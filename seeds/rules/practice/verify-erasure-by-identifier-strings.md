---
name: verify-erasure-by-identifier-strings
description: "Proving that a person's data was erased means scanning every store for their identifier strings, not counting rows by id fields; copies keyed by email or held in free text are never read by an id census"
transfer: practice
origin: adopted
evidence: "In the originating practice an erasure reported complete by an id census left the person's email in audit rows, an invitation and a request record"
enforcement:
  kind: prose
  ref: "prose until the project adds an erasure test that scans for strings"
trigger:
  - "testing a deletion or erasure path"
  - "reporting that a purge is complete"
relates:
  - {to: side-effects-split-across-parallel-paths, kind: see-also}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 406}
---

**The rule.** To prove an erasure, serialize every record in every store and search for each identifier the person had: email (case-insensitive), raw id, derived ids, and name where known.

**Why.** A census by id fields proves only that the id-keyed rows are gone. Identifiers also live in detail fields, in records keyed by email, and in logs.

**How to apply.**

- Run the scan before and after the erasure.
- A record that must be kept (audit, billing) is anonymized, not left as it is.
- Say which stores were sampled or skipped, and why.
