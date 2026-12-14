from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class DailyGiftMetadata(IdleonModel):
	setsAvailable: Integer
	plushieMaxLevel: Integer
	plushieLevelRequirements: List[Integer]
	rewardQuantities: List[Integer]
	baseRewardOdds: List[Numeric]
	tabTypes: List[Integer]
