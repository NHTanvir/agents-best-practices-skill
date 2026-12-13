# How do I audit an existing AI agent's code?

1. Run `uvx agents-best-practices-skill lint <path>` to get leads with `file:line`.
2. Install the skill and ask your coding agent: "audit this agent with agents-best-practices".
3. The skill locates the loop, tool registry, permission check, prompt assembly and model client, then scores nine areas from 0 to 2 with evidence.
4. The report lists findings with `file:line`, the top three fixes and what was not checked.

Linter findings are heuristics; confirm each in context. The full checklist is in [audit-checklist.md](../../skills/agents-best-practices/references/audit-checklist.md).
