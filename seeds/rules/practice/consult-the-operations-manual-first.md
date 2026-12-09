---
name: consult-the-operations-manual-first
description: "Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script"
transfer: practice
origin: adopted
evidence: "In the originating practice a command was about to be reconstructed from a script when a curated manual already recorded that one of the targets did not work"
enforcement:
  kind: prose
  ref: "behavioural"
trigger:
  - "about to run a command against a deployed or local environment"
relates: []
occurrences: []
index: {section: "Memory, records and documents", order: 308}
---

**The rule.** Operational commands (remote execution, log queries, data reads, status checks) come from the manual.

**Why.** A manual carries what a script cannot: query syntax, naming references, retention windows and known traps. A reconstructed command works until it hits one of them.

**How to apply.**

- If the project has no such manual, start one with the first command that needed figuring out.
- When a command in the manual is wrong, fix the manual in the same change.
