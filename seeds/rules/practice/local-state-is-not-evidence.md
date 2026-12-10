---
name: local-state-is-not-evidence
description: "Local stores hold months of test leftovers; a finding rests on code or read-only production evidence, and local state is evidence only for an experiment that created and cleaned it"
transfer: practice
origin: adopted
evidence: "In the originating practice a stale local queue entry was presented as an instance of a defect; the defect was real, proven from code alone, and the entry was unrelated"
enforcement:
  kind: prose
  ref: "behavioural: no mechanical check can tell a test leftover from a real finding"
trigger:
  - "citing something found in a local database, cache or queue"
relates:
  - {to: no-active-probes-in-production, kind: see-also}
  - {to: empty-result-verify-the-names-first, kind: see-also}
occurrences: []
index: {section: "Evidence before conclusions", order: 503}
---

**The rule.**

- A finding rests on code (file and line) or on read-only production evidence.
- An observation in local state proves the state exists, not what caused it. Report it labelled as local and unattributed, never as corroboration.
- Local state is evidence for a controlled experiment: one that creates its own state, records a baseline, attributes only the change after its action, and cleans up.

**How to apply.** Before writing "found locally" into a finding, ask whether your experiment created that state. If not, drop it or label it. A local service reached by a host port may be another, stale instance on the same port: when a probe returns implausibly little, suspect the wrong instance first.
