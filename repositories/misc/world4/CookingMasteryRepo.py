import json
from typing import List

from definitions.misc.world4.CookingMasteryUpgrade import CookingMasteryUpgrade
from helpers.HelperFunctions import getFromMixedArray, getFromSplit, replaceUnderscores
from repositories.master.Repository import Repository


class CookingMasteryRepo(Repository[CookingMasteryUpgrade]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/4"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["RandoList2", "CookingMasteryRankRequirements", "CookingMasteryDescriptions"]

	@classmethod
	def generateRepo(cls) -> None:
		data = getFromMixedArray(
			cls.getSection(), replaceUnderscores = False, formatSubSection = False, respectDelimiter = True
		)
		# Raw RandoListo2 positions: 8 = per-level coefficients, 9 = upgrade names.
		coefficients = data[8]
		names = data[9]
		requirements = getFromSplit(cls.getSection(1))

		# CodeReader excludes the opening semantic literal prefix and closing quote.
		descriptionSection = next(section for section in cls.codeReader.sections if section.sectionName == cls.sections[2])
		descriptionText = json.loads(descriptionSection.start + cls.getSection(2) + '"')
		descriptions = descriptionText.split(" ")

		# The requirements table also contains thresholds without upgrade definitions.
		for index, name in enumerate(names):
			upgrade = CookingMasteryUpgrade(
				index = index,
				name = replaceUnderscores(name),
				bonusPerLevel = coefficients[index],
				requiredMasteryLevel = requirements[index],
				description = replaceUnderscores(descriptions[index]),
			)
			cls.addList(upgrade)
			cls.add(str(index), upgrade)
