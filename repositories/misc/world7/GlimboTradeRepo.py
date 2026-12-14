from typing import List

from definitions.misc.world7.glimboTrade import GlimboTrade
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class GlimboTradeRepo(Repository[GlimboTrade]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Research"]

    @classmethod
    def generateRepo(cls) -> None:
        research = getFromMixedArray(cls.getSection(), replaceUnderscores=False, respectDelimiter=True)
        rows = [research[index] for index in (26, 27, 28, 29)]
        if len({len(row) for row in rows}) != 1:
            raise ValueError("GlimboTradeRepo: Research[26:30] arrays must have aligned lengths")

        vaultUpgradeIndexes, costItems, costScalings, enhancedMaxLevelEligibility = rows
        for index, (vaultUpgradeIndex, costItem, costScaling, eligibility) in enumerate(
            zip(vaultUpgradeIndexes, costItems, costScalings, enhancedMaxLevelEligibility)
        ):
            trade = GlimboTrade(
                index=index,
                vaultUpgradeIndex=vaultUpgradeIndex,
                costItem=costItem,
                costScaling=costScaling,
                enhancedMaxLevelEligible=eligibility,
            )
            cls.addList(trade)
            cls.add(str(index), trade)
