import re
from typing import Dict, List

from definitions.misc.OreMunch import OreMunchUpgrade
from helpers.HelperFunctions import _stringValue, _topLevelArray, formatStr
from repositories.master.Repository import Repository


class OreMunchRepo(Repository[OreMunchUpgrade]):
	@classmethod
	def getCategory(cls) -> str:
		return "Misc"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["OreMunch", "OreMunchRankRequirements"]

	@classmethod
	def _parseRankRequirements(cls, section: str) -> tuple[Dict[int, int], int]:
		pairs = {
			int(slot): int(rank)
			for slot, rank in re.findall(r"(\d+)\s*==\s*[A-Za-z_$][\w$]*\s*\?\s*(\d+)", section)
		}
		defaultMatch = re.search(r":\s*(\d+)\s*:\s*$", section.strip())
		if not pairs or not defaultMatch:
			raise ValueError("OreMunchRepo: could not parse RankREQ_forBonus schedule")
		return pairs, int(defaultMatch.group(1))

	@classmethod
	def _parseMuncherTables(cls, section: str) -> List[List[List[str]]]:
		source, rootArray = _topLevelArray(section)
		if rootArray is None or rootArray.type != "array":
			raise ValueError("OreMunchRepo: expected top-level array in OreMunch section")

		munchers: List[List[List[str]]] = []
		for muncherNode in rootArray.named_children:
			if muncherNode.type != "array":
				continue
			upgrades: List[List[str]] = []
			for upgradeNode in muncherNode.named_children:
				if upgradeNode.type != "array":
					continue
				values: List[str] = []
				for elemNode in upgradeNode.named_children:
					if elemNode.type != "string":
						raise ValueError("OreMunchRepo: expected string literal in OreMunch entry")
					values.append(_stringValue(source, elemNode))
				upgrades.append(values)
			munchers.append(upgrades)
		return munchers

	@classmethod
	def generateRepo(cls) -> None:
		munchers = cls._parseMuncherTables(cls.getSection(0))
		rankMap, defaultRank = cls._parseRankRequirements(cls.getSection(1))

		for muncherIndex, upgrades in enumerate(munchers):
			for upgradeIndex, row in enumerate(upgrades):
				if len(row) < 5:
					raise ValueError(
						f"OreMunchRepo: entry ({muncherIndex}, {upgradeIndex}) has {len(row)} fields, expected at least 5"
					)
				flatIndex = 5 * muncherIndex + upgradeIndex
				costType = 2 * muncherIndex + 1 + (upgradeIndex // 3)
				upgrade = OreMunchUpgrade(
					index=flatIndex,
					muncherIndex=muncherIndex,
					upgradeIndex=upgradeIndex,
					name=formatStr(row[0], replaceUnderscores=True),
					costItem=f"Ore{costType}",
					baseCost=row[1],
					costScale=row[2],
					bonusPerLevel=row[3],
					description=formatStr(row[4], replaceUnderscores=True),
					rankRequired=rankMap.get(upgradeIndex, defaultRank),
				)
				cls.addList(upgrade)
				cls.add(str(flatIndex), upgrade)
