---
name: attribution-key-threaded-through-every-hop
description: "A key that attributes cost or ownership must be passed through every intermediate function; one hop that lets it default strands the amount in an unattributed bucket with no error"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; a helper received the key and did not pass it on, and a large share of one job's cost was never billed"
enforcement:
  kind: prose
  ref: "checked at review; a test asserts that the unattributed bucket is empty after a run"
trigger:
  - "adding a function between a caller and a recorder"
  - "a recorder parameter that defaults to None"
relates:
  - {to: side-effects-split-across-parallel-paths, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 701}
---

**The rule.** When a recorder accepts an attribution key, every function between the caller and the recorder takes it and passes it on.

**Why.** A defaulted parameter makes the omission legal. Whether the stranded amount is later swept into some row or lost can depend on timing, so a small test run passes and a large real run leaks.

**How to apply.**

- Make the key a required parameter on recorders and on helpers that call them.
- Treat anything recorded without a key as a failure in tests.
