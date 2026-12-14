from typing import List

from definitions.misc.ResourceFund import ResourceFundEntry, ResourceFundTab
from helpers.HelperFunctions import formatStr, getFromNestedSplitArray
from repositories.master.Repository import Repository
from repositories.misc.ResourceFundInfoRepo import ResourceFundInfoRepo


class ResourceFundRepo(Repository[ResourceFundTab]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["ResourceFund"]

	@classmethod
	def initDependencies(cls, log=True) -> None:
		ResourceFundInfoRepo.initialise(cls.codeReader, log)

	@classmethod
	def generateRepo(cls) -> None:
		info = ResourceFundInfoRepo.get("0")
		if info is None:
			raise ValueError("ResourceFundRepo: ResourceFundInfoRepo was not initialized")
		costTiers = info.costTiers

		# Preserve raw item identifiers (entry[1]); format only display names.
		tabs = getFromNestedSplitArray(cls.getSection(), replaceUnderscores=False)
		for tabIndex, rows in enumerate(tabs):
			entries: List[ResourceFundEntry] = []
			for entryIndex, row in enumerate(rows):
				if len(row) < 5:
					raise ValueError(
						f"ResourceFundRepo: tab {tabIndex} entry {entryIndex} has {len(row)} fields, expected at least 5"
					)
				costTier = int(row[2])
				if costTier < 0 or costTier >= len(costTiers):
					raise ValueError(
						f"ResourceFundRepo: tab {tabIndex} entry {entryIndex} costTier {costTier} out of range"
					)
				entries.append(
					ResourceFundEntry(
						index=entryIndex,
						tabIndex=tabIndex,
						name=formatStr(row[0], replaceUnderscores=True),
						item=row[1],
						costTier=costTier,
						costQuantity=costTiers[costTier],
						bonusIndex=int(row[3]),
						bonusValue=row[4],
					)
				)
			tab = ResourceFundTab(tabIndex=tabIndex, entries=entries)
			cls.addList(tab)
			cls.add(str(tabIndex), tab)
