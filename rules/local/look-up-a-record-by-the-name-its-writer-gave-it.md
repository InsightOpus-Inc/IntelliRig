---
name: look-up-a-record-by-the-name-its-writer-gave-it
description: "Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record"
transfer: craft
origin: induced
enforcement:
  kind: test
  ref: "core/tests/test_status.py::test_a_sharded_run_is_shown_as_its_shards"
trigger:
  - "reading the run log, or any record a tool writes, by a name or label"
  - "changing how a tool names what it writes"
relates:
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences:
  - "2026-11-30"
  - "2026-11-30"
index: {section: "Memory, records and documents", order: 310}
---

**The rule.** When code looks up entries in a record by name, it works the
names out with the function the writer uses, never from config or from what
the name used to be.

**Why.** The release suite was split into four shards, and the runner began
recording `tests [1/4]` to `tests [4/4]`. Two readers of the run log still
asked for `tests`. The scorecard (H-4) scored every release since as missing
its suite, though every shard passed. The status page (H-6) found a record
under `tests` from before the split and showed it as passed, so a failing
shard would have been shown as a pass.

**How to apply.**

- A reader of the run log expands level-2 runs with `gates.expand`, as the
  writer does.
- When a change renames what a tool writes, search for every reader of that
  record in the same change.
- A lookup that finds nothing is reported as not measured, never filled from
  an older record under another name.
