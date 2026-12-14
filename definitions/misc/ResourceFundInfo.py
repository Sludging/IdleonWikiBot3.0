from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class ResourceFundTabInfo(IdleonModel):
	tabIndex: Integer
	bonusDescriptions: List[str]


class ResourceFundInfo(IdleonModel):
	tabs: List[ResourceFundTabInfo]
	costTiers: List[Integer]
