import re
from typing import List

from definitions.misc.ballotRotation import BallotRotation
from helpers.CodeReader import CodeReader
from repositories.master.Repository import Repository


class BallotRotationRepo(Repository[BallotRotation]):
    @classmethod
    def getCategory(cls) -> str:
        return "Misc"

    @classmethod
    def getSections(cls) -> List[str]:
        return [
            "BonusBallotRotationOffset",
            "BonusBallotRotationPeriod",
            "MultiMeritocracyRotationOffset",
            "MultiMeritocracyRotationPeriod",
        ]

    @classmethod
    def initialise(cls, codeReader: CodeReader, log: bool = True, export: bool = True) -> None:
        # The base initializer silently returns on a missing first section.
        for section in cls.getSections():
            count = codeReader.sectionMatchCounts.get(section, 0)
            if count != 1 or not codeReader.getSection(section):
                raise ValueError(
                    f"BallotRotationRepo: expected one nonempty {section} section, found {count}"
                )
        try:
            super().initialise(codeReader, log, export)
        except Exception:
            cls.codeReader = None
            raise

    @classmethod
    def generateRepo(cls) -> None:
        for key, sectionIndex in (("bonus_ballot", 0), ("multi_meritocracy", 2)):
            offset = re.fullmatch(r"\s*([+-]?\d+)\s*", cls.getSection(sectionIndex))
            period = re.fullmatch(
                r"\s*(?P<period>\d+)\s*-\s*\([^;{}]*?"
                r"\b(?P=period)\s*\*\s*Math\.floor\([^;{}]*?/\s*"
                r"(?P=period)\s*\)\s*\)\s*",
                cls.getSection(sectionIndex + 1),
                re.DOTALL,
            )
            if offset is None:
                raise ValueError(f"BallotRotationRepo: {key} offset must be one integer literal")
            if period is None:
                raise ValueError(f"BallotRotationRepo: {key} countdown must use one consistent integer period")

            rotation = BallotRotation(
                periodSeconds=int(period.group("period")),
                offsetSeconds=int(offset.group(1)),
            )
            cls.add(key, rotation)
            cls.addList(rotation)
