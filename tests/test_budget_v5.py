import unittest

from medex_engineering.budget_v5 import (
    Budget, get_budget
)


class Session:
    pass


class BudgetTests(unittest.TestCase):

    def test_initial(self):

        b = Budget()
        self.assertEqual(b.calls, 0)
        self.assertEqual(b.total_tokens, 0)

    def test_begin(self):

        b = Budget()
        self.assertTrue(b.begin())
        self.assertEqual(b.calls, 1)

    def test_usage(self):

        b = Budget()
        b.record(1000, 500, 200)

        self.assertEqual(b.total_tokens, 1500)
        self.assertEqual(b.cached_tokens, 200)

    def test_call_limit(self):

        b = Budget(
            maximum_calls=10,
            reserve_calls=2
        )

        for _ in range(8):
            self.assertTrue(b.begin())

        self.assertFalse(b.begin())

    def test_final_reserve(self):

        b = Budget(
            maximum_calls=10,
            reserve_calls=2
        )

        b.calls = 8

        self.assertFalse(b.begin())
        self.assertTrue(b.begin(final=True))

    def test_hard_call_limit(self):

        b = Budget()
        b.calls = b.maximum_calls

        self.assertFalse(
            b.begin(final=True)
        )

    def test_token_reserve(self):

        b = Budget(
            maximum_tokens=1000,
            reserve_tokens=200
        )

        b.record(700, 100)

        self.assertFalse(b.available())
        self.assertTrue(b.available(final=True))

    def test_hard_token_limit(self):

        b = Budget(
            maximum_tokens=1000
        )

        b.record(800, 200)

        self.assertFalse(
            b.available(final=True)
        )

    def test_invalid_usage(self):

        with self.assertRaises(ValueError):
            Budget().record(-1, 100)

    def test_invalid_cache(self):

        with self.assertRaises(ValueError):
            Budget().record(100, 50, 200)

    def test_session_isolation(self):

        self.assertIsNot(
            get_budget(Session()),
            get_budget(Session())
        )

    def test_status(self):

        b = Budget()
        b.begin()
        b.record(100, 50)

        self.assertEqual(
            b.status()["total_tokens"], 150
        )
