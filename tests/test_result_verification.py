import unittest

from medex_engineering.result_verification import (
    verify_result,
    verify_constraint,
)


class ResultVerificationTests(unittest.TestCase):

    def test_correct_arithmetic(self):
        r = verify_result(
            2000, "999+1001", "dimensionless",
            "dimensionless"
        )
        self.assertTrue(r["verified"])

    def test_wrong_arithmetic(self):
        r = verify_result(
            1999, "999+1001", "dimensionless",
            "dimensionless"
        )
        self.assertEqual(r["status"], "FAIL")

    def test_ohms_law(self):
        r = verify_result(3, "24/8", "A", "A")
        self.assertTrue(r["verified"])

    def test_wrong_current(self):
        r = verify_result(0.33, "24/8", "A", "A")
        self.assertFalse(r["verified"])

    def test_current_conversion(self):
        r = verify_result(3000, "24/8", "mA", "A")
        self.assertTrue(r["verified"])

    def test_power_conversion(self):
        r = verify_result(2, "2000", "kW", "W")
        self.assertTrue(r["verified"])

    def test_pressure_conversion(self):
        r = verify_result(1, "1000000", "MPa", "Pa")
        self.assertTrue(r["verified"])

    def test_incompatible_units(self):
        r = verify_result(3, "24/8", "kg", "A")
        self.assertEqual(r["status"], "UNKNOWN")

    def test_rounding(self):
        r = verify_result(
            3.14159, "pi", "m", "m",
            rel_tol=1e-5
        )
        self.assertTrue(r["verified"])

    def test_strict_tolerance(self):
        r = verify_result(
            3.14, "pi", "m", "m",
            rel_tol=1e-9
        )
        self.assertFalse(r["verified"])

    def test_negative_tolerance(self):
        r = verify_result(
            3, "3", "A", "A", rel_tol=-1
        )
        self.assertEqual(r["status"], "UNKNOWN")

    def test_invalid_expression(self):
        r = verify_result(3, "1/0", "A", "A")
        self.assertFalse(r["verified"])

    def test_nonfinite(self):
        r = verify_result(
            float("nan"), "3", "A", "A"
        )
        self.assertFalse(r["verified"])

    def test_boolean(self):
        r = verify_result(True, "1", "A", "A")
        self.assertFalse(r["verified"])

    def test_constraint_pass(self):
        self.assertTrue(
            verify_constraint(50, 0, 100)["verified"]
        )

    def test_constraint_maximum(self):
        self.assertEqual(
            verify_constraint(120, 0, 100)["status"],
            "FAIL"
        )

    def test_constraint_minimum(self):
        self.assertEqual(
            verify_constraint(-5, 0, 100)["status"],
            "FAIL"
        )

    def test_constraint_boundary(self):
        self.assertTrue(
            verify_constraint(100, 0, 100)["verified"]
        )

    def test_invalid_bounds(self):
        self.assertEqual(
            verify_constraint(50, 100, 0)["status"],
            "UNKNOWN"
        )

    def test_missing_bounds(self):
        self.assertFalse(
            verify_constraint(50)["verified"]
        )


if __name__ == "__main__":
    unittest.main()
