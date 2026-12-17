"""MEDEX deterministic engineering unit validation."""

import math
import re
import pint

VERSION = "1.0.0"

UREG = pint.UnitRegistry()

MAX_UNIT_LENGTH = 100
MAX_VALUE = 1e100

UNIT_PATTERN = re.compile(
    r"[\w\s*/^().%°µΩ+-]+",
    re.UNICODE
)


def parse_unit(unit):
    if not isinstance(unit, str):
        raise TypeError("Unit must be text")

    unit = unit.strip()

    if not unit or len(unit) > MAX_UNIT_LENGTH:
        raise ValueError("Invalid unit length")

    if not UNIT_PATTERN.fullmatch(unit):
        raise ValueError("Invalid unit syntax")

    return UREG.parse_units(unit)


def checked_number(value):
    if type(value) not in (int, float):
        raise TypeError("Value must be numeric")

    if abs(value) > MAX_VALUE:
        raise ValueError("Magnitude limit exceeded")

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    return value


def convert(value, source, target):
    value = checked_number(value)

    src = parse_unit(source)
    dst = parse_unit(target)

    quantity = UREG.Quantity(value, src)
    result = quantity.to(dst)

    magnitude = checked_number(
        float(result.magnitude)
    )

    return {
        "engine": "MEDEX-UNIT-VALIDATOR",
        "version": VERSION,
        "success": True,
        "input_value": value,
        "source_unit": str(src),
        "target_unit": str(dst),
        "result": magnitude,
        "dimensionality": str(result.dimensionality),
    }


def compatible(source, target):
    src = parse_unit(source)
    dst = parse_unit(target)

    return src.dimensionality == dst.dimensionality


def validate_unit(value, source, target):
    try:
        return convert(value, source, target)

    except (
        ValueError,
        TypeError,
        ArithmeticError,
        pint.errors.PintError,
        SyntaxError,
        RecursionError,
    ) as exc:

        return {
            "engine": "MEDEX-UNIT-VALIDATOR",
            "success": False,
            "error": type(exc).__name__,
            "message": str(exc),
        }
