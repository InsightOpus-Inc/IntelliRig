---
extends: intellirig/never-truncate-a-gate@0.17.0
occurrences:
- '2026-12-11'
- '2026-12-13'
- '2026-12-20'
- '2026-12-20'
- '2026-12-20'
enforcement:
  planned: D-H-23-1
---

Why this repository holds it: on 2026-12-11 the agent piped the push of H-20 through `tail -3`. The pre-push check refused the commit, and the three lines kept were the summary: the failing tests and their reasons were cut, and the commit had to be judged again, about twenty minutes, to read them (H-21, decision 4).

On 2026-12-13, during H-23, a run of the existing tests for the changed files was piped through `head`, which cut its totals; the failure that mattered (a missing license header) was only seen when the run was repeated with its whole output (H-23, finding 10).
