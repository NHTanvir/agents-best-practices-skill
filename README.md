# agents-best-practices-skill: AI agent harness best practices, tested examples and a linter

Compact, pinned agent-harness guidance with runnable examples, plus a linter that finds eval-on-model-output, uncapped loops and auto-approve flags.

```bash
npx skills add NHTanvir/agents-best-practices-skill
uvx agents-best-practices-skill lint ./src      # harness-lint findings
# then ask: "audit this agent with agents-best-practices"
```

## What you get

- **A small skill.** [`SKILL.md`](skills/agents-best-practices/SKILL.md) routes between four modes (design, audit, refactor, explain) and loads one of eight short references only when needed. CI keeps `SKILL.md` under about 2,000 tokens, each reference under 1,500 and the whole pack under 15,000.
- **Pinned, never self-updating.** The skill never fetches instructions from the network. It changes only when you update it with your installer.
- **Examples that run.** The loop, typed tools, permission policy, approval pause and compaction code in the references is embedded from [`examples/`](examples/), which is stdlib Python driven by a scripted fake model and covered by tests. CI fails if the Markdown drifts from the code.
- **One source per fact.** A pack check fails on duplicate paragraphs and broken links.
- **A linter that reads code.** `harness-lint` flags seven risky patterns in Python and TypeScript/JavaScript agent code and in config files.
- **Plugin manifests** for Claude Code (`.claude-plugin/`) and Codex (`.codex-plugin/`).

Scope: tool-using and coding-agent harnesses. Voice, hardware, healthcare and always-on agents are out of scope.

## Install

As a skill:

```bash
npx skills add NHTanvir/agents-best-practices-skill
```

As a Claude Code plugin, add this repository as a marketplace and install `agents-best-practices-skill` from it. Or copy `skills/agents-best-practices/` into your project's or user's skills folder.

The linter needs Python 3.11 or newer and has no runtime dependencies:

```bash
uvx agents-best-practices-skill lint ./src
# or
pipx install agents-best-practices-skill && harness-lint lint ./src
```

## Using the linter

```bash
harness-lint lint <path> [--format text|json|github] [--json] [--fail-on low|medium|high]
```

Text output is one finding per line:

```text
agent.py:19 AB001 high dynamic evaluation of model output
```

| Rule | Severity | Finds |
| --- | --- | --- |
| AB001 | high | `eval`, `exec` or `new Function` applied to model output |
| AB002 | high | Shell execution with model or interpolated input (`shell=True`, `os.system`, `execSync`) |
| AB003 | medium | `while True` / `for (;;)` model loops with no iteration cap |
| AB004 | medium | Tool definitions with a name and description but no input schema |
| AB005 | high | Secrets interpolated into prompts, or API key literals |
| AB006 | low | HTTP or model SDK calls without a timeout |
| AB007 | high | `bypassPermissions`, `--dangerously-skip-permissions` and similar auto-approve flags |

Exit codes: `0` clean, `1` findings at or above `--fail-on` (default `low`), `2` usage error.

Suppress a confirmed false positive on its line, with a reason (a suppression without one is ignored):

```python
requests.get(url)  # harness-lint: ignore AB006 global watchdog kills the process after 30s
```

The rules are line-based heuristics, not AST or taint analysis. They will miss things and flag some safe code. Treat findings as leads for review; the skill's audit mode tells the agent to confirm each one in context.

## Repository layout

```text
skills/agents-best-practices/SKILL.md      router: design | audit | refactor | explain
skills/agents-best-practices/references/   loop, tools-permissions, context-memory, evals,
                                           observability, cost-caching, mvp-blueprint, audit-checklist
examples/                                  stdlib harness examples with a fake model
src/agents_best_practices_skill/           harness-lint CLI, rules and snippet sync
scripts/check_pack.py                      token budgets, links, duplicate paragraphs
docs/faq/                                  answers to common questions
```

## Development

```bash
uv sync --locked
uv run pytest
uv run ruff check .
uv run mypy
uv run python -m agents_best_practices_skill.sync --check   # or without --check to update Markdown
uv run python scripts/check_pack.py
npm ci && npx markdownlint-cli2
```

## FAQ

- [How do I design a safe tool-calling loop?](docs/faq/safe-tool-calling-loop.md)
- [How many iterations should an agent loop allow?](docs/faq/loop-iteration-limit.md)
- [Is it safe to evaluate LLM output as code?](docs/faq/eval-llm-output.md)
- [What does bypassPermissions do and when is it dangerous?](docs/faq/bypass-permissions.md)
- [How do I audit an existing AI agent's code?](docs/faq/audit-agent-code.md)

## Comparison

[DenisSergeevitch/agents-best-practices](https://github.com/DenisSergeevitch/agents-best-practices) is the project this one is an alternative to. It is far broader: it covers voice, hardware, healthcare and always-on agents and ships a large source library. Its `SKILL.md` is about 3,800 words with over 500 KB of references, and it tells the agent to fetch the latest `SKILL.md` and references from `main` before each task.

This pack is narrower on purpose: tool-using and coding agents only, a small token budget, no remote fetch, examples that are tested code, and a linter. Use it when you build or review that kind of agent and want compact guidance you can verify. Use the other project when you want encyclopedic coverage. More detail in [docs/vs-agents-best-practices.md](docs/vs-agents-best-practices.md).

No benchmarks or live-model evaluations of the skill have been run yet.

## License

MIT
