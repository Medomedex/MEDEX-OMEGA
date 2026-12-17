import unittest

from medex_engineering.document_intelligence import (
    POLICIES,
    COMMON_POLICY,
    policy_for
)


class DocumentTests(unittest.TestCase):

    def test_pdf(self):
        self.assertIn("PDF", POLICIES["pdf"])

    def test_excel(self):
        self.assertIn("formulas", POLICIES["xlsx"])

    def test_word(self):
        self.assertIn("paragraphs", POLICIES["docx"])

    def test_csv(self):
        self.assertIn("delimiter", POLICIES["csv"])

    def test_json(self):
        self.assertIn("parser", POLICIES["json"])

    def test_cad(self):
        self.assertIn("geometry", POLICIES["cad"])

    def test_planner(self):
        self.assertIn(
            "Do not modify task files",
            policy_for("planner")
        )

    def test_worker(self):
        self.assertIn(
            "exact path",
            policy_for("worker")
        )

    def test_verifier(self):
        self.assertIn(
            "Recompute critical results",
            policy_for("verifier")
        )

    def test_fair_play(self):
        self.assertIn(
            "Never inspect graders",
            COMMON_POLICY
        )

    def test_invalid_role(self):
        with self.assertRaises(ValueError):
            policy_for("unknown")

    def test_no_fake_execution(self):
        self.assertIn(
            "Never invent file creation",
            policy_for("worker")
        )
