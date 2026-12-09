---
name: deferrals-are-not-scheduled
description: "A deferral records what is owed and what unblocks it, never when it will be done or which unit of work will do it; sequencing is decided at planning time over the whole pool"
transfer: practice
origin: adopted
evidence: "Two strikes in the originating practice; deferrals written with a future unit's number pre-empted the owner's planning decision"
enforcement:
  kind: prose
  ref: "prose until the change-log lint is ported"
trigger:
  - "writing a Deferred block"
relates: []
occurrences: []
index: {section: "Rulings, approvals and plans", order: 112}
---

**The rule.** A deferral carries an id, its constraint (`blocked_by:`), its category and its evidence. It does not carry a schedule.

**Why.** What gets built next is decided by weighing every open item against the others, including ones logged weeks apart. A deferral that names its slot has made that decision with the narrow view of whoever happened to be writing the entry.

**How to apply.**

- Do not reserve identifiers for future work in a deferral.
- Before planning, list the open deferrals and let the owner pick.
