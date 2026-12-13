# Is it safe to evaluate LLM output as code?

No. Passing model output to `eval`, `exec`, `new Function` or a shell string lets anyone who can influence the model, including text injected through a web page, file or issue, run code with your harness's permissions.

Ask the model for JSON, parse it, and validate it against a schema. If the agent truly must run code, run it in a sandbox with no credentials, a network allow list and time limits, and pass commands as argument lists.

`harness-lint` rules AB001 and AB002 flag these patterns. See [tools-permissions.md](../../skills/agents-best-practices/references/tools-permissions.md).
