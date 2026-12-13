"""Gate tool calls through the policy and pause for a human when it says ask."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from loop import ToolCall
from permissions import Decision, Policy
from tools import Tool, call_tool


class ApprovalRequired(Exception):
    """Raised when no approver is attached; the host saves state and resumes later."""

    def __init__(self, call: ToolCall) -> None:
        super().__init__(f"approval required for {call.name}")
        self.call = call


def execute_gated(
    call: ToolCall,
    tools: dict[str, Tool],
    policy: Policy,
    approve: Callable[[ToolCall], bool] | None = None,
) -> str:
    tool = tools.get(call.name)
    if tool is None:
        return f"error: unknown tool {call.name!r}"
    decision = policy.decide(call.name, tool.level, call.args)
    if decision is Decision.DENY:
        return f"denied by policy: {call.name}"
    if decision is Decision.ASK:
        if approve is None:
            raise ApprovalRequired(call)
        if not approve(call):
            return f"denied by user: {call.name}"
    return call_tool(tools, call.name, call.args)


def as_loop_tools(tools: dict[str, Tool], policy: Policy,
                  approve: Callable[[ToolCall], bool] | None) -> dict[str, Callable[[dict[str, Any]], str]]:
    def bind(name: str) -> Callable[[dict[str, Any]], str]:
        return lambda args: execute_gated(ToolCall(name, args), tools, policy, approve)

    return {name: bind(name) for name in tools}
