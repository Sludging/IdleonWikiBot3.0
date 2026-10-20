from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class MineheadGridSize(IdleonModel):
    width: Integer
    height: Integer


class MineheadMetadata(IdleonModel):
    gridSizesByLevel: List[MineheadGridSize]
    damageMultiplierByQuantity: List[Numeric]
    additivePercentByQuantity: List[Integer]
