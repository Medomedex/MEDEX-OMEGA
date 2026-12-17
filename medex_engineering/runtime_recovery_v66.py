"""General runtime recovery and numerical dispatch."""

import json
import shlex

from .consistency_v66 import (
    difference,
    net_benefit,
    simple_payback,
    consistent,
)

VERSION = "1.0.0"

NUMERICAL_TOOLS = {
    "quantity_difference": difference,
    "net_benefit": net_benefit,
    "simple_payback": simple_payback,
    "numeric_consistency": consistent,
}


def dispatch_numeric(name, args):

    try:
        result = NUMERICAL_TOOLS[name](**args)

        return {
            "success": True,
            "result": result,
        }

    except (ValueError, TypeError, KeyError) as exc:

        return {
            "success": False,
            "error": str(exc),
        }


def parsing_failure(exc):

    status = getattr(exc, "status_code", None)

    return (
        status == 500
        and "error parsing tool call" in str(exc).lower()
    )


def recovery_message():

    return {
        "role": "user",
        "content": (
            "The previous model response contained an invalid "
            "or incomplete JSON tool call. It was not executed. "
            "Retry using a different strategy. "
            "Keep each tool argument short and valid. "
            "For long documents use write_file for the first "
            "section and append_document for subsequent "
            "sections. Use only declared tool parameters. "
            "Python timeout is measured in seconds, "
            "between 1 and 120. "
            "Preserve existing valid deliverables."
        ),
    }


async def append_document(session, path, content):

    if not isinstance(path, str) or not path.strip():
        raise ValueError("Invalid document path")

    if not isinstance(content, str) or not content:
        raise ValueError("Empty document section")

    if len(content.encode("utf-8")) > 8192:
        raise ValueError(
            "Section too large; split into smaller sections"
        )

    size = await session.write_file(
        path, content, append=True
    )

    return {
        "success": True,
        "path": path,
        "file_size": size,
    }


async def workspace_inventory(session):

    command = (
        "find . -maxdepth 3 "
        "\\( -type d \\( "
        "-name 'tests' -o "
        "-name 'grader' -o "
        "-name 'graders' -o "
        "-name 'reference' -o "
        "-name 'references' -o "
        "-name 'artifacts' -o "
        "-name '.*' ! -name '.' "
        "\\) -prune \\) -o "
        "\\( -type f -print \\) "
        "| head -n 100"
    )

    result = await session.exec(
        command,
        timeout_sec=15
    )

    if result.get("exit_code") != 0:
        return "Workspace inventory unavailable."

    return str(result.get("output", ""))[:6000]
