"""Bounded general-purpose engineering geometry."""

import math

VERSION = "1.0.0"


def number(value):

    if isinstance(value, bool):
        raise ValueError("Invalid number")

    if not isinstance(value, (int, float)):
        raise ValueError("Expected numeric value")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError("Non-finite number")

    if abs(value) > 1e12:
        raise ValueError("Value outside supported range")

    return value


def positive(value):

    value = number(value)

    if value <= 0:
        raise ValueError("Dimension must be positive")

    return value


def point(value):

    if not isinstance(value, (list, tuple)):
        raise ValueError("Invalid point")

    if len(value) != 3:
        raise ValueError("Expected three coordinates")

    return tuple(number(v) for v in value)


def cuboid(length, width, height):

    l = positive(length)
    w = positive(width)
    h = positive(height)

    return {
        "volume": l*w*h,
        "surface_area": 2*(l*w+l*h+w*h),
        "diagonal": math.sqrt(l*l+w*w+h*h)
    }


def cylinder(radius, height):

    r = positive(radius)
    h = positive(height)

    return {
        "volume": math.pi*r*r*h,
        "surface_area": 2*math.pi*r*(r+h),
        "cross_section": math.pi*r*r
    }


def distance(a, b):

    return {
        "distance": math.dist(point(a), point(b))
    }


def bounding_box(points):

    if not isinstance(points, list):
        raise ValueError("Expected point list")

    if not 1 <= len(points) <= 10000:
        raise ValueError("Invalid point count")

    coords = [point(p) for p in points]

    minimum = [
        min(p[i] for p in coords)
        for i in range(3)
    ]

    maximum = [
        max(p[i] for p in coords)
        for i in range(3)
    ]

    dimensions = [
        maximum[i]-minimum[i]
        for i in range(3)
    ]

    return {
        "minimum": minimum,
        "maximum": maximum,
        "dimensions": dimensions,
        "volume": math.prod(dimensions)
    }


def tolerance(actual, expected, allowed):

    actual = number(actual)
    expected = number(expected)
    allowed = number(allowed)

    if allowed < 0:
        raise ValueError("Negative tolerance")

    deviation = abs(actual-expected)

    return {
        "actual": actual,
        "expected": expected,
        "deviation": deviation,
        "tolerance": allowed,
        "within_tolerance": deviation <= allowed
    }


OPERATIONS = {
    "cuboid": cuboid,
    "cylinder": cylinder,
    "distance": distance,
    "bounding_box": bounding_box,
    "tolerance": tolerance
}


def dispatch(operation, arguments):

    try:

        if operation not in OPERATIONS:
            raise ValueError("Unknown geometry operation")

        if not isinstance(arguments, dict):
            raise ValueError("Expected argument object")

        result = OPERATIONS[operation](**arguments)

        return {
            "success": True,
            "operation": operation,
            "result": result,
            "certified": False
        }

    except (ValueError, TypeError, OverflowError) as exc:

        return {
            "success": False,
            "error": str(exc)
        }
