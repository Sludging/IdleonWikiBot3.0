import re
from typing import List

from definitions.misc.world2.FractalIslandReward import FractalIslandReward
from helpers.HelperFunctions import replaceUnderscores
from repositories.master.Repository import Repository


class FractalIslandRewardRepo(Repository[FractalIslandReward]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/2"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["FractalIslandRewards"]

    @classmethod
    def generateRepo(cls) -> None:
        descriptions = re.findall(r'this\._DL1\.push\("([^"]*)"\)', cls.getSection())
        requiredHours = re.findall(
            r'this\._DL1\.push\((\d+(?:[eE][+-]?\d+)?)\)',
            cls.getSection(),
        )
        for index, (description, hours) in enumerate(zip(descriptions, requiredHours, strict=True)):
            toAdd = FractalIslandReward(
                index=index,
                description=replaceUnderscores(description),
                requiredHours=int(float(hours)),
            )
            cls.addList(toAdd)
            cls.add(f"{index}", toAdd)
