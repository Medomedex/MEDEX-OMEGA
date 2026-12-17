import json
import unittest

from medex_engineering.guardian_v5 import (
    Guardian, get_guardian
)

from medex_engineering.evidence_v5 import Evidence


class Session:

    def time_left(self):
        return 600


def tool(name):

    return {
        "function": {"name": name}
    }


def call(name, arguments=None):

    return {
        "name": name,
        "arguments": json.dumps(
            arguments or {}
        )
    }


class GuardianTests(
    unittest.IsolatedAsyncioTestCase
):

    async def asyncSetUp(self):

        self.session = Session()
        self.guard = Guardian()
        self.executions = 0

    async def executor(self, session, fn):

        self.executions += 1

        return '{"success":true,"result":42}'

    async def bad_executor(self, session, fn):

        self.executions += 1

        return '{"success":false,"error":"failed"}'

    async def run_tool(
        self, name, args=None, executor=None
    ):

        return await self.guard.dispatch(
            self.session,
            call(name, args),
            [tool(name)],
            executor or self.executor
        )

    async def test_math_cache(self):

        await self.run_tool(
            "math_calculate", {"expression":"6*7"}
        )

        await self.run_tool(
            "math_calculate", {"expression":"6*7"}
        )

        self.assertEqual(self.executions, 1)

    async def test_no_write_cache(self):

        await self.run_tool("write_file")
        await self.run_tool("write_file")

        self.assertEqual(self.executions, 2)

    async def test_no_mcp_cache(self):

        await self.run_tool("mcp_execute")
        await self.run_tool("mcp_execute")

        self.assertEqual(self.executions, 2)

    async def test_role_protection(self):

        result = await self.guard.dispatch(
            self.session,
            call("write_file"),
            [tool("read_file")],
            self.executor
        )

        self.assertFalse(
            json.loads(result)["success"]
        )

        self.assertEqual(self.executions, 0)

    async def test_failure_limit(self):

        for _ in range(5):

            await self.run_tool(
                "bash",
                executor=self.bad_executor
            )

        self.assertEqual(self.executions, 3)

    async def test_total_limit(self):

        self.guard.maximum_calls = 1

        await self.run_tool("bash")

        result = await self.run_tool("bash")

        self.assertFalse(
            json.loads(result)["success"]
        )

    async def test_deadline(self):

        self.session.time_left = lambda: 1

        result = await self.run_tool("bash")

        self.assertFalse(
            json.loads(result)["success"]
        )

        self.assertEqual(self.executions, 0)

    async def test_evidence(self):

        await self.run_tool("python_execute")

        self.assertEqual(
            self.guard.evidence.total, 1
        )

        record = self.guard.evidence.records[0]

        self.assertTrue(
            Evidence.verify(record)
        )

    async def test_evidence_tampering(self):

        await self.run_tool("python_execute")

        record = dict(
            self.guard.evidence.records[0]
        )

        record["result"] = "modified"

        self.assertFalse(
            Evidence.verify(record)
        )

    async def test_session_isolation(self):

        self.assertIsNot(
            get_guardian(Session()),
            get_guardian(Session())
        )

    async def test_context_limit(self):

        evidence = Evidence(maximum=3)

        for _ in range(10):

            evidence.record(
                "read_file", "{}", "x"*5000
            )

        self.assertEqual(
            len(evidence.records), 3
        )

        self.assertEqual(evidence.total, 10)

        context = json.loads(
            evidence.context(maximum=6000)
        )

        self.assertLessEqual(
            context["included_records"], 3
        )

    async def test_invalid_json(self):

        result = await self.guard.dispatch(
            self.session,
            {
                "name":"bash",
                "arguments":"invalid"
            },
            [tool("bash")],
            self.executor
        )

        self.assertFalse(
            json.loads(result)["success"]
        )

        self.assertEqual(self.executions, 0)
