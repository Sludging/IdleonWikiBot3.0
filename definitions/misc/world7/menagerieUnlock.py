from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class MenagerieUnlock(IdleonModel):
    index: Integer
    description: str
    tooltip: str
