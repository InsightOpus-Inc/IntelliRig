---
name: verify-at-the-destination
description: "A call site proves a value was computed and passed, not that the far side accepted it; verify at the destination, especially across an adapter, a template or another service"
transfer: craft
origin: adopted
evidence: "Eight strikes in the originating practice; coverage was reported by counting call sites for an adapter that silently dropped the value"
enforcement:
  kind: prose
  ref: "behavioural at review; an end-to-end test against the real destination pins each case"
trigger:
  - "claiming that a value reaches an external system"
  - "counting call sites as evidence of coverage"
relates:
  - {to: capability-must-be-reachable, kind: see-also}
  - {to: measure-tests-the-words-of-the-claim, kind: see-also}
occurrences: []
index: {section: "Tests and verification", order: 602}
---

**The rule.** Counting call sites answers "did we send it". It does not answer "did it arrive".

**Why.** The far side may need the value in another form, require something to be provisioned first, or ignore what it does not recognize. In each case the call succeeds.

**How to apply.**

- Read back from the destination, or inspect what it actually stored or rendered.
- For each adapter, check what it does with a value it cannot map.
- Report call-site counts as intent, and destination checks as coverage.
