---
name: H-8-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T21:53:27Z'
  message: H-8 approved. go ahead and implement
  fingerprint: 8491af90618b810a60c07a322b4847a2
  left:
  - D-H-4-16
  - D-H-4-6
---
# H-8: An acceptance row is a requirement, sealed by the ruling that approved it

## Deferrals taken: 1 (1 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-7 | decision | owner | each ruling records the acceptance rows' requirement columns; the gate refuses a row added, removed or changed after the last ruling | `core/tests/test_approve.py` | every plan approved after this unit, and every amendment |

## Context

The approval seal covers a plan's text except the sections filled in as the
work goes (config `plan.free_sections`). `## Acceptance` is one of them,
because each row's status and evidence are written during the work. But a row
is also a requirement: its id, kind, workspace, steps and expected result
say what must be shown before the unit is done. With the whole table outside
the seal, after the owner approves a plan an agent can:

- add a row, which is a requirement the owner never approved, without an
  amendment;
- remove a row, dropping a requirement the owner did approve;
- change a row's kind from `manual` to `auto` or `local`, so it no longer
  blocks a commit (config `plan.blocking_kinds`) and the owner is never asked;
- weaken a row's expected result.

H-4 recorded this as D-H-4-7, in category `decision`. The owner has decided:
fix it, as H-8. H-7 closed the same kind of gap for the `leave (owner)` rows
of `## Deferrals on the path`, by having each ruling record what it ruled on;
this unit does the same for the acceptance rows.

**What already exists, and is therefore not built here.**

- `approve.record` writes each ruling into the frontmatter, and since H-7
  records `left` there. It gains a record of the acceptance rows the same way.
- `approve.problems` is where the plan gate checks a plan against its seals
  (`plan_gate.plan_problems` calls it). The row check goes there, so
  `plan_gate.py` does not change.
- `approve.first_sealed` and `_same` already refuse a ruling edited after it
  was committed; `FIELDS` gains the new field so the same check covers it.
- `acceptance_table.rows` reads the table into dicts by column.
- An amendment already may not hold a table of its own: its rows go in the
  one table, marked `(Amendment N)` (`approve.tables_in_amendments`). That is
  where a row added by an amendment lives.

## Locked decisions

- 2026-11-30 The owner asked for D-H-4-7 to be fixed as H-8.
- 2026-11-30 A row's requirement is its `id`, `kind`, `workspace`, `steps`
  and `expected`. Its `status` and `evidence` stay free: they are written as
  the work goes.
- 2026-11-30 Each ruling, the approval and every amendment ruling, records
  `acceptance:`, a short fingerprint of each row's requirement, by id. The
  latest ruling's record is the one the table must match: a row added,
  removed or changed after it is refused until an amendment is approved with
  the table as it then reads.
- 2026-11-30 `## Acceptance` stays outside the plan's fingerprint, so
  settling rows is not an amendment.
- 2026-11-30 An approval recorded before this unit carries no `acceptance:`;
  its table is read as before. H-8's own approval is one of these.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files core/rig/approve.py core/rig/acceptance_table.py core/tests/test_approve.py core/tests/test_acceptance_table.py spec/plans.md

core/rig/approve.py:
  [OPEN ] D-H-4-16 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-6 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [OPEN ] D-H-4-7 blocked_by:owner cat:decision (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent
core/rig/acceptance_table.py:
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent
core/tests/test_approve.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
core/tests/test_acceptance_table.py: none (no entry, open deferral or rule has touched this file)
spec/plans.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
```

"An approval is sealed to the plan as approved" wrote the seal and its free
sections; H-7 added what a ruling records about the deferrals left. This unit
follows H-7's pattern: a record in the ruling, legacy approvals read as
before, the fingerprint unchanged. "Findings from the first full unit built
under the rig by a live agent" is where the acceptance table's exact format
came from; the format does not change. Rules carried into the forbidden
actions: `a-requirement-added-after-approval-is-an-amendment`,
`measure-tests-the-words-of-the-claim`, `never-test-a-tool-against-a-real-record`,
`never-bypass-a-gate`, `commit-only-the-work-units-files`.

## Deferrals on the path

Two are eligible on this unit's files and the pickup duty owes 2. D-H-4-7 is
taken above but is a `decision` deferral, so it does not count toward the
duty. The owner's approval of this plan is the ruling on each `leave` below.

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-16 | harness | leave (owner) | writing recalled rules into a plan after approval, not what a ruling records about acceptance |
| D-H-4-6 | fix_tested | leave (owner) | whether a deferred amendment's deferral exists and its work was left unbuilt, not the acceptance rows |

## Forbidden actions

- Do not let a row be added, removed, or changed in its id, kind, workspace, steps or expected after the last ruling, without an amendment: `a-requirement-added-after-approval-is-an-amendment`
- Do not seal `status` or `evidence`: settling a row is not an amendment: `measure-tests-the-words-of-the-claim`
- Do not change the plan fingerprint; every sealed plan (H-4 to H-8) must still verify: `a-requirement-added-after-approval-is-an-amendment`
- Do not run the new checks against this repository's plans; the tests build their own: `never-test-a-tool-against-a-real-record`
- Do not commit with a gate failing or waived, unless the owner waives it in words: `never-bypass-a-gate`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`

## A: Each ruling records the acceptance rows, and the gate holds the table to the latest

`core/rig/approve.py`:

- `acceptance_record(text) -> dict[str, str]`: for each row, by id, a
  12-character fingerprint of its `kind`, `workspace`, `steps` and
  `expected`, whitespace collapsed.
- `record` writes `acceptance:` into the approval and into each amendment
  ruling, from the plan as it reads when the ruling is recorded. `FIELDS`
  gains `acceptance`.
- `problems`: when the latest ruling (by `at`) that carries `acceptance:`
  exists, the table is compared with it, and each difference is named:
  "acceptance row M3 was added after the last ruling", "... was removed
  ...", "... changed (kind) ...". The message says what to do: restore it,
  or put the change under `## Amendment N: <title>`, mark the row
  `(Amendment N)`, and have the owner rule.
- `show` prints how many rows the latest ruling seals.
- The docstring says what a ruling records about the table.

`core/rig/acceptance_table.py`, `--add`: on a plan whose ruling records the
table, it still adds the row, and prints that the row is a requirement added
after approval, refused by the plan gate until an amendment is approved with
it.

Tests in `core/tests/test_approve.py`, each with a plan written by the test:

- the approval records each row's fingerprint, and an amendment ruling
  records the table as it reads at that ruling;
- a row added after approval is refused, naming it; approving an amendment
  with the row there lets it through;
- a row removed, a row whose kind changed from `manual` to `auto`, and a row
  whose expected result changed are each refused, naming the row and what
  changed;
- setting a row's status and evidence (`acceptance_table --set`) passes;
- an approval without `acceptance:` reads its table as before;
- `--add` on an approved plan prints the note and the gate refuses the row.

`spec/plans.md`, "The seal, and amendments": the acceptance table's rows are
requirements; their status and evidence are free, and the rest is held to
the latest ruling.

## B: Closing

Commits, each shown before it is made: A; the closing entry with the spec
change, resolving D-H-4-7; the records commit with this plan's verdicts and
H-8's score.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | the tests listed under A | pass; the added, removed and kind-changed cases fail before A | core/tests/test_approve.py: the added, removed, kind-changed and expected-changed cases fail on the code before A (the gate accepted them); settling a row and an old approval pass; full suite 618 passed; committed in 66ad510 |
| A2 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at 9457d86: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok |
| L1 | local | PASS | this repository | `python -m rig.plan_gate` on the commit of A | passes; pickup owed 2, took 0, left by the owner 2 (H-8's approval carries no `acceptance:`, so its table is read as before) | rig.plan_gate on 66ad510: passed; pickup: owed 2, took 0, left by the owner 2, both recorded by the approval's left list |
| L2 | local | PASS | this repository | after the closing commit: `python -m rig.causal_graph --query-files core/rig/approve.py`; `scorecard --unit "H-8:" --write`, read back | D-H-4-7 no longer open; 27 open deferrals; H-8 scored, with no miss | after 9457d86: the lookup on core/rig/approve.py no longer lists D-H-4-7; 27 open deferrals; scorecard --unit H-8 --write appended a79516, 11/11, no miss; scorecard --check current (49 units) |

## Post-implementation audit

Before the closing commit: the do-not-repeat lookup again on every changed
file; run the full suite; confirm `git status` shows nothing of another
session's. The record goes in the closing change-log entry.

## Release runbook: NONE

Nothing is deployed. Adopters receive the change with the next update; plans
they approved before it are read as before.

## Rollout: NONE

## Deliberately not built

- **Sealing the acceptance table into the plan's fingerprint.** Every
  settled row would then be an amendment.
- **A scorecard bit for the table.** The gate refuses an unruled change
  before it is committed; a score would only repeat it.
- **Checking a deferred amendment's rows** (D-H-4-6), left above.

## Deferred: NONE

## Appendix: decision history

- One fingerprint over the whole table's requirement columns was set aside
  for one per row: the gate can then name the row that changed.
- Comparing with any earlier ruling was set aside for the latest: removing
  the rows an amendment added would otherwise match the original approval.
