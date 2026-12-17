import unittest

from medex_engineering.discovery_policy import (
    DISCOVERY_POLICY,
    EXECUTION_POLICY,
    EVIDENCE_REVIEW_POLICY,
)


class DiscoveryPolicyTests(unittest.TestCase):

    def test_confirmed_paths(self):
        self.assertIn(
            "confirmed paths", DISCOVERY_POLICY
        )

    def test_directory_discovery(self):
        self.assertIn(
            "Directories must be listed",
            DISCOVERY_POLICY
        )

    def test_no_repeated_guessing(self):
        self.assertIn(
            "repeatedly guessing",
            DISCOVERY_POLICY
        )

    def test_fair_play(self):
        self.assertIn(
            "reference answers", DISCOVERY_POLICY
        )

    def test_deliverables(self):
        self.assertIn(
            "required deliverables",
            EXECUTION_POLICY
        )

    def test_real_execution(self):
        self.assertIn(
            "execute", EXECUTION_POLICY
        )

    def test_independent_calculation(self):
        self.assertIn(
            "Independently recompute",
            EVIDENCE_REVIEW_POLICY
        )

    def test_no_invented_requirements(self):
        self.assertIn(
            "does not request",
            EVIDENCE_REVIEW_POLICY
        )

    def test_no_false_pass(self):
        self.assertIn(
            "Never mark an incorrect",
            EVIDENCE_REVIEW_POLICY
        )

    def test_concrete_defects(self):
        self.assertIn(
            "concrete defect",
            EVIDENCE_REVIEW_POLICY
        )
