from pathlib import Path

import pytest
from approval import ApprovalRequired, as_loop_tools, execute_gated
from compaction import compact, estimate_tokens
from loop import FakeModel, Reply, ToolCall, run_loop, truncate_observation
from permissions import Decision, Level, Policy
from tools import Tool, call_tool, validate_args

WRITE_SCHEMA = {
    "type": "object",
    "properties": {"path": {"type": "string"}, "text": {"type": "string"}},
    "required": ["path", "text"],
    "additionalProperties": False,
}


def make_tools(written: list[str]) -> dict[str, Tool]:
    def write(args: dict) -> str:
        written.append(args["path"])
        return "ok"

    read_schema = {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}
    return {
        "read_file": Tool("read_file", "Read a file", read_schema, Level.READ, lambda a: "contents"),
        "write_file": Tool("write_file", "Write a file", WRITE_SCHEMA, Level.WRITE, write),
    }


def test_loop_returns_final_answer():
    model = FakeModel([Reply(tool_calls=[ToolCall("echo", {"x": "a"})]), Reply(text="finished")])
    result = run_loop(model, {"echo": lambda a: a["x"]}, "task")
    assert result.status == "done"
    assert result.text == "finished"
    assert result.iterations == 2


def test_loop_stops_at_max_iterations():
    model = FakeModel([Reply(tool_calls=[ToolCall("echo", {"x": "a"})])] * 50)
    result = run_loop(model, {"echo": lambda a: a["x"]}, "task", max_iterations=3)
    assert result.status == "max_iterations"
    assert model.calls == 3


def test_tool_errors_are_returned_to_model():
    def boom(args: dict) -> str:
        raise ValueError("disk full")

    model = FakeModel([Reply(tool_calls=[ToolCall("boom", {}), ToolCall("missing", {})]), Reply(text="ok")])
    result = run_loop(model, {"boom": boom}, "task")
    tool_msgs = [m["content"] for m in result.messages if m["role"] == "tool"]
    assert tool_msgs[0] == "error: ValueError: disk full"
    assert "unknown tool" in tool_msgs[1]


def test_observation_truncated_to_limit():
    text = "a" * 500 + "MIDDLE" + "z" * 500
    out = truncate_observation(text, 200)
    assert len(out) <= 200
    assert out.startswith("a") and out.endswith("z")
    assert "truncated" in out
    model = FakeModel([Reply(tool_calls=[ToolCall("big", {})]), Reply(text="ok")])
    result = run_loop(model, {"big": lambda a: text}, "task", observation_limit=100)
    assert len(result.messages[2]["content"]) <= 100


def test_bad_tool_args_rejected_by_schema():
    written: list[str] = []
    tools = make_tools(written)
    assert validate_args(WRITE_SCHEMA, {"path": 3}) == ["missing required argument 'text'", "'path' must be string"]
    assert "unexpected argument 'mode'" in call_tool(tools, "write_file", {"path": "a", "text": "b", "mode": "x"})
    assert written == []
    assert call_tool(tools, "write_file", {"path": "a", "text": "b"}) == "ok"


def test_schema_rejects_bool_as_integer():
    schema = {"type": "object", "properties": {"n": {"type": "integer"}}}
    assert validate_args(schema, {"n": True}) == ["'n' must be integer"]


def test_write_tool_requires_approval(tmp_path: Path):
    written: list[str] = []
    tools = make_tools(written)
    policy = Policy(tmp_path)
    call = ToolCall("write_file", {"path": "notes.txt", "text": "hi"})
    with pytest.raises(ApprovalRequired):
        execute_gated(call, tools, policy)
    assert execute_gated(call, tools, policy, approve=lambda c: False) == "denied by user: write_file"
    assert written == []
    assert execute_gated(call, tools, policy, approve=lambda c: True) == "ok"
    assert written == ["notes.txt"]


def test_read_tool_runs_without_approval(tmp_path: Path):
    tools = make_tools([])
    out = execute_gated(ToolCall("read_file", {"path": "a.txt"}), tools, Policy(tmp_path))
    assert out == "contents"


def test_path_outside_workspace_denied(tmp_path: Path):
    policy = Policy(tmp_path)
    assert policy.decide("read_file", Level.READ, {"path": "../../etc/passwd"}) is Decision.DENY
    assert policy.decide("read_file", Level.READ, {"path": "src/a.py"}) is Decision.ALLOW
    assert policy.decide("x", Level.EXTERNAL, {}) is Decision.ASK


def test_denied_tool_never_runs(tmp_path: Path):
    written: list[str] = []
    policy = Policy(tmp_path, denied_tools=frozenset({"write_file"}))
    out = execute_gated(ToolCall("write_file", {"path": "a", "text": "b"}), make_tools(written), policy,
                        approve=lambda c: True)
    assert out == "denied by policy: write_file"
    assert written == []


def test_gated_tools_plug_into_loop(tmp_path: Path):
    written: list[str] = []
    gated = as_loop_tools(make_tools(written), Policy(tmp_path), approve=lambda c: False)
    model = FakeModel([Reply(tool_calls=[ToolCall("write_file", {"path": "a", "text": "b"})]), Reply(text="ok")])
    result = run_loop(model, gated, "task")
    assert result.messages[2]["content"] == "denied by user: write_file"
    assert written == []


def test_compaction_keeps_task_and_recent_turns():
    messages = [{"role": "user", "content": "task"}]
    for i in range(10):
        messages.append({"role": "assistant", "content": "x" * 400, "tool_calls": [("t", {})]})
        messages.append({"role": "tool", "content": f"result {i}"})
    out = compact(messages, budget=100, keep_recent=3, summarize=lambda ms: f"{len(ms)} turns")
    assert out[0] == messages[0]
    assert out[1]["content"].startswith("Summary of earlier work:")
    assert out[2]["role"] == "assistant"
    assert estimate_tokens(out) < estimate_tokens(messages)


def test_compaction_noop_under_budget():
    messages = [{"role": "user", "content": "short"}]
    assert compact(messages, budget=100, keep_recent=2, summarize=lambda ms: "") is messages
