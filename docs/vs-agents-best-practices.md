# agents-best-practices-skill vs DenisSergeevitch/agents-best-practices

Both projects are MIT-licensed Agent Skills about building agent harnesses. They make different trade-offs.

| | agents-best-practices-skill | DenisSergeevitch/agents-best-practices |
| --- | --- | --- |
| Scope | Tool-using and coding agents | Coding agents through voice, hardware and healthcare agents |
| Size | `SKILL.md` capped near 2,000 tokens, pack under 15,000, enforced in CI | `SKILL.md` about 3,785 words; references about 518 KB in 25 files |
| Updates | Pinned; changes only when you update the install | Tells the agent to fetch `SKILL.md` and references from the current `main` before each task |
| Examples | Embedded from tested Python in `examples/`; CI fails on drift | Markdown examples |
| Code audit | `harness-lint` with seven line-based rules | Guidance only |
| Plugin manifests | Claude Code and Codex included | Requested in its issue tracker |

## When to use the other project

Pick it when you need its breadth: voice, hardware, always-on or recursive harnesses, or its large library of sources. This pack does not cover those and does not plan to.

## When to use this one

Pick this pack when you build or review a tool-using or coding agent and want guidance small enough to load cheaply, examples you can run, and a linter that points at `file:line`.

## Known open issues in the other project

These are listed as reported in its tracker at the time of writing: a Responses API continuation example that drops instructions after the first tool call, `SKILL.md` content duplicating reference files, and missing Codex and Claude plugin definitions.
