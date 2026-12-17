import unittest

from medex_engineering.consistency_v66 import (
    finite,
    difference,
    net_benefit,
    simple_payback,
    consistent,
    CALCULATION_POLICY,
    DOCUMENT_POLICY,
    REVIEW_POLICY
)


class ConsistencyTests(unittest.TestCase):

    def test_difference(self):
        self.assertEqual(difference(100, 70), 30)

    def test_zero_difference(self):
        self.assertEqual(difference(100, 100), 0)

    def test_invalid_difference(self):
        with self.assertRaises(ValueError):
            difference(100, 120)

    def test_negative_difference(self):
        with self.assertRaises(ValueError):
            difference(100, -1)

    def test_net_benefit(self):
        self.assertEqual(net_benefit(50, 4, 20), 180)

    def test_negative_benefit(self):
        self.assertEqual(net_benefit(10, 2, 30), -10)

    def test_payback(self):
        self.assertEqual(simple_payback(900, 180), 5)

    def test_zero_payback(self):
        with self.assertRaises(ValueError):
            simple_payback(900, 0)

    def test_negative_payback(self):
        with self.assertRaises(ValueError):
            simple_payback(900, -20)

    def test_finite(self):
        self.assertEqual(finite(5), 5.0)

    def test_nan(self):
        with self.assertRaises(ValueError):
            finite(float("nan"))

    def test_infinity(self):
        with self.assertRaises(ValueError):
            finite(float("inf"))

    def test_boolean(self):
        with self.assertRaises(ValueError):
            finite(True)

    def test_string(self):
        with self.assertRaises(ValueError):
            finite("5")

    def test_consistent(self):
        self.assertTrue(consistent(100.01, 100))

    def test_inconsistent(self):
        self.assertFalse(consistent(150, 100))

    def test_dependency_chain(self):
        avoided = difference(1000, 750)
        benefit = net_benefit(avoided, 2, 50)
        payback = simple_payback(1800, benefit)

        self.assertEqual(avoided, 250)
        self.assertEqual(benefit, 450)
        self.assertEqual(payback, 4)

    def test_calculation_policy(self):
        self.assertIn(
            "dependency chain",
            CALCULATION_POLICY
        )

    def test_document_policy(self):
        self.assertIn(
            "small sections",
            DOCUMENT_POLICY
        )

    def test_review_policy(self):
        self.assertIn(
            "missing mandatory deliverables",
            REVIEW_POLICY
        )
