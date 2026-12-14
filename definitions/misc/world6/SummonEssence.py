from typing import Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class SummonEssence(IdleonModel):
	colour: Integer
	knowledgeUpgradeId: Integer
	victoryUpgradeId: Integer
	unlockUpgradeId: Optional[Integer] = None
