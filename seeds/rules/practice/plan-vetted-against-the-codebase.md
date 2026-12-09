---
name: plan-vetted-against-the-codebase
description: "Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented"
transfer: practice
origin: adopted
evidence: "In the originating practice one plan carried line numbers off by dozens, a miscounted model set, a library that was not installed and a new abstraction duplicating an existing one"
enforcement:
  kind: prose
  ref: "behavioural: the check is reading the code the plan talks about"
trigger:
  - "drafting an implementation plan"
  - "proposing a new helper, abstraction or naming convention"
relates:
  - {to: derive-conventions-from-the-corpus, kind: sibling}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 110}
---

**The rule.** Before a plan is presented, verify each claim it makes about the codebase against the code. Say explicitly what already exists and is therefore reused, not built.

**Why.** A mature codebase has months of testing in its patterns. A plan written from general intuition proposes abstractions that duplicate or conflict with what is there, and each deviation costs more than reuse.

**How to apply.**

- Reference real files, lines and function signatures.
- Name the existing pattern each part of the plan follows, or say why there is none.
- Check that every dependency the plan assumes is declared.
- Match existing conventions for flags, names and file locations.
