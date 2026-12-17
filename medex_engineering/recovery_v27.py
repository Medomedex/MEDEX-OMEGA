import math
import re
import json


def normalize_expression(expression):
    if not isinstance(expression, str):
        raise ValueError("Expression must be text")

    expression = expression.replace("^", "**")

    expression = re.sub(
        r"\bmath\.(sqrt|sin|cos|tan|asin|acos|atan|log|log10|exp|pi|e)\b",
        r"\1",
        expression
    )

    return expression


REACTIVE_UNITS = {
    "var": 1.0,
    "kvar": 1000.0,
    "mvar": 1000000.0
}


def reactive_verify(
    calculator,
    claimed,
    expression,
    claimed_unit,
    expected_unit
):
    source = claimed_unit.strip().lower()
    target = expected_unit.strip().lower()

    if source not in REACTIVE_UNITS:
        raise ValueError("Incompatible reactive power unit")

    if target not in REACTIVE_UNITS:
        raise ValueError("Incompatible reactive power unit")

    result = calculator(expression)

    if not result.get("success"):
        return result

    converted = (
        float(claimed)
        * REACTIVE_UNITS[source]
        / REACTIVE_UNITS[target]
    )

    expected = float(result["result"])

    if not all(map(math.isfinite, [converted, expected])):
        raise ValueError("Non-finite result")

    error = abs(converted - expected)
    tolerance = max(1e-9, abs(expected)*1e-6)

    return {
        "engine": "MEDEX-REACTIVE-VERIFY",
        "status": "PASS" if error <= tolerance else "FAIL",
        "verified": error <= tolerance,
        "converted_claim": converted,
        "expected": expected,
        "expected_unit": expected_unit,
        "absolute_error": error,
        "allowed_error": tolerance,
        "scope": "numeric_recomputation_and_unit_conversion"
    }


def motor_energy_balance(
    mechanical_kw,
    efficiency,
    hours_per_day,
    days_per_year,
    price_per_kwh
):
    values = [
        mechanical_kw, efficiency,
        hours_per_day, days_per_year,
        price_per_kwh
    ]

    if not all(
        isinstance(v, (int, float))
        and not isinstance(v, bool)
        and math.isfinite(v)
        for v in values
    ):
        raise ValueError("Invalid numeric input")

    if mechanical_kw <= 0:
        raise ValueError("Invalid mechanical power")

    if not 0 < efficiency <= 1:
        raise ValueError("Efficiency must be 0..1")

    if not 0 <= hours_per_day <= 24:
        raise ValueError("Invalid daily hours")

    if not 0 <= days_per_year <= 366:
        raise ValueError("Invalid annual days")

    if price_per_kwh < 0:
        raise ValueError("Invalid energy price")

    electrical_kw = mechanical_kw / efficiency
    hours = hours_per_day * days_per_year

    electrical_kwh = electrical_kw * hours
    mechanical_kwh = mechanical_kw * hours

    return {
        "success": True,
        "mechanical_kw": mechanical_kw,
        "electrical_kw": electrical_kw,
        "motor_losses_kw": electrical_kw-mechanical_kw,
        "annual_hours": hours,
        "annual_electrical_kwh": electrical_kwh,
        "annual_mechanical_kwh": mechanical_kwh,
        "annual_motor_losses_kwh":
            electrical_kwh-mechanical_kwh,
        "annual_electricity_cost":
            electrical_kwh*price_per_kwh,
        "scope":
            "Constant load, efficiency and energy price. "
            "Supply cable losses excluded."
    }


RECOVERY_POLICY = """
MEDEX V2.7 RECOVERY POLICY:

- For annual motor electricity consumption, always
  use electrical input power, not mechanical output.

- For motor energy and cost calculations, call
  engineering_utility with operation motor_energy_balance.

- Required arguments for motor_energy_balance:
  mechanical_kw, efficiency, hours_per_day,
  days_per_year, price_per_kwh.

- Use the deterministic energy balance as evidence.
  Correct any contradictory draft results.

- Mathematical expressions use sqrt(), tan(), acos()
  and ** for powers.

- Reactive power units are var and kvar.
  Do not substitute watts for reactive power.

- Create long documents in short sections.
  Write the initial section with write_file.
  Add further sections with append_document.
  Prefer less than 800 characters per section.

- Do not repeat failed tool calls without correcting
  the cause of the failure.

- If a task cannot be completed, preserve available
  results and explicitly list unfinished work.

- Power factor correction does not automatically
  reduce active energy consumption of the motor.

- Distinguish supply cable losses from motor losses.

- Do not claim independent physical validation.
"""
