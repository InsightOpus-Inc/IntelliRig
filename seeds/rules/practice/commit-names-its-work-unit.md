---
name: commit-names-its-work-unit
description: "Every commit that touches code names the unit of work it belongs to in its subject, because attribution cannot be recovered afterwards"
transfer: practice
origin: adopted
evidence: "In the originating practice a unit of work was scored as failing a duty on a commit that belonged to different work interleaved with it"
enforcement:
  kind: prose
  ref: "prose until a commit-msg lint is ported"
trigger:
  - "writing a commit message"
relates:
  - {to: commit-only-the-work-units-files, kind: sibling}
occurrences: []
index: {section: "Gates and commits", order: 203}
---

**The rule.** A commit whose staged files include code says which unit of work it is part of. Documentation-only commits are exempt.

**Why.** Anything that later asks "was this approved before its first code change?" must find that first change. When different streams of work interleave, nothing but the commit itself says whose it is.

**How to apply.** Put the unit's identifier in the subject, in the project's agreed form.
