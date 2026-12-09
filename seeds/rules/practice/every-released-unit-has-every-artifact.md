---
name: every-released-unit-has-every-artifact
description: "Every released unit of work, sub-units included, carries all of its artifacts under its own full identifier; a sibling's file never stands in, and a gap is never quiet"
transfer: practice
origin: adopted
evidence: "In the originating practice six of twenty-five releases lacked a plan record, and the lint passed them because it matched only a prefix of the identifier"
enforcement:
  kind: prose
  ref: "prose until an artifact lint is ported; it must match the full identifier"
trigger:
  - "closing out a unit of work"
  - "a sub-unit shares a prefix with its parent"
relates:
  - {to: identifier-parser-accepts-the-full-grammar, kind: see-also}
  - {to: release-ships-with-its-runbook, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 114}
---

**The rule.** Decide the set of artifacts a released unit must have (plan, audit record, runbook, and whatever else the project requires) and check each one exists for that exact unit.

**Why.** Work that goes from conversation straight to code leaves out the artifact nobody is asked for, and a check keyed on a shortened identifier lets a parent's file satisfy every child.

**How to apply.**

- Check by the unit's full identifier.
- A missing artifact is written, or waived by the owner with the reason recorded. It is never simply absent.
