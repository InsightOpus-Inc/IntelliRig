---
name: no-personal-data-in-committed-artifacts
description: "Committed artifacts carry no personal or customer-identifying data; a finding is restated generically, with internal identifiers, at the moment it becomes a plan, record, test or rule"
transfer: practice
origin: adopted
evidence: "In the originating practice a first-draft plan named a reporting user, two customers and a contact, none of which the plan needed"
enforcement:
  kind: prose
  ref: "prose until a scanner for the project's identifier patterns is added"
trigger:
  - "turning an investigation into a plan, record, test, fixture or rule"
relates:
  - {to: no-secret-values-in-the-transcript, kind: sibling}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 403}
---

**The rule.** Plans, specifications, audit records, runbooks, change-log entries, tests, fixtures and rules contain no emails, personal names, customer names, profile links or customer file names.

**Why.** Committed files are permanent and widely readable. The boundary is the transfer: an investigation may need specifics, but the artifact that comes out of it does not.

**How to apply.**

- Refer to cases by internal identifiers.
- Describe the party generically: "a customer reported", "a contact at a prospect".
- Scratch space outside version control may hold specifics.
