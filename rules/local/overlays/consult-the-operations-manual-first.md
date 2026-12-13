---
extends: intellirig/consult-the-operations-manual-first@0.18.0
occurrences:
- '2026-12-13'
---

Why this repository holds it: on 2026-12-13 the agent started H-23's first release run as `python core/intellirig gates`. CLAUDE.md and CONTRIBUTING.md say the gates run as the hook runs them, `PYTHONPATH=core python -m intellirig.gates`; without `core` on the path of the processes the gates start, every gate failed to import IntelliRig and the run had to be started again (H-23, finding 12).
