---
name: cookie-is-keyed-by-name-and-domain
description: "A cookie is identified by its name, domain and path; writing, expiring or reading it on one domain while the browser holds it on another leaves a copy behind"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; a consent withdrawal expired a cookie on the host while the real one lived on the parent domain"
enforcement:
  kind: prose
  ref: "checked at review; a browser test pins the contract"
trigger:
  - "setting, clearing or reading a cookie"
  - "a site and its subdomains share a cookie"
applies_to: [web]
relates: []
occurrences: []
index: {section: "Code craft", order: 704}
---

**The rule.** Clear every copy, on the host and on each parent domain, then write one.

**Why.** Reading cookies in script hides the domain: two cookies with the same name both come back and a reader takes whichever is listed first. A write or expiry without a domain touches only the host-only copy.

**How to apply.**

- One helper computes the candidate domains and is used for every write and expiry.
- Test withdrawal by checking that no copy remains, on any domain.
