from typing import List

from definitions.misc.DailyGiftSet import DailyGiftSet, DailyGiftSetBonus
from helpers.HelperFunctions import formatStr, getFromSplitArray
from repositories.master.Repository import Repository


class DailyGiftSetRepo(Repository[DailyGiftSet]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["GiftsSets"]

	@classmethod
	def generateRepo(cls) -> None:
		rows = getFromSplitArray(cls.getSection(), replaceUnderscores=False)
		for setIndex, row in enumerate(rows):
			if len(row) < 17:
				raise ValueError(
					f"DailyGiftSetRepo: set {setIndex} has {len(row)} tokens, expected at least 17"
				)
			rewards = row[0:9]
			bonuses: List[DailyGiftSetBonus] = []
			for bonusIndex in range(4):
				rawBonus = row[9 + bonusIndex]
				if "|" not in rawBonus:
					raise ValueError(
						f"DailyGiftSetRepo: set {setIndex} bonus {bonusIndex} missing '|' format specifier: {rawBonus!r}"
					)
				rawLabel, formatType = rawBonus.split("|", 1)
				bonuses.append(
					DailyGiftSetBonus(
						index=bonusIndex,
						label=formatStr(rawLabel, replaceUnderscores=True),
						formatType=formatType,
						colourThresholdBase=row[13 + bonusIndex],
					)
				)
			giftSet = DailyGiftSet(index=setIndex, rewards=rewards, bonuses=bonuses)
			cls.addList(giftSet)
			cls.add(str(setIndex), giftSet)
