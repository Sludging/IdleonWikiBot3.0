from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class CookingMasteryUpgrade(IdleonModel):
	index: Integer
	name: str
	# Static coefficient per upgrade level, not the final computed percentage.
	bonusPerLevel: Numeric
	# Zero-based mastery level; the displayed mastery rank is this level plus one.
	requiredMasteryLevel: Integer
	description: str
