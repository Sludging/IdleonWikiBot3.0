from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class LegendTalentResearchCapSource(IdleonModel):
	researchGridIndex: Integer
	talentIndices: List[Integer]


class LegendTalentMenagerieCapSource(IdleonModel):
	menagerieUnlockIndex: Integer
	talentIndices: List[Integer]
	capIncrement: Integer


class LegendTalentActivation(IdleonModel):
	talentIndex: Integer
	menagerieUnlockIndex: Integer
	canonicalName: str


class LegendTalentMetadata(IdleonModel):
	researchCapSources: List[LegendTalentResearchCapSource]
	menagerieCapSources: List[LegendTalentMenagerieCapSource]
	activations: List[LegendTalentActivation]
