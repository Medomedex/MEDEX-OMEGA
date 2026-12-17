import unittest

from medex_engineering.dependency_engine import (
    calculate_graph,
    dispatch_graph,
    evaluate,
)


class DependencyEngineTests(unittest.TestCase):

    def test_addition(self):
        self.assertEqual(evaluate("2+3", {}), 5)

    def test_subtraction(self):
        self.assertEqual(evaluate("20-7", {}), 13)

    def test_multiplication(self):
        self.assertEqual(evaluate("5*4", {}), 20)

    def test_division(self):
        self.assertEqual(evaluate("24/8", {}), 3)

    def test_power(self):
        self.assertEqual(evaluate("3**2", {}), 9)

    def test_square_root(self):
        self.assertEqual(evaluate("sqrt(81)", {}), 9)

    def test_hypot(self):
        self.assertEqual(evaluate("hypot(3,4)", {}), 5)

    def test_negative(self):
        self.assertEqual(evaluate("-5", {}), -5)

    def test_dependency(self):

        result = calculate_graph(
            {"a": 10, "b": 3},
            {
                "difference": "a-b",
                "double": "difference*2",
                "final": "double+1"
            }
        )

        self.assertEqual(
            result["results"]["final"], 15
        )

    def test_generic_cost_chain(self):

        result = calculate_graph(
            {
                "baseline": 500,
                "remaining": 300,
                "price": 4,
                "maintenance": 50,
                "investment": 3000,
            },
            {
                "avoided": "baseline-remaining",
                "gross": "avoided*price",
                "net": "gross-maintenance",
                "payback": "investment/net"
            }
        )

        self.assertEqual(
            result["results"]["avoided"], 200
        )

        self.assertEqual(
            result["results"]["net"], 750
        )

        self.assertEqual(
            result["results"]["payback"], 4
        )

    def test_unknown_dependency(self):
        self.assertFalse(
            dispatch_graph(
                {}, {"result": "missing+1"}
            )["success"]
        )

    def test_division_by_zero(self):
        self.assertFalse(
            dispatch_graph(
                {}, {"result": "10/0"}
            )["success"]
        )

    def test_nan(self):
        self.assertFalse(
            dispatch_graph(
                {"a": float("nan")},
                {"result": "a+1"}
            )["success"]
        )

    def test_infinity(self):
        self.assertFalse(
            dispatch_graph(
                {"a": float("inf")},
                {"result": "a+1"}
            )["success"]
        )

    def test_boolean(self):
        self.assertFalse(
            dispatch_graph(
                {"a": True},
                {"result": "a+1"}
            )["success"]
        )

    def test_duplicate_variable(self):
        self.assertFalse(
            dispatch_graph(
                {"a": 10},
                {"a": "5"}
            )["success"]
        )

    def test_import_blocked(self):
        self.assertFalse(
            dispatch_graph(
                {},
                {"result": "__import__('os')"}
            )["success"]
        )

    def test_attribute_blocked(self):
        self.assertFalse(
            dispatch_graph(
                {},
                {"result": "(1).__class__"}
            )["success"]
        )

    def test_large_exponent(self):
        self.assertFalse(
            dispatch_graph(
                {},
                {"result": "2**100000"}
            )["success"]
        )

    def test_no_semantic_claim(self):

        result = calculate_graph(
            {"a": 10},
            {"result": "a*2"}
        )

        self.assertFalse(
            result["semantic_validation"]
        )
