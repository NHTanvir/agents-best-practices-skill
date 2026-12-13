# How do I design a safe tool-calling loop?

Give the loop a hard iteration cap and a wall-clock budget, validate every tool call against a schema before it runs, send write and external calls through a permission check that can pause for a human, truncate every tool result, and record one stop reason per run.

The harness, not the model, decides what runs. The model only proposes tool calls.

See the runnable loop in [loop.md](../../skills/agents-best-practices/references/loop.md) and the permission gate in [tools-permissions.md](../../skills/agents-best-practices/references/tools-permissions.md). Both are embedded from tested code in `examples/`.
