from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class MenagerieBonus(IdleonModel):
    index: Integer
    description: str
    bonusPerLevel: Numeric
    costExponent: Numeric
