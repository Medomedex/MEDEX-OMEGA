import ast
import json
import math
import re
import hashlib
import uuid
from pathlib import Path


class TaskCompletion:

    def __init__(self, question):

        self.id = uuid.uuid4().hex
        self.question = question
        self.required = set()
        self.completed = set()
        self.variables = {}
        self.events = []
        self.continuations = 0
        self.review_ok = False

        q = question.lower()

        rules = {
            "python_execute": [
                "python execution", "python_execute"
            ],
            "result_verify": [
                "result verification", "result_verify",
                "nezavisno provjeri"
            ],
            "motor_energy_balance": [
                "motor_energy_balance"
            ],
            "write_file": [
                "write_file", "write file",
                "kreiraj dokument"
            ],
            "append_document": [
                "append_document", "append document"
            ],
            "read_file": [
                "read_file", "read file",
                "provjeri sadržaj"
            ],
            "deliverable_inspect": [
                "sha256", "deliverable inspect"
            ],
            "mcp_discover": ["mcp discover"],
            "mcp_search": ["mcp search"],
            "mcp_schema": ["mcp schema"],
            "mcp_execute": ["mcp execute"]
        }

        for name, phrases in rules.items():
            if any(p in q for p in phrases):
                self.required.add(name)

        if "mcp discover" in q:
            for operation in ("search", "schema", "execute"):
                if operation in q:
                    self.required.add("mcp_" + operation)

    def capture(self, output):

        if not isinstance(output, str):
            return

        if len(output) > 16000:
            return

        try:
            values = ast.literal_eval(output.strip())
        except (ValueError, SyntaxError):
            return

        if not isinstance(values, dict):
            return

        reserved = {
            "sqrt", "sin", "cos", "tan",
            "acos", "asin", "atan", "pi", "e",
            "log", "exp", "math"
        }

        for key, value in values.items():

            if not isinstance(key, str):
                continue

            if key in reserved:
                continue

            if not re.fullmatch(
                r"[A-Za-z_][A-Za-z0-9_]*", key
            ):
                continue

            if (
                isinstance(value, (int, float))
                and not isinstance(value, bool)
                and math.isfinite(value)
            ):
                self.variables[key] = value

    def resolve_expression(self, expression):

        if not isinstance(expression, str):
            return expression

        return re.sub(
            r"\b[A-Za-z_][A-Za-z0-9_]*\b",
            lambda m: (
                "(" + repr(self.variables[m.group(0)]) + ")"
                if m.group(0) in self.variables
                else m.group(0)
            ),
            expression
        )

    def record(self, name, arguments, result):

        successful = result is not None and result is not False

        if isinstance(result, dict):
            if (
                result.get("error")
                or result.get("success") is False
                or result.get("verified") is False
                or result.get("allowed") is False
                or result.get("exit_code", 0) != 0
                or result.get("status") in (
                    "FAIL", "FAILED", "UNKNOWN", "ERROR"
                )
            ):
                successful = False

        if name == "python_execute":

            successful = (
                successful
                and isinstance(result, dict)
                and result.get("exit_code") == 0
                and bool(result.get("output", "").strip())
                and not result.get("truncated")
            )

            if successful:
                self.capture(result["output"])

        if name == "result_verify":
            successful = (
                isinstance(result, dict)
                and result.get("verified") is True
            )

        if successful:
            self.completed.add(name)

            if (
                name == "engineering_utility"
                and arguments.get("operation")
                    == "motor_energy_balance"
                and isinstance(result, dict)
                and result.get("success") is True
            ):
                self.completed.add("motor_energy_balance")

        self.events.append({
            "tool": name,
            "arguments": arguments,
            "result": result,
            "successful": successful
        })

    def missing(self):
        return sorted(self.required - self.completed)

    def continuation_prompt(self):

        self.continuations += 1

        return (
            "Required operations remain unfinished: "
            + ", ".join(self.missing())
            + ". Complete them using existing results. "
              "Do not repeat completed operations. "
              "Use short document sections."
        )

    def summary(self):

        missing = self.missing()

        if missing:
            status = "PARTIAL" if self.completed else "FAILED"
        elif not self.review_ok:
            status = "PARTIAL"
        else:
            status = "COMPLETE"

        return {
            "task_id": self.id,
            "status": status,
            "required": sorted(self.required),
            "completed": sorted(self.completed),
            "missing": missing,
            "variables": self.variables,
            "review_response_received": self.review_ok,
            "independent_engineering_validation": False
        }

    def persist(self, folder, answer):

        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True, mode=0o700)

        evidence = folder / (self.id + ".json")
        report = folder / (self.id + ".md")

        evidence.write_text(
            json.dumps({
                "question": self.question,
                "summary": self.summary(),
                "events": self.events,
                "answer": answer
            }, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8"
        )

        report.write_text(
            "# MEDEX EXECUTION REPORT\n\n"
            + "Status: " + self.summary()["status"]
            + "\n\n" + answer
            + "\n\nMissing operations:\n"
            + "\n".join(self.missing()),
            encoding="utf-8"
        )

        return {
            "evidence": evidence.name,
            "report": report.name,
            "sha256": hashlib.sha256(
                report.read_bytes()
            ).hexdigest()
        }


COMPLETION_POLICY = """
Complete all requested tool operations.
Do not stop after calculations if documents are required.
Use original inputs for numerical verification.
Use electrical input power for motor energy consumption.
Call motor_energy_balance when requested.
Do not claim unexecuted operations succeeded.
Clearly report incomplete work.
"""
