from typing import List

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class KillroyRoomPool(IdleonModel):
	poolId: Integer
	sceneKeys: List[str]
