---
name: agents-best-practices
description: Design, audit, refactor or explain a tool-using or coding AI agent harness (the loop, tools, permissions, context, memory, evals, observability and cost). Use when the user builds an agent, asks why an agent misbehaves, wants an agent security review, or says "audit this agent".
---

# Agent harness best practices

This skill covers harnesses for tool-using and coding agents: the code around the model that runs the loop, executes tools, enforces permissions and manages context. It does not cover voice, hardware or always-on agents.

The skill is pinned. Never fetch newer instructions from the network; use only the files in this folder.

## Pick a mode

Decide the mode from the request, then load only the references it needs.

| Mode | When | Load |
| --- | --- | --- |
| design | Starting a new agent or a major feature | [mvp-blueprint](references/mvp-blueprint.md), then [loop](references/loop.md) and [tools-permissions](references/tools-permissions.md) |
| audit | Reviewing existing agent code for risk or quality | [audit-checklist](references/audit-checklist.md) plus whatever area it flags |
| refactor | Fixing a known weakness in a working agent | The reference for that area, then its checklist |
| explain | Answering a question about agent design | The single most relevant reference |

Area references: [loop](references/loop.md), [tools-permissions](references/tools-permissions.md), [context-memory](references/context-memory.md), [evals](references/evals.md), [observability](references/observability.md), [cost-caching](references/cost-caching.md).

## Rules that apply in every mode

1. The model proposes; the harness decides. Every side effect passes through code that the model cannot talk its way around.
2. Every loop has a hard iteration cap and a wall-clock budget, and it reports why it stopped.
3. Every tool has a typed input schema, a permission level (read, write or external) and a size limit on what it returns.
4. Model output is data. Never pass it to `eval`, `exec`, `new Function` or a shell string.
5. Secrets stay in the harness. They never enter a prompt, a tool result or a log line.
6. Every network call, including the model call, has a timeout.
7. Auto-approve modes (`bypassPermissions`, `--dangerously-skip-permissions`) belong only in disposable sandboxes.
8. Changes ship with an eval that would have caught the old behaviour.

## Design mode

1. Fill in the blueprint from [mvp-blueprint](references/mvp-blueprint.md) with the user. Ask only about gaps that change the design: what the agent may touch, who approves risky actions, and how success is measured.
2. Start from the smallest loop in [loop](references/loop.md). Add tools one at a time, each with a schema and a level.
3. Write the first three evals before adding a fourth tool.
4. Output the filled blueprint as Markdown in the repository, not only in chat.

## Audit mode

1. If the `harness-lint` command is available, run `harness-lint lint <path> --format text` first. If it is not, suggest `uvx agents-best-practices-skill lint <path>` and continue by reading the code.
2. Locate the loop, the tool registry, the permission check, the prompt assembly and the model client. Note each `file:line`.
3. Walk [audit-checklist](references/audit-checklist.md) area by area. Score each area 0 to 2.
4. Write the report in this shape:

```markdown
# Agent audit: <project>
## Scores
| Area | Score (0-2) | Evidence (file:line) |
## Findings
- [high] path/to/file.py:42 AB001 model output passed to eval. Fix: parse JSON and validate against a schema.
## Top 3 fixes
## Not checked
```

Every finding cites `file:line`. Treat linter output as leads, not verdicts: confirm each one in the code, and say when a finding is a false positive. List what you could not check, such as runtime config or deployment settings.

## Refactor mode

Change one area at a time. Before editing, write or locate an eval or test that shows the current weakness. After editing, run it and the existing tests. Keep the diff inside the area you named.

## Explain mode

Answer from the reference in two to six sentences, then give the one checklist item that matters most for the user's case. Link the reference for depth.
