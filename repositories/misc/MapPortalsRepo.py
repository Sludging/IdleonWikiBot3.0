from typing import List

from definitions.misc.MapInfo import MapInfo
from helpers.HelperFunctions import getFrom4dArray, getFromSplit
from repositories.enemies.EnemyDetailsRepo import EnemyDetailsRepo
from repositories.master.Repository import Repository


class MapPortalsRepo(Repository[MapInfo]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def initDependencies(cls, log = True) -> None:
		EnemyDetailsRepo.initialise(cls.codeReader, log)

	@classmethod
	def getSections(cls) -> List[str]:
		return ["MapPortals", "MapEnemies"]

	@classmethod
	def generateRepo(cls) -> None:
		data = getFrom4dArray(cls.getSection())
		mapTargets = getFromSplit(cls.getSection(1))
		for n, v in enumerate(data[0]):
			target = mapTargets[n]
			enemy = EnemyDetailsRepo.get(target)
			toAdd = MapInfo(
				id = n,
				portalRequirements = v[0],
				maxOnScreen = v[1][0],
				movementDistance = v[1][1],
				afkTarget = target,
				afkType = enemy.AFKtype if enemy is not None else None,
				x = v[2][0],
				y = v[2][1]
			)
			cls.add(f"{n}", toAdd)
			cls.addList(toAdd)
