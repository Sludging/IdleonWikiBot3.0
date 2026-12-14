from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class LibraryArenaMembershipBonus(IdleonModel):
    arenaBonusIndex: Integer
    membershipIncrease: Numeric


class LibraryVipTalent(IdleonModel):
    skillIndex: Integer
    requiredMembership: Numeric


class LibraryMetadata(IdleonModel):
    baseMaximumLevel: Integer
    oxygenAtomIndex: Integer
    oxygenMaximumIncrease: Integer
    checkoutAchievementIndex: Integer
    checkoutAchievementMaximumIncrease: Integer
    checkoutAchievementChargeRateIncrease: Numeric
    vipMinimumBookLevel: Integer
    vipCheckoutBookCost: Integer
    arenaMembershipBonuses: List[LibraryArenaMembershipBonus]
    vipTalents: List[LibraryVipTalent]
