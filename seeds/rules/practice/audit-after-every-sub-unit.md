---
name: audit-after-every-sub-unit
description: "Run a fixed audit pass after each sub-unit of implementation before starting the next, covering the failure modes that recur across units"
transfer: practice
origin: adopted
evidence: "Eight failure modes recurred across units of work in the originating practice until a checklist was run between them"
enforcement:
  kind: prose
  ref: "behavioural checklist; individual checks can be promoted as the project compiles them"
trigger:
  - "finishing a sub-unit of a larger piece of work"
relates:
  - {to: plan-carries-its-audit-section, kind: sibling}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 111}
---

**The rule.** After each sub-unit, check the following before moving on. Fix any finding first. Ask when in doubt.

1. **Name consistency.** Plurals and prefixes match existing conventions, across every layer that carries the name.
2. **Signatures.** New and changed functions match every call site.
3. **Field names end to end.** Input columns, internal names, stored fields and output names agree.
4. **Known framework limits.** The project's recorded workarounds are followed.
5. **Schema conventions.** New fields and enum values follow their neighbours.
6. **Configuration declared everywhere.** A new setting appears in the code and in the example configuration.
7. **No hardcoding.** Thresholds, limits and URLs are configuration. If unsure whether something should be configurable, ask.
8. **Data migration.** A required new field, a rename or a removal needs a migration for existing data.

**Why.** These failures are silent: a mismatched name returns nothing instead of raising.

**How to apply.**

- At the end of each sub-unit, before starting the next, go down the eight checks against what the sub-unit changed, and write each finding into the unit's audit record as it is found.
- A finding is fixed in the sub-unit that made it. One that cannot be fixed there is put to the owner, never carried silently into the next.
- A check that does not apply is noted as such; it is not skipped.
- A sub-unit that adds, renames or serialises fields checks that the keys producers write are the keys consumers read.
