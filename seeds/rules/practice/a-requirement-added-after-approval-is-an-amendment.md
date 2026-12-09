---
name: a-requirement-added-after-approval-is-an-amendment
description: "A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit it"
transfer: practice
origin: adopted
evidence: "In the originating practice, plans under build grew sections headed Amendment 1, 1a, 2, 3, each carrying the owner's time and words, or a deferral where the owner pushed the addition to a later unit; without them the approval given at the start would have covered requirements that did not exist when it was given"
enforcement:
  kind: gate
  ref: "python -m intellirig.plan_gate"
trigger:
  - "the person asks for something more while a plan is being implemented"
  - "the build shows the approved plan was wrong or incomplete"
  - "an approved plan's text is about to be edited"
relates:
  - {to: plan-approved-before-code, kind: sibling}
  - {to: never-assume-an-approval, kind: sibling}
  - {to: approval-to-build-is-not-approval-to-commit, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 106}
---

**The rule.** An approval covers the plan as it read when it was given. Anything added afterwards, whether the person asked for it mid-build or the work showed it was needed, is an amendment. Write it as `## Amendment N: <title>` in the plan, present it, and stop. Build it after the owner approves it. If the owner defers it, it becomes a deferral for a later unit and is not built now.

**Why.** A plan that can grow after approval makes the approval mean nothing: the owner said yes to one thing and something larger ships under their name. A request made in passing is also the easiest kind to build without anyone deciding it belonged in this unit. Naming it an amendment makes the decision visible. It is taken on, or it is put off, and the record says who chose.

**How to apply.**

- Do not edit the approved sections. The plan gate compares them with the fingerprint recorded at approval and refuses a plan that differs.
- A change of direction is also an amendment: say what it replaces. The original text stays as it was approved.
- "While you are there, also do X" from the person is a requirement, not an approval. Write the amendment, show it, and record their answer with `rig approve <plan> --amendment N --message "<their words>"`.
- When they say "later" or "next phase", record that with `--defer D-<unit>-<n>` and write the deferral under `## Deferred`.
- The acceptance table, the audit, the deferral sections and the appendix are filled in as the work goes. An amendment's acceptance rows go in the plan's one table under `## Acceptance`, each marked with the amendment. The amendment names their ids and holds no table of its own: it is sealed when the owner rules, so a row inside it could never be settled.
