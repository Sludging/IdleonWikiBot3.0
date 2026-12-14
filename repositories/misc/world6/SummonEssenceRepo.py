import re
from typing import Dict, List, Optional, Tuple

from tree_sitter import Node

from definitions.misc.world6.SummonEssence import SummonEssence
from helpers.CodeReader import CodeReader
from helpers.HelperFunctions import _findNodes, _nodeText, javascriptParser
from repositories.master.Repository import Repository
from repositories.misc.world6.SummonUpgradeRepo import SummonUpgradeRepo


def _unwrap(node: Node) -> Node:
	while node.type == "parenthesized_expression" and len(node.named_children) == 1:
		node = node.named_children[0]
	return node


def _integer(source: bytes, node: Node) -> Optional[int]:
	node = _unwrap(node)
	text = _nodeText(source, node)
	return int(text) if node.type == "number" and re.fullmatch(r"\d+", text) else None


def _string(source: bytes, node: Node) -> Optional[str]:
	node = _unwrap(node)
	if node.type != "string":
		return None
	# Semantic keys are plain strings, not compiler-generated bindings.
	return _nodeText(source, node)[1:-1]


def _call(source: bytes, node: Node, method: str, key: str) -> Optional[List[Node]]:
	node = _unwrap(node)
	if node.type != "call_expression":
		return None
	function = node.child_by_field_name("function")
	arguments = node.child_by_field_name("arguments")
	if function is None or arguments is None or function.type != "member_expression":
		return None
	propertyNode = function.child_by_field_name("property")
	values = arguments.named_children
	if propertyNode is None or _nodeText(source, propertyNode) != method:
		return None
	if not values or _string(source, values[0]) != key:
		return None
	return values


def _summoningId(source: bytes, node: Node, key: str) -> Optional[int]:
	arguments = _call(source, node, "_customBlock_Summoning", key)
	if arguments is None or len(arguments) != 3 or _integer(source, arguments[2]) != 0:
		return None
	return _integer(source, arguments[1])


def _gameIndex(source: bytes, node: Node, attribute: str, indices: List[int]) -> bool:
	node = _unwrap(node)
	for index in reversed(indices):
		if node.type != "subscript_expression":
			return False
		indexNode = node.child_by_field_name("index")
		if indexNode is None or _integer(source, indexNode) != index:
			return False
		node = _unwrap(node.child_by_field_name("object"))
	arguments = _call(source, node, "getGameAttribute", attribute)
	return arguments is not None and len(arguments) == 1


def _operator(source: bytes, node: Node) -> str:
	operator = node.child_by_field_name("operator")
	return _nodeText(source, operator) if operator is not None else ""


def _terms(source: bytes, node: Node, operator: str) -> List[Node]:
	node = _unwrap(node)
	if node.type == "binary_expression" and _operator(source, node) == operator:
		return (
			_terms(source, node.child_by_field_name("left"), operator)
			+ _terms(source, node.child_by_field_name("right"), operator)
		)
	return [node]


def _colourCondition(source: bytes, node: Node) -> List[Tuple[str, int]]:
	colours = []
	for term in _terms(source, node, "&&"):
		if term.type != "binary_expression" or _operator(source, term) not in ("==", "==="):
			continue
		left = _unwrap(term.child_by_field_name("left"))
		right = _unwrap(term.child_by_field_name("right"))
		for selector, value in ((left, right), (right, left)):
			colour = _integer(source, value)
			if selector.type == "identifier" and colour is not None:
				colours.append((_nodeText(source, selector), colour))
	return colours


class SummonEssenceRepo(Repository[SummonEssence]):
	@classmethod
	def getCategory(cls) -> str:
		return "Worlds/6"

	@classmethod
	def getSections(cls) -> List[str]:
		return ["SummonEssenceGeneration", "SummonEssenceUnlocks"]

	@classmethod
	def initialise(cls, codeReader: CodeReader, log: bool = True, export: bool = True) -> None:
		try:
			# The base initializer silently skips a missing first section.
			for section in cls.getSections() + SummonUpgradeRepo.getSections():
				count = getattr(codeReader, "sectionMatchCounts", {}).get(section)
				if not codeReader.getSection(section) or (count is not None and count != 1):
					raise cls._error(section, f"expected one nonempty section, found {count}")
			super().initialise(codeReader, log, export)
		except Exception:
			# Failed extraction must not leave partial data or a same-version cache hit.
			cls.codeReader = None
			cls.repository = {}
			cls.listRepository = []
			raise

	@classmethod
	def initDependencies(cls, log = True) -> None:
		SummonUpgradeRepo.initialise(cls.codeReader, log)

	@classmethod
	def _error(cls, section: str, detail: str) -> ValueError:
		return ValueError(f"SummonEssenceRepo: {section}: {detail}")

	@classmethod
	def _expression(cls, section: str) -> Tuple[bytes, Node]:
		body = cls.codeReader.getSection(section).strip()
		# Narrow CodeReader boundaries stop inside the next semantic key's quote.
		body = re.sub(r'''\s*:\s*["']\s*$''', "", body)
		source = f"const essence = ({body});".encode("utf-8")
		root = javascriptParser.parse(source).root_node
		if root.has_error:
			raise cls._error(section, "malformed JavaScript expression")
		declarations = _findNodes(root, "variable_declarator")
		if len(declarations) != 1:
			raise cls._error(section, "expected one JavaScript expression")
		return source, _unwrap(declarations[0].child_by_field_name("value"))

	@classmethod
	def _generation(cls) -> Dict[int, Tuple[int, int]]:
		section = "SummonEssenceGeneration"
		source, expression = cls._expression(section)
		selector = None
		links = {}
		for branch in _findNodes(expression, "ternary_expression"):
			colours = _colourCondition(source, branch.child_by_field_name("condition"))
			if not colours:
				continue
			if len(colours) != 1:
				raise cls._error(section, "ambiguous colour branch")
			binding, colour = colours[0]
			if selector is not None and selector != binding:
				raise cls._error(section, "colour branches use different selectors")
			selector = binding
			if colour in links:
				raise cls._error(section, f"duplicate colour {colour} branch")
			knowledge = []
			victory = []
			value = branch.child_by_field_name("consequence")
			for product in _findNodes(value, "binary_expression"):
				if _operator(source, product) != "*":
					continue
				left = _unwrap(product.child_by_field_name("left"))
				right = _unwrap(product.child_by_field_name("right"))
				for upgrade, multiplier in ((left, right), (right, left)):
					upgradeId = _summoningId(source, upgrade, "SummUpgBonus")
					if upgradeId is None:
						continue
					if any(_gameIndex(source, node, "Lv0", [18]) for node in _findNodes(multiplier, "subscript_expression")):
						knowledge.append(upgradeId)
					victoryColour = _summoningId(source, multiplier, "SummVictories")
					if victoryColour is not None:
						if victoryColour != colour:
							raise cls._error(section, f"colour {colour} has SummVictories colour {victoryColour}")
						victory.append(upgradeId)
			if len(knowledge) != 1 or len(victory) != 1:
				raise cls._error(section, f"colour {colour}: expected one knowledge and one victory link, found {len(knowledge)} and {len(victory)}")
			links[colour] = (knowledge[0], victory[0])
		if set(links) != set(range(8)):
			raise cls._error(section, f"expected colour branches 0..7, found {sorted(links)}")
		return links

	@classmethod
	def _unlocks(cls) -> Dict[int, Optional[int]]:
		section = "SummonEssenceUnlocks"
		source, expression = cls._expression(section)
		if expression.type != "ternary_expression":
			raise cls._error(section, "expected unlock predicate ternary")
		links = {}
		selector = None
		for predicate in _terms(source, expression.child_by_field_name("condition"), "||"):
			colours = _colourCondition(source, predicate)
			if len(colours) != 1:
				raise cls._error(section, "missing or ambiguous colour selector in unlock predicate")
			binding, colour = colours[0]
			if selector is not None and selector != binding:
				raise cls._error(section, "unlock predicates use different colour selectors")
			selector = binding
			if colour in links:
				raise cls._error(section, f"duplicate colour {colour} unlock predicate")
			upgrades = []
			for node in _findNodes(predicate, "subscript_expression"):
				objectNode = node.child_by_field_name("object")
				if objectNode is not None and _gameIndex(source, objectNode, "Summon", [0]):
					upgradeId = _integer(source, node.child_by_field_name("index"))
					if upgradeId is None:
						raise cls._error(section, f"colour {colour}: unlock upgrade ID is not literal")
					upgrades.append(upgradeId)
			if len(upgrades) > 1:
				raise cls._error(section, f"colour {colour}: expected at most one unlock upgrade link, found {len(upgrades)}")
			links[colour] = upgrades[0] if upgrades else None
		if set(links) != set(range(8)):
			raise cls._error(section, f"expected colour unlock predicates 0..7, found {sorted(links)}")
		return links

	@classmethod
	def generateRepo(cls) -> None:
		generation = cls._generation()
		unlocks = cls._unlocks()
		upgradeCount = len(SummonUpgradeRepo.itemsList())
		seen = set()
		essences = []
		for colour in sorted(generation):
			knowledge, victory = generation[colour]
			unlock = unlocks[colour]
			for role, upgradeId in (("knowledge", knowledge), ("victory", victory), ("unlock", unlock)):
				if upgradeId is None:
					continue
				if not 0 <= upgradeId < upgradeCount:
					raise cls._error("upgrade references", f"colour {colour} {role} ID {upgradeId} is outside SummonUpgradeRepo list of {upgradeCount} upgrades")
				if upgradeId in seen:
					raise cls._error("upgrade references", f"duplicate {role} upgrade ID {upgradeId} for colour {colour}")
				seen.add(upgradeId)
			essences.append(SummonEssence(
				colour = colour,
				knowledgeUpgradeId = knowledge,
				victoryUpgradeId = victory,
				unlockUpgradeId = unlock,
			))
		# Commit only after every colour and reference has passed validation.
		for essence in essences:
			cls.add(str(essence.colour), essence)
			cls.addList(essence)
