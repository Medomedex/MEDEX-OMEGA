"""General recovery guidance for failed file operations."""

import re
from collections import Counter

VERSION = "1.0.0"

MISSING = re.compile(
    r"no such file|file not found|"
    r"does not exist|not a directory",
    re.I
)


class FileRecovery:

    def __init__(self):
        self.failures = Counter()

    def observe(self, name, result, failed):

        if name != "read_file":
            return result

        if not failed:
            self.failures[name] = 0
            return result

        self.failures[name] += 1

        if self.failures[name] < 2:
            return result

        return (
            str(result)
            + "\n\nMEDEX RECOVERY: "
            "Repeated file reads have failed. "
            "Stop guessing file paths. "
            "Use confirmed task input locations. "
            "If your role permits directory discovery, "
            "list only authorized input directories. "
            "Never inspect graders, reference answers "
            "or evaluation internals. "
            "If discovery is unavailable, report "
            "the missing input and continue with "
            "other supported work. "
            "Do not invent missing data."
        )


def get_recovery(session):

    state = getattr(
        session, "_medex_file_recovery", None
    )

    if state is None:
        state = FileRecovery()
        session._medex_file_recovery = state

    return state
