---
extends: intellirig/look-up-a-record-by-the-name-its-writer-gave-it@0.16.0
occurrences:
- '2026-11-30'
- '2026-11-30'
enforcement:
  kind: test
  ref: core/tests/test_status.py::test_a_sharded_run_is_shown_as_its_shards
---

Why this repository holds it: The release suite was split into four shards, and the runner began
recording `tests [1/4]` to `tests [4/4]`. Two readers of the run log still
asked for `tests`. The scorecard (H-4) scored every release since as missing
its suite, though every shard passed. The status page (H-6) found a record
under `tests` from before the split and showed it as passed, so a failing
shard would have been shown as a pass.
