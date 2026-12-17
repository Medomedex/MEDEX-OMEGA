"""Bounded task-scoped tool dispatch."""

import asyncio
import json
import re
from collections import Counter, OrderedDict

from .evidence_v5 import Evidence
from .file_recovery import get_recovery


PURE_TOOLS = {
    "math_calculate",
    "unit_convert",
    "result_verify",
    "constraint_verify"
}


def error(message):

    return json.dumps({
        "success": False,
        "error": message
    })


def failed(result):

    match = re.match(
        r"^exit code (-?\d+)\b",
        str(result)
    )

    if match:
        return int(match.group(1)) != 0


    try:

        data = json.loads(result)

        return (
            isinstance(data, dict)
            and (
                data.get("success") is False
                or data.get("isError") is True
                or bool(data.get("error"))
            )
        )

    except (ValueError, TypeError):

        return str(result).lower().startswith(
            "error:"
        )


class Guardian:

    def __init__(self):

        self.total = 0
        self.failures = Counter()
        self.cache = OrderedDict()
        self.evidence = Evidence()

        self.maximum_calls = 1200
        self.maximum_failures = 3

    async def dispatch(
        self, session, fn, tools, executor
    ):

        name = fn.get("name")

        allowed = {
            t["function"]["name"]
            for t in tools
        }

        if name not in allowed:
            fn["arguments"] = "{}"
            return error("Tool not allowed for role")

        left = session.time_left()

        if left is not None and left <= 5:
            return error("Task deadline approaching")

        try:

            args = json.loads(
                fn.get("arguments") or "{}"
            )

            if not isinstance(args, dict):
                raise ValueError("Expected object")

            canonical = json.dumps(
                args,
                sort_keys=True,
                allow_nan=False
            )

        except (ValueError, TypeError):

            fn["arguments"] = "{}"
            return error("Invalid tool arguments")

        fn["arguments"] = canonical


        # MEDEX V70 SELF COMPARISON

        if name == "numeric_consistency":
            actual = args.get("actual")
            expected = args.get("expected")

            if (
                actual is not None
                and expected is not None
                and actual == expected
            ):
                return error(
                    "Identical values alone do not prove "
                    "independent verification. Recompute "
                    "from original inputs."
                )

        key = (name, canonical)

        self.total += 1

        if self.total > self.maximum_calls:

            return error(
                "Tool budget exhausted. "
                "Finish with existing results."
            )

        if self.failures[key] >= self.maximum_failures:

            return error(
                "Repeated failed operation. "
                "Change approach."
            )

        if name in PURE_TOOLS and key in self.cache:

            self.cache.move_to_end(key)

            return self.cache[key]

        timeout = (
            600 if left is None
            else min(600, left - 2)
        )

        try:

            result = await asyncio.wait_for(
                executor(session, fn),
                timeout=timeout
            )

        except asyncio.CancelledError:
            raise

        except asyncio.TimeoutError:

            result = error("Tool execution timeout")

        except Exception as exc:

            result = error(type(exc).__name__)

        result = str(result)

        self.evidence.record(
            name, canonical, result
        )

        if failed(result):

            self.failures[key] += 1

        else:

            self.failures.pop(key, None)

            if name in PURE_TOOLS:

                self.cache[key] = result

                if len(self.cache) > 512:
                    self.cache.popitem(last=False)

        return get_recovery(session).observe(
            name, result, failed(result)
        )


def get_guardian(session):

    guardian = getattr(
        session, "_medex_guardian_v5", None
    )

    if guardian is None:

        guardian = Guardian()

        session._medex_guardian_v5 = guardian

    return guardian


async def guarded_dispatch_v5(
    session, fn, tools, executor
):

    return await get_guardian(session).dispatch(
        session, fn, tools, executor
    )
