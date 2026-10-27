from typing import Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class RandoIslandReward(IdleonModel):
    index: Integer
    initialBaseCost: Numeric
    initialCostGrowth: Optional[Numeric] = None
    refreshedBaseCost: Optional[Numeric] = None
    refreshedCostGrowth: Optional[Numeric] = None
    itemId: Optional[str] = None
    bookPayload: Optional[Integer] = None
