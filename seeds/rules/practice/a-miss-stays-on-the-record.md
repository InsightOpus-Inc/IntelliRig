---
name: a-miss-stays-on-the-record
description: "Never edit history to improve a score; a failed duty stays recorded where it happened, and a later fix benefits the next unit of work, not the one being scored"
transfer: practice
origin: adopted
evidence: "Ruled by the owner in the originating practice after an artifact was about to be amended so that a failed check would flip"
enforcement:
  kind: prose
  ref: "structural where scoring reads artifacts at the commit that recorded them; behavioural otherwise"
trigger:
  - "a scorecard or audit marks a duty failed"
  - "tempted to amend, backdate or re-scope an artifact"
relates:
  - {to: two-strike-compile, kind: see-also}
occurrences: []
index: {section: "Memory, records and documents", order: 304}
---

**The rule.** When a duty is marked failed, the failure is the record. Fix the artifact because a future reader deserves a complete one, commit that as a plain later change, and leave the score where it landed.

**Why.** The archive of misses is what the learning loop learns from. A record edited to look clean teaches nothing and hides the pattern that would have compiled a rule.

**How to apply.** Scoring tools read each artifact as it was at the commit being scored, never at the head of the branch.
