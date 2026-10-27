from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer


class BallotRotation(IdleonModel):
    """Static timing; offsetSeconds is added to TimeAway.GlobalTime in seconds."""

    periodSeconds: Integer
    offsetSeconds: Integer
