"""A minimal tool-calling agent loop with a scripted fake model."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass
class Reply:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)


class FakeModel:
    """Returns scripted replies in order, so examples run without any provider."""

    def __init__(self, script: list[Reply]) -> None:
        self.script = list(script)
        self.calls = 0

    def complete(self, messages: list[dict[str, Any]]) -> Reply:
        self.calls += 1
        return self.script.pop(0) if self.script else Reply(text="done")


@dataclass
class LoopResult:
    status: str
    text: str
    iterations: int
    messages: list[dict[str, Any]]


def truncate_observation(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    marker = f"\n[... {len(text) - limit} chars truncated ...]\n"
    keep = max(limit - len(marker), 0)
    head = keep // 2
    return text[:head] + marker + text[len(text) - (keep - head):]


def run_loop(
    model: FakeModel,
    tools: dict[str, Callable[[dict[str, Any]], str]],
    task: str,
    max_iterations: int = 8,
    observation_limit: int = 2000,
) -> LoopResult:
    messages: list[dict[str, Any]] = [{"role": "user", "content": task}]
    for step in range(1, max_iterations + 1):
        reply = model.complete(messages)
        messages.append({"role": "assistant", "content": reply.text,
                         "tool_calls": [(c.name, c.args) for c in reply.tool_calls]})
        if not reply.tool_calls:
            return LoopResult("done", reply.text, step, messages)
        for call in reply.tool_calls:
            tool = tools.get(call.name)
            try:
                result = tool(call.args) if tool else f"error: unknown tool {call.name!r}"
            except Exception as exc:  # errors go back to the model, not up the stack
                result = f"error: {type(exc).__name__}: {exc}"
            messages.append({"role": "tool", "name": call.name,
                             "content": truncate_observation(result, observation_limit)})
    return LoopResult("max_iterations", "", max_iterations, messages)


if __name__ == "__main__":
    demo = FakeModel([Reply(tool_calls=[ToolCall("echo", {"text": "hi"})]), Reply(text="said hi")])
    print(run_loop(demo, {"echo": lambda a: str(a["text"])}, "say hi").status)
