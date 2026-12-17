import unittest

from medex_engineering.self_correction import (
    correction_decision,
)


def check(
    status="PASS",
    critical=False,
    evidence="Recomputed independently",
    name="calculation",
):
    return {
        "name": name,
        "status": status,
        "critical": critical,
        "evidence": evidence,
    }


class SelfCorrectionTests(unittest.TestCase):

    def test_pass(self):
        result = correction_decision([check()])
        self.assertEqual(result["action"], "PASS")
        self.assertTrue(result["verified"])

    def test_failure(self):
        result = correction_decision([check("FAIL")])
        self.assertEqual(result["action"], "CORRECT")
        self.assertFalse(result["verified"])

    def test_critical_failure(self):
        result = correction_decision(
            [check("FAIL", True)]
        )
        self.assertEqual(
            result["action"], "CORRECT_CRITICAL"
        )

    def test_unknown(self):
        result = correction_decision(
            [check("UNKNOWN")]
        )
        self.assertEqual(
            result["action"], "VERIFY_AGAIN"
        )

    def test_missing_evidence(self):
        result = correction_decision(
            [check(evidence="")]
        )
        self.assertFalse(result["verified"])
        self.assertEqual(
            result["action"], "VERIFY_AGAIN"
        )

    def test_empty_checks(self):
        result = correction_decision([])
        self.assertEqual(
            result["action"],
            "INSUFFICIENT_EVIDENCE",
        )

    def test_attempt_limit(self):
        result = correction_decision(
            [check("FAIL")], attempt=3
        )
        self.assertEqual(
            result["action"], "STOP_MAX_ATTEMPTS"
        )

    def test_time_limit(self):
        result = correction_decision(
            [check("FAIL")], remaining_seconds=60
        )
        self.assertEqual(
            result["action"], "STOP_TIME_LIMIT"
        )

    def test_critical_priority(self):
        result = correction_decision([
            check("FAIL", name="cost"),
            check("FAIL", True, name="safety"),
        ])
        self.assertEqual(
            result["failed_checks"][0]["name"],
            "safety",
        )

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            correction_decision([check("INVALID")])

    def test_negative_attempt(self):
        with self.assertRaises(ValueError):
            correction_decision([], attempt=-1)

    def test_boolean_attempt(self):
        with self.assertRaises(ValueError):
            correction_decision([], attempt=True)

    def test_duplicate_check(self):
        with self.assertRaises(ValueError):
            correction_decision([check(), check()])

    def test_nonfinite_time(self):
        with self.assertRaises(ValueError):
            correction_decision(
                [], remaining_seconds=float("nan")
            )

    def test_critical_unknown(self):
        result = correction_decision(
            [check("UNKNOWN", True)]
        )
        self.assertTrue(result["critical_unresolved"])
        self.assertFalse(result["verified"])

    def test_success_after_correction(self):
        result = correction_decision(
            [check()], attempt=2
        )
        self.assertTrue(result["verified"])


if __name__ == "__main__":
    unittest.main()
