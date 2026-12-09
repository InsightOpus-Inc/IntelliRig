---
name: timestamps-are-utc-rfc-3339
description: "Timestamps in project documents are UTC in RFC 3339 form with an explicit offset; a bare local date creates drift that is not real"
transfer: practice
origin: adopted
evidence: "Two strikes in the originating practice; apparent date inconsistencies between records were the same instant stamped in two time zones"
enforcement:
  kind: prose
  ref: "prose until a convention lint is ported"
trigger:
  - "writing a date or time into a document or record"
relates: []
occurrences: []
index: {section: "Memory, records and documents", order: 312}
---

**The rule.** Write instants as `2026-06-18T00:00:00Z`. A historical date may be the UTC full date `2026-06-18`.

**Why.** Records are compared across tools and people in different zones. With the offset explicit, any reader can resolve the time; without it, two correct records look contradictory.

**How to apply.** When a local time matters to the reader, show both, with UTC as the canonical one.
