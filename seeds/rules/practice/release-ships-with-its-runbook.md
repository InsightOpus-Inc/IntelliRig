---
name: release-ships-with-its-runbook
description: "Writing the release runbook is a step in the plan that fires when the code is complete, not a deploy-day task; a convention with no gate is the one that gets missed"
transfer: practice
origin: adopted
evidence: "Missed on two consecutive releases in the originating practice, both with every other check green"
enforcement:
  kind: prose
  ref: "the causal grammar can require a runbook token on each entry (config grammar.required_tokens)"
trigger:
  - "code for a unit of work is complete"
  - "writing a plan"
relates:
  - {to: every-released-unit-has-every-artifact, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 113}
---

**The rule.** Each release has a runbook: what to deploy, in what order, how to verify, how to roll back. It is written while the work is fresh.

**Why.** Every other artifact had a check that failed loudly. The runbook had none, so its absence looked exactly like a release that needed no runbook. A runbook reconstructed on the day is written from memory.

**How to apply.**

- Put "write the runbook" in the plan as its own step.
- End each runbook step with a check.
- Make the artifact required: add `runbook` to the grammar's required tokens so an entry without one fails.
