---
name: look-up-a-record-by-the-name-its-writer-gave-it
description: Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
transfer: craft
origin: adopted
evidence: 'Recorded twice in IntelliRig''s own development: after a run was split into shards, two readers of the run log still asked for the old name, one finding nothing and one finding an older record'
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test that its readers find what its writer writes'
trigger:
- reading the run log, or any record a tool writes, by a name or label
- changing how a tool names what it writes
relates:
- to: read-back-what-a-tool-wrote
  kind: sibling
occurrences: []
index:
  section: Memory, records and documents
  order: 310
---

**The rule.** When code looks up entries in a record by name, it works the names out with the function the writer uses, never from config or from what the name used to be.

**Why.** A writer that changes how it names entries leaves every reader that computed the name its own way behind: one finds nothing and reports it missing, another finds an older entry under the old name and reports it as current, so a failure can be shown as a pass.

**How to apply.**

- Read a record's entry names through the writer's own naming function.
- When a change renames what a tool writes, search for every reader of that record in the same change.
- A lookup that finds nothing is reported as not measured, never filled from an older record under another name.
