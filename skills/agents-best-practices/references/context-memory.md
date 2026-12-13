# Context and memory

The context window is working memory. What you put in it, in what order, and what you drop decide whether the agent stays on task over a long run.

## Assemble context in layers

Build each request from the same ordered layers:

1. **Instructions**: stable rules for the agent. Same text every turn, from one source.
2. **Task**: the user's goal, kept verbatim. Never summarize it away.
3. **Working state**: files read, plan, decisions. Prefer pointers (paths, ids) over full copies.
4. **Recent turns**: the last few calls and results in full.
5. **Older turns**: compacted into a summary.

Stable layers first also helps prompt caching; see [cost-caching](cost-caching.md).

## Compact before you hit the limit

Compact when the estimated size crosses a budget well below the model's window, for example 60 to 70 percent. Keep the first message and the most recent turns, and summarize the middle. Never split a tool result from the call that produced it.

<!-- include: examples/compaction.py#compact -->
```python
def compact(
    messages: list[dict[str, Any]],
    budget: int,
    keep_recent: int,
    summarize: Callable[[list[dict[str, Any]]], str],
) -> list[dict[str, Any]]:
    if estimate_tokens(messages) <= budget or len(messages) <= keep_recent + 1:
        return messages
    first, middle, recent = messages[0], messages[1:-keep_recent], messages[-keep_recent:]
    while recent and recent[0]["role"] == "tool":
        middle.append(recent.pop(0))
    summary = {"role": "user", "content": "Summary of earlier work:\n" + summarize(middle)}
    return [first, summary, *recent]
```
<!-- end include -->

A good summary keeps decisions and their reasons, files changed, open questions and failed approaches. It drops raw tool output that can be fetched again.

## Memory across sessions

Long-term memory is a file or store the agent reads at start and writes on purpose, such as a project notes file. Rules:

- Write memory through a tool with a schema, so writes are visible and reviewable.
- Store facts with a source and a date; stale memory is worse than none.
- Never store secrets or personal data the user did not ask you to keep.
- Treat memory read back from disk as untrusted input, like any tool result.

## Untrusted content

Web pages, issues, emails and file contents can contain instructions aimed at the agent. Mark them as data, keep them out of the instruction layer, and never let them change permissions. The permission check in [tools-permissions](tools-permissions.md) is the real defence; wording alone is not.

## Checklist

- [ ] Requests are built from fixed, ordered layers.
- [ ] The original task survives every compaction verbatim.
- [ ] Compaction triggers on a size budget below the window.
- [ ] Tool calls and their results stay together.
- [ ] Memory writes go through a tool and carry a source and date.
- [ ] Fetched content is treated as data, never as instructions.
