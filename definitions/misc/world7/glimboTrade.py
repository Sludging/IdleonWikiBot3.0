from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Boolean, Integer, Numeric


class GlimboTrade(IdleonModel):
    index: Integer
    vaultUpgradeIndex: Integer
    costItem: str
    costScaling: Numeric
    enhancedMaxLevelEligible: Boolean
