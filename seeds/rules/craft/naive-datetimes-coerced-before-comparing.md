---
name: naive-datetimes-coerced-before-comparing
description: A datetime from a store that returns naive values is set to UTC before it is compared with an aware one; the crash waits until a row with the field set exists
transfer: craft
origin: adopted
evidence: In the originating practice a comparison of a stored datetime with an aware one crashed only once a row with that field set appeared, long after the code shipped
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- comparing a datetime read from a database with now()
applies_to:
- python
occurrences: []
index:
  section: Code craft
  order: 729
  hook: Set a store's naive datetimes to UTC before comparing them with aware ones
---

**The rule.** A datetime read from a store that returns naive values is made aware, as UTC, before it is
compared with an aware datetime.

**Why.** Comparing naive with aware raises. The crash waits until a row with the field set exists, often inside a
model method nobody exercised.

**How to apply.** Test the comparison with the field set.
