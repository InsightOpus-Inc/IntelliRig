---
name: derive-conventions-from-the-corpus
description: "An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one"
transfer: practice
origin: adopted
evidence: "Two strikes in the originating practice; three misses in one unit of work all came from writing from memory what existing files already specified, and one made a gate read the wrong column"
enforcement:
  kind: prose
  ref: "prose until an artifact lint is ported"
trigger:
  - "creating a plan, record, runbook or any artifact that has earlier instances"
relates:
  - {to: plan-vetted-against-the-codebase, kind: sibling}
occurrences: []
index: {section: "Memory, records and documents", order: 309}
---

**The rule.** Before writing an artifact, open the newest existing one of its kind and copy its folder, naming and structure.

**Why.** Tools read these artifacts by position and name. A table with its columns in a new order is not untidy; it is a table a gate misreads.

**How to apply.**

- List the folder holding the previous instances.
- Copy the newest one's section and column order exactly.
- If no earlier instance exists, say so, and choose deliberately.
