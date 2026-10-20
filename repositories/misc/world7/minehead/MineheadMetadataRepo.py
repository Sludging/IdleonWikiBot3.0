import json
import re
from typing import List

from definitions.misc.world7.minehead.MineheadMetadata import MineheadGridSize, MineheadMetadata
from helpers.CustomTypes import Numeric
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class MineheadMetadataRepo(Repository[MineheadMetadata]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Research", "MineheadUpgradeDescriptions"]

    @classmethod
    def generateRepo(cls) -> None:
        research = getFromMixedArray(cls.getSection(0), respectDelimiter = True)
        try:
            gridRows = research[9]
        except IndexError as error:
            raise ValueError("MineheadMetadataRepo: Research section has no grid progression at data[9]") from error

        gridSizes = []
        for level, row in enumerate(gridRows):
            dimensions = row.split(",")
            if len(dimensions) != 2 or any(re.fullmatch(r"\d+", value) is None for value in dimensions):
                raise ValueError(
                    f"MineheadMetadataRepo: invalid grid dimensions at Research[9][{level}]: {row!r}"
                )
            gridSizes.append(MineheadGridSize(width = dimensions[0], height = dimensions[1]))

        upgradeDescriptions = cls.getSection(1)
        damageMultiplier = cls._extractSchedule(upgradeDescriptions, 12, "damage multiplier")
        additivePercent = cls._extractSchedule(upgradeDescriptions, 17, "additive percent")
        metadata = MineheadMetadata(
            gridSizesByLevel = gridSizes,
            damageMultiplierByQuantity = damageMultiplier,
            additivePercentByQuantity = additivePercent,
        )
        cls.add("metadata", metadata)
        cls.addList(metadata)

    @classmethod
    def _extractSchedule(cls, section: str, quantityIndex: int, label: str) -> List[Numeric]:
        # Bind each schedule only to its semantic quantity lookup, not to obfuscated identifiers.
        pattern = re.compile(
            r'(?P<schedule>"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\')'
            r'\s*\.\s*split\(\s*(["\'])\s+\2\s*\)\s*'
            r'\[\s*0\s*\|\s*(?:[A-Za-z_$][\w$]*\s*\.\s*)+'
            r'_customBlock_Minehead\(\s*(["\'])UpgradeQTY\3\s*,\s*'
            + str(quantityIndex)
            + r'\s*,\s*0\s*\)\s*\]'
        )
        matches = list(pattern.finditer(section))
        if len(matches) != 1:
            raise ValueError(
                f"MineheadMetadataRepo: expected one {label} schedule for "
                f'UpgradeQTY index {quantityIndex}, found {len(matches)}'
            )

        try:
            values = json.loads(matches[0].group("schedule"))
        except json.JSONDecodeError as error:
            raise ValueError(f"MineheadMetadataRepo: invalid {label} schedule literal") from error
        entries = values.split(" ")
        if not entries or any(re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", value) is None for value in entries):
            raise ValueError(f"MineheadMetadataRepo: {label} schedule contains a non-numeric value")
        return [float(value) if "." in value else int(value) for value in entries]
