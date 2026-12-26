
from datetime import datetime, timezone

from langchain.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Calculate a basic arithmetic expression.

    Supports addition, subtraction, multiplication,
    division and parentheses.
    """

    import ast
    import operator

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    def evaluate(node):
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numeric values are allowed")
            return node.value

        if isinstance(node, ast.BinOp):
            op = type(node.op)

            if op not in operations:
                raise ValueError("Unsupported operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op == ast.Pow and abs(right) > 10:
                raise ValueError("Exponent too large")

            return operations[op](left, right)

        if isinstance(node, ast.UnaryOp):
            op = type(node.op)

            if op not in operations:
                raise ValueError("Unsupported unary operator")

            return operations[op](evaluate(node.operand))

        raise ValueError("Invalid expression")

    try:
        if len(expression) > 200:
            return "Expression too long"

        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree.body)

        return str(result)

    except Exception as e:
        return f"Calculation error: {str(e)}"


@tool
def get_current_time() -> str:
    """Get the current date and time in UTC."""

    return datetime.now(timezone.utc).isoformat()
