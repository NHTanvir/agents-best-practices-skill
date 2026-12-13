# Audit checklist

Use this to review an existing agent. Score each area 0 (missing), 1 (partial) or 2 (solid), and cite `file:line` for every score and finding.

## Linter rules

`harness-lint` flags line-level patterns. They are heuristics: confirm each in context.

| Rule | Severity | Pattern | Usual fix |
| --- | --- | --- | --- |
| AB001 | high | `eval`, `exec` or `new Function` on model output | Parse JSON, validate with a schema |
| AB002 | high | Shell execution with model or interpolated input | Argument list, sandbox, allow list |
| AB003 | medium | `while True` style model loop without a cap | Iteration cap and stop reason |
| AB004 | medium | Tool defined without an input schema | Add a typed schema |
| AB005 | high | Secret interpolated into a prompt, or a key literal | Keep secrets in the harness |
| AB006 | low | Model or HTTP call without a timeout | Per-call or client timeout |
| AB007 | high | `bypassPermissions` or `--dangerously-skip-permissions` | Remove, or confine to a sandbox |

Suppress a confirmed false positive on its line with `# harness-lint: ignore AB006 <reason>`. A suppression without a reason is ignored.

## Areas

1. **Loop**: cap, wall-clock budget, stop reasons, error handling. See [loop](loop.md).
2. **Tools**: schemas, validation, result limits. See [tools-permissions](tools-permissions.md).
3. **Permissions**: levels, approval, workspace confinement, sandbox. See [tools-permissions](tools-permissions.md).
4. **Code execution**: no eval of model output, no shell strings.
5. **Secrets**: not in prompts, tool results or logs.
6. **Context**: layered assembly, compaction, untrusted content handling. See [context-memory](context-memory.md).
7. **Evals**: fake-model tests in CI, live evals with pass rates. See [evals](evals.md).
8. **Observability**: run ids, tool call logs, redaction. See [observability](observability.md).
9. **Cost**: budgets, caching-friendly prefix. See [cost-caching](cost-caching.md).

## Report rules

- Lead with the top three fixes ranked by risk times ease.
- Each finding has severity, `file:line`, what is wrong and a concrete fix.
- Say plainly what you did not check: deployment config, runtime flags, third-party services, anything you could not read.
- Do not award a 2 without evidence in the code.

## Checklist

- [ ] Linter run, or noted as unavailable.
- [ ] Each linter finding confirmed or marked false positive.
- [ ] All nine areas scored with `file:line` evidence.
- [ ] Top three fixes listed.
- [ ] Not-checked section written.
