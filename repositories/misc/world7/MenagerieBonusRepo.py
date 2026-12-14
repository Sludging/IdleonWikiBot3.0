import re
from typing import Dict, List

from definitions.misc.world7.menagerieBonus import MenagerieBonus
from helpers.HelperFunctions import getFromMixedArray, javascriptParser
from repositories.master.Repository import Repository


class MenagerieBonusRepo(Repository[MenagerieBonus]):
    @classmethod
    def getCategory(cls) -> str:
        return "Worlds/7"

    @classmethod
    def getSections(cls) -> List[str]:
        return ["Research", "MenagerieBonusCostExponent"]

    @classmethod
    def _getCostExponents(cls, count: int) -> Dict[int, str]:
        section = cls.getSection(1)
        section_source = f'function extract() {{ if ("CostExponent" == {section} }}'.encode("utf-8")
        section_root = javascriptParser.parse(section_source).root_node
        if section_root.has_error or len(section_root.named_children) != 1:
            raise ValueError("MenagerieBonusRepo: malformed CostExponent source section")
        function = section_root.named_children[0]
        body = function.child_by_field_name("body") if function.type == "function_declaration" else None
        statements = body.named_children if body is not None and body.type == "statement_block" else []
        statement = statements[0] if len(statements) == 1 else None
        condition = statement.child_by_field_name("condition") if statement is not None and statement.type == "if_statement" else None
        consequence = statement.child_by_field_name("consequence") if statement is not None else None
        comparison = condition.named_children[0] if condition is not None and condition.type == "parenthesized_expression" else None
        if (
            function.type != "function_declaration"
            or len(statements) != 1
            or comparison is None
            or comparison.type != "binary_expression"
            or section_source[comparison.child_by_field_name("left").start_byte : comparison.child_by_field_name("left").end_byte] != b'"CostExponent"'
            or comparison.child_by_field_name("right").type != "identifier"
            or consequence is None
            or consequence.type != "return_statement"
            or len(consequence.named_children) != 1
        ):
            raise ValueError("MenagerieBonusRepo: expected CostExponent return expression")

        expression = section_source[consequence.named_children[0].start_byte : consequence.named_children[0].end_byte]
        source = b"const value = " + expression + b";"
        root = javascriptParser.parse(source).root_node

        declaration = root.named_children[0]
        declarator = declaration.named_children[0] if declaration.type == "lexical_declaration" else None
        value = declarator.child_by_field_name("value") if declarator else None
        if (
            declaration.type != "lexical_declaration"
            or len(declaration.named_children) != 1
            or declarator.child_by_field_name("name").type != "identifier"
            or source[declarator.child_by_field_name("name").start_byte : declarator.child_by_field_name("name").end_byte] != b"value"
            or value is None
        ):
            raise ValueError("MenagerieBonusRepo: expected one CostExponent expression")

        exponents: Dict[int, str] = {}
        index_identifier = None

        def text(node):
            return source[node.start_byte : node.end_byte].decode("utf-8")

        def numeric_literal(node):
            if node.type == "number":
                raw = text(node)
                if re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", raw):
                    return raw
            if node.type == "unary_expression" and len(node.named_children) == 1:
                operator = node.children[0]
                operand = node.named_children[0]
                if operator.type in ("-", "+") and operand.type == "number":
                    raw = text(operand)
                    if re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", raw):
                        return text(operator) + raw
            return None

        def integer_index(node):
            if node.type == "number" and re.fullmatch(r"\d+", text(node)):
                return int(text(node))
            if node.type == "string":
                raw = text(node)
                match = re.fullmatch(r"""(["'])(\d+)\1""", raw)
                if match and str(int(match.group(2))) == match.group(2):
                    return int(match.group(2))
            raise ValueError("MenagerieBonusRepo: malformed CostExponent literal index")

        def register_index_identifier(node):
            nonlocal index_identifier
            if node.type != "identifier":
                raise ValueError("MenagerieBonusRepo: CostExponent condition must use one index identifier")
            identifier = text(node)
            if index_identifier is None:
                index_identifier = identifier
            elif index_identifier != identifier:
                raise ValueError("MenagerieBonusRepo: inconsistent CostExponent index identifiers")

        def condition_indices(condition):
            if condition.type == "call_expression":
                function = condition.child_by_field_name("function")
                arguments = condition.child_by_field_name("arguments")
                if (
                    function is None
                    or function.type != "member_expression"
                    or function.child_by_field_name("object") is None
                    or function.child_by_field_name("object").type != "identifier"
                    or function.child_by_field_name("property") is None
                    or text(function.child_by_field_name("property")) != "contains"
                    or arguments is None
                    or len(arguments.named_children) != 2
                ):
                    raise ValueError("MenagerieBonusRepo: expected provider.contains(literalIndices, indexString)")
                array, index_string = arguments.named_children
                if array.type != "array":
                    raise ValueError("MenagerieBonusRepo: CostExponent membership indices must be a literal array")
                if (
                    index_string.type != "binary_expression"
                    or text(index_string.child_by_field_name("operator")) != "+"
                    or index_string.child_by_field_name("left").type != "string"
                    or text(index_string.child_by_field_name("left")) not in ('""', "''")
                ):
                    raise ValueError("MenagerieBonusRepo: CostExponent membership must stringify its index")
                register_index_identifier(index_string.child_by_field_name("right"))
                return [integer_index(item) for item in array.named_children]

            if condition.type == "binary_expression":
                operator = condition.child_by_field_name("operator")
                left = condition.child_by_field_name("left")
                right = condition.child_by_field_name("right")
                if operator is None or text(operator) != "==":
                    raise ValueError("MenagerieBonusRepo: unsupported CostExponent condition")
                if left.type == "identifier":
                    register_index_identifier(left)
                    return [integer_index(right)]
                if right.type == "identifier":
                    register_index_identifier(right)
                    return [integer_index(left)]
            raise ValueError("MenagerieBonusRepo: unsupported CostExponent condition")

        def add_case(indices, branch_value):
            for index in indices:
                if index in exponents:
                    raise ValueError(f"MenagerieBonusRepo: duplicate CostExponent case index {index}")
                exponents[index] = branch_value

        def parse_table(expression):
            if expression.type != "ternary_expression":
                fallback = numeric_literal(expression)
                if fallback is None:
                    raise ValueError("MenagerieBonusRepo: CostExponent fallback must be numeric")
                return fallback
            condition = expression.child_by_field_name("condition")
            consequence = expression.child_by_field_name("consequence")
            alternative = expression.child_by_field_name("alternative")
            branch_value = numeric_literal(consequence)
            if branch_value is None:
                raise ValueError("MenagerieBonusRepo: CostExponent branch value must be numeric")
            indices = condition_indices(condition)
            add_case(indices, branch_value)
            return parse_table(alternative)

        fallback = parse_table(value)
        return {index: exponents.get(index, fallback) for index in range(count)}


    @classmethod
    def generateRepo(cls) -> None:
        research = getFromMixedArray(cls.getSection(), respectDelimiter=True)
        descriptions, bonusesPerLevel = research[57], research[58]
        if len(descriptions) != len(bonusesPerLevel):
            raise ValueError("MenagerieBonusRepo: Research[57] and Research[58] arrays must have aligned lengths")

        costExponents = cls._getCostExponents(len(descriptions))
        for index, (description, bonusPerLevel) in enumerate(zip(descriptions, bonusesPerLevel)):
            bonus = MenagerieBonus(
                index=index,
                description=description,
                bonusPerLevel=bonusPerLevel,
                costExponent=costExponents[index],
            )
            cls.addList(bonus)
            cls.add(str(index), bonus)
