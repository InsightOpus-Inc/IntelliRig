---
name: decide-before-the-first-write
description: A flow that can reject an item runs every check that can reject it before its first durable write; a record a rejected item left is fixed by moving the decision, never by adding an undo
transfer: craft
origin: adopted
evidence: In the originating practice twice a rejected item left a partial record because a check ran after the first write; the first fix added a delete path, which failed in turn
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- a flow that writes, then validates
- adding a cleanup or undo for a rejected item
occurrences: []
index:
  section: Code craft
  order: 724
  hook: Run every check that can reject an item before its first durable write; fix leftovers by moving the decision
---

**The rule.** A flow that can reject an item builds it in memory, runs every check that can reject it, and
only then writes it, once.

**Why.** A check that runs after the first write leaves a record behind whenever it rejects. An undo path added to
remove it has its own failures, and the record outlives them.

**How to apply.**

- Order the flow: build, decide, write.
- When a rejected item has left a record, move the decision before the write. Do not add a delete.
- A project can add a syntax-tree test that the rejecting checks come before the first write call.
