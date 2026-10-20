from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class MenagerieMission(IdleonModel):
    index: Integer
    description: str
    label: str
    initialRequirement: Integer
    requirementIncrement: Integer
