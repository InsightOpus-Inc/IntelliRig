---
name: plan-approved-before-code
description: "No change to code without a plan the owner approved in words, whatever the size of the change; approval to write a plan is not approval to implement it"
transfer: practice
origin: adopted
evidence: "Eight strikes in the originating practice; every miss was justified afterwards as small or obvious, and none produced an incident that would have counted itself"
enforcement:
  kind: prose
  ref: "python -m intellirig.plan_gate at commit when plan.enforce is on; the Claude Code adapter adds the session check that proves the approval against the transcript"
trigger:
  - "about to edit code, configuration or a migration"
  - "the owner names a fix without saying to build it"
relates:
  - {to: never-assume-an-approval, kind: see-also}
  - {to: approval-to-build-is-not-approval-to-commit, kind: sibling}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 104}
---

**The rule.** Before changing code, write the plan, present it, and stop until the owner approves it in words. Record the approving message, who gave it and when.

**Why.** This duty fails silently. A change made without an approved plan still ships, still passes every gate and still scores well, so nothing counts the violation and recurrence never finds it. "It was small" is the judgement that failed each time, so the rule cannot leave size to judgement.

**How to apply.**

- There is no size exemption. Small and large are relative, and the harness cannot decide.
- Code is anything that alters the state or behaviour of the published system: source, configuration, content loaded at run time. Tests, migrations and harness files count too.
- A message that names the problem and the version is scoping, not approval.
- An approval is recorded at the time of the owner's message, read from the transcript, never the clock when it is recorded.
- The only exemption is the owner explicitly deferring the plan for one change. That opens a deferral, and the full plan is still owed before the work is recorded as done.
