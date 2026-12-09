---
name: or-fallback-defeats-a-deliberate-null
description: "An `or <original>` fallback downstream silently restores a value that a gate deliberately nulled, or replaces a real zero; check every write path downstream of a rejection"
transfer: craft
origin: adopted
evidence: "Seven strikes in the originating practice; a value proven bad was put back on a master record by a trailing fallback, and the third occurrence reached customers"
enforcement:
  kind: prose
  ref: "checked at review; a test that rejects a value and asserts it stays rejected pins each path"
trigger:
  - "code that nulls or rejects a value"
  - "an expression of the form a or b or seed"
relates:
  - {to: failed-call-is-not-an-answer, kind: see-also}
  - {to: side-effects-split-across-parallel-paths, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 715}
---

**The rule.** When code deliberately clears a value, audit every later write for `x = a or b or original`. The trailing term restores exactly what was rejected.

**Why.** Nothing errors, and the record of the rejection upstream still looks correct. Truthiness also treats a legitimate `0`, `""` or `False` as missing.

**How to apply.**

- Represent "rejected" distinctly from "absent", so a fallback cannot fill it.
- Test for `is None` where zero and empty are real values.
- Ask whether the fallback is reachable at all. Often the seed was already written and the fallback's only effect is the resurrection.
