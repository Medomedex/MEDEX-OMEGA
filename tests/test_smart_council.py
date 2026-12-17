import unittest

from medex_engineering.smart_council import (
    select_roles,
    council_summary,
    ALL_ROLES
)


class SmartCouncilTests(unittest.TestCase):

    def test_electrical(self):

        self.assertEqual(
            select_roles("Calculate circuit voltage"),
            ("safety", "electrical")
        )

    def test_mechanical(self):

        self.assertEqual(
            select_roles("Calculate shaft torque"),
            ("safety", "mechanical")
        )

    def test_civil(self):

        self.assertEqual(
            select_roles("Design concrete foundation"),
            ("safety", "civil")
        )

    def test_multidisciplinary(self):

        self.assertEqual(
            select_roles(
                "Electrical circuit and cooling pump"
            ),
            (
                "safety",
                "electrical",
                "mechanical"
            )
        )

    def test_unknown(self):

        self.assertEqual(
            select_roles("General analysis"),
            ALL_ROLES
        )

    def test_empty(self):

        self.assertEqual(
            select_roles(""),
            ALL_ROLES
        )

    def test_case_insensitive(self):

        self.assertIn(
            "electrical",
            select_roles("VOLTAGE")
        )

    def test_safety_always_present(self):

        for text in (
            "voltage",
            "thermal",
            "foundation",
            "unknown"
        ):

            self.assertIn(
                "safety",
                select_roles(text)
            )

    def test_invalid_input(self):

        with self.assertRaises(ValueError):

            select_roles(None)

    def test_summary(self):

        result = council_summary(
            "Calculate transformer voltage"
        )

        self.assertEqual(
            result["consultations"], 2
        )

        self.assertTrue(
            result["advisory_only"]
        )
