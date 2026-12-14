import re
from typing import List

from definitions.misc.world3.LibraryMetadata import (
    LibraryArenaMembershipBonus, LibraryMetadata, LibraryVipTalent,
)
from repositories.master.Repository import Repository
from repositories.misc.RandoListRepo import RandoListDescriptions, RandoListRepo


_NUMBER = r'(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?'


def _one(pattern: str, source: str, description: str):
    matches = list(re.finditer(pattern, source, re.DOTALL))
    if len(matches) != 1:
        raise ValueError(f"Library metadata: expected one {description}, found {len(matches)}")
    return matches[0]


def _number(value: str):
    number = float(value)
    return int(number) if number.is_integer() else number


class LibraryMetadataRepo(Repository[LibraryMetadata]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/3"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["LibraryCharge", "LibraryMaximum", "LibraryMembership", "LibraryVipCap", "LibraryVipCheckout"]

    @classmethod
    def initialise(cls, codeReader, log: bool = True, export: bool = True) -> None:
        for section in cls.getSections():
            count = codeReader.sectionMatchCounts.get(section, 0)
            if count != 1 or not codeReader.getSection(section):
                raise ValueError(f"Library metadata: expected one nonempty {section} section, found {count}")
        super().initialise(codeReader, log, export)

    @classmethod
    def initDependencies(cls, log = True) -> None:
        RandoListRepo.initialise(cls.codeReader, log)

    @classmethod
    def generateRepo(cls) -> None:
        charge, maximum, membership, cap, checkout = (cls.getSection(i) for i in range(len(cls.sections)))

        base = _one(rf'Math\.round\(\s*({_NUMBER})\s*\+', maximum, 'base maximum level')
        oxygen = _one(
            rf'({_NUMBER})\s*\*\s*Math\.min\(\s*\w+\.asNumber\(\s*\w+\.engine\.getGameAttribute\("Atoms"\)\[(\d+)\]\s*\)\s*,\s*({_NUMBER})\s*\)',
            maximum, 'oxygen maximum increase',
        )
        if _number(oxygen.group(3)) != 1:
            raise ValueError('Library metadata: oxygen bonus is not capped at one atom')
        achievement_pattern = (
            rf'Math\.min\(\s*({_NUMBER})\s*,\s*Math\.max\(\s*0\s*,\s*({_NUMBER})\s*\*\s*'
            r'\w+\._customBlock_AchieveStatus\(\s*(\d+)\s*\)\s*\)\s*\)'
        )
        maximum_achievement = _one(achievement_pattern, maximum, 'maximum level achievement')
        charge_achievement = _one(achievement_pattern, charge, 'charge rate achievement')
        if (maximum_achievement.group(3) != charge_achievement.group(3)
                or _number(maximum_achievement.group(1)) != _number(maximum_achievement.group(2))
                or _number(charge_achievement.group(1)) != _number(charge_achievement.group(2))):
            raise ValueError('Library metadata: achievement bonuses have incompatible indices or caps')

        arena_pattern = (
            rf'({_NUMBER})\s*\*\s*\w+\._customBlock_Breeding\(\s*"PetArenaBonus"\s*,\s*"0"\s*,\s*(\d+)\s*,\s*0\s*\)'
        )
        arena = [LibraryArenaMembershipBonus(arenaBonusIndex=int(m.group(2)), membershipIncrease=_number(m.group(1)))
                 for m in re.finditer(arena_pattern, membership)]
        if (not arena or len({item.arenaBonusIndex for item in arena}) != len(arena)
                or len(re.findall(r'_customBlock_Breeding\(\s*"PetArenaBonus"', membership)) != len(arena)):
            raise ValueError('Library metadata: missing, duplicate, or unsupported arena membership bonuses')

        limit = _one(
            rf'Math\.min\(\s*(\d+)\s*,\s*\w+\.engine\.getGameAttribute\("CustomLists"\)\.h\.RANDOlist\[(\d+)\]\.length\s*\)',
            cap, 'VIP talent cap',
        )
        if int(limit.group(2)) != RandoListDescriptions.vipMembershipStarTalent.value - 1:
            raise ValueError('Library metadata: VIP talent cap references a different random list')
        _one(
            rf'_customBlock_Labb\(\s*"VIPmembership"[^)]*\)\s*>=\s*\w+\.asNumber\(\s*\w+\.engine\.getGameAttribute\("CustomLists"\)\.h\.RANDOlist\[{limit.group(2)}\]\[',
            cap, 'VIP membership threshold lookup',
        )
        thresholds = RandoListRepo.get(RandoListDescriptions.vipMembershipStarTalent)
        if thresholds is None or not thresholds.elements:
            raise ValueError('Library metadata: VIP membership thresholds are missing')
        talent_base = _one(
            rf'_customBlock_addImgInst\(\s*"UISkillIcon"\s*\+\s*Math\.round\(\s*(\d+)\s*\+\s*\w+\.asNumber\(this\._GenINFO\[(\d+)\]\)\s*\)',
            checkout, 'VIP talent base',
        )
        talent_assignment = _one(
            r'this\.[\w$]+\s*=\s*Math\.round\(\s*(\d+)\s*\+\s*\w+\.asNumber\(this\._GenINFO\[(\d+)\]\)\s*\)',
            checkout, 'VIP talent checkout index',
        )
        if talent_base.groups() != talent_assignment.groups():
            raise ValueError('Library metadata: displayed and checked-out VIP talent indices differ')
        cost = _one(
            rf'getGameAttribute\("OptionsListAccount"\)\[\d+\]\s*=\s*Math\.round\(\s*\w+\.asNumber\(\s*\w+\.engine\.getGameAttribute\("OptionsListAccount"\)\[\d+\]\s*\)\s*-\s*(\d+)\s*\)',
            checkout, 'VIP checkout book cost',
        )
        minimum = _one(
            r'\.randomInt\(\s*(\d+)\s*,\s*0\s*\|\s*\w+\._customBlock_WorkbenchStuff\(\s*"maxBookLv"',
            checkout, 'VIP minimum book level',
        )
        talents = [LibraryVipTalent(skillIndex=int(talent_base.group(1)) + index, requiredMembership=threshold)
                   for index, threshold in enumerate(thresholds.elements[:int(limit.group(1))])]
        metadata = LibraryMetadata(
            baseMaximumLevel=int(base.group(1)),
            oxygenAtomIndex=int(oxygen.group(2)),
            oxygenMaximumIncrease=int(oxygen.group(1)),
            checkoutAchievementIndex=int(maximum_achievement.group(3)),
            checkoutAchievementMaximumIncrease=int(maximum_achievement.group(1)),
            checkoutAchievementChargeRateIncrease=_number(charge_achievement.group(1)),
            vipMinimumBookLevel=int(minimum.group(1)),
            vipCheckoutBookCost=int(cost.group(1)),
            arenaMembershipBonuses=arena,
            vipTalents=talents,
        )
        cls.add('Library', metadata)
        cls.addList(metadata)
