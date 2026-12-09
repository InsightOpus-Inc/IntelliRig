---
name: failed-call-is-not-an-answer
description: "A call that failed (error status, rate limit, timeout, exhausted retries) must never be recorded as the answer a successful call would have given; mark it unresolved and keep the item"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; an outage at a provider was recorded as \"nothing found\" and hundreds of items were discarded as if judged"
enforcement:
  kind: prose
  ref: "checked at review; tests pin each client to return a distinct value on failure"
trigger:
  - "writing a client for an external service"
  - "a function returns an empty list, None or zero on error"
relates:
  - {to: or-fallback-defeats-a-deliberate-null, kind: see-also}
  - {to: empty-result-verify-the-names-first, kind: see-also}
occurrences: []
index: {section: "Evidence before conclusions", order: 507}
---

**The rule.** A failed call and a real "nothing" reach the caller as different values. The same holds for an item that was never looked up at all.

**Why.** When both come back as `[]`, `None` or `0.0`, every rule downstream turns an outage into a verdict.

**How to apply.**

- Return or raise a distinct failure, never an empty success.
- Check for failure with an explicit comparison. `if status:` treats a status of `0` as fine.
- Downstream, an unresolved item is kept and retried, not scored.
