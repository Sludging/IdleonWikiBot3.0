from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class DailyGiftSetBonus(IdleonModel):
	index: Integer
	label: str
	formatType: str
	colourThresholdBase: Numeric


class DailyGiftSet(IdleonModel):
	index: Integer
	rewards: List[str]
	bonuses: List[DailyGiftSetBonus]
