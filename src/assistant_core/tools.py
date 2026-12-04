"""Deterministic tools for credit parsing and tuition calculation.

Step 6: Pure deterministic business logic without external side effects or LLM dependencies.
"""

from __future__ import annotations

import json
import re

from pydantic import BaseModel, Field, ValidationError

from assistant_core.errors import InvalidRequest

__all__ = [
    "parse_credits",
    "tuition",
    "run_tool_call",
]

RETAKE_WORD_COUNTS = {
    word: count
    for count, word in enumerate("one two three four five six seven eight nine ten".split(), start=1)
}
RETAKE_COUNT = re.compile(
    rf"\b(?:(?P<digits>\d+)\s*|(?P<word>{'|'.join(RETAKE_WORD_COUNTS)})\s+)retakes?\b",
    flags=re.IGNORECASE,
)


def parse_credits(text: str) -> tuple[int, int]:
    """Extract regular credits and a retake count written as digits or one through ten."""
    retake = RETAKE_COUNT.search(text)
    retake_n = 0
    if retake:
        digits = retake.group("digits")
        retake_n = int(digits) if digits is not None else RETAKE_WORD_COUNTS[retake.group("word").lower()]
        # Remove the matched phrase so a numeric retake count cannot become the regular credit count.
        text = f"{text[:retake.start()]} {text[retake.end():]}"

    credits = re.search(r"\d+", text)
    if credits is None:
        raise InvalidRequest("How many credits?")

    return int(credits.group()), retake_n


def tuition(
    credits: int,
    retake: int,
    rate: int,
    retake_multiplier: float,
    max_credits: int,
) -> int:
    """Calculate total tuition fee deterministically."""
    if not 1 <= credits <= max_credits:
        raise InvalidRequest(f"Credits must be between 1 and {max_credits}.")

    if retake < 0:
        raise InvalidRequest("Retake credits cannot be negative.")

    return int(credits * rate + retake * rate * retake_multiplier)


# ---------------------------------------------------------------- Lab 6: tool calling
# An LLM may ask for a tool with JSON like {"tool": "calc_fee", "args": {"credits": 18, "retake": 2}}.
# We never trust the arguments: they are validated with a schema, then a deterministic function runs.
class FeeArgs(BaseModel):
    credits: int = Field(ge=1, le=30)
    retake: int = Field(default=0, ge=0, le=30)


TOOL_SPECS = {
    "calc_fee": {
        "description": "Compute tuition in VND for a number of credits and retake credits.",
        "parameters": FeeArgs.model_json_schema(),
    },
}


def run_tool_call(raw: str, rate: int, retake_multiplier: float, max_credits: int) -> str | None:
    """Return the tool result as text, or None if `raw` is not a tool call. Raises InvalidRequest on bad args."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or "tool" not in data:
        return None
    if data["tool"] != "calc_fee":
        raise InvalidRequest(f"unknown tool {data['tool']!r}")
    try:
        args = FeeArgs.model_validate(data.get("args", {}))
    except ValidationError as exc:
        raise InvalidRequest("invalid tool arguments") from exc
    total = tuition(args.credits, args.retake, rate, retake_multiplier, max_credits)
    return f"Your tuition is {total:,} VND."
