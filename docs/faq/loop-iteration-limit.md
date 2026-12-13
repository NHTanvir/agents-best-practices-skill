# How many iterations should an agent loop allow?

Set the cap from measured runs. Narrow question-answering tasks usually finish in 3 to 5 turns; coding tasks that read, edit and run tests often need 20 to 50. Log how many turns successful runs use, then set the cap a little above the high end.

Pair the turn cap with a time and cost budget, return a clear `max_iterations` status when it is hit, and do not silently restart the task.

`harness-lint` rule AB003 flags `while True` style loops around model calls that have no visible cap. Details in [loop.md](../../skills/agents-best-practices/references/loop.md).
