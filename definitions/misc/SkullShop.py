from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Boolean, Integer


class SkullShop(IdleonModel):
	id: Integer
	descriptionTemplate: str
	skullCost: Integer
	dropsItem: Boolean
	itemIdOrPattern: str
	rawQuantity: Integer
