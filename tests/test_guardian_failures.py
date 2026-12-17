import unittest

from medex_engineering.guardian_v5 import failed


class FailureTests(unittest.TestCase):

    def test_bash_success(self):
        self.assertFalse(
            failed("exit code 0\nOK")
        )

    def test_bash_failure(self):
        self.assertTrue(
            failed("exit code 1\nFailed")
        )

    def test_bash_missing_command(self):
        self.assertTrue(
            failed("exit code 127\nNot found")
        )

    def test_json_failure(self):
        self.assertTrue(
            failed('{"success":false}')
        )

    def test_json_success(self):
        self.assertFalse(
            failed('{"success":true}')
        )
