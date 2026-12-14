from typing import List

from definitions.misc.world7.menagerieMission import MenagerieMission
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class MenagerieMissionRepo(Repository[MenagerieMission]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Research"]

    @classmethod
    def generateRepo(cls) -> None:
        research = getFromMixedArray(cls.getSection(), respectDelimiter=True)
        descriptions, increments, initialRequirements, labels = (
            research[index] for index in (52, 53, 54, 55)
        )
        if len({len(descriptions), len(increments), len(initialRequirements)}) != 1:
            raise ValueError("MenagerieMissionRepo: Research[52:55] arrays must have aligned lengths")
        if len(labels) > len(descriptions):
            raise ValueError("MenagerieMissionRepo: Research[55] labels cannot exceed Research[52:55] length")

        for index, (description, increment, initialRequirement) in enumerate(
            zip(descriptions, increments, initialRequirements)
        ):
            label = labels[index] if index < len(labels) else ""
            mission = MenagerieMission(
                index=index,
                description=description,
                label=label,
                initialRequirement=initialRequirement,
                requirementIncrement=increment,
            )
            cls.addList(mission)
            cls.add(str(index), mission)
