"""Task-scoped model usage controller."""

from dataclasses import dataclass

VERSION = "1.0.0"


@dataclass
class Budget:

    maximum_calls: int = 240
    maximum_tokens: int = 3000000
    reserve_calls: int = 8
    reserve_tokens: int = 128000

    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    cached_tokens: int = 0

    @property
    def total_tokens(self):

        return self.input_tokens + self.output_tokens

    def available(self, final=False):

        call_limit = self.maximum_calls
        token_limit = self.maximum_tokens

        if not final:

            call_limit -= self.reserve_calls
            token_limit -= self.reserve_tokens

        return (
            self.calls < call_limit
            and self.total_tokens < token_limit
        )

    def begin(self, final=False):

        if not self.available(final):

            return False

        self.calls += 1

        return True

    def record(
        self,
        input_tokens,
        output_tokens,
        cached_tokens=0
    ):

        values = (
            input_tokens,
            output_tokens,
            cached_tokens
        )

        if any(
            type(v) is not int or v < 0
            for v in values
        ):
            raise ValueError("Invalid token usage")

        if cached_tokens > input_tokens:
            raise ValueError("Invalid cached tokens")

        self.input_tokens += input_tokens
        self.output_tokens += output_tokens
        self.cached_tokens += cached_tokens

    def status(self):

        return {
            "calls": self.calls,
            "input_tokens": self.input_tokens,
            "output_tokens": self.output_tokens,
            "cached_tokens": self.cached_tokens,
            "total_tokens": self.total_tokens,
            "remaining_calls": max(
                0, self.maximum_calls-self.calls
            ),
            "remaining_tokens": max(
                0,
                self.maximum_tokens-self.total_tokens
            )
        }


def get_budget(session):

    budget = getattr(
        session, "_medex_budget_v5", None
    )

    if budget is None:

        budget = Budget()
        session._medex_budget_v5 = budget

    return budget
