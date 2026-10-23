import re
from decimal import Decimal
from typing import List

from definitions.misc.world4.CookingMetadata import CookingKitchenCost, CookingMetadata, CookingRecipeOdds, CookingSpiceRecipe
from helpers.HelperFunctions import getFromMixedArray, getFromSplit
from repositories.master.Repository import Repository


class CookingMetadataRepo(Repository[CookingMetadata]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/4"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["RandoList", "CookingKitchenCosts", "CookingMasteryRankRequirements", "CookingRibbonMaxLevel"]

	@classmethod
	def generateRepo(cls) -> None:
		data = getFromMixedArray(
			cls.getSection(), replaceUnderscores = False, formatSubSection = False, respectDelimiter = True
		)
		# Read only literal branch results, not the kitchen-index comparisons.
		costLiterals = re.findall(r"[?:]\s*(\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)\s*(?=:|$)", cls.getSection(1))
		kitchenCosts = []
		for kitchenIndex, literal in enumerate(costLiterals, start = 1):
			cost = Decimal(literal)
			# Preserve large integral exponent literals without a float round trip.
			coinCost = int(cost) if cost == cost.to_integral_value() else float(cost)
			kitchenCosts.append(CookingKitchenCost(kitchenIndex = kitchenIndex, coinCost = coinCost))

		ribbonCap = re.search(r"\?\s*(\d+)\s*:", cls.getSection(3)).group(1)
		metadata = CookingMetadata(
			# RANDOlist[49] maps spice indices to candidate meals, not all recipes.
			spiceRecipes = [
				CookingSpiceRecipe(spiceIndex = index, mealIndex = mealIndex)
				for index, mealIndex in enumerate(data[49])
			],
			# RANDOlist[50] supplies base trial odds, before discovery modifiers.
			recipeOdds = [
				CookingRecipeOdds(index = index, baseChance = chance)
				for index, chance in enumerate(data[50])
			],
			kitchenCosts = kitchenCosts,
			masteryRankRequirements = getFromSplit(cls.getSection(2)),
			maxRibbonRank = ribbonCap,
		)
		cls.addList(metadata)
		cls.add("cooking", metadata)
