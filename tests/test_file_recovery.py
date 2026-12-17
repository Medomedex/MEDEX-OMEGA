import unittest

from medex_engineering.file_recovery import (
    FileRecovery, get_recovery
)


class RecoveryTests(unittest.TestCase):

    def setUp(self):
        self.r = FileRecovery()

    def test_first_failure(self):
        self.assertEqual(
            self.r.observe(
                "read_file", "error", True
            ),
            "error"
        )

    def test_repeated_failure(self):
        self.r.observe("read_file", "error", True)
        result = self.r.observe(
            "read_file", "error", True
        )
        self.assertIn("MEDEX RECOVERY", result)

    def test_preserve_original_error(self):
        self.r.observe("read_file", "error", True)
        result = self.r.observe(
            "read_file", "missing input", True
        )
        self.assertTrue(
            result.startswith("missing input")
        )

    def test_success_resets(self):
        self.r.observe("read_file", "error", True)
        self.r.observe("read_file", "error", True)
        self.r.observe("read_file", "content", False)

        self.assertEqual(
            self.r.failures["read_file"], 0
        )

    def test_other_tool_unchanged(self):
        self.assertEqual(
            self.r.observe("bash", "output", True),
            "output"
        )

    def test_success_unchanged(self):
        self.assertEqual(
            self.r.observe(
                "read_file", "content", False
            ),
            "content"
        )

    def test_no_fabrication(self):
        self.r.observe("read_file", "error", True)
        result = self.r.observe(
            "read_file", "error", True
        )
        self.assertIn(
            "Do not invent missing data", result
        )

    def test_session_isolation(self):
        class Session:
            pass

        self.assertIsNot(
            get_recovery(Session()),
            get_recovery(Session())
        )
