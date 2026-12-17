import unittest
import math

from medex_engineering.math_engine import (
    evaluate,
    calculate,
)


class MathEngineTests(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(evaluate("999 + 1001"), 2000)

    def test_subtraction(self):
        self.assertEqual(evaluate("250 - 175"), 75)

    def test_multiplication(self):
        self.assertEqual(evaluate("125 * 48"), 6000)

    def test_division(self):
        self.assertEqual(evaluate("144 / 12"), 12)

    def test_ohms_law(self):
        self.assertEqual(evaluate("24 / 8"), 3)

    def test_parentheses(self):
        self.assertEqual(evaluate("(2 + 3) * 4"), 20)

    def test_power(self):
        self.assertEqual(evaluate("2 ** 10"), 1024)

    def test_square_root(self):
        self.assertEqual(evaluate("sqrt(144)"), 12)

    def test_negative(self):
        self.assertEqual(evaluate("-5 + 2"), -3)

    def test_modulo(self):
        self.assertEqual(evaluate("17 % 5"), 2)

    def test_sine(self):
        self.assertAlmostEqual(
            evaluate("sin(radians(30))"), 0.5
        )

    def test_cosine(self):
        self.assertAlmostEqual(
            evaluate("cos(radians(60))"), 0.5
        )

    def test_logarithm(self):
        self.assertAlmostEqual(evaluate("log10(1000)"), 3)

    def test_pi(self):
        self.assertAlmostEqual(evaluate("pi"), math.pi)

    def test_circle_area(self):
        self.assertAlmostEqual(
            evaluate("pi * 5 ** 2"), math.pi * 25
        )

    def test_hypotenuse(self):
        self.assertEqual(evaluate("hypot(3, 4)"), 5)

    def test_zero_division(self):
        self.assertFalse(calculate("1 / 0")["success"])

    def test_invalid_root(self):
        self.assertFalse(calculate("sqrt(-1)")["success"])

    def test_exponent_limit(self):
        self.assertFalse(calculate("2 ** 10000")["success"])

    def test_invalid_function(self):
        self.assertFalse(
            calculate("unknown(5)")["success"]
        )

    def test_import_rejected(self):
        self.assertFalse(
            calculate("__import__('os')")["success"]
        )

    def test_attribute_rejected(self):
        self.assertFalse(
            calculate("(1).__class__")["success"]
        )

    def test_boolean_rejected(self):
        self.assertFalse(calculate("True")["success"])

    def test_large_expression(self):
        self.assertFalse(calculate("1" * 600)["success"])

    def test_empty_expression(self):
        self.assertFalse(calculate("")["success"])

    def test_nonfinite(self):
        self.assertFalse(calculate("1e999")["success"])

    def test_structured_result(self):
        result = calculate("12 * 12")
        self.assertTrue(result["success"])
        self.assertEqual(result["result"], 144)
        self.assertEqual(
            result["engine"], "MEDEX-MATH-ENGINE"
        )


if __name__ == "__main__":
    unittest.main()
