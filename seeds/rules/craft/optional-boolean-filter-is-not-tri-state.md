---
name: optional-boolean-filter-is-not-tri-state
description: "An optional boolean filter exposed to model clients must not treat false as an active negative filter; clients fill optional booleans with false to mean \"not required\" and results silently collapse"
transfer: craft
origin: adopted
evidence: "In the originating practice one client returned one of eight records because it sent false for filters another client omitted"
enforcement:
  kind: prose
  ref: "checked at review of tool schemas"
trigger:
  - "designing a tool or API schema with optional boolean parameters"
applies_to: [tool-schemas, api]
relates: []
occurrences: []
index: {section: "Code craft", order: 714}
---

**The rule.** For an optional boolean filter, `false` and absent mean the same thing: do not filter.

**Why.** Some model clients omit optional parameters and others fill them with defaults. A handler that reads `false` as "exclude rows that have this" returns correct results for one client and almost nothing for another.

**How to apply.**

- Express a negative filter as a separate, explicit parameter or an enumerated value.
- Describe in the schema exactly what each value does.
- Test the handler with every optional boolean sent as false.
