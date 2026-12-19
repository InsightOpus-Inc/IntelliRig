---
name: the-path-table-is-checked-against-what-changed
description: "Here, at code complete and before the release run, the do-not-repeat lookup runs on the staged change and every open deferral on a changed file has a row in the plan, because a file the plan did not list hides its deferrals from the plan-time lookup; since H-20 the plan gate reports a missing row with every other failure, so the release run shows it"
transfer: codebase
origin: induced
enforcement:
  kind: gate
  ref: "python -m intellirig.plan_gate"
trigger:
  - "the build of a plan is code complete"
  - "about to run a plan's release run (L1)"
  - "a change touches a file the plan does not list"
relates:
  - {to: the-plan-is-in-its-gate-form-before-the-owner-rules, kind: sibling}
  - {to: the-rig-checks-itself-before-green, kind: sibling}
occurrences:
  - "2026-12-10"
  - "2026-12-10"
  - "2026-12-19"
refused:
  - "2026-12-19"
index: {section: "Rulings, approvals and plans", order: 108, hook: "Here, at code complete and before the release run, run the lookup on the staged change and give every open deferral on a changed file a row in the plan; a missing row found after L3 costs an amendment at commit time"}
---

**The rule.** In this repository, when a plan's build is code complete and
before its release run, run `python core/intellirig lookup --write <audit>`
on the staged change and compare it with the plan's `## Deferrals on the
path`. Every open deferral on a file the change touches has a row. A file the
plan did not list is a finding in the audit, and a missing row is written as
an amendment and put to the owner then.

**Why.** Until H-20, the plan gate stopped at its first failure. While the acceptance rows
L1 to L3 are open, the release run fails on them and never reaches the
check of the path table. On 2026-12-10 (H-18) a ruled check that rode
along with a struck rule had no row, and the commit waited on Amendment 1.
On 2026-12-10 (H-19) the heredoc warning needed code in the guard, a file
the plan did not list, and its three deferrals had no row: the commit waited
on Amendment 2. Both were found only after the owner had accepted L3.
On 2026-12-19 (H-29) the owner ruled strikes after L3, each recorded on a
rule whose check is planned on a deferral. Four such deferrals rode along
with their rules and had no row. The agent ran `plan_gate --status`, which
read "approved" and does not judge the path, and started the commit; the
plan gate refused it 25 minutes into the release run, and the commit waited
on Amendment 4.

**How to apply.**

- At code complete, stage the change and run the lookup on it, not on the
  plan's file list.
- For each open deferral the lookup names, find its row in the plan. A
  missing row is an amendment in gate form, put to the owner before L1.
- A file changed that the plan did not list is a finding in the audit.
- A strike recorded after L3 changes the path: a check planned on a
  deferral rides along with its rule. After recording one, run the plan
  gate itself over the staged change (`python -m intellirig.plan_gate`,
  with `core` on `PYTHONPATH`), not `--status`, before starting the commit.
- This rule is for this repository, where the plan gate's order is the
  one under test.
