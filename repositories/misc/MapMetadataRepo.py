import re
from decimal import Decimal
from typing import List

from definitions.misc.MapMetadata import MapMetadata
from repositories.master.Repository import Repository


class MapMetadataRepo(Repository[MapMetadata]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["NonAFKscreens", "MapMulticharReq"]

	@classmethod
	def generateRepo(cls) -> None:
		assignmentPattern = r"\.h\[\s*(\d+)\s*\]\s*=\s*([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?)(?=\s*[,);])"
		assignments = re.findall(assignmentPattern, cls.getSection())
		gateAssignments = re.findall(assignmentPattern, cls.getSection(1))
		metadata = MapMetadata(
			nonAfkScreenDestinations = {
				mapId: int(Decimal(destination)) for mapId, destination in assignments
			},
			multiCharacterPortalRequirements = {
				mapId: int(Decimal(requiredCharacters)) for mapId, requiredCharacters in gateAssignments
			},
		)
		cls.add("metadata", metadata)
		cls.addList(metadata)
