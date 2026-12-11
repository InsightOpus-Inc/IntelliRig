---
extends: intellirig/harness-surface-is-declared@0.17.0
occurrences:
- '2026-12-11'
---

Why this repository holds it: in H-20 the agent wrote a new git hook, `core/hooks/pre-push`, before declaring it on `rig/surface.json`. The session guard then refused every tool call but an edit of the surface file, which declared it; the repair stayed open. The owner ruled it a strike on 2026-12-11 (H-20 audit, finding 24).
