import json
import unittest

from medex_engineering.verification_protocol import (
    parse_review,
    assess_review,
    correction_prompt,
)


def review(status="PASS", evidence="Recomputed",
           critical=True):

    return json.dumps({
        "checks": [{
            "name": "calculation",
            "status": status,
            "critical": critical,
            "evidence": evidence,
        }]
    })


class VerificationProtocolTests(unittest.TestCase):

    def test_valid_review(self):
        self.assertEqual(
            parse_review(review())[0]["status"],
            "PASS",
        )

    def test_pass(self):
        result = assess_review(review(), 0, 600)
        self.assertTrue(result["verified"])

    def test_empty(self):
        result = assess_review("", 0, 600)
        self.assertFalse(result["verified"])

    def test_bare_pass(self):
        result = assess_review("PASS", 0, 600)
        self.assertFalse(result["verified"])

    def test_invalid_json(self):
        result = assess_review("{", 0, 600)
        self.assertFalse(result["verified"])

    def test_empty_checks(self):
        result = assess_review(
            '{"checks":[]}', 0, 600
        )
        self.assertFalse(result["verified"])

    def test_missing_evidence(self):
        result = assess_review(
            review(evidence=""), 0, 600
        )
        self.assertFalse(result["verified"])

    def test_critical_failure(self):
        result = assess_review(
            review("FAIL"), 0, 600
        )
        self.assertEqual(
            result["action"], "CORRECT_CRITICAL"
        )

    def test_noncritical_failure(self):
        result = assess_review(
            review("FAIL", critical=False), 0, 600
        )
        self.assertEqual(result["action"], "CORRECT")

    def test_unknown(self):
        result = assess_review(
            review("UNKNOWN"), 0, 600
        )
        self.assertFalse(result["verified"])

    def test_attempt_limit(self):
        result = assess_review(
            review("FAIL"), 3, 600
        )
        self.assertEqual(
            result["action"], "STOP_MAX_ATTEMPTS"
        )

    def test_time_limit(self):
        result = assess_review(
            review("FAIL"), 0, 30
        )
        self.assertEqual(
            result["action"], "STOP_TIME_LIMIT"
        )

    def test_success_after_correction(self):
        result = assess_review(review(), 3, 600)
        self.assertTrue(result["verified"])

    def test_prompt(self):
        result = assess_review(
            review("FAIL"), 0, 600
        )
        prompt = correction_prompt(result)
        self.assertIn("CORRECT_CRITICAL", prompt)
        self.assertIn("untrusted data", prompt)


if __name__ == "__main__":
    unittest.main()
