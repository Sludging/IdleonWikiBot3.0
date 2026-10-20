from typing import List

from definitions.misc.world7.coralKidUpgrade import CoralKidUpgrade
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class CoralKidUpgradeRepo(Repository[CoralKidUpgrade]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Spelunking"]

    @classmethod
    def generateRepo(cls) -> None:
        descriptions = getFromMixedArray(cls.getSection(0), respectDelimiter=True)[25]
        if len(descriptions) != 12:
            raise ValueError(
                f"CoralKidUpgradeRepo: expected 12 descriptions in Spelunky[25], found {len(descriptions)}"
            )

        for index, description in enumerate(descriptions):
            upgrade = CoralKidUpgrade(
                index=index,
                description=description,
                mode="original" if index < 6 else "singularity",
            )
            cls.addList(upgrade)
            cls.add(str(index), upgrade)

