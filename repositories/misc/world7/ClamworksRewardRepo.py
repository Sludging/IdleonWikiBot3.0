from typing import List

from definitions.misc.world7.clamworksReward import ClamworksReward
from helpers.HelperFunctions import getFromSplitArray, replaceUnderscores
from repositories.master.Repository import Repository


class ClamworksRewardRepo(Repository[ClamworksReward]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Spelunking"]

    @classmethod
    def generateRepo(cls) -> None:
        rewards = getFromSplitArray(cls.getSection())[30]
        for index, description in enumerate(rewards):
            reward = ClamworksReward(
                index=index,
                description=replaceUnderscores(description),
                requiredWorkerClassLevel=index + 1,
            )
            cls.add(f"{index}", reward)
            cls.addList(reward)
