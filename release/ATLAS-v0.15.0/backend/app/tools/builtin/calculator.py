import ast
import operator
from typing import Any, Dict, Union
from app.tools.base import (
    BaseTool,
    ToolDefinition,
    ToolExecutionContext,
    ToolPermission,
    ToolRiskLevel,
    ToolValidationError,
)

# Whitelisted binary operators
SAFE_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

# Whitelisted unary operators
SAFE_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


class CalculatorTool(BaseTool):
    """Secure mathematical expression evaluator using AST parsing with zero eval() or exec()."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="calculator",
            description=(
                "Performs basic arithmetic calculations (addition, subtraction, multiplication, "
                "division, modulo, power, and parentheses). Uses a strictly sandboxed AST evaluator."
            ),
            permission=ToolPermission.COMPUTATION,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "expression": {
                        "type": "string",
                        "description": "Mathematical expression to compute, e.g. '125000 * 0.18' or '(45 + 15) / 2'.",
                    }
                },
                "required": ["expression"],
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def _eval_ast_node(self, node: ast.AST) -> Union[int, float]:
        """Recursively evaluates an AST node strictly against safe whitelisted nodes and operators."""
        if isinstance(node, ast.Expression):
            return self._eval_ast_node(node.body)

        elif isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return node.value
            raise ToolValidationError(f"Invalid constant type in expression: {type(node.value).__name__}")

        elif isinstance(node, ast.UnaryOp):
            op_type = type(node.op)
            if op_type in SAFE_UNARY_OPERATORS:
                operand = self._eval_ast_node(node.operand)
                return SAFE_UNARY_OPERATORS[op_type](operand)
            raise ToolValidationError(f"Unsupported unary operator: {op_type.__name__}")

        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)
            if op_type not in SAFE_OPERATORS:
                raise ToolValidationError(f"Unsupported binary operator: {op_type.__name__}")

            left = self._eval_ast_node(node.left)
            right = self._eval_ast_node(node.right)

            # Guard against division by zero
            if op_type in (ast.Div, ast.FloorDiv, ast.Mod) and right == 0:
                raise ToolValidationError("Division or modulo by zero is not permitted.")

            # Guard against exponential compute explosion
            if op_type == ast.Pow:
                if abs(right) > 1000 or (abs(left) > 1e10 and right > 10):
                    raise ToolValidationError("Exponent operation exceeds safe numeric computation limits.")

            try:
                result = SAFE_OPERATORS[op_type](left, right)
                # Check for infinite or overflowing results
                if isinstance(result, float) and (result == float('inf') or result == float('-inf')):
                    raise ToolValidationError("Calculation resulted in numeric overflow.")
                return result
            except OverflowError:
                raise ToolValidationError("Numeric computation overflow.")

        else:
            raise ToolValidationError(
                f"Unsupported syntax '{type(node).__name__}'. Only basic arithmetic expressions are permitted."
            )

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        """Safely parses and evaluates mathematical expression."""
        self.validate_arguments(arguments)
        expression = arguments.get("expression")

        if not isinstance(expression, str) or not expression.strip():
            raise ToolValidationError("Expression must be a non-empty string.")

        expression_clean = expression.strip()
        if len(expression_clean) > 500:
            raise ToolValidationError("Expression exceeds maximum allowed length of 500 characters.")

        try:
            parsed_tree = ast.parse(expression_clean, mode="eval")
        except SyntaxError as e:
            raise ToolValidationError(f"Invalid mathematical syntax: {e.msg}")

        result = self._eval_ast_node(parsed_tree)
        # Format integer results cleanly if whole number
        if isinstance(result, float) and result.is_integer():
            result = int(result)

        return {
            "result": result,
            "expression": expression_clean,
        }
