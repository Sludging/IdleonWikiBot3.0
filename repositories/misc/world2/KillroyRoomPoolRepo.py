from typing import List

from definitions.misc.world2.KillroyRoomPool import KillroyRoomPool
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class KillroyRoomPoolRepo(Repository[KillroyRoomPool]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/2"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["RandoList"]

	@classmethod
	def generateRepo(cls) -> None:
		data = getFromMixedArray(
			cls.getSection(), replaceUnderscores = False, formatSubSection = False, respectDelimiter = True
		)
		# Native RANDOlist positions include literal arrays as well as .split() rows.
		for poolId in (68, 69, 70, 71, 72, 99):
			toAdd = KillroyRoomPool(poolId = poolId, sceneKeys = data[poolId])
			cls.add(str(poolId), toAdd)
			cls.addList(toAdd)
