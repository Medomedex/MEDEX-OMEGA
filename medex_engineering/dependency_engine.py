"""Bounded deterministic numerical dependency evaluator."""

import ast
import math
import operator
import re

VERSION = "1.0.0"

MAX_INPUTS = 100
MAX_FORMULAS = 100
MAX_EXPRESSION = 512
MAX_MAGNITUDE = 1e100

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}

FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "acos": math.acos,
    "asin": math.asin,
    "atan": math.atan,
    "hypot": math.hypot,
    "abs": abs,
    "min": min,
    "max": max,
}

NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")


def number(value):

    if type(value) not in (int, float):
        raise ValueError("Expected numeric value")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    if abs(value) > MAX_MAGNITUDE:
        raise ValueError("Magnitude exceeds limit")

    return value


def validate_name(name):

    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError("Invalid variable name")

    if name in FUNCTIONS or name == "pi":
        raise ValueError("Reserved variable name")


def evaluate(expression, values):

    if not isinstance(expression, str):
        raise ValueError("Expression must be text")

    if len(expression) > MAX_EXPRESSION:
        raise ValueError("Expression too long")

    tree = ast.parse(expression, mode="eval")

    if sum(1 for _ in ast.walk(tree)) > 100:
        raise ValueError("Expression too complex")

    def visit(node):

        if isinstance(node, ast.Constant):
            return number(node.value)

        if isinstance(node, ast.Name):

            if node.id == "pi":
                return math.pi

            if node.id not in values:
                raise ValueError(
                    "Unknown dependency: " + node.id
                )

            return number(values[node.id])

        if isinstance(node, ast.UnaryOp):

            value = visit(node.operand)

            if isinstance(node.op, ast.USub):
                return number(-value)

            if isinstance(node.op, ast.UAdd):
                return value

        if isinstance(node, ast.BinOp):

            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Operator not allowed")

            left = visit(node.left)
            right = visit(node.right)

            if isinstance(node.op, ast.Pow):

                if abs(right) > 20:
                    raise ValueError("Exponent too large")

            return number(operation(left, right))

        if isinstance(node, ast.Call):

            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            function = FUNCTIONS.get(node.func.id)

            if function is None or node.keywords:
                raise ValueError("Function not allowed")

            if not 1 <= len(node.args) <= 8:
                raise ValueError("Invalid argument count")

            return number(
                function(*(visit(a) for a in node.args))
            )

        raise ValueError("Unsupported expression")

    return visit(tree.body)


def calculate_graph(inputs, formulas):

    if not isinstance(inputs, dict):
        raise ValueError("Inputs must be an object")

    if not isinstance(formulas, dict):
        raise ValueError("Formulas must be an object")

    if len(inputs) > MAX_INPUTS:
        raise ValueError("Too many inputs")

    if not 1 <= len(formulas) <= MAX_FORMULAS:
        raise ValueError("Invalid formula count")

    values = {}
    evidence = []

    for name, value in inputs.items():

        validate_name(name)
        values[name] = number(value)

    for name, expression in formulas.items():

        validate_name(name)

        if name in values:
            raise ValueError("Variable already defined")

        result = evaluate(expression, values)

        values[name] = result

        evidence.append({
            "name": name,
            "formula": expression,
            "result": result,
        })

    return {
        "success": True,
        "results": {
            name: values[name]
            for name in formulas
        },
        "evidence": evidence,
        "semantic_validation": False,
    }


def dispatch_graph(inputs, formulas):

    try:
        return calculate_graph(inputs, formulas)

    except (
        ValueError,
        TypeError,
        ArithmeticError,
        SyntaxError,
        RecursionError,
    ) as exc:

        return {
            "success": False,
            "error": str(exc),
        }


GRAPH_POLICY = (
    "For interconnected calculations, use "
    "calculate_dependency_graph. "
    "Define meaningful intermediate variables. "
    "Provide inputs from observed task data. "
    "Define formulas in dependency order. "
    "Keep baseline, remaining, avoided and net "
    "quantities distinct. "
    "Inspect formulas against the task definitions "
    "before accepting numerical results. "
    "The engine verifies arithmetic, not the "
    "engineering meaning of chosen formulas. "
    "Independently verify critical assumptions."
)
