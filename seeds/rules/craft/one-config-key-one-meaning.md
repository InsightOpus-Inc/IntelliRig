---
name: one-config-key-one-meaning
description: When flows sharing a pipeline write one config key with different meanings, a destructive action is gated on the flow, never on whether the key is present; a new entry flow checks every key the pipeline reads
transfer: craft
origin: adopted
evidence: In the originating practice a new entry flow set a key another flow used to mean something else, and a destructive step gated on the key's presence ran for it
enforcement:
  kind: prose
  ref: 'prose: which meaning a key carries is not visible to a check'
trigger:
- adding an entry flow to a shared pipeline
- gating a destructive step on a config key
occurrences: []
index:
  section: Code craft
  order: 732
  hook: Gate a destructive step on which flow is running, never on a shared config key being present
---

**The rule.** When flows that share a pipeline write the same config key with different meanings, a
destructive action is gated on which flow is running, never on whether the key is present.

**Why.** A key's presence means different things to different flows. A new flow that sets it for its own reason
triggers the action meant for another.

**How to apply.** When adding an entry flow, list every key the pipeline reads and what each means there.
