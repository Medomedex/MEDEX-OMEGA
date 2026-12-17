import json
import unittest

from medex_engineering.reasoning import augment_policy
from medex_engineering.math_engine import evaluate
from medex_engineering.unit_validator import (
    convert,
    compatible,
)
from medex_engineering.result_verification import (
    verify_result,
    verify_constraint,
)
from medex_engineering.verification_protocol import (
    assess_review,
    correction_prompt,
)


class EngineeringIntegrationTests(unittest.TestCase):

    def test_electrical_current(self):
        voltage = convert(24000, "mV", "V")["result"]
        resistance = convert(8, "ohm", "ohm")["result"]

        self.assertTrue(compatible("V/ohm", "A"))

        expression = f"{voltage}/{resistance}"
        current = evaluate(expression)

        self.assertAlmostEqual(current, 3)

        result = verify_result(
            current, expression, "A", "A"
        )

        self.assertTrue(result["verified"])

    def test_electrical_power(self):
        current = evaluate("24/8")
        power = evaluate(f"24*{current}")

        self.assertAlmostEqual(power, 72)
        self.assertTrue(compatible("V*A", "W"))

        result = verify_result(
            power, "24**2/8", "W", "W"
        )

        self.assertTrue(result["verified"])

    def test_mechanical_stress(self):
        force = convert(20, "kN", "N")["result"]
        area = convert(
            400, "mm**2", "m**2"
        )["result"]

        stress = evaluate(f"{force}/{area}")

        result = convert(stress, "Pa", "MPa")

        self.assertAlmostEqual(result["result"], 50)

        self.assertTrue(
            verify_constraint(
                result["result"], 0, 100
            )["verified"]
        )

    def test_civil_volume(self):
        volume = evaluate("5*4*0.2")

        self.assertAlmostEqual(volume, 4)

        result = convert(
            volume, "m**3", "liter"
        )

        self.assertAlmostEqual(
            result["result"], 4000
        )

    def test_beam_reaction(self):
        reaction = evaluate("12000/2")

        self.assertTrue(
            verify_result(
                reaction, "6000", "N", "N"
            )["verified"]
        )

    def test_energy_consumption(self):
        energy = evaluate("2.5*8")

        result = convert(
            energy, "kWh", "MJ"
        )

        self.assertAlmostEqual(
            result["result"], 72
        )

    def test_wrong_result_detected(self):
        result = verify_result(
            0.33, "24/8", "A", "A"
        )

        self.assertEqual(result["status"], "FAIL")

    def test_incompatible_unit_detected(self):
        result = verify_result(
            3, "24/8", "kg", "A"
        )

        self.assertFalse(result["verified"])

    def test_constraint_violation(self):
        result = verify_constraint(
            250, maximum=200
        )

        self.assertEqual(result["status"], "FAIL")

    def test_correction_cycle(self):
        wrong = verify_result(
            1999, "999+1001",
            "dimensionless", "dimensionless"
        )

        review = json.dumps({
            "checks": [{
                "name": "arithmetic",
                "status": wrong["status"],
                "critical": True,
                "evidence": json.dumps(wrong),
            }]
        })

        decision = assess_review(
            review, 0, 600
        )

        self.assertEqual(
            decision["action"],
            "CORRECT_CRITICAL"
        )

        self.assertIn(
            "CORRECT_CRITICAL",
            correction_prompt(decision)
        )

        corrected = evaluate("999+1001")

        result = verify_result(
            corrected, "999+1001",
            "dimensionless", "dimensionless"
        )

        self.assertTrue(result["verified"])

        final_review = json.dumps({
            "checks": [{
                "name": "arithmetic",
                "status": result["status"],
                "critical": True,
                "evidence": json.dumps(result),
            }]
        })

        self.assertTrue(
            assess_review(
                final_review, 1, 400
            )["verified"]
        )

    def test_empty_review_rejected(self):
        self.assertFalse(
            assess_review("", 0, 600)["verified"]
        )

    def test_reasoning_roles(self):
        for role in (
            "planner", "worker", "verifier"
        ):
            result = augment_policy(
                role, "Original instructions"
            )
            self.assertIn(
                "MEDEX ENGINEERING"
                if role != "verifier"
                else "MEDEX INDEPENDENT",
                result,
            )


if __name__ == "__main__":
    unittest.main()
