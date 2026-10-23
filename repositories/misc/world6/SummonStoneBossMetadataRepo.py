import re
from math import isfinite
from typing import List, Tuple

from definitions.misc.world6.SummonStoneBossMetadata import SummonStoneBoss, SummonStoneBossMetadata
from helpers.CodeReader import CodeReader
from helpers.HelperFunctions import getFromMixedArray, replaceUnderscores
from repositories.master.Repository import Repository


class SummonStoneBossMetadataRepo(Repository[SummonStoneBossMetadata]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/6"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["SummonEnemies", "SummonStoneBossDamage", "SummonStoneBossHp"]

	@classmethod
	def initialise(cls, codeReader: CodeReader, log: bool = True, export: bool = True) -> None:
		try:
			# The base initializer only logs and skips a missing first section.
			for section in cls.getSections():
				count = getattr(codeReader, "sectionMatchCounts", {}).get(section)
				if not codeReader.getSection(section) or (count is not None and count != 1):
					raise cls._error(section, f"expected one nonempty section, found {count}")
			super().initialise(codeReader, log, export)
		except Exception:
			cls.codeReader = None
			cls.repository = {}
			cls.listRepository = []
			raise

	@classmethod
	def _error(cls, section: str, detail: str) -> ValueError:
		return ValueError(f"SummonStoneBossMetadataRepo: {section}: {detail}")

	@classmethod
	def _formula(cls, section: str) -> Tuple[int, float, float]:
		body = cls.codeReader.getSection(section)
		identifier = r"[A-Za-z_$][\w$]*"
		binding = rf"{identifier}(?:\.{identifier})*"
		number = r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
		stone = rf'''{binding}\._customBlock_Thingies\(\s*["']SumStoneType["']\s*,\s*0\s*,\s*0\s*\)'''
		# Match the complete stone-only ternary value, not nearby normal-battle coefficients.
		# Bind by semantic keys and syntax; compiler-generated identifiers may change.
		pattern = rf'''
			\?\s*(?P<multiplier>{number})\s*\*\s*
			{binding}\.asNumber\(\s*
			{binding}\.getGameAttribute\(\s*["']CustomLists["']\s*\)
			(?:\.{identifier})*\.SummonEnemies
			\[\s*(?P<row>\d+)\s*\]\[\s*0\s*\|\s*{stone}\s*\]\s*\)\s*\*\s*
			Math\.pow\(\s*(?P<scaling>{number})\s*,\s*
			{binding}\._customBlock_Thingies\(\s*["']SumStoneTrialz["']\s*,\s*{stone}\s*,\s*0\s*\)\s*\)
			(?=\s*:)
		'''
		matches = list(re.finditer(pattern, body, re.VERBOSE))
		trialKeys = re.findall(r'''["']SumStoneTrialz["']''', body)
		if len(matches) != 1 or len(trialKeys) != 1:
			raise cls._error(section, f"expected one stone formula, found {len(matches)} formulas and {len(trialKeys)} trial keys")
		match = matches[0]
		multiplier = cls._positiveNumber(match["multiplier"], section)
		scaling = cls._positiveNumber(match["scaling"], section)
		return int(match["row"]), multiplier, scaling

	@classmethod
	def _positiveNumber(cls, value: str, context: str) -> float:
		try:
			number = float(value)
		except (ValueError, TypeError):
			raise cls._error(context, f"expected a positive finite number, found {value!r}") from None
		if not isfinite(number) or number <= 0:
			raise cls._error(context, f"expected a positive finite number, found {value!r}")
		return number

	@classmethod
	def generateRepo(cls) -> None:
		data = getFromMixedArray(cls.getSection(), replaceUnderscores = False)
		damageRow, damageMultiplier, damageScaling = cls._formula("SummonStoneBossDamage")
		hpRow, hpMultiplier, hpScaling = cls._formula("SummonStoneBossHp")
		if hpScaling != damageScaling:
			raise cls._error("formulas", f"HP and damage trial scaling differ: {hpScaling} != {damageScaling}")
		if len(data) <= max(4, damageRow, hpRow):
			raise cls._error("SummonEnemies", "missing enemy, territory, HP, or damage row")
		enemyIds, territories = data[0], data[4]
		damage, hp = data[damageRow], data[hpRow]
		if not hp or len(hp) != len(damage):
			raise cls._error("SummonEnemies", f"HP and damage row lengths must match and be nonzero: {len(hp)}, {len(damage)}")
		# The game's stone battle selector uses indexOf("babaMummy") + SumStoneType.
		if enemyIds.count("babaMummy") != 1:
			raise cls._error("SummonEnemies", "expected exactly one babaMummy stone boss anchor")
		bossStart = enemyIds.index("babaMummy")
		if bossStart + len(hp) > min(len(enemyIds), len(territories)):
			raise cls._error("SummonEnemies", "stone stat rows extend beyond enemy and territory rows")
		bosses = []
		for stoneIndex in range(len(hp)):
			enemyIndex = bossStart + stoneIndex
			bosses.append(SummonStoneBoss(
				stoneIndex = stoneIndex,
				enemyId = enemyIds[enemyIndex],
				territoryName = replaceUnderscores(territories[enemyIndex]),
				baseHp = cls._positiveNumber(hp[stoneIndex], f"stone {stoneIndex} HP") * hpMultiplier,
				baseDamage = cls._positiveNumber(damage[stoneIndex], f"stone {stoneIndex} damage") * damageMultiplier,
			))
		metadata = SummonStoneBossMetadata(bosses = bosses, trialWinScalingBase = hpScaling)
		cls.addList(metadata)
		cls.add("summonStoneBosses", metadata)
