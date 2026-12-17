"""General engineering specialist selection."""

import re

VERSION = "1.0.0"

PATTERNS = {

    "electrical": (
        r"\b(voltage|current|electrical|circuit|"
        r"transformer|cable|solar|photovoltaic|"
        r"switchgear|grounding|power|volts|"
        r"napon|struja|elektrika)\b"
    ),

    "mechanical": (
        r"\b(mechanical|stress|torque|shaft|"
        r"thermal|cooling|heating|pump|"
        r"fluid|ventilation|hvac|pressure|"
        r"bearing|temperature|motor)\b"
    ),

    "civil": (
        r"\b(civil|structural|beam|foundation|"
        r"concrete|steel|soil|building|"
        r"seismic|wind|roof|column|"
        r"excavation|bridge|settlement)\b"
    )
}

ALL_ROLES = (
    "safety",
    "electrical",
    "mechanical",
    "civil"
)


def select_roles(task):

    if not isinstance(task, str):
        raise ValueError("Expected task text")

    selected = ["safety"]

    for role, pattern in PATTERNS.items():

        if re.search(pattern, task, re.I):

            selected.append(role)

    # Unknown or interdisciplinary tasks retain
    # the complete advisory council.

    if len(selected) == 1:

        return ALL_ROLES

    return tuple(selected)


def council_summary(task):

    roles = select_roles(task)

    return {
        "roles": list(roles),
        "consultations": len(roles),
        "maximum": len(ALL_ROLES),
        "advisory_only": True
    }
