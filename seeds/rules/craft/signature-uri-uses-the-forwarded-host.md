---
name: signature-uri-uses-the-forwarded-host
description: Behind a proxy, a signature bound to a URI is verified against the forwarded host and scheme, never the incoming Host header, and URLs registered for signing come from a configured public base
transfer: craft
origin: adopted
evidence: In the originating practice webhook signatures failed verification behind a proxy because the service rebuilt the URI from its own Host header
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- verifying a webhook or request signature
- registering a callback URL
applies_to:
- web
- api
occurrences: []
index:
  section: Code craft
  order: 728
  hook: Behind a proxy, verify a URI-bound signature with the forwarded host and scheme, not the Host header
---

**The rule.** Behind a proxy, a signature bound to a URI is verified against the forwarded host and scheme,
never the Host header the service received. URLs registered for signing come from a configured public base URL.

**Why.** The proxy changes the host and scheme the service sees, so a URI rebuilt from them is not the one that was
signed.

**How to apply.** Test verification with the proxy's forwarded headers set.
