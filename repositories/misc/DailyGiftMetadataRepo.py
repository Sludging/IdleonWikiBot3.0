import re
from typing import List

from definitions.misc.DailyGiftMetadata import DailyGiftMetadata
from helpers.HelperFunctions import getFromMixedArray
from repositories.master.Repository import Repository


class DailyGiftMetadataRepo(Repository[DailyGiftMetadata]):
	RESEARCH_TAB_TYPES_ROW = 64

	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return [
			"DailyGiftSetsAvailable",
			"DailyGiftPlushieLvMax",
			"DailyGiftPlushieLvReq",
			"DailyGiftRewardQty",
			"DailyGiftRewardOdds",
			"Research",
		]

	@classmethod
	def _parseReturnInt(cls, section: str, name: str) -> int:
		match = re.search(r"return\s+(\d+)\b", section)
		if not match:
			raise ValueError(f"DailyGiftMetadataRepo: could not parse integer return for {name}")
		return int(match.group(1))

	@classmethod
	def _parseIndexedTernary(cls, section: str, name: str) -> List[int]:
		pairs = {
			int(idx): int(val)
			for idx, val in re.findall(r"(\d+)\s*==\s*[A-Za-z_$][\w$]*\s*\?\s*(\d+)", section)
		}
		defaultMatch = re.search(r":\s*(\d+)\s*$", section.strip())
		if not pairs or not defaultMatch:
			raise ValueError(f"DailyGiftMetadataRepo: could not parse ternary schedule for {name}")
		defaultVal = int(defaultMatch.group(1))
		maxIndex = max(pairs.keys())
		return [pairs.get(i, defaultVal) for i in range(maxIndex + 1)]

	@classmethod
	def _parseBaseRewardOdds(cls, section: str) -> List[float]:
		odds = [
			float(val)
			for val in re.findall(r"\.DG_OddsDL\.push\(\s*([0-9]+(?:\.[0-9]+)?)\s*\)", section)
		]
		if not odds:
			raise ValueError("DailyGiftMetadataRepo: could not parse base reward odds")
		return odds

	@classmethod
	def generateRepo(cls) -> None:
		setsAvailable = cls._parseReturnInt(cls.getSection(0), "SetsAvailable")
		plushieMaxLevel = cls._parseReturnInt(cls.getSection(1), "PlushieLvMax")
		plushieLevelRequirements = cls._parseIndexedTernary(cls.getSection(2), "PlushieLvREQ")
		rewardQuantities = cls._parseIndexedTernary(cls.getSection(3), "RewardQTY")
		baseRewardOdds = cls._parseBaseRewardOdds(cls.getSection(4))

		research = getFromMixedArray(cls.getSection(5), respectDelimiter=True)
		if len(research) <= cls.RESEARCH_TAB_TYPES_ROW:
			raise ValueError(
				f"DailyGiftMetadataRepo: Research row {cls.RESEARCH_TAB_TYPES_ROW} is missing"
			)
		tabTypes = [int(value) for value in research[cls.RESEARCH_TAB_TYPES_ROW]]

		metadata = DailyGiftMetadata(
			setsAvailable=setsAvailable,
			plushieMaxLevel=plushieMaxLevel,
			plushieLevelRequirements=plushieLevelRequirements,
			rewardQuantities=rewardQuantities,
			baseRewardOdds=baseRewardOdds,
			tabTypes=tabTypes,
		)
		cls.addList(metadata)
		cls.add("0", metadata)
