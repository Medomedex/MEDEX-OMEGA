import unittest
from unittest.mock import AsyncMock

from medex_engineering.runtime_recovery_v66 import (
    dispatch_numeric,
    parsing_failure,
    recovery_message,
    append_document,
    workspace_inventory,
)


class FakeError(Exception):
    status_code = 500


class RuntimeRecoveryTests(unittest.IsolatedAsyncioTestCase):

    def test_difference(self):

        result = dispatch_numeric(
            "quantity_difference",
            {"total": 900, "remaining": 300}
        )

        self.assertTrue(result["success"])
        self.assertEqual(result["result"], 600)

    def test_net_benefit(self):

        result = dispatch_numeric(
            "net_benefit",
            {
                "quantity": 600,
                "unit_value": 2,
                "operating_cost": 100
            }
        )

        self.assertEqual(result["result"], 1100)

    def test_payback(self):

        result = dispatch_numeric(
            "simple_payback",
            {
                "investment": 5500,
                "annual_benefit": 1100
            }
        )

        self.assertEqual(result["result"], 5)

    def test_invalid_payback(self):

        result = dispatch_numeric(
            "simple_payback",
            {
                "investment": 5500,
                "annual_benefit": 0
            }
        )

        self.assertFalse(result["success"])

    def test_consistency(self):

        result = dispatch_numeric(
            "numeric_consistency",
            {
                "actual": 100,
                "expected": 100.01,
                "tolerance": 0.001
            }
        )

        self.assertTrue(result["result"])

    def test_parse_failure(self):

        self.assertTrue(
            parsing_failure(
                FakeError("error parsing tool call")
            )
        )

    def test_other_failure(self):

        self.assertFalse(
            parsing_failure(
                FakeError("server unavailable")
            )
        )

    def test_recovery_message(self):

        self.assertIn(
            "append_document",
            recovery_message()["content"]
        )

    async def test_append(self):

        session = AsyncMock()
        session.write_file.return_value = 120

        result = await append_document(
            session,
            "output/report.md",
            "New section"
        )

        self.assertTrue(result["success"])

        session.write_file.assert_awaited_once_with(
            "output/report.md",
            "New section",
            append=True
        )

    async def test_append_limit(self):

        session = AsyncMock()

        with self.assertRaises(ValueError):

            await append_document(
                session,
                "output/report.md",
                "x" * 8193
            )

        session.write_file.assert_not_called()

    async def test_inventory(self):

        session = AsyncMock()

        session.exec.return_value = {
            "exit_code": 0,
            "output": "./input/example.csv"
        }

        result = await workspace_inventory(session)

        self.assertIn("example.csv", result)

    async def test_inventory_failure(self):

        session = AsyncMock()

        session.exec.return_value = {
            "exit_code": 1,
            "output": ""
        }

        self.assertIn(
            "unavailable",
            await workspace_inventory(session)
        )
