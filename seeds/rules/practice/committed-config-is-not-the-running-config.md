---
name: committed-config-is-not-the-running-config
description: 'A committed manifest or env file is prose: read the value off the workload that consumes it before concluding, because repository sources agree with each other and drift together'
transfer: practice
origin: adopted
evidence: In the originating practice four diagnoses rested on a committed manifest or env file whose value differed from what the running workload had; each was corrected by reading the workload
enforcement:
  kind: prose
  ref: 'prose: reading a running workload is a person''s probe, not a check a commit can run'
trigger:
- concluding from a manifest, env file or committed default
- a value two repository files agree on
relates:
- to: one-authority-per-topic
  kind: see-also
occurrences: []
index:
  section: Evidence before conclusions
  order: 510
  hook: Read a config value off the running workload, not the committed file; repository sources drift together
---

**The rule.** A committed manifest, env file or default describes what was intended, not what runs. Before
concluding or escalating on a value, read it from the workload that consumes it.

**Why.** Repository sources that agree with each other share an origin and drift together, so their agreement is
not evidence. Four times in the source the committed value and the running value differed. A default that depends
on a separate deploy step is also the value that stays harmless when that step is forgotten, so it hides the gap.

**How to apply.**

- Read the value from the running process, its environment or its admin endpoint, read-only.
- Write which of the two you read in the finding.
