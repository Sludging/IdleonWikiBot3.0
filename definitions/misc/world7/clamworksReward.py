from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class ClamworksReward(IdleonModel):
    index: Integer
    description: str
    requiredWorkerClassLevel: Integer
