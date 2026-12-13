# Tools and permissions

Tools are where an agent touches the world, so they are where most real damage happens. Treat each tool as a public API that an untrusted caller will hit with odd arguments, because the model is exactly that caller, and prompt injection can make it a hostile one.

## Give every tool a schema

A schema tells the model what to send and lets the harness reject anything else before it runs. Validate on the harness side even if the provider also validates.

<!-- include: examples/tools.py#validate_args -->
```python
def validate_args(schema: dict[str, Any], args: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    props: dict[str, Any] = schema.get("properties", {})
    for key in schema.get("required", []):
        if key not in args:
            errors.append(f"missing required argument {key!r}")
    for key, value in args.items():
        if key not in props:
            if schema.get("additionalProperties", True) is False:
                errors.append(f"unexpected argument {key!r}")
            continue
        expected = _TYPES[props[key]["type"]]
        if isinstance(value, bool) and props[key]["type"] in ("integer", "number"):
            errors.append(f"{key!r} must be {props[key]['type']}")
        elif not isinstance(value, expected):
            errors.append(f"{key!r} must be {props[key]['type']}")
        elif "enum" in props[key] and value not in props[key]["enum"]:
            errors.append(f"{key!r} must be one of {props[key]['enum']}")
    return errors
```
<!-- end include -->

Good tool design:

- Few, sharp tools beat many overlapping ones. `edit_file(path, old, new)` is safer than `run_shell("sed ...")`.
- Set `additionalProperties: false` so invented arguments fail loudly.
- Use enums for modes instead of free text.
- Return short, structured results and say what was truncated.
- Write the description for the model: what it does, when to use it, what it returns, and one example.

## Give every tool a permission level

Use three levels and decide per call, not per session:

| Level | Examples | Default |
| --- | --- | --- |
| read | read file, search, list | allow inside the workspace |
| write | edit file, create branch, write database row | ask a human |
| external | send email, HTTP POST, deploy, pay | ask a human, every time |

<!-- include: examples/permissions.py#Policy -->
```python
class Policy:
    def __init__(self, workspace: Path, auto_allow: frozenset[Level] = frozenset({Level.READ}),
                 denied_tools: frozenset[str] = frozenset()) -> None:
        self.workspace = workspace.resolve()
        self.auto_allow = auto_allow
        self.denied_tools = denied_tools

    def decide(self, tool_name: str, level: Level, args: dict[str, Any]) -> Decision:
        if tool_name in self.denied_tools:
            return Decision.DENY
        path = args.get("path")
        if isinstance(path, str) and not self._inside_workspace(path):
            return Decision.DENY
        return Decision.ALLOW if level in self.auto_allow else Decision.ASK

    def _inside_workspace(self, path: str) -> bool:
        target = (self.workspace / path).resolve()
        return target == self.workspace or self.workspace in target.parents
```
<!-- end include -->

Check paths after resolving them, so `../../etc/passwd` and symlinks cannot escape the workspace. Deny lists beat allow-everything-but: name the tools a context may never use.

## Pause for approval

When the policy says ask, stop and show the human the exact call, arguments included. If no human is attached, raise and let the host persist the pending call, then resume later. A denial goes back to the model as an observation so it can choose another path.

<!-- include: examples/approval.py#execute_gated -->
```python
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
```
<!-- end include -->

## Shell and code execution

If the agent must run commands, pass an argument list, never a shell string built from model output. Run it in a sandbox (container or VM) with no credentials, a network allow list and a CPU and time limit. Never call `eval` or `exec` on model output; parse JSON and validate it instead.

## Auto-approve flags

`bypassPermissions` in Claude Code settings and `--dangerously-skip-permissions` on the command line turn off the approval step entirely. That is acceptable only in a throwaway container with no secrets and no access to anything you cannot rebuild. In a developer's normal shell or in CI with deploy keys, it hands every injected instruction full control.

## Checklist

- [ ] Every tool has a typed schema with required fields and no extra properties.
- [ ] Arguments are validated by the harness before the tool runs.
- [ ] Every tool has a level: read, write or external.
- [ ] Write and external calls need human approval outside a sandbox.
- [ ] Paths are resolved and confined to the workspace.
- [ ] No shell strings or `eval` built from model output.
- [ ] Auto-approve flags appear only in disposable sandboxes.
