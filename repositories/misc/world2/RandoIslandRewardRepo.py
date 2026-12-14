import re
from typing import List

from definitions.misc.world2.RandoIslandReward import RandoIslandReward
from repositories.master.Repository import Repository


class RandoIslandRewardRepo(Repository[RandoIslandReward]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["ExpeditionRewardCosts", "ExpeditionRewardPurchases", "ExpeditionIslandRefresh"]

    @classmethod
    def generateRepo(cls) -> None:
        costSource = cls.getSection(0).split("this._GenINFO.push(this._DL1)")[1]
        initialCosts = re.findall(
            r'this\._DL1\.push\((\d+)(?:\s*\*\s*Math\.pow\((\d+(?:\.\d+)?),)?',
            costSource,
        )
        refreshedCosts = {
            int(index): (baseCost, costGrowth)
            for index, baseCost, costGrowth in re.findall(
                r'this\._GenINFO\[3\]\[(\d+)\]\s*=\s*(\d+)\s*\*\s*Math\.pow\((\d+(?:\.\d+)?),',
                cls.getSection(2),
            )
        }
        purchaseSource = cls.getSection(1).split("} else if (1 == this._GenINFO[1]) {")[1]
        drops = {
            int(index): (itemId, rawQuantity)
            for index, itemId, rawQuantity in re.findall(
                r'(\d+)\s*==\s*\w+\s*(?:\?|&&)\s*\w+\._customBlock_DropSomething\("([^"]+)",\s*(\d+),',
                purchaseSource,
            )
        }

        for index, (initialBaseCost, initialCostGrowth) in enumerate(initialCosts):
            # Refresh changes only assigned rows; the book retains its initial cost.
            refreshedBaseCost, refreshedCostGrowth = refreshedCosts.get(
                index, (initialBaseCost, initialCostGrowth or None)
            )
            itemId, rawQuantity = drops.get(index, (None, None))
            toAdd = RandoIslandReward(
                index=index,
                initialBaseCost=initialBaseCost,
                initialCostGrowth=initialCostGrowth or None,
                refreshedBaseCost=refreshedBaseCost,
                refreshedCostGrowth=refreshedCostGrowth,
                itemId=itemId,
                bookPayload=rawQuantity if itemId == "TalentBook1" else None,
            )
            cls.addList(toAdd)
            cls.add(f"{index}", toAdd)
