# What does bypassPermissions do and when is it dangerous?

In Claude Code, the `bypassPermissions` permission mode and the `--dangerously-skip-permissions` flag skip the approval prompts, so the agent can edit files and run commands without asking.

It is dangerous anywhere the agent can reach something you cannot rebuild: your normal shell, real credentials, production data, or CI with deploy keys. Any instruction the agent reads, including injected text, then runs with no human check.

Use it only in a disposable container or VM with no secrets. `harness-lint` rule AB007 flags these settings in code, shell scripts and JSON, YAML or TOML config.
