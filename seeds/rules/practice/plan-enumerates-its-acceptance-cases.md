---
name: plan-enumerates-its-acceptance-cases
description: "A plan enumerates its acceptance cases one by one, automated and manual, because a stated principle is not a test and a green suite proves almost nothing about a screen"
transfer: practice
origin: adopted
evidence: "Three strikes in the originating practice; plans stated validation requirements without one runnable, numbered case, on work whose only visible change was in the interface"
enforcement:
  kind: prose
  ref: "python -m intellirig.plan_gate requires the Acceptance section and a well-formed table, when plan.enforce is on"
trigger:
  - "writing a plan's validation section"
relates:
  - {to: manual-step-names-a-real-gesture, kind: see-also}
  - {to: verdict-cell-holds-only-the-verdict, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 108}
---

**The rule.** The plan lists every acceptance case with an id, its kind (automated, local, manual) and what passing looks like. Each case is run and recorded before release.

**Why.** "Must be proven end to end" is a requirement, not a case. Artifacts that a gate checks get produced; the ungated one silently does not. Enumeration is what makes a missing case visible.

**How to apply.**

- One row per case. No "and similar".
- Any change a person can see has at least one manual case.
- A case that cannot be run locally says where it will be run.
