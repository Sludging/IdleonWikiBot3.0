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
        rows = [research[index] for index in (52, 53, 54, 55)]
        if len({len(row) for row in rows}) != 1:
            raise ValueError("MenagerieMissionRepo: Research[52:56] arrays must have aligned lengths")

        descriptions, increments, initialRequirements, labels = rows
        for index, (description, increment, initialRequirement, label) in enumerate(
            zip(descriptions, increments, initialRequirements, labels)
        ):
            mission = MenagerieMission(
                index=index,
                description=description,
                label=label,
                initialRequirement=initialRequirement,
                requirementIncrement=increment,
            )
            cls.addList(mission)
            cls.add(str(index), mission)
