from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class CoralKidUpgrade(IdleonModel):
    index: Integer
    description: str
    mode: str
    requiredTotalDivinityLevel: Integer
