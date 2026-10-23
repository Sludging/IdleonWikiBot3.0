from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class SummonStoneBoss(IdleonModel):
	stoneIndex: Integer
	enemyId: str
	territoryName: str
	baseHp: Numeric
	baseDamage: Numeric


class SummonStoneBossMetadata(IdleonModel):
	bosses: List[SummonStoneBoss]
	trialWinScalingBase: Numeric
