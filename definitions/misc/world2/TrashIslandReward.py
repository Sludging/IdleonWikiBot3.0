from typing import Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class TrashIslandReward(IdleonModel):
    index: Integer
    baseCost: Numeric
    costGrowth: Optional[Numeric] = None
    itemId: Optional[str] = None
    bookPayload: Optional[Integer] = None
