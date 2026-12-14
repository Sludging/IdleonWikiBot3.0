from typing import List

from definitions.misc.DailyGiftCode import DailyGiftCode
from helpers.HelperFunctions import formatStr, getFromArrayArray
from repositories.master.Repository import Repository


class DailyGiftCodeRepo(Repository[DailyGiftCode]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["GiftCodes"]

	@classmethod
	def generateRepo(cls) -> None:
		rows = getFromArrayArray(cls.getSection(), repU=False)
		for index, row in enumerate(rows):
			if len(row) < 2:
				raise ValueError(f"DailyGiftCodeRepo: code entry {index} has {len(row)} fields, expected 2")
			entry = DailyGiftCode(
				index=index,
				code=row[0],
				description=formatStr(row[1], replaceUnderscores=True),
			)
			cls.addList(entry)
			cls.add(str(index), entry)
