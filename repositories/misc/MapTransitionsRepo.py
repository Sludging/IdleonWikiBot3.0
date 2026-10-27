from typing import List

from definitions.misc.MapTransition import MapTransition
from helpers.HelperFunctions import getFromArrayArray
from repositories.master.Repository import Repository
from repositories.misc.MapNameRepo import MapNameRepo
from repositories.misc.MapPortalsRepo import MapPortalsRepo


class MapTransitionsRepo(Repository[MapTransition]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["SceneTransitions"]

	@classmethod
	def initDependencies(cls, log = True) -> None:
		MapNameRepo.initialise(cls.codeReader, log)
		MapPortalsRepo.initialise(cls.codeReader, log)

	@classmethod
	def generateRepo(cls) -> None:
		sceneMapIds = {}
		for mapName in MapNameRepo.itemsList():
			# Match the game's MapName.indexOf when placeholder scene names repeat.
			sceneMapIds.setdefault(mapName.intName, mapName.id)

		# Keep each map's position; this helper flattens its two-field transition rows.
		data = getFromArrayArray(cls.getSection(), repU = False)
		for sourceMapId, rows in enumerate(data):
			mapInfo = MapPortalsRepo.get(f"{sourceMapId}")
			requirements = mapInfo.portalRequirements if mapInfo is not None else []
			for rowIndex in range(0, len(rows), 2):
				transitionIndex = rowIndex // 2
				destinationScene = rows[rowIndex + 1]
				# Map-unlock UI starts at row 1 and passes j - 1 to CanWeEnterPortal.
				# Source: codefiles/idleon1.24.txt:125295-125310.
				requirementIndex = transitionIndex - 1 if transitionIndex > 0 else None
				initialRequirement = (
					requirements[requirementIndex]
					if requirementIndex is not None and requirementIndex < len(requirements)
					else None
				)
				toAdd = MapTransition(
					sourceMapId = sourceMapId,
					transitionIndex = transitionIndex,
					transitionCode = rows[rowIndex],
					destinationScene = destinationScene,
					destinationMapId = sceneMapIds.get(destinationScene),
					requirementIndex = requirementIndex,
					initialRequirement = initialRequirement
				)
				cls.add(f"{sourceMapId}:{transitionIndex}", toAdd)
				cls.addList(toAdd)
