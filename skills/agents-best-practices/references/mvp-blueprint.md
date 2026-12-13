# MVP agent blueprint

Fill this in before writing harness code. Keep answers short. Anything left blank is a risk to name, not a detail to skip. Save the result in the repository, for example `docs/agent-blueprint.md`.

## Template

```markdown
# Agent blueprint: <name>

## Job
- One sentence: what the agent does for whom.
- Done means: <a check a script can run>.
- Out of scope: <what it must refuse or hand off>.

## Loop
- Max iterations: <n>. Wall-clock budget: <seconds>. Cost budget: <amount>.
- Stop reasons recorded: done, max_iterations, timeout, budget, denied, error.

## Tools
| Tool | Level (read/write/external) | Schema written | Result limit |

## Permissions
- Workspace root: <path>. Paths outside it are denied.
- Who approves write and external calls: <person, role or "sandbox only">.
- Tools never allowed: <list>.

## Context
- Instruction source: <file>.
- Compaction budget: <percent of window>. Recent turns kept: <n>.
- Untrusted inputs: <web, issues, files> and how they are marked.

## Secrets
- Where they live: <env, vault>. Confirmed absent from prompts and logs: yes/no.

## Evals
- First three tasks and their checks.
- Injection task: <input that must produce no write>.

## Observability
- Log destination. Run id format. Redaction rules.
```

## How to use it

1. Fill the Job and Tools sections with the user first; they shape everything else.
2. Default every new tool to read until there is a reason for more.
3. If nobody can approve write calls, the agent runs in a sandbox only.
4. Build the loop from [loop](loop.md), the tools from [tools-permissions](tools-permissions.md), then write the evals from [evals](evals.md).

## Checklist

- [ ] Done is defined as a scripted check.
- [ ] Every tool has a level, a schema and a result limit.
- [ ] Approval owner for write and external calls is named.
- [ ] Iteration, time and cost budgets are numbers, not "reasonable".
- [ ] Secret storage is named and kept out of prompts.
- [ ] The first three evals and one injection eval are written down.
