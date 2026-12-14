from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class ResourceFundEntry(IdleonModel):
	index: Integer
	tabIndex: Integer
	name: str
	item: str
	costTier: Integer
	costQuantity: Integer
	bonusIndex: Integer
	bonusValue: Numeric


class ResourceFundTab(IdleonModel):
	tabIndex: Integer
	entries: List[ResourceFundEntry]
