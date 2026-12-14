from typing import List

from definitions.misc.DailyGiftPlushie import DailyGiftPlushie, DailyGiftPlushieTier
from helpers.HelperFunctions import formatStr, getFromSplitArray
from repositories.master.Repository import Repository


class DailyGiftPlushieRepo(Repository[DailyGiftPlushie]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["GiftsPlushies"]

	@classmethod
	def generateRepo(cls) -> None:
		rows = getFromSplitArray(cls.getSection(), replaceUnderscores=False)
		for plushieIndex, row in enumerate(rows):
			if len(row) < 6:
				raise ValueError(
					f"DailyGiftPlushieRepo: plushie {plushieIndex} has {len(row)} tokens, expected at least 6"
				)
			tiers: List[DailyGiftPlushieTier] = []
			for level, rawTier in enumerate(row[5:]):
				if rawTier == "_":
					continue
				if "," in rawTier:
					parts = rawTier.split(",")
					if len(parts) != 3:
						raise ValueError(
							f"DailyGiftPlushieRepo: plushie {plushieIndex} level {level} malformed tier {rawTier!r}"
						)
					template = formatStr(parts[0], replaceUnderscores=True).strip()
					tiers.append(
						DailyGiftPlushieTier(
							level=level,
							template=template,
							bonusIndex=int(parts[1]),
							amount=parts[2],
							isDaily="(Daily)" in parts[0],
						)
					)
				else:
					tiers.append(
						DailyGiftPlushieTier(
							level=level,
							template=formatStr(rawTier, replaceUnderscores=True).strip(),
							bonusIndex=None,
							amount=None,
							isDaily=False,
						)
					)
			plushie = DailyGiftPlushie(
				index=plushieIndex,
				setIndex=int(row[0]),
				name=formatStr(row[1], replaceUnderscores=True),
				rarity=int(row[2]),
				tiers=tiers,
			)
			cls.addList(plushie)
			cls.add(str(plushieIndex), plushie)
