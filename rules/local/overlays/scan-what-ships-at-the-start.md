---
extends: intellirig/scan-what-ships-at-the-start@0.22.0
occurrences:
- '2026-12-18'
---

Why this repository holds it: H-28 ran the dependency sweep at code complete, when the audit's first pass asked for its record, and not when the unit started. The sweep had no finding, and the unit changed no dependency and no pin, so nothing was planned from a stale list this time. The plan was still written and built with no scan of what the unit before it had shipped (H-28, finding 24).
