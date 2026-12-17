"""Bounded deterministic engineering calculator."""

import ast
import math
import operator

VERSION = "1.0.0"

MAX_LENGTH = 512
MAX_NODES = 128
MAX_VALUE = 1e100
MAX_EXPONENT = 100

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "asin": math.asin,
    "acos": math.acos,
    "atan": math.atan,
    "atan2": math.atan2,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "abs": abs,
    "radians": math.radians,
    "degrees": math.degrees,
    "hypot": math.hypot,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def checked(value):
    if type(value) not in (int, float):
        raise ValueError("Non-real result")

    if abs(value) > MAX_VALUE:
        raise ValueError("Magnitude limit exceeded")

    if not math.isfinite(value):
        raise ValueError("Non-finite result")

    return value


def evaluate(expression):
    if not isinstance(expression, str):
        raise TypeError("Expression must be text")

    expression = expression.strip()

    if not expression or len(expression) > MAX_LENGTH:
        raise ValueError("Invalid expression length")

    tree = ast.parse(expression, mode="eval")

    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise ValueError("Expression too complex")

    def visit(node):
        if isinstance(node, ast.Constant):
            return checked(node.value)

        if isinstance(node, ast.Name):
            if node.id not in CONSTANTS:
                raise ValueError("Unknown constant")
            return CONSTANTS[node.id]

        if isinstance(node, ast.UnaryOp):
            value = visit(node.operand)

            if isinstance(node.op, ast.UAdd):
                return checked(value)

            if isinstance(node.op, ast.USub):
                return checked(-value)

            raise ValueError("Unsupported unary operator")

        if isinstance(node, ast.BinOp):
            op = type(node.op)

            if op not in OPERATORS:
                raise ValueError("Unsupported operator")

            a = visit(node.left)
            b = visit(node.right)

            if op is ast.Pow:
                if abs(b) > MAX_EXPONENT:
                    raise ValueError("Exponent limit exceeded")

            return checked(OPERATORS[op](a, b))

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Unsupported function")

            if node.func.id not in FUNCTIONS:
                raise ValueError("Unknown function")

            if node.keywords or not 1 <= len(node.args) <= 2:
                raise ValueError("Invalid arguments")

            args = [visit(arg) for arg in node.args]

            return checked(FUNCTIONS[node.func.id](*args))

        raise ValueError("Unsupported expression")

    return visit(tree.body)


def calculate(expression):
    try:
        result = evaluate(expression)

        return {
            "engine": "MEDEX-MATH-ENGINE",
            "version": VERSION,
            "success": True,
            "expression": expression,
            "result": result,
            "angle_unit": "radians",
            "numeric_mode": "bounded-real",
        }

    except (
        ValueError,
        TypeError,
        SyntaxError,
        ArithmeticError,
        RecursionError,
    ) as exc:

        return {
            "engine": "MEDEX-MATH-ENGINE",
            "success": False,
            "error": type(exc).__name__,
            "message": str(exc),
        }
