---
name: feature-ships-with-its-support-content
description: "A user-visible feature ships with its help content in the same unit of work, because that content is the support surface, not documentation"
transfer: practice
origin: adopted
evidence: "Six strikes in the originating practice; three features shipped with no help content and nobody noticed until an unrelated review"
enforcement:
  kind: prose
  ref: "prose until the project adds a check comparing shipped features with help topics"
trigger:
  - "shipping a user-visible feature"
relates:
  - {to: capability-must-be-reachable, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 115}
---

**The rule.** A unit of work that ships something a user can see adds or updates the help content for it.

**Why.** Wherever support answers come from (a knowledge base, an assistant's corpus, a help centre), a feature absent from it is a feature nobody can explain to the user who just tried it.

**How to apply.** List "help content" among the unit's artifacts, and check it before release.
