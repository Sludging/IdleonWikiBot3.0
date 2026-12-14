import json
import re

from typing import List

from definitions.misc.SkullShop import SkullShop
from helpers.HelperFunctions import formatStr
from repositories.master.Repository import Repository


class SkullShopRepo(Repository[SkullShop]):

	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["SkullShop"]

	@classmethod
	def generateRepo(cls) -> None:
		# Decode literal rows directly: strToArray removes native interpolation braces.
		rows = re.findall(
			r'\[\s*"(?:[^"\\]|\\.)*"(?:\s*,\s*"(?:[^"\\]|\\.)*")*\s*\]',
			cls.getSection(),
		)
		for index, row in enumerate(rows):
			description, cost, dropsItem, itemIdOrPattern, quantity = json.loads(row)
			toAdd = SkullShop(
				id = index,
				descriptionTemplate = formatStr(description, remove = ["-|"], replaceUnderscores = True),
				skullCost = cost,
				dropsItem = dropsItem,
				itemIdOrPattern = itemIdOrPattern,
				rawQuantity = quantity,
			)
			cls.add(str(index), toAdd)
			cls.addList(toAdd)
