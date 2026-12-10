---
name: one-to-many-needs-two-limits
description: A selection across a one-to-many relationship asks for two limits (parents, and children per parent), "all" resolves to a finite ceiling, and the estimate and the work call the same planner
transfer: craft
origin: adopted
evidence: In the originating practice a selection with one limit on parents fanned out to an unbounded number of children, and the estimate shown beforehand used different logic from the work
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- selecting parents and their children for a batch job
occurrences: []
index:
  section: Code craft
  order: 733
  hook: A one-to-many selection takes two limits; "all" is a finite ceiling; estimate and work share one planner
---

**The rule.** A selection across a one-to-many relationship asks for two limits up front: how many parents, and
how many children per parent. "All" resolves to a finite ceiling. The estimate and the work call the same planner.

**Why.** One limit on parents leaves the children unbounded, and an estimate computed by different code from the
work quotes something other than what runs.

**How to apply.** Test that the work produced no more than the plan said it would.
