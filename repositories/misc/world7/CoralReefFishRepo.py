from typing import List

from definitions.misc.world7.coralReefFish import CoralReefFish
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class CoralReefFishRepo(Repository[CoralReefFish]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Spelunking"]

    @classmethod
    def generateRepo(cls) -> None:
        # Spelunky[19] stores each fish tuple as x,y,mapId,cost coefficient,
        # cost exponent, fish x offset, and raw fish y offset.
        fishData = getFromMixedArray(cls.getSection(), respectDelimiter=True)[19]
        for index, rawFish in enumerate(fishData):
            fish = CoralReefFish.fromList([index] + rawFish.split(","))
            cls.addList(fish)
            cls.add(str(index), fish)
