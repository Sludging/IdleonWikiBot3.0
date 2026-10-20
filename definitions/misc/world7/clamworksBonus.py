from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric
from typing import Optional

class ClamworksBonus(IdleonModel):
    description: str
    value: Integer
    cost: Optional[Numeric] = None
