"""Verification of explicitly requested task deliverables."""

import hashlib
from pathlib import PurePosixPath

VERSION = "1.0.0"

MAX_BYTES = 100000


def validate_path(path):

    if not isinstance(path, str):
        raise ValueError("Invalid path")

    if not path or len(path) > 1024:
        raise ValueError("Invalid path length")

    if "\x00" in path or "\\" in path:
        raise ValueError("Invalid path characters")

    p = PurePosixPath(path)

    if not p.is_absolute():
        raise ValueError("Absolute path required")

    if ".." in p.parts:
        raise ValueError("Parent traversal prohibited")

    if p == PurePosixPath("/"):
        raise ValueError("File path required")

    blocked = {
        "tests", "grader", "graders",
        "reference", "references", "artifacts"
    }

    if blocked.intersection(
        part.lower() for part in p.parts
    ):
        raise ValueError("Restricted path")

    return str(p)


def inspect_bytes(data, suffix=""):

    if not isinstance(data, bytes):
        raise ValueError("Expected bytes")

    suffix = suffix.lower()

    signatures = {
        ".pdf": b"%PDF-",
        ".xlsx": b"PK\x03\x04",
        ".docx": b"PK\x03\x04",
        ".pptx": b"PK\x03\x04",
        ".png": b"\x89PNG\r\n\x1a\n",
        ".ifc": b"ISO-10303-21;"
    }

    signature = signatures.get(suffix)

    return {
        "size": len(data),
        "nonempty": bool(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "signature_match": (
            data.startswith(signature)
            if signature is not None
            else None
        ),
        "semantic_validation": False
    }


async def verify_deliverable(session, path):

    try:

        path = validate_path(path)

        data = await session.read_file(path)

        if len(data) > MAX_BYTES:
            return {
                "success": False,
                "error": (
                    "File exceeds direct inspection limit. "
                    "Use permitted task-container tools."
                )
            }

        result = inspect_bytes(
            data,
            PurePosixPath(path).suffix
        )

        return {
            "success": (
                result["nonempty"]
                and result["signature_match"] is not False
            ),
            "path": path,
            **result
        }

    except Exception as exc:

        return {
            "success": False,
            "error": type(exc).__name__,
            "message": str(exc)[:300]
        }


CAD_POLICY = (
    " For CAD and BIM tasks, inspect coordinate systems, "
    "dimensions, units and geometric constraints. "
    "Use available evaluator-provided applications and "
    "task-container libraries for actual IFC or CAD parsing. "
    "A bounding box is not a clash detection result. "
    "A valid file signature is not proof of semantic validity. "
    "Reopen deliverables and check required geometry, "
    "properties and engineering constraints. "
    "Do not inspect graders or reference answers."
)
