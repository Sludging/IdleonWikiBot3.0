from definitions.master.IdleonModel import IdleonModel
from helpers.CustomTypes import Integer, Numeric


class OreMunchUpgrade(IdleonModel):
	index: Integer
	muncherIndex: Integer
	upgradeIndex: Integer
	name: str
	costItem: str
	baseCost: Numeric
	costScale: Numeric
	bonusPerLevel: Numeric
	description: str
	rankRequired: Integer
