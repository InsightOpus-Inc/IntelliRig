---
extends: intellirig/the-plan-is-in-its-gate-form-before-the-owner-rules@0.16.0
occurrences:
- '2026-12-04'
- '2026-12-04'
- '2026-12-07'
enforcement:
  kind: test
  ref: core/tests/test_approve.py::test_approve_refuses_what_the_gate_cannot_read_and_writes_nothing
---

Why this repository holds it: Twice on H-12, on the same day, an approval recorded less than the owner ruled:

- The plan approval recorded `left: []`. The deferral rows still read "owner: leave (recommended)", with several ids to a row, and the gate reads only `leave (owner)`, one id per row. Amendment 1 had to exist only to record what the owner had already left.
- Amendment 2 described a new acceptance row, A20, in its prose. The row was added to the table only after the approval, so the gate refused it as a requirement nobody had ruled on.

Each time, the owner had to rule a second time on something already decided.
