from typing import List

from definitions.master.IdleonModel import IdleonModel
from definitions.misc.world6.NinjaFloorDroptable import NinjaFloorDrop
from helpers.CustomTypes import Integer, Numeric


class NinjaFloor(IdleonModel):
	"""Static floor data with ordered drop rolls, not normalized probabilities.

	The final drop is a fallback regardless of its stored chance.
	"""

	floorIndex: Integer
	baseDoorHp: Numeric
	baseDetectionThreshold: Numeric
	baseJadePerAction: Numeric
	baseXpPerAction: Numeric
	drops: List[NinjaFloorDrop]
