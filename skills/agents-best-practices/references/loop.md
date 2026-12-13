# The agent loop

The loop is the harness's heartbeat: call the model, run the tools it asks for, feed results back, repeat until the model answers or a limit stops it. Most agent failures that look like "the model got confused" are loop bugs: no cap, errors swallowed, huge observations, or no record of why it stopped.

## The smallest correct loop

This runs as-is with the fake model in `examples/loop.py`; tests cover the cap, tool errors and truncation.

<!-- include: examples/loop.py#run_loop -->
```python
def run_loop(
    model: FakeModel,
    tools: dict[str, Callable[[dict[str, Any]], str]],
    task: str,
    max_iterations: int = 8,
    observation_limit: int = 2000,
) -> LoopResult:
    messages: list[dict[str, Any]] = [{"role": "user", "content": task}]
    for step in range(1, max_iterations + 1):
        reply = model.complete(messages)
        messages.append({"role": "assistant", "content": reply.text,
                         "tool_calls": [(c.name, c.args) for c in reply.tool_calls]})
        if not reply.tool_calls:
            return LoopResult("done", reply.text, step, messages)
        for call in reply.tool_calls:
            tool = tools.get(call.name)
            try:
                result = tool(call.args) if tool else f"error: unknown tool {call.name!r}"
            except Exception as exc:  # errors go back to the model, not up the stack
                result = f"error: {type(exc).__name__}: {exc}"
            messages.append({"role": "tool", "name": call.name,
                             "content": truncate_observation(result, observation_limit)})
    return LoopResult("max_iterations", "", max_iterations, messages)
```
<!-- end include -->

What it gets right:

- **A hard cap.** `max_iterations` is a parameter, not a constant hidden in a `while True`. The result says `max_iterations` so the caller can tell a timeout from an answer.
- **Errors become observations.** An exception in a tool is turned into text the model can read and react to. The loop does not crash and does not hide the failure.
- **Unknown tools are reported, not ignored.** The model learns the name was wrong instead of waiting for a result that never comes.
- **Observations are bounded.** Large outputs are cut in the middle, keeping the head and tail where errors and summaries usually sit.

## How many iterations?

Pick the cap from the task, not from hope. A narrow task (answer from one document) needs 3 to 5 turns. A coding task that reads, edits and runs tests often needs 20 to 50. Start low, log how many turns successful runs actually use, and set the cap a little above the high end. Add a wall-clock budget next to the turn cap, because one slow tool can burn minutes inside a single turn.

When the cap is hit, return a clear status and the work so far. Do not silently retry the whole task: that doubles cost and usually repeats the same failure.

## Stop reasons

Record exactly one stop reason per run: `done`, `max_iterations`, `timeout`, `denied`, `error` or `cancelled`. Stop reasons are the cheapest eval signal you have; a rising share of `max_iterations` is an early warning.

## Common loop bugs

- `while True` around a model call with only the model's own "I am done" as the exit.
- Retrying a failed model call forever with no backoff limit.
- Appending the full tool output, so one large file evicts the task from context.
- Running several tool calls from one reply in parallel when they write to the same files.
- Dropping the system instructions when continuing a conversation after a tool call. Rebuild the request from the same instruction source every turn.

## Checklist

- [ ] The loop has an explicit iteration cap and a wall-clock budget.
- [ ] Every run ends with one recorded stop reason.
- [ ] Tool exceptions and unknown tool names return to the model as text.
- [ ] Every observation is truncated to a fixed limit before it enters context.
- [ ] Model call retries are bounded and use backoff.
- [ ] Instructions are re-sent from one source on every turn.
