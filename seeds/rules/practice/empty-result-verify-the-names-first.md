---
name: empty-result-verify-the-names-first
description: "Many stores return empty for a wrong collection or field name instead of raising; verify every name against its definition before reporting an empty result as a finding"
transfer: practice
origin: adopted
evidence: "Seven strikes in the originating practice, three in one session, each a typo reported to the owner as missing data"
enforcement:
  kind: prose
  ref: "behavioural at query time; in the originating practice tests pin the names of the stores most often misnamed"
trigger:
  - "a query returned nothing, all nulls or zero"
  - "about to report that data is missing"
relates:
  - {to: read-the-documentation-before-concluding, kind: sibling}
  - {to: check-freshness-before-trusting-a-derived-store, kind: sibling}
occurrences: []
index: {section: "Evidence before conclusions", order: 506}
---

**The rule.** Do not report a defect from an empty result until the names in the query have been checked against the schema or model.

**Why.** An unknown collection returns an empty cursor. An unknown key returns the default. A typo is indistinguishable from missing data.

**How to apply.**

- Copy names from the definition; do not type them from memory.
- Run a query that is known to return something, to prove the access path works.
- Say what was verified alongside the result.
