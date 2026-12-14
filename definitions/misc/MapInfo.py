from typing import List, Optional

from definitions.enemy.AFKType import AFKType
from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class MapInfo(IdleonModel):
	id: Integer
	portalRequirements: List[Integer]
	maxOnScreen: Integer
	movementDistance: Integer
	afkTarget: str
	afkType: Optional[AFKType]
	# MapDetails coordinates, retaining raw sentinel values.
	x: Integer
	y: Integer
