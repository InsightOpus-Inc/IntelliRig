---
name: plan-carries-its-audit-section
description: "Every plan includes a post-implementation audit section, completed before commit, listing the standard passes and which apply"
transfer: practice
origin: adopted
evidence: "In the originating practice bug classes that existing tooling could catch mechanically were missed whenever each change invented its own checklist"
enforcement:
  kind: prose
  ref: "prose until a plan lint is ported"
trigger:
  - "writing a plan"
relates:
  - {to: audit-after-every-sub-unit, kind: sibling}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 109}
---

**The rule.** A plan carries a standard audit section near its end. Each pass is marked as applying or not, with one line on what to check.

**Why.** A fixed checklist turns "did anyone think about tenancy, erasure, time zones?" from memory into a row that must be answered.

**How to apply.** Keep the project's own list of passes. A reasonable starting set:

1. Access and tenancy scoping of every new read and write.
2. Security: input handling, authentication, secrets.
3. Common coding errors the project has compiled rules for.
4. Lint and type checks.
5. Data lifecycle: deletion and erasure paths cover the new data.
6. Runtime behaviour: scheduling, scaling to zero, retries.

Skip a pass only when every check in it is not applicable, and say so.
