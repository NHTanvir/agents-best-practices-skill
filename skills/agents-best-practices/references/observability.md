# Observability

When an agent does something wrong, you need to replay what it saw and did. Log enough to reconstruct every run, and nothing that leaks secrets.

## What to record per run

- A run id, start and end time, model and version, harness version.
- Every model request size and response size in tokens, and latency.
- Every tool call: name, validated arguments, permission decision (allow, ask, deny), who approved, duration, result size, and whether it was truncated.
- The stop reason and the final status.

Use structured logs (one JSON object per event) with the run id on every line, so a single run can be pulled out and replayed.

## What never to record

- API keys, tokens, passwords, cookies or connection strings. Redact by key name and by pattern before writing.
- Full file contents or user data when a hash, path or size will do.

## Traces

If you already use tracing (for example OpenTelemetry), make each run a trace, each model call and tool call a span, and attach token counts and the permission decision as attributes. If you do not, plain structured logs are enough for v1.

## Alerts worth having

- Share of runs ending in `max_iterations` or `timeout` rising.
- Denied or asked calls spiking, which can indicate prompt injection.
- Cost per successful run rising.
- Any tool call to a path outside the workspace, even if denied.

## Checklist

- [ ] Every log line carries a run id.
- [ ] Tool calls log name, arguments, decision, approver and duration.
- [ ] Token use and latency are logged per model call.
- [ ] Secrets are redacted before anything is written.
- [ ] A single run can be replayed from its logs.
- [ ] Alerts exist for stop-reason, denial and cost spikes.
