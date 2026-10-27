from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class ExpeditionIsland(IdleonModel):
    index: Integer
    name: str
    description: str
    unlockBaseCost: Integer
