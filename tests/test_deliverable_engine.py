import unittest
import hashlib

from medex_engineering.deliverable_engine import (
    validate_path,
    inspect_bytes,
    verify_deliverable
)


class FakeSession:

    async def read_file(self, path):
        return b"synthetic engineering report"


class DeliverableTests(unittest.IsolatedAsyncioTestCase):

    def test_valid_path(self):
        self.assertEqual(
            validate_path("/app/output/report.pdf"),
            "/app/output/report.pdf"
        )

    def test_relative_path(self):
        with self.assertRaises(ValueError):
            validate_path("report.pdf")

    def test_traversal(self):
        with self.assertRaises(ValueError):
            validate_path("/app/../report.pdf")

    def test_restricted_path(self):
        with self.assertRaises(ValueError):
            validate_path("/app/graders/example.py")

    def test_pdf_signature(self):
        self.assertTrue(
            inspect_bytes(
                b"%PDF-1.7\n", ".pdf"
            )["signature_match"]
        )

    def test_invalid_pdf(self):
        self.assertFalse(
            inspect_bytes(
                b"not a pdf", ".pdf"
            )["signature_match"]
        )

    def test_empty_file(self):
        self.assertFalse(
            inspect_bytes(b"")["nonempty"]
        )

    def test_ifc_signature(self):
        self.assertTrue(
            inspect_bytes(
                b"ISO-10303-21;\n", ".ifc"
            )["signature_match"]
        )

    def test_hash(self):
        self.assertEqual(
            inspect_bytes(b"MEDEX")["sha256"],
            hashlib.sha256(b"MEDEX").hexdigest()
        )

    async def test_deliverable(self):
        result = await verify_deliverable(
            FakeSession(),
            "/app/output/report.txt"
        )
        self.assertTrue(result["success"])
        self.assertFalse(result["semantic_validation"])
