---
name: name-match-is-not-identity
description: "A search result whose name matches but that nothing else ties to the target is not the target; every acceptance site requires a second linking fact before merging"
transfer: craft
origin: adopted
evidence: "Four strikes in the originating practice; a namesake's profile was merged over correct data, and conflicting fields were marked as corrected"
enforcement:
  kind: prose
  ref: "checked at review; tests pin each acceptance site to require linkage"
trigger:
  - "matching a person, company or record returned by a search"
  - "merging external data into a record"
relates:
  - {to: failed-call-is-not-an-answer, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 712}
---

**The rule.** A search by name returns everyone with that name. "Does the name agree?" is answered yes by every one of them.

**Why.** Once merged, the stranger's data overwrites the input wherever the two disagree, and a review flag added afterwards rolls nothing back.

**How to apply.**

- Require a second independent fact: an organization, a location with context, or an identifier the user supplied.
- Decide before merging, not after.
- With no linking fact, keep the candidate as unresolved.
