---
extends: intellirig/never-truncate-a-gate@0.17.0
occurrences:
- '2026-12-11'
---

Why this repository holds it: on 2026-12-11 the agent piped the push of H-20 through `tail -3`. The pre-push check refused the commit, and the three lines kept were the summary: the failing tests and their reasons were cut, and the commit had to be judged again, about twenty minutes, to read them (H-21, decision 4).
