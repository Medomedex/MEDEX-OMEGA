import unittest
import shlex

from medex_engineering.python_execution import (
    validate_source,
    validate_timeout,
    execute_python,
)


class MockSession:

    def __init__(self, result=None, remaining=600):
        self.result = result or {
            "exit_code": 0,
            "output": "42\n",
            "timed_out": False,
            "truncated": False,
        }
        self.remaining = remaining
        self.command = None
        self.timeout = None

    def time_left(self):
        return self.remaining

    async def exec(self, command, timeout_sec=120):
        self.command = command
        self.timeout = timeout_sec
        return self.result


class ValidationTests(unittest.TestCase):

    def test_valid_source(self):
        self.assertEqual(
            validate_source("print(42)"),
            "print(42)"
        )

    def test_empty_source(self):
        with self.assertRaises(ValueError):
            validate_source("")

    def test_invalid_syntax(self):
        with self.assertRaises(SyntaxError):
            validate_source("print(")

    def test_null_byte(self):
        with self.assertRaises(ValueError):
            validate_source("print(1)\x00")

    def test_large_source(self):
        with self.assertRaises(ValueError):
            validate_source("x" * 70000)

    def test_invalid_type(self):
        with self.assertRaises(TypeError):
            validate_source(123)

    def test_timeout_limit(self):
        with self.assertRaises(ValueError):
            validate_timeout(121)

    def test_boolean_timeout(self):
        with self.assertRaises(ValueError):
            validate_timeout(True)

    def test_valid_timeout(self):
        self.assertEqual(validate_timeout(60), 60)


class ExecutionTests(unittest.IsolatedAsyncioTestCase):

    async def test_success(self):
        session = MockSession()
        result = await execute_python(
            session, "print(6 * 7)"
        )
        self.assertTrue(result["success"])
        self.assertEqual(result["output"], "42\n")

    async def test_command_arguments(self):
        session = MockSession()
        code = 'print("hello; world")'
        await execute_python(session, code)
        self.assertEqual(
            shlex.split(session.command),
            ["python3", "-I", "-B", "-c", code]
        )

    async def test_runtime_error(self):
        session = MockSession({
            "exit_code": 1,
            "output": "ZeroDivisionError",
        })
        result = await execute_python(
            session, "print(1 / 0)"
        )
        self.assertFalse(result["success"])

    async def test_timeout_result(self):
        session = MockSession({
            "exit_code": 124,
            "output": "",
            "timed_out": True,
        })
        result = await execute_python(session, "pass")
        self.assertFalse(result["success"])
        self.assertTrue(result["timed_out"])

    async def test_remaining_time(self):
        session = MockSession(remaining=20)
        await execute_python(session, "pass", 60)
        self.assertEqual(session.timeout, 17)

    async def test_insufficient_time(self):
        session = MockSession(remaining=2)
        with self.assertRaises(TimeoutError):
            await execute_python(session, "pass")

    async def test_output_limit(self):
        session = MockSession({
            "exit_code": 0,
            "output": "A" * 50000,
        })
        result = await execute_python(session, "pass")
        self.assertTrue(result["truncated"])
        self.assertLess(len(result["output"]), 20100)


if __name__ == "__main__":
    unittest.main()
