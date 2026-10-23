import re
from typing import List, Tuple

from definitions.misc.world7.legendTalentMetadata import (
	LegendTalentActivation,
	LegendTalentMenagerieCapSource,
	LegendTalentMetadata,
	LegendTalentResearchCapSource,
)
from helpers.CodeReader import CodeReader
from helpers.HelperFunctions import replaceUnderscores
from repositories.master.Repository import Repository


_IDENTIFIER = r"[A-Za-z_$][\w$]*"
_DNSM = _IDENTIFIER + r'''\.engine\.getGameAttribute\(\s*["']DNSM["']\s*\)'''
_CURRENT_CAP = (
	_IDENTIFIER + r"\.asNumber\(\s*" + _DNSM + r"\.h\.LgdTalDN\s*\)"
)
_INTEGER = r'''(?:\d+|"\d+"|'\d+')'''
_MEMBERSHIP = re.compile(
	_IDENTIFIER + r"\.contains\(\s*(?P<indices>\[[^\[\]]*\]|"
	r'''(?:"[^"\n]*"|'[^'\n]*')\s*\.split\(\s*(?:" "|' ')\s*\))'''
	r'''\s*,\s*(?:""|'')\s*\+\s*(?P<talent>''' + _IDENTIFIER + r")\s*\)",
	re.DOTALL,
)
_RESEARCH_CALL = (
	_IDENTIFIER + r'''\._customBlock_ResearchStuff\(\s*["']Grid_Bonus["']'''
	r"\s*,\s*(?P<research>\d+)\s*,\s*1\s*\)"
)
_MENAGERIE_GUARD = (
	r"1\s*==\s*" + _IDENTIFIER
	+ r'''\._customBlock_MenagerieStuff\(\s*["']UnlockOwned["']'''
	r"\s*,\s*(?P<unlock>\d+)\s*,\s*0\s*\)"
)


def _capUpdate(value: str) -> str:
	# Match one native tuple, not an arbitrary span leading to a later branch.
	return (
		r"\(\s*\(\s*(?P<state>" + _IDENTIFIER + r")\s*=\s*" + _DNSM + r"\s*\)\s*,\s*"
		r"\(\s*(?P<value>" + _IDENTIFIER + r")\s*=\s*Math\.floor\(\s*"
		+ value + r"\s*\)\s*\)\s*,\s*"
		r"\(\s*(?P=state)\.h\.LgdTalDN\s*=\s*(?P=value)\s*\)\s*\)"
	)


_RESEARCH_BRANCH = re.compile(
	r"\s*(?P<operator>\?|&&)\s*" + _capUpdate(_RESEARCH_CALL + r"\s*\+\s*" + _CURRENT_CAP)
	+ r"\s*(?P<separator>:|,)\s*", re.DOTALL,
)
_MENAGERIE_BRANCH = re.compile(
	r"\s*&&\s*" + _MENAGERIE_GUARD + r"\s*&&\s*"
	+ _capUpdate(r"(?P<increment>[+-]?\d+)\s*\+\s*" + _CURRENT_CAP)
	+ r"\s*,\s*", re.DOTALL,
)
_ACTIVATION_ASSIGNMENT = re.compile(
	r"\(\s*" + _IDENTIFIER
	+ r'''\.engine\.getGameAttribute\(\s*["']CustomLists["']\s*\)\.h\.LegendTalents'''
	r"\s*\[\s*(?P<talent>\d+)\s*\]\s*\[\s*0\s*\]\s*=\s*"
	r'''(?P<quote>["'])(?P<name>[^"'\\\n]+)(?P=quote)\s*\)''', re.DOTALL,
)


class LegendTalentMetadataRepo(Repository[LegendTalentMetadata]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/7"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["LegendTalentCapSources", "LegendTalentActivations"]

	@classmethod
	def initialise(cls, codeReader: CodeReader, log: bool = True, export: bool = True) -> None:
		# The base initializer silently returns on a missing first section.
		for section in cls.getSections():
			count = getattr(codeReader, "sectionMatchCounts", {}).get(section)
			if not codeReader.getSection(section) or (count is not None and count != 1):
				raise ValueError(
					f"LegendTalentMetadataRepo: expected one nonempty {section} section, found {count}"
				)
		try:
			super().initialise(codeReader, log, export)
		except Exception:
			# A failed parse must not become a successful same-version cache hit.
			cls.codeReader = None
			raise

	@classmethod
	def _error(cls, section: str, detail: str) -> ValueError:
		return ValueError(f"LegendTalentMetadataRepo: {section}: {detail}")

	@classmethod
	def _indices(cls, source: str) -> List[int]:
		if source.startswith("["):
			if not re.fullmatch(r"\[\s*" + _INTEGER + r"(?:\s*,\s*" + _INTEGER + r")*\s*\]", source):
				raise cls._error("LegendTalentCapSources", "unsupported talent membership array")
			return [int(value.strip().strip("\"'")) for value in source[1:-1].split(",")]
		match = re.fullmatch(
			r'''(?P<quote>["'])(?P<indices>\d+(?: \d+)*)(?P=quote)'''
			r'''\s*\.split\(\s*(?:" "|' ')\s*\)''', source,
		)
		if not match:
			raise cls._error("LegendTalentCapSources", "unsupported talent membership split")
		return [int(value) for value in match.group("indices").split(" ")]

	@classmethod
	def _requireCovered(cls, section: str, source: str, pattern: str, spans: List[Tuple[int, int]]) -> None:
		for occurrence in re.finditer(pattern, source):
			if not any(start <= occurrence.start() and occurrence.end() <= end for start, end in spans):
				raise cls._error(section, f"unsupported relationship near {source[occurrence.start():occurrence.start() + 90]!r}")

	@classmethod
	def _capSources(cls, source: str):
		section = "LegendTalentCapSources"
		memberships = list(_MEMBERSHIP.finditer(source))
		if not memberships:
			raise cls._error(section, "missing talent membership groups")
		research = []
		menagerie = []
		spans = []
		ternaryPending = False
		for index, membership in enumerate(memberships):
			if membership.group("talent") != memberships[0].group("talent"):
				raise cls._error(section, "membership groups use different talent selectors")
			end = memberships[index + 1].start() if index + 1 < len(memberships) else len(source)
			branch = source[membership.end():end]
			match = _RESEARCH_BRANCH.match(branch)
			if match:
				if (match.group("operator") == "?") != (match.group("separator") == ":"):
					raise cls._error(section, "unsupported research branch operator")
				ternaryPending = match.group("operator") == "?"
				research.append(LegendTalentResearchCapSource(
					researchGridIndex = int(match.group("research")),
					talentIndices = cls._indices(membership.group("indices")),
				))
			else:
				if ternaryPending:
					raise cls._error(section, "Menagerie branch cannot close a research ternary chain")
				match = _MENAGERIE_BRANCH.match(branch)
				if not match:
					raise cls._error(section, "unsupported membership cap branch")
				menagerie.append(LegendTalentMenagerieCapSource(
					menagerieUnlockIndex = int(match.group("unlock")),
					talentIndices = cls._indices(membership.group("indices")),
					capIncrement = int(match.group("increment")),
				))
			remainder = branch[match.end():]
			if index + 1 < len(memberships):
				if remainder.strip():
					raise cls._error(section, "unconsumed code between cap branches")
			elif not re.fullmatch(r"\s*" + _DNSM + r"\.h\.LgdTalDN\s*\)\s*;?\s*", remainder):
				raise cls._error(section, "unsupported final cap return")
			spans.append((membership.start(), membership.end() + match.end()))
		cls._requireCovered(
			section, source,
			r'''\.contains\s*\(|\._customBlock_ResearchStuff\s*\(|\._customBlock_MenagerieStuff\s*\(''',
			spans,
		)
		if ternaryPending:
			raise cls._error(section, "unterminated research ternary chain")
		if not research or not menagerie:
			raise cls._error(section, "missing research or Menagerie cap sources")
		return research, menagerie

	@classmethod
	def _activations(cls, source: str) -> List[LegendTalentActivation]:
		section = "LegendTalentActivations"
		guard = re.match(r"\s*" + _MENAGERIE_GUARD + r"\s*&&\s*\(\s*", source)
		if not guard:
			raise cls._error(section, "unsupported Menagerie activation guard")
		position = guard.end()
		activations = []
		spans = [(guard.start(), guard.end())]
		while True:
			assignment = _ACTIVATION_ASSIGNMENT.match(source, position)
			if not assignment:
				raise cls._error(section, "unsupported guarded talent name assignment")
			activations.append(LegendTalentActivation(
				talentIndex = int(assignment.group("talent")),
				menagerieUnlockIndex = int(guard.group("unlock")),
				canonicalName = replaceUnderscores(assignment.group("name")),
			))
			spans.append(assignment.span())
			position = assignment.end()
			separator = re.match(r"\s*(?P<separator>[,)])\s*", source[position:])
			if not separator:
				raise cls._error(section, "unterminated activation assignment group")
			position += separator.end()
			if separator.group("separator") == ")":
				break
		if len({item.talentIndex for item in activations}) != len(activations):
			raise cls._error(section, "duplicate talent activation assignments")
		cls._requireCovered(
			section, source,
			r'''\._customBlock_MenagerieStuff\s*\(|\.LegendTalents\s*\[[^;]*?\]\s*\[[^;]*?\]\s*=(?!=)''',
			spans,
		)
		return activations

	@classmethod
	def generateRepo(cls) -> None:
		research, menagerie = cls._capSources(cls.getSection(0))
		metadata = LegendTalentMetadata(
			researchCapSources = research,
			menagerieCapSources = menagerie,
			activations = cls._activations(cls.getSection(1)),
		)
		cls.add("metadata", metadata)
		cls.addList(metadata)
