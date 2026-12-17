import json
import math
import hashlib

class IntelligentGuardian:

    def __init__(self):
        self.seen = {}
        self.events = []
        self.calls = 0
        self.rejected = 0
        self.verified = 0

    def fingerprint(self, name, arguments):
        data = json.dumps(
            [name, arguments],
            sort_keys=True,
            ensure_ascii=False,
            default=str
        )
        return hashlib.sha256(
            data.encode()
        ).hexdigest()

    def before(self, name, arguments):

        self.calls += 1

        key = self.fingerprint(name, arguments)

        if name == "numeric_consistency":
            actual = arguments.get("actual")
            expected = arguments.get("expected")

            if actual == expected:
                self.rejected += 1

                return {
                    "allowed": False,
                    "error": "IDENTICAL_VALUES",
                    "instruction":
                        "Comparing identical numbers is not "
                        "independent verification. Use "
                        "result_verify with a recomputed "
                        "expression instead."
                }

        if key in self.seen:
            self.rejected += 1

            return {
                "allowed": False,
                "error": "REPEATED_TOOL_CALL",
                "instruction":
                    "This exact tool call was already executed. "
                    "Reuse its previous result or change "
                    "the calculation.",
                "previous_result": self.seen[key]
            }

        return {
            "allowed": True,
            "key": key
        }

    def after(self, name, arguments, result):

        key = self.fingerprint(name, arguments)
        self.seen[key] = result

        successful = not (
            isinstance(result, dict)
            and (
                result.get("error")
                or result.get("success") is False
                or result.get("exit_code", 0) != 0
            )
        )

        if name == "result_verify":
            if isinstance(result, dict):
                if result.get("verified") is True:
                    self.verified += 1

        self.events.append({
            "tool": name,
            "successful": successful,
            "result": result
        })

        return result

    def summary(self):
        return {
            "total_calls": self.calls,
            "rejected_calls": self.rejected,
            "numerical_checks_passed": self.verified,
            "unique_calls": len(self.seen),
            "independent_engineering_validation": False
        }


GUARDIAN_POLICY = """
MEDEX INTELLIGENT GUARDIAN RULES:

1. Never compare a numerical result with itself
   and describe it as independent verification.

2. Recompute numerical results using an alternative
   expression or deterministic calculation method.

3. Use result_verify for numerical and dimensional
   verification where appropriate.

4. Group related calculations in one Python call
   or dependency graph whenever possible.

5. Python scripts must print their results.
   Python timeout is measured in seconds.
   Use timeout=60.

6. Do not repeat identical tool calls.

7. Use sqrt(3), not prematurely rounded constants.

8. Preserve full precision in intermediate results.

9. Distinguish mechanical output power from
   electrical input power.

10. For power factor correction of inductive loads,
    distinguish upstream supply current from
    motor winding current.

11. Power factor correction does not automatically
    reduce active motor energy consumption.

12. Capacitor banks may compensate inductive
    reactive power. Check harmonics, resonance,
    switching and overcompensation risks.

13. Do not invent energy savings without
    supporting measurements or calculations.

14. Reserve sufficient steps for requested
    documents, file inspection and final reporting.

15. Clearly distinguish:
    - calculated results
    - numerical verification
    - engineering assumptions
    - unresolved uncertainties

16. Never claim professional engineering
    certification or independent physical validation.
"""
