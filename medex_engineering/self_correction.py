"""Bounded engineering correction decisions."""

import math

VERSION = "1.0.0"

MAX_ATTEMPTS = 3
MIN_REMAINING_SECONDS = 120

VALID_STATUSES = {
    "PASS",
    "FAIL",
    "UNKNOWN",
}


def correction_decision(
    checks,
    attempt=0,
    remaining_seconds=600,
):
    if type(attempt) is not int or attempt < 0:
        raise ValueError("Invalid attempt")

    if type(remaining_seconds) not in (int, float):
        raise ValueError("Invalid remaining time")

    if not math.isfinite(remaining_seconds):
        raise ValueError("Invalid remaining time")

    if remaining_seconds < 0:
        raise ValueError("Negative remaining time")

    if not isinstance(checks, list):
        raise ValueError("Checks must be a list")

    if len(checks) > 100:
        raise ValueError("Too many checks")

    failures = []
    unknown = []
    seen = set()

    for check in checks:

        if not isinstance(check, dict):
            raise ValueError("Invalid check")

        name = check.get("name")
        status = check.get("status")
        critical = check.get("critical", False)
        evidence = check.get("evidence", "")

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Invalid check name")

        if name in seen:
            raise ValueError("Duplicate check")

        seen.add(name)

        if status not in VALID_STATUSES:
            raise ValueError("Invalid check status")

        if type(critical) is not bool:
            raise ValueError("Invalid critical flag")

        if not isinstance(evidence, str):
            raise ValueError("Invalid evidence")

        item = {
            "name": name,
            "critical": critical,
            "evidence": evidence,
        }

        if status == "FAIL":
            failures.append(item)

        elif status == "UNKNOWN":
            unknown.append(item)

        elif not evidence.strip():
            unknown.append(item)

    failures.sort(
        key=lambda item: not item["critical"]
    )

    unknown.sort(
        key=lambda item: not item["critical"]
    )

    unresolved = failures + unknown

    critical_unresolved = any(
        item["critical"] for item in unresolved
    )

    if not checks:
        action = "INSUFFICIENT_EVIDENCE"

    elif not unresolved:
        action = "PASS"

    elif attempt >= MAX_ATTEMPTS:
        action = "STOP_MAX_ATTEMPTS"

    elif remaining_seconds < MIN_REMAINING_SECONDS:
        action = "STOP_TIME_LIMIT"

    elif critical_unresolved:
        action = "CORRECT_CRITICAL"

    elif failures:
        action = "CORRECT"

    else:
        action = "VERIFY_AGAIN"

    return {
        "engine": "MEDEX-SELF-CORRECTION",
        "version": VERSION,
        "action": action,
        "verified": action == "PASS",
        "attempt": attempt,
        "max_attempts": MAX_ATTEMPTS,
        "remaining_seconds": remaining_seconds,
        "failed_checks": failures,
        "unknown_checks": unknown,
        "critical_unresolved": critical_unresolved,
    }
