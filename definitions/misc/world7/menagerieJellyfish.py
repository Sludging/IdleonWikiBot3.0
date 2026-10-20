from typing import List, Optional

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric
from pydantic import Field


class MenagerieJellyfishCurrency(IdleonModel):
    kind: str
    id: str


class MenagerieJellyfishUpgrade(IdleonModel):
    index: Integer
    label: str
    maxLevel: Optional[Integer] = None
    bonusPerLevel: Optional[Numeric] = None


class MenagerieJellyfishReward(IdleonModel):
    requirementType: str
    requiredItem: str
    requiredCount: Integer
    rewardItem: str
    rewardQuantity: Integer


class MenagerieJellyfish(IdleonModel):
    index: Integer
    color: str
    unlockId: Integer
    description: str
    label: str
    currency: Optional[MenagerieJellyfishCurrency] = None
    upgrades: List[MenagerieJellyfishUpgrade] = Field(default_factory=list)
    reward: Optional[MenagerieJellyfishReward] = None
