"""Compact old turns into a summary while keeping the task and recent turns."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any


def estimate_tokens(messages: list[dict[str, Any]]) -> int:
    return sum(len(str(m.get("content", ""))) for m in messages) // 4


def compact(
    messages: list[dict[str, Any]],
    budget: int,
    keep_recent: int,
    summarize: Callable[[list[dict[str, Any]]], str],
) -> list[dict[str, Any]]:
    if estimate_tokens(messages) <= budget or len(messages) <= keep_recent + 1:
        return messages
    first, middle, recent = messages[0], messages[1:-keep_recent], messages[-keep_recent:]
    while recent and recent[0]["role"] == "tool":
        middle.append(recent.pop(0))
    summary = {"role": "user", "content": "Summary of earlier work:\n" + summarize(middle)}
    return [first, summary, *recent]
