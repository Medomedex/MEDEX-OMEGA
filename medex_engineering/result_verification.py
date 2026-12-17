"""Deterministic numerical and dimensional verification."""

import math

from medex_engineering.math_engine import evaluate
from medex_engineering.unit_validator import convert

VERSION = "1.0.0"


def number(value):
    if type(value) not in (int, float):
        raise ValueError("Numeric value required")

    if abs(value) > 1e100:
        raise ValueError("Magnitude limit exceeded")

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    return float(value)


def tolerance(value):
    value = number(value)

    if value < 0:
        raise ValueError("Negative tolerance")

    return value


def verify_result(
    claimed,
    expression,
    claimed_unit,
    expected_unit,
    rel_tol=1e-6,
    abs_tol=1e-9,
):
    try:
        claimed = number(claimed)
        expected = number(evaluate(expression))

        rel_tol = tolerance(rel_tol)
        abs_tol = tolerance(abs_tol)

        if rel_tol > 1:
            raise ValueError("Relative tolerance too large")

        converted = convert(
            claimed,
            claimed_unit,
            expected_unit,
        )["result"]

        error = abs(converted - expected)

        allowed_error = max(
            abs_tol,
            rel_tol * abs(expected),
        )

        passed = error <= allowed_error

        return {
            "engine": "MEDEX-RESULT-VERIFICATION",
            "version": VERSION,
            "status": "PASS" if passed else "FAIL",
            "verified": passed,
            "claimed": claimed,
            "claimed_unit": claimed_unit,
            "converted_claim": converted,
            "expected": expected,
            "expected_unit": expected_unit,
            "absolute_error": error,
            "allowed_error": allowed_error,
            "expression": expression,
            "scope": "numerical_and_dimensional",
        }

    except Exception as exc:
        return {
            "engine": "MEDEX-RESULT-VERIFICATION",
            "status": "UNKNOWN",
            "verified": False,
            "error": type(exc).__name__,
            "message": str(exc),
        }


def verify_constraint(value, minimum=None, maximum=None):
    try:
        value = number(value)

        if minimum is None and maximum is None:
            raise ValueError("Constraint bounds missing")

        if minimum is not None:
            minimum = number(minimum)

        if maximum is not None:
            maximum = number(maximum)

        if (
            minimum is not None
            and maximum is not None
            and minimum > maximum
        ):
            raise ValueError("Invalid bounds")

        passed = (
            (minimum is None or value >= minimum)
            and
            (maximum is None or value <= maximum)
        )

        return {
            "status": "PASS" if passed else "FAIL",
            "verified": passed,
            "value": value,
            "minimum": minimum,
            "maximum": maximum,
        }

    except Exception as exc:
        return {
            "status": "UNKNOWN",
            "verified": False,
            "error": type(exc).__name__,
            "message": str(exc),
        }
