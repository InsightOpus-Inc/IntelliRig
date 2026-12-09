---
name: timeout-belongs-on-the-blocking-call
description: "Wrapping a non-blocking call in a timeout does nothing; inside a loop it spins a full core, so pass the timeout to the call that actually waits"
transfer: craft
origin: adopted
evidence: "In the originating practice each open streaming connection consumed a core, and the autoscaler did not react because open streams were not counted as load"
enforcement:
  kind: prose
  ref: "checked at review"
trigger:
  - "writing a polling or streaming loop"
  - "wrapping a library call in a timeout helper"
applies_to: [async]
relates: []
occurrences: []
index: {section: "Code craft", order: 721}
---

**The rule.** Check what the inner call does when nothing is available. If it returns immediately, an outer timeout never fires and the loop runs as fast as the processor allows.

**How to apply.**

- Use the library's own blocking form with its timeout parameter.
- Read the default of that parameter; a default of zero means non-blocking.
- Measure processor use with one idle connection open.
