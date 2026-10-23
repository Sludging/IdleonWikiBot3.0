from typing import List

from definitions.misc.world6.NinjaFloor import NinjaFloor
from definitions.misc.world6.NinjaFloorDroptable import NinjaFloorDrop
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class NinjaFloorRepo(Repository[NinjaFloor]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/6"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["NinjaInfo"]

	@classmethod
	def generateRepo(cls) -> None:
		data = getFromMixedArray(cls.getSection(), respectDelimiter = True)
		# NinjaInfo[3, 9, 10, 11] = door HP, detection threshold, jade, XP.
		# NinjaInfo[12 + floorIndex] = ordered item/chance pairs (idleon1.24.txt:308814-308838).
		for floorIndex, baseDoorHp in enumerate(data[3]):
			dropData = data[12 + floorIndex]
			floor = NinjaFloor(
				floorIndex = floorIndex,
				baseDoorHp = baseDoorHp,
				baseDetectionThreshold = data[9][floorIndex],
				baseJadePerAction = data[10][floorIndex],
				baseXpPerAction = data[11][floorIndex],
				drops = [
					NinjaFloorDrop(ninjaItem = dropData[index], chance = dropData[index + 1])
					for index in range(0, len(dropData), 2)
				],
			)
			cls.addList(floor)
			cls.add(str(floorIndex), floor)
