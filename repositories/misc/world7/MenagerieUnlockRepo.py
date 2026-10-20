from typing import List

from definitions.misc.world7.menagerieUnlock import MenagerieUnlock
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class MenagerieUnlockRepo(Repository[MenagerieUnlock]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Research"]

    @classmethod
    def generateRepo(cls) -> None:
        research = getFromMixedArray(cls.getSection(), respectDelimiter=True)
        descriptions, tooltips = research[56], research[62]
        if len(descriptions) != len(tooltips):
            raise ValueError("MenagerieUnlockRepo: Research[56] and Research[62] arrays must have aligned lengths")

        for index, (description, tooltip) in enumerate(zip(descriptions, tooltips)):
            unlock = MenagerieUnlock(index=index, description=description, tooltip=tooltip)
            cls.addList(unlock)
            cls.add(str(index), unlock)
