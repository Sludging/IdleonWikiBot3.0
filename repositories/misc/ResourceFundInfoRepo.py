from typing import List

from definitions.misc.ResourceFundInfo import ResourceFundInfo, ResourceFundTabInfo
from helpers.HelperFunctions import getFromSplitArray
from repositories.master.Repository import Repository


class ResourceFundInfoRepo(Repository[ResourceFundInfo]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["ResourceFundInfo"]

	@classmethod
	def generateRepo(cls) -> None:
		rows = getFromSplitArray(cls.getSection(), replaceUnderscores=True)
		if len(rows) < 6:
			raise ValueError(f"ResourceFundInfoRepo: expected 6 rows (5 tabs + cost tiers), got {len(rows)}")

		tabs = [
			ResourceFundTabInfo(
				tabIndex=tabIndex,
				bonusDescriptions=rows[tabIndex],
			)
			for tabIndex in range(5)
		]
		costTiers = [int(value) for value in rows[5]]

		info = ResourceFundInfo(tabs=tabs, costTiers=costTiers)
		cls.addList(info)
		cls.add("0", info)
