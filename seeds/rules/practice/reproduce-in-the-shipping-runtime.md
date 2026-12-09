---
name: reproduce-in-the-shipping-runtime
description: "A reproduction or test runs in the runtime the product ships in, never in a convenient host environment whose dependencies differ"
transfer: practice
origin: adopted
evidence: "Three strikes in the originating practice; a defect reproduced on 11 of 13 rows in the shipping container and 0 of 13 on the host, whose data library was a major version behind"
enforcement:
  kind: prose
  ref: "the gate runner refuses a non-host run without a runtime_cmd and never falls back when its environment is unavailable"
trigger:
  - "reproducing a defect"
  - "running a test suite as release evidence"
relates:
  - {to: dependency-governed-where-declared-and-resolved, kind: see-also}
occurrences: []
index: {section: "Evidence before conclusions", order: 505}
---

**The rule.** "Does this code do X" is answered where the code will actually run.

**Why.** The difference between environments is rarely the code. A host environment installed months ago and never updated runs the same source to a different result, and a clean run there is reported as exoneration.

**How to apply.**

- Run reproductions inside the shipping image.
- Record which runtime produced a result.
- When the shipping runtime is unavailable, say so and stop. Do not substitute the host.
