# Cost and caching

Agent cost grows with turns times context size. A loop that resends a large context on every turn can cost far more than the work deserves. Control it with budgets, smaller context and caching.

## Budgets

- Set a per-run token or money budget and stop with status `budget` when it is reached.
- Track cost per successful run, not just cost per run; cheap failures are not cheap.
- Cap output tokens per call; long rambling replies cost and rarely help.

## Make context smaller

- Truncate observations (see [loop](loop.md)) and compact history (see [context-memory](context-memory.md)).
- Return pointers from tools: paths, line ranges, ids. Let the model ask for more.
- Search before reading: a grep tool beats reading whole files into context.

## Prompt caching

Many providers can cache a stable prefix of the request and bill repeated reads at a lower rate. To benefit:

- Put stable content first: instructions, tool definitions, then long reference material.
- Keep that prefix byte-identical across turns. A timestamp or random id near the top breaks the cache for everything after it.
- Append new turns at the end instead of rewriting earlier ones.

Check your provider's documentation for minimum prefix sizes, cache lifetime and pricing; they differ and change.

## Model choice

Use a smaller, cheaper model for narrow steps such as classification, routing or summarizing old turns, and the strongest model for planning and code changes. Measure with your evals before switching; a cheaper model that needs twice the turns is not cheaper.

## Checklist

- [ ] Each run has a token or cost budget with its own stop reason.
- [ ] Output tokens are capped per call.
- [ ] Tools return pointers and bounded results.
- [ ] The request prefix is stable across turns, with no timestamps at the top.
- [ ] Cost per successful run is tracked.
- [ ] Model downgrades are checked against evals first.
