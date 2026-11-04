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
        return ["Spelunking", "CoralKidDivinityRequirements"]

    @classmethod
    def generateRepo(cls) -> None:
        descriptions = getFromMixedArray(cls.getSection(0), respectDelimiter=True)[25]
        if len(descriptions) != 12:
            raise ValueError(
                f"CoralKidUpgradeRepo: expected 12 descriptions in Spelunky[25], found {len(descriptions)}"
            )

        try:
            requirements = [int(value) for value in cls.getSection(1).split(",")]
        except (AssertionError, ValueError) as error:
            raise ValueError(
                "CoralKidUpgradeRepo: missing or invalid CoralKidDivinityRequirements; expected comma-separated integers"
            ) from error
        if len(requirements) < len(descriptions):
            raise ValueError(
                f"CoralKidUpgradeRepo: expected at least {len(descriptions)} Divinity requirements, found {len(requirements)}"
            )

        for index, description in enumerate(descriptions):
            upgrade = CoralKidUpgrade(
                index=index,
                description=description,
                mode="original" if index < 6 else "singularity",
                requiredTotalDivinityLevel=requirements[index],
            )
            cls.addList(upgrade)
            cls.add(str(index), upgrade)

