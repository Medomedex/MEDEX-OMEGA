import json
import unittest

from medex_engineering.competition_v70 import (
    get_completion,
    observe,
    should_continue
)

from medex_engineering.guardian_v5 import Guardian


class Session:

    instruction = (
        "Use Python Execution and Result Verification."
    )

    def time_left(self):
        return 600


class CompletionTests(unittest.TestCase):

    def test_session_isolation(self):
        a, b = Session(), Session()
        self.assertIsNot(
            get_completion(a),
            get_completion(b)
        )

    def test_python_evidence(self):

        session = Session()

        observe(
            session,
            "python_execute",
            "{}",
            json.dumps({
                "exit_code": 0,
                "output": "{'Pin':156250}",
                "truncated": False
            })
        )

        tracker = get_completion(session)

        self.assertEqual(
            tracker.variables["Pin"], 156250
        )

        self.assertIn(
            "result_verify", tracker.missing()
        )

    def test_error_not_success(self):

        session = Session()

        observe(
            session,
            "python_execute",
            "{}",
            "error: execution failed"
        )

        self.assertIn(
            "python_execute",
            get_completion(session).missing()
        )

    def test_continuation_limit(self):

        session = Session()
        tracker = get_completion(session)

        self.assertTrue(
            should_continue(session, 100)
        )

        tracker.continuations = 2

        self.assertFalse(
            should_continue(session, 100)
        )

    def test_deadline_respected(self):

        session = Session()

        self.assertFalse(
            should_continue(session, 700)
        )


class GuardianTests(unittest.IsolatedAsyncioTestCase):

    async def test_self_comparison(self):

        guardian = Guardian()

        async def executor(session, fn):
            raise AssertionError(
                "Invalid comparison executed"
            )

        result = await guardian.dispatch(
            Session(),
            {
                "name": "numeric_consistency",
                "arguments": json.dumps({
                    "actual": 100,
                    "expected": 100,
                    "tolerance": 0.001
                })
            },
            [{
                "function": {
                    "name": "numeric_consistency"
                }
            }],
            executor
        )

        self.assertFalse(
            json.loads(result)["success"]
        )
