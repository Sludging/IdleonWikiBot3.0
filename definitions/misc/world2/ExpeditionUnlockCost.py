from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class ExpeditionUnlockCost(IdleonModel):
    ownedCount: Integer
    additionalCost: Integer
