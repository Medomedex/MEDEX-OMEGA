"""Execute Python through the permitted PLE task container."""

import ast
import asyncio
import shlex
import time

VERSION = "1.0.0"

MAX_SOURCE_BYTES = 65536
MAX_TIMEOUT = 120
MAX_OUTPUT = 20000


def validate_source(code):
    if not isinstance(code, str):
        raise TypeError("Python source must be text")

    if not code.strip():
        raise ValueError("Empty Python source")

    if len(code.encode("utf-8")) > MAX_SOURCE_BYTES:
        raise ValueError("Python source too large")

    if "\x00" in code:
        raise ValueError("Invalid null byte")

    ast.parse(code)

    return code


def validate_timeout(timeout):
    if type(timeout) is not int:
        raise ValueError("Timeout must be an integer")

    if not 1 <= timeout <= MAX_TIMEOUT:
        raise ValueError("Timeout outside allowed range")

    return timeout


async def execute_python(session, code, timeout=60):
    code = validate_source(code)
    timeout = validate_timeout(timeout)

    remaining = session.time_left()

    if remaining is not None:
        if remaining < 5:
            raise TimeoutError("Insufficient task time")

        timeout = min(timeout, int(remaining - 3))

    command = "python3 -I -B -c " + shlex.quote(code)

    started = time.monotonic()

    result = await asyncio.wait_for(
        session.exec(command, timeout_sec=timeout),
        timeout=timeout + 2,
    )

    output = str(result.get("output", ""))
    clipped = len(output) > MAX_OUTPUT

    if clipped:
        half = MAX_OUTPUT // 2
        output = (
            output[:half]
            + "\n[OUTPUT TRUNCATED]\n"
            + output[-half:]
        )

    exit_code = result.get("exit_code")
    timed_out = bool(result.get("timed_out", False))
    truncated = clipped or bool(
        result.get("truncated", False)
    )

    return {
        "engine": "MEDEX-PYTHON-EXECUTION",
        "success": (
            type(exit_code) is int
            and exit_code == 0
            and not timed_out
        ),
        "exit_code": exit_code,
        "output": output,
        "timed_out": timed_out,
        "truncated": truncated,
        "seconds": round(time.monotonic() - started, 4),
    }
