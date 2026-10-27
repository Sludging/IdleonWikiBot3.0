import re
from typing import List

from definitions.misc.world2.TrashIslandReward import TrashIslandReward
from repositories.master.Repository import Repository


class TrashIslandRewardRepo(Repository[TrashIslandReward]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["ExpeditionRewardCosts", "ExpeditionRewardPurchases", "ExpeditionIslandRefresh"]

    @classmethod
    def generateRepo(cls) -> None:
        costSource = cls.getSection(0).split("this._GenINFO.push(this._DL1)")[0]
        costs = re.findall(
            r'this\._DL1\.push\((\d+)(?:\s*\*\s*Math\.pow\((\d+(?:\.\d+)?),)?',
            costSource,
        )
        refreshedCosts = {
            int(index): (baseCost, costGrowth)
            for index, baseCost, costGrowth in re.findall(
                r'this\._GenINFO\[2\]\[(\d+)\]\s*=\s*(\d+)\s*\*\s*Math\.pow\((\d+(?:\.\d+)?),',
                cls.getSection(2),
            )
        }
        purchaseSource = cls.getSection(1).split("} else if (1 == this._GenINFO[1]) {")[0]
        drops = {
            int(index): (itemId, rawQuantity)
            for index, itemId, rawQuantity in re.findall(
                r'(\d+)\s*==\s*\w+\s*(?:\?|&&)\s*\w+\._customBlock_DropSomething\("([^"]+)",\s*(\d+),',
                purchaseSource,
            )
        }

        for index, (baseCost, costGrowth) in enumerate(costs):
            baseCost, costGrowth = refreshedCosts.get(index, (baseCost, costGrowth or None))
            itemId, rawQuantity = drops.get(index, (None, None))
            toAdd = TrashIslandReward(
                index=index,
                baseCost=baseCost,
                costGrowth=costGrowth,
                itemId=itemId,
                bookPayload=rawQuantity if itemId == "TalentBook1" else None,
            )
            cls.addList(toAdd)
            cls.add(f"{index}", toAdd)
