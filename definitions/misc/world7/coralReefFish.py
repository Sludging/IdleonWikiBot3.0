from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class CoralReefFish(IdleonModel):
    index: Integer
    x: Integer
    y: Integer
    mapId: Integer
    costCoefficient: Numeric
    costExponent: Integer
    fishOffsetX: Integer
    fishOffsetY: Integer
