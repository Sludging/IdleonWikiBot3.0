from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class CookingSpiceRecipe(IdleonModel):
	# Spice-specific candidate mapping, not an exhaustive list of meal recipes.
	spiceIndex: Integer
	mealIndex: Integer


class CookingRecipeOdds(IdleonModel):
	index: Integer
	# Base recipe trial chance, before player-dependent discovery modifiers.
	baseChance: Numeric


class CookingKitchenCost(IdleonModel):
	# Zero-based kitchen index; purchasable kitchens start at index 1.
	kitchenIndex: Integer
	coinCost: Numeric


class CookingMetadata(IdleonModel):
	spiceRecipes: List[CookingSpiceRecipe]
	recipeOdds: List[CookingRecipeOdds]
	kitchenCosts: List[CookingKitchenCost]
	masteryRankRequirements: List[Integer]
	maxRibbonRank: Integer
