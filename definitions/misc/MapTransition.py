from typing import Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class MapTransition(IdleonModel):
	sourceMapId: Integer
	transitionIndex: Integer
	transitionCode: str
	destinationScene: str
	destinationMapId: Optional[Integer]
	requirementIndex: Optional[Integer]
	initialRequirement: Optional[Integer]
