"""General numerical consistency and delivery policies."""

import math

VERSION = "1.0.0"


def finite(value):

    if isinstance(value, bool):
        raise ValueError("Boolean is not numeric")

    if not isinstance(value, (int, float)):
        raise ValueError("Expected numeric value")

    value = float(value)

    if not math.isfinite(value):
        raise ValueError("Non-finite value")

    return value


def difference(total, remaining):

    total = finite(total)
    remaining = finite(remaining)

    if total < 0 or remaining < 0:
        raise ValueError("Negative quantity")

    if remaining > total:
        raise ValueError("Remaining exceeds total")

    return total - remaining


def net_benefit(quantity, unit_value, operating_cost):

    quantity = finite(quantity)
    unit_value = finite(unit_value)
    operating_cost = finite(operating_cost)

    if min(quantity, unit_value, operating_cost) < 0:
        raise ValueError("Negative input")

    return quantity * unit_value - operating_cost


def simple_payback(investment, annual_benefit):

    investment = finite(investment)
    annual_benefit = finite(annual_benefit)

    if investment < 0:
        raise ValueError("Negative investment")

    if annual_benefit <= 0:
        raise ValueError("No positive payback")

    return investment / annual_benefit


def consistent(actual, expected, tolerance=0.001):

    actual = finite(actual)
    expected = finite(expected)
    tolerance = finite(tolerance)

    if tolerance < 0:
        raise ValueError("Negative tolerance")

    return math.isclose(
        actual,
        expected,
        rel_tol=tolerance,
        abs_tol=0.000001
    )


CALCULATION_POLICY = (
    "Build an explicit dependency chain for calculations. "
    "Distinguish total, remaining, avoided, incremental "
    "and net quantities. "
    "For savings or avoided impacts, identify the correct "
    "difference relative to the baseline. "
    "Do not substitute remaining consumption for avoided "
    "consumption. "
    "Use the task's definitions rather than generic assumptions. "
    "Compute dependent results from verified intermediate "
    "values in one executable calculation where practical. "
    "Independently recompute critical derived quantities. "
    "Check dimensional consistency and physical plausibility. "
    "Correct upstream errors before downstream calculations."
)


DOCUMENT_POLICY = (
    "Create every requested deliverable before extended review. "
    "For long documents use short, valid tool arguments. "
    "When the write tool supports append, write in small "
    "sections rather than one oversized tool call. "
    "Otherwise use permitted task-container commands "
    "to construct the document safely. "
    "Never report a file as complete before checking "
    "its actual existence, format and contents. "
    "If a tool fails repeatedly, change execution strategy "
    "instead of repeating the same malformed request."
)


REVIEW_POLICY = (
    "Verify the actual requested output files. "
    "Recompute critical numerical dependencies independently. "
    "Check the distinction between baseline, remaining "
    "and avoided quantities. "
    "Identify the specific incorrect value and its cause. "
    "Do not invent missing requirements. "
    "Never approve missing mandatory deliverables. "
    "Do not replace an independent calculation with "
    "an unsupported assertion of correctness."
)
