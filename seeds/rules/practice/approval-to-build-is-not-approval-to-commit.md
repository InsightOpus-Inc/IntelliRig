---
name: approval-to-build-is-not-approval-to-commit
description: "\"Go ahead\" in response to a plan authorizes implementing it, not committing it; present what is ready and wait for an explicit instruction to commit"
transfer: practice
origin: adopted
evidence: "Three strikes in the originating practice; the owner verifies behaviour in their own environment before a commit, especially for changes touching money, integrations or data"
enforcement:
  kind: prose
  ref: "python -m intellirig.plan_gate holds a code commit while a blocking acceptance row is open, when plan.enforce is on"
trigger:
  - "implementation is finished"
  - "about to run git commit"
relates:
  - {to: plan-approved-before-code, kind: sibling}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 103}
---

**The rule.** After implementing and running the local checks, say what is ready (files changed, what to rebuild, how to verify) and stop. Commit when asked to.

**Why.** The person accountable for the change often needs to build and exercise it before it enters history. A commit made on "go ahead" pre-empts that verification.

**How to apply.**

- Offer the commit; do not make it.
- When the owner says "commit", commit promptly. The rule is about not pre-empting, not about adding friction.
- An unanswered "shall I include X?" defaults to leaving X out.
