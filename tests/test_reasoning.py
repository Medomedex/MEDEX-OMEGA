import unittest

from medex_engineering.reasoning import (
    VERSION,
    augment_policy,
    PLANNER_POLICY,
    WORKER_POLICY,
    VERIFIER_POLICY,
)


class ReasoningTests(unittest.TestCase):

    def test_version(self):
        self.assertEqual(VERSION, "1.0.0")

    def test_planner(self):
        result = augment_policy("planner", "Original")
        self.assertIn("Original", result)
        self.assertIn(PLANNER_POLICY.strip(), result)

    def test_worker(self):
        result = augment_policy("worker", "Original")
        self.assertIn(WORKER_POLICY.strip(), result)

    def test_verifier(self):
        result = augment_policy("verifier", "Original")
        self.assertIn(VERIFIER_POLICY.strip(), result)

    def test_unknown_role(self):
        with self.assertRaises(ValueError):
            augment_policy("unknown", "Original")

    def test_empty_policy(self):
        with self.assertRaises(ValueError):
            augment_policy("planner", "")

    def test_original_preserved(self):
        original = "Original {workdir} instructions"
        result = augment_policy("worker", original)
        self.assertTrue(result.startswith(original))

    def test_template_compatibility(self):
        for role in ("planner", "worker", "verifier"):
            result = augment_policy(role, "Work in {workdir}")
            self.assertIn("/app", result.format(workdir="/app"))


if __name__ == "__main__":
    unittest.main()
