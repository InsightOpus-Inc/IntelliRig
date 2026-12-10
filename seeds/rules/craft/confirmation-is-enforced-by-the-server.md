---
name: confirmation-is-enforced-by-the-server
description: A confirm-before-spending step is enforced by the server (an estimate recorded under a hash of the arguments, consumed on execute), never by instructions to a model client
transfer: craft
origin: adopted
evidence: In the originating practice model clients were told to show an estimate before a costly action; some clients skipped the estimate call and executed directly
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- a tool or endpoint that spends money, credits or quota
applies_to:
- api
occurrences: []
index:
  section: Code craft
  order: 726
  hook: 'Confirm-before-spending lives on the server: execute needs a recorded estimate for the same arguments'
---

**The rule.** A step that must be confirmed before it spends is enforced by the server: the estimate is recorded
under a hash of its arguments, and execute is refused unless it consumes a matching estimate.

**Why.** Instructions to a model client are advice. Some clients skip the estimate call, and nothing stops them.

**How to apply.**

- Record the estimate with a hash of the arguments and an expiry.
- Execute consumes it, and refuses when there is none for those arguments.
- Test that execute without a matching estimate is refused.
