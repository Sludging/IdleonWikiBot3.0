import re
from typing import List

from definitions.misc.world2.ExpeditionUnlockCost import ExpeditionUnlockCost
from repositories.master.Repository import Repository


class ExpeditionUnlockCostRepo(Repository[ExpeditionUnlockCost]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["ExpeditionIslandRefresh"]

    @classmethod
    def generateRepo(cls) -> None:
        surcharges = re.findall(
            r'(\d+)\s*==\s*this\._DN3\s*(?:\?|&&)\s*\(this\._DN2\s*=\s*(\d+)\)',
            cls.getSection(),
        )
        for ownedCount, additionalCost in surcharges:
            toAdd = ExpeditionUnlockCost(
                ownedCount=ownedCount,
                additionalCost=additionalCost,
            )
            cls.addList(toAdd)
            cls.add(ownedCount, toAdd)
