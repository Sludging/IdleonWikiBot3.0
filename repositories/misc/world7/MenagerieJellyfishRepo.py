import re
from typing import List, Optional

from definitions.misc.world7.menagerieJellyfish import (
    MenagerieJellyfish,
    MenagerieJellyfishCurrency,
    MenagerieJellyfishReward,
    MenagerieJellyfishUpgrade,
)
from repositories.item.ItemDetailRepo import ItemDetailRepo
from repositories.master.Repository import Repository
from repositories.misc.world7.MenagerieUnlockRepo import MenagerieUnlockRepo


class MenagerieJellyfishRepo(Repository[MenagerieJellyfish]):
    _labels = (
        "Purple Shell/Lumi purchases",
        "Blue Ladle donation",
        "Red Spelunking page reading",
        "Silver Obol upgrades",
        "Yellow Construction bonuses",
        "Green Gallery nametag reward",
    )
    _purple_upgrades = ("Shell purchase", "Lumi gains")
    _silver_upgrades = ("Miscellaneous Obol bonuses", "Automatic fragment conversion")
    _yellow_upgrades = ("Build speed", "Construction EXP", "Flaggy rate", "Lumi gains")

    @classmethod
    def initDependencies(cls, log=True) -> None:
        ItemDetailRepo.initialise(cls.codeReader, log)
        MenagerieUnlockRepo.initialise(cls.codeReader, log)

    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["JellyfishUnlocks", "JellyfishConstructionBonuses", "JellyfishActions"]

    @classmethod
    def _required(cls, pattern: str, text: str, name: str, flags: int = 0) -> re.Match:
        matches = list(re.finditer(pattern, text, flags))
        if len(matches) != 1:
            raise ValueError(f"Menagerie jellyfish source must contain exactly one {name}")
        return matches[0]

    @classmethod
    def _panel_branches(cls, text: str) -> dict:
        markers = list(re.finditer(r"(?<![\w$])(\d+)\s*==\s*this\._PersonalNUM\b", text))
        branches = {}
        for position, marker in enumerate(markers):
            panel = int(marker.group(1))
            if panel not in range(1, 7) or panel in branches:
                raise ValueError("Menagerie jellyfish panel source has invalid or duplicate panel branches")
            end = markers[position + 1].start() if position + 1 < len(markers) else len(text)
            branches[panel] = text[marker.start():end]
        if set(branches) != set(range(1, 7)):
            raise ValueError("Menagerie jellyfish source must contain all six panel branches")
        return branches

    @classmethod
    def generateRepo(cls) -> None:
        unlock_source, construction_source, actions_source = (cls.getSection(i) for i in range(3))

        unlock_pairs = [
            (int(panel), int(unlock))
            for panel, unlock in re.findall(
                r"\(\s*(\d+)\s*==\s*[\w.$]+\s*&&\s*1\s*==\s*[\w.$]+\._customBlock_MenagerieStuff\(\s*\"UnlockOwned\"\s*,\s*(\d+)\s*,\s*0\s*\)\s*\)",
                unlock_source,
            )
        ]
        if len(unlock_pairs) != 6 or {panel for panel, _ in unlock_pairs} != set(range(6)):
            raise ValueError("Menagerie jellyfish unlock source must map native panel indices 0 through 5")
        unlock_ids = dict(unlock_pairs)

        coefficient_array = cls._required(
            r'return\s+[\w$]+\.asNumber\(\s*\[\s*((?:"\d+"|\d+)(?:\s*,\s*(?:"\d+"|\d+))*)\s*\]\s*\[',
            construction_source,
            "literal construction bonus array",
        )
        yellow_coefficients = [int(value.strip().strip('"')) for value in coefficient_array.group(1).split(",")]
        if len(yellow_coefficients) != 4:
            raise ValueError("Menagerie construction bonus array must contain four coefficients")

        branches = cls._panel_branches(actions_source)
        purple_branch, blue_branch, silver_branch, green_branch = (
            branches[1], branches[2], branches[4], branches[6]
        )
        purple_cost_slots = [int(slot) for slot in re.findall(r'"PinkJellyCosts"\s*,\s*(\d+)\s*,', purple_branch)]
        if sorted(purple_cost_slots) != [0, 0, 1, 1]:
            raise ValueError("Menagerie Purple source must associate both purchase slots with checks and debits")
        purple_currency_ids = set(re.findall(
            r'getGameAttribute\(\s*"([A-Za-z_$][\w$]*)"\s*\)\s*>=\s*[\w.$]+\._customBlock_MenagerieStuff\(\s*"PinkJellyCosts"',
            purple_branch,
        ))
        if len(purple_currency_ids) != 1:
            raise ValueError("Menagerie Purple purchase currency association is unsupported")
        purple_currency_id = purple_currency_ids.pop()
        purple = [MenagerieJellyfishUpgrade(index=i, label=label) for i, label in enumerate(cls._purple_upgrades)]

        owned_ids = set(re.findall(r"_ItemsAndStorageOWNED\s*\.\s*h\s*\.\s*([A-Za-z_$][\w$]*)", blue_branch))
        removed_ids = set(re.findall(r'_customBlock_removeitems\(\s*"([A-Za-z_$][\w$]*)"', blue_branch))
        if len(owned_ids) != 1 or owned_ids != removed_ids:
            raise ValueError("Menagerie Blue donation item source association is unsupported")
        blue_currency = MenagerieJellyfishCurrency(kind="item", id=owned_ids.pop())

        silver_caps = {}
        for match in re.finditer(
            r'(?:&&|\()\s*(\d+)\s*>\s*[\w.$]+\.asNumber\(\s*[\w.$]+\.engine\.getGameAttribute\(\s*"Menagerie"\s*\)\s*\[\s*0\s*\]\s*\[\s*(9|10)\s*\]\s*\)',
            silver_branch,
        ):
            slot, cap = int(match.group(2)), int(match.group(1))
            if slot in silver_caps:
                raise ValueError("Menagerie Silver source has duplicate upgrade caps")
            silver_caps[slot] = cap
        if set(silver_caps) != {9, 10} or any(cap <= 0 for cap in silver_caps.values()):
            raise ValueError("Menagerie Silver source must associate positive caps with upgrade slots 9 and 10")
        silver_currency_ids = set(re.findall(
            r'getGameAttribute\(\s*"CurrenciesOwned"\s*\)\s*\.\s*h\s*\.\s*([A-Za-z_$][\w$]*)\s*\)\s*>=\s*[\w.$]+\._customBlock_MenagerieStuff\(\s*"SilverJellyCosts"',
            silver_branch,
        ))
        if len(silver_currency_ids) != 1:
            raise ValueError("Menagerie Silver upgrade currency association is unsupported")
        silver = [
            MenagerieJellyfishUpgrade(index=0, label=cls._silver_upgrades[0], maxLevel=silver_caps[9]),
            MenagerieJellyfishUpgrade(index=1, label=cls._silver_upgrades[1], maxLevel=silver_caps[10]),
        ]

        requirement_matches = list(re.finditer(
            r'(?:&&|\()\s*(\d+)\s*<=\s*[\w.$]+\.asNumber\(\s*[\w.$]+\.engine\.getGameAttribute\(\s*"Spelunk"\s*\)\s*\[\s*17\s*\]\s*\[\s*(\d+)\s*\]\s*\)',
            green_branch,
        ))
        if len(requirement_matches) != 1:
            raise ValueError("Menagerie Green source must contain one Gallery slot requirement")
        required_count, gallery_slot = map(int, requirement_matches[0].groups())
        reward_match = cls._required(
            r'_customBlock_DropSomething\(\s*"([A-Za-z_$][\w$]*)"\s*,\s*(\d+)\s*,',
            green_branch,
            "Green reward item association",
        )
        reward_item, reward_quantity = reward_match.group(1), int(reward_match.group(2))
        if required_count <= 0 or gallery_slot <= 0 or reward_quantity <= 0:
            raise ValueError("Menagerie Green source facts must use positive requirement and reward quantities")
        if not ItemDetailRepo.contains(reward_item):
            raise ValueError(f"Menagerie Green reward item {reward_item} is not defined in ItemDetailRepo")
        candidates = [
            item.internalID for _, item in ItemDetailRepo.items()
            if item.ID == gallery_slot and item.Type == "Nametag"
        ]
        if len(candidates) != 1:
            raise ValueError(f"Menagerie Gallery slot {gallery_slot} must resolve to one ordinary Nametag item")
        green_reward = MenagerieJellyfishReward(
            requirementType="galleryDeposit",
            requiredItem=candidates[0],
            requiredCount=required_count,
            rewardItem=reward_item,
            rewardQuantity=reward_quantity,
        )

        for index in range(6):
            unlock_id = unlock_ids[index]
            unlock = MenagerieUnlockRepo.get(str(unlock_id))
            color_match = re.search(r"\b([A-Z][a-z]+)\s+Jellyfish\b", unlock.description)
            if not color_match:
                raise ValueError(f"Menagerie unlock {unlock_id} description has no jellyfish color")
            currency: Optional[MenagerieJellyfishCurrency] = None
            upgrades = []
            reward = None
            if index == 0:
                currency = MenagerieJellyfishCurrency(kind="account", id=purple_currency_id)
                upgrades = purple
            elif index == 1:
                currency = blue_currency
            elif index == 3:
                currency = MenagerieJellyfishCurrency(kind="account", id=silver_currency_ids.pop())
                upgrades = silver
            elif index == 4:
                upgrades = [
                    MenagerieJellyfishUpgrade(index=i, label=label, bonusPerLevel=coefficient)
                    for i, (label, coefficient) in enumerate(zip(cls._yellow_upgrades, yellow_coefficients))
                ]
            elif index == 5:
                reward = green_reward
            record = MenagerieJellyfish(
                index=index,
                color=color_match.group(1),
                unlockId=unlock_id,
                description=unlock.description,
                label=cls._labels[index],
                currency=currency,
                upgrades=upgrades,
                reward=reward,
            )
            cls.add(str(index), record)
            cls.addList(record)
