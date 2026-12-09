---
name: dedup-key-identifies-the-row
description: "A deduplication key must identify the thing each row represents; a key built only from a parent entity's columns collapses distinct rows into \"exact duplicates\" that are dropped without review"
transfer: craft
origin: adopted
evidence: "In the originating practice an inferred key covering only the organization columns reduced a file of six contacts to one"
enforcement:
  kind: prose
  ref: "checked at review; a test with several children of one parent pins the key"
trigger:
  - "choosing or inferring the columns for a deduplication hash"
relates:
  - {to: name-match-is-not-identity, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 705}
---

**The rule.** Before deduplicating, state what one row is, and make sure the key includes what distinguishes one such thing from another.

**How to apply.**

- Never accept an inferred or model-chosen key on its own. Add the identifying columns of the row's own entity.
- Column order in the input must not change the key.
- Rows removed as exact duplicates are counted and reported, not silently skipped.
