from typing import List, Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class DailyGiftPlushieTier(IdleonModel):
	level: Integer
	template: str
	bonusIndex: Optional[Integer] = None
	amount: Optional[Numeric] = None
	isDaily: bool


class DailyGiftPlushie(IdleonModel):
	index: Integer
	setIndex: Integer
	name: str
	rarity: Integer
	tiers: List[DailyGiftPlushieTier]
