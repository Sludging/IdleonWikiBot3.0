import re
from typing import List

from definitions.misc.world2.ExpeditionIsland import ExpeditionIsland
from helpers.HelperFunctions import replaceUnderscores
from repositories.master.Repository import Repository


class ExpeditionIslandRepo(Repository[ExpeditionIsland]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["ExpeditionIslandIdentity", "ExpeditionIslandRefresh"]

    @classmethod
    def generateRepo(cls) -> None:
        identityRows = cls.getSection(0).split("this._GenINFO.push(this._DL1)")
        descriptions = re.findall(r'this\._DL1\.push\("([^"]*)"\)', identityRows[0])
        names = re.findall(r'this\._DL1\.push\("([^"]*)"\)', identityRows[1])
        baseCosts = re.findall(
            r'this\._DL1\.push\(Math\.round\((\d+)\s*\+\s*this\._DN2\)\)',
            cls.getSection(1),
        )

        for index, (name, description, baseCost) in enumerate(
            zip(names, descriptions, baseCosts, strict=True)
        ):
            toAdd = ExpeditionIsland(
                index=index,
                name=replaceUnderscores(name),
                description=replaceUnderscores(description),
                unlockBaseCost=baseCost,
            )
            cls.addList(toAdd)
            cls.add(f"{index}", toAdd)
