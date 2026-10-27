from typing import Dict

from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class MapMetadata(IdleonModel):
	nonAfkScreenDestinations: Dict[str, Integer]
	# Counts characters whose requirement / portal ID 0 is cleared, not pooled kills or all-account completion.
	multiCharacterPortalRequirements: Dict[str, Integer]
