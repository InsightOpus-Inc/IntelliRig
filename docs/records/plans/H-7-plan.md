---
name: H-7-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T21:23:44Z'
  message: add the seal gap to H-7, then approved
  fingerprint: 6e7db6ab9d83f7b339ed72f6778f7bb4
---
# H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say

## Deferrals taken: 0

Five deferrals are eligible on this unit's files; the pickup duty owes 3,
and they are left by the owner under "Deferrals on the path".

## Context

The scorecard reads the files of a unit from the one commit that added its
change-log entry (`core/rig/scorecard.py`, `Scorer._prepare`). A unit built
in several commits puts its code in the earlier ones and closes with a
commit that holds the change log and records. Read that way, the closing
commit has no code, so the duties that ask what the unit changed see
nothing:

- H-5 put 8 code files in three commits (0469e95, 31616fa, 557ab82) and
  took deferrals on them; its row says `deferrals_picked_up` is n/a, "no
  open eligible deferral on its files".
- H-4 did the same in two commits (0187108, a5b5285).
- `plan_cited` has the same blind spot: a unit whose code is all in earlier
  commits, with no plan cited where plans were in force, would score n/a,
  "no code in the commit", instead of a miss.
- `pattern` asks whether a rule already implicates a file "the commit
  touched", with the same reading.

The owner asked for a fix rather than a deferral.

Drafting this plan showed a second fault in the same duty. The pickup duty
counts as taken every deferral ID that appears anywhere under `## Deferrals
taken` (`core/rig/plan_gate.py`, `pickup`). The first draft of this plan
said there that D-H-4-19 was eligible and would be left, and the check
counted it as taken. A sentence that mentions a deferral, to say it is not
taken, met the duty. The check that the closing entry resolves every taken
deferral (`plan_gate.decide`) reads the section the same way, so the same
sentence would also have demanded that the entry settle D-H-4-19. The owner
asked for this fix in H-7.

Looking at that section showed a third. `## Deferrals on the path` is
outside the approval seal (config `plan.free_sections`), because it is filled
in as the work goes. A row there reading `leave (owner)` is what the gate
accepts as the owner leaving a deferral. So a row added after the owner
approved the plan counts as the owner's ruling though the owner never saw
it, against "an agent cannot leave one on its own say-so" (`spec/plans.md`).
The owner asked for this fix in H-7 too.

**How the fix works.** A unit's commits are those after the commit of the
change-log entry before it, up to and including its own. The duties that ask
what the unit changed read the files of all of them, against the causal
graph as it was before the first of them. A prototype over this
repository's history finds that one row changes: H-5's pickup duty becomes
met (owed 3 of 8 eligible; took D-H-4-26 and D-H-4-27; 6 left by the owner).
H-4 stays n/a (no deferral was open on its files before it), and no rule
implicates a file of any earlier multi-commit unit, so no `pattern` bit
changes.

**What already exists, and is therefore not built here.**

- `entry_commit` finds the commit that added an entry; `_git` and `json_at`
  read history and files at a commit.
- `plan_gate.section` already cuts a plan into its sections; the new
  reading of `## Deferrals taken` works on its lines.
- `plan_gate.eligible_deferrals` and `plan_gate.pickup` compute the duty, as
  the gate does at each commit; the scorecard calls them with the unit's
  files instead of the closing commit's.
- The series is append-only, and a changed row is appended beside the old
  one (`append_row`, `fingerprint`), so H-5's row from d584a66 stays on the
  record.

## Locked decisions

- 2026-11-30 The owner asked for a fix to the closing-commit reading, as a
  planned unit.
- 2026-11-30 A unit's commits run from just after the previous entry's
  commit to its own. A commit that adds no entry belongs to the next entry.
  An entry with no earlier entry in its history (the first) is its own
  commit only, so a project bootstrapped into long history is not scored
  on that history.
- 2026-11-30 The duties that ask what the unit changed (`plan_cited`'s code,
  the pickup duty, `pattern`) read the unit's files against the graph before
  its first commit. The duties that ask what the closing commit did
  (`graph_regenerated`, `catalog_regenerated`, the librarian's) keep reading
  the closing commit.
- 2026-11-30 Whether plans were in force stays as H-5 ruled: the config
  before the closing commit and at it.
- 2026-11-30 The owner asked for the "Deferrals taken" fix in H-7. A
  deferral is taken when its ID is the first cell of a table row (the form
  `templates/plan.md` gives), the first word of a list item, or on a line
  that lists IDs and nothing else (`D-1-1, D-1-2`). An ID in a sentence is
  not taken. The gate and the scorecard use the same reading, and so does
  the check that the closing entry resolves what was taken.
- 2026-11-30 The owner asked for the seal gap to be fixed in H-7. A deferral
  is left by the owner only when a ruling of the owner's records it:
  `rig approve` writes into the approval, and into each amendment ruling,
  the deferrals the plan marks `leave (owner)` at that moment. A row added
  later counts once an amendment is approved after it. The section stays
  outside the fingerprint, so filling in its other rows during the work is
  not an amendment.
- 2026-11-30 An approval recorded before this unit carries no such list; its
  rows are read as before. H-7's own approval is one of these: it is
  recorded before `rig approve` can write the list, and the rows the owner
  approves here are in the text being approved.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files core/rig/scorecard.py core/tests/test_self_eval.py spec/self-evaluation.md core/rig/plan_gate.py core/tests/test_plan_gate.py spec/plans.md core/rig/approve.py core/tests/test_approve.py

core/rig/scorecard.py:
  [OPEN ] D-H-4-19 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
core/rig/plan_gate.py:
  [OPEN ] D-H-4-12 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [OPEN ] D-H-4-30 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-6 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
core/tests/test_plan_gate.py:
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
spec/plans.md:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
core/rig/approve.py:
  [OPEN ] D-H-4-16 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-6 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [OPEN ] D-H-4-7 blocked_by:owner cat:decision (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent
core/tests/test_approve.py: none (no entry, open deferral or rule has touched this file)
```

"Every plan pays down deferred work" is the duty being measured; the gate
judges it per commit and this unit makes the score judge it per unit. H-4
and H-5 shaped how the scorecard reads a commit's config and run log; this
unit follows the same pattern for its files. "Every plan pays down deferred
work" also wrote `pickup`, whose reading of `## Deferrals taken` this unit
narrows. "An approval is sealed to the plan as approved" wrote the seal and
its free sections; this unit adds the record of what the owner left, and
keeps the fingerprint as it is. D-H-4-7 (the acceptance table is outside
the seal) is the same kind of gap for acceptance rows; it is a `decision`
deferral, not eligible for pickup, and is not taken here. Rules carried into the
forbidden actions: `a-miss-stays-on-the-record`,
`measure-tests-the-words-of-the-claim`, `never-test-a-tool-against-a-real-record`,
`read-back-what-a-tool-wrote`, `never-bypass-a-gate`,
`commit-only-the-work-units-files`.

## Deferrals on the path

Five are eligible and the pickup duty owes 3. The owner's approval of this
plan is the ruling on each `leave` below.

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-19 | harness | leave (owner) | a query server for scores is new machinery, not how a unit's files are read |
| D-H-4-6 | fix_tested | leave (owner) | policing deferred amendments is `approve.py` and the seal, not the pickup reading |
| D-H-4-12 | fix_tested | leave (owner) | choosing among several open plans, not the pickup reading |
| D-H-4-30 | harness | leave (owner) | where a waiver is recorded, not the pickup reading |
| D-H-4-16 | harness | leave (owner) | writing recalled rules into a plan after approval, not what the approval records |

## Forbidden actions

- Do not rewrite or delete H-5's existing row; the corrected row is appended beside it: `a-miss-stays-on-the-record`
- Do not count a deferral as picked up unless it was open before the unit's first commit and on a file the unit changed: `measure-tests-the-words-of-the-claim`
- Do not count an ID mentioned in a sentence as taken, in the gate or the score: `measure-tests-the-words-of-the-claim`
- Do not count a `leave (owner)` row as the owner's ruling unless a ruling records it, where the approval carries the list: `measure-tests-the-words-of-the-claim`
- Do not change the fingerprint of an approved plan: H-4 to H-7's seals must still verify: `a-miss-stays-on-the-record`
- Do not test the scorecard against this repository's history; the tests build their own: `never-test-a-tool-against-a-real-record`
- Do not report the new rows without reading back the records `--write` produced: `read-back-what-a-tool-wrote`
- Do not commit with a gate failing or waived, unless the owner waives it in words: `never-bypass-a-gate`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`

## A: The scorecard reads a unit's commits

`core/rig/scorecard.py`:

- `Scorer.unit_commits(e)`: the commits from just after the nearest earlier
  entry's commit in `e`'s history up to `e`'s commit, oldest first; `e`'s
  commit alone when there is no earlier entry.
- `_prepare` adds `unit_files` (every file those commits changed) beside
  `files` (the closing commit's, unchanged), and `context` adds `base_graph`,
  the causal graph at the parent of the unit's first commit.
- `a_plan`: the code is the unit's; with no plan and no code, the evidence is
  "no code in the unit's commits". The pickup duty uses `base_graph`.
- `a_grammar`: `pattern` looks for rules implicating the unit's files in
  `base_graph`; the evidence says "the unit's files".

Tests in `core/tests/test_self_eval.py`, each in a temporary repository:

- a unit with code in two commits and a closing commit holding only the log:
  a deferral open on the first commit's file before the unit is eligible;
  taken, the duty is met; neither taken nor left, it is a miss;
- the same unit with no plan cited while plans were in force: `plan_cited`
  is a miss, not n/a;
- a deferral declared within the unit, after its first commit, is not
  eligible;
- the previous unit's records commit falls in the next unit's range and adds
  no code;
- the first entry is scored on its own commit only;
- a rule implicating a file changed in an earlier commit of the unit makes
  `pattern` expected.

`spec/self-evaluation.md`, table A: `grammar` reads "the causal graph before
the unit's first commit"; `plan` adds "the code in every commit of the unit";
the line under the table says "a file the unit touched", and a sentence says
what a unit's commits are.

## B: A deferral is taken only by naming it as taken

`core/rig/plan_gate.py`:

- `taken_ids(plan_text) -> set[str]`: the IDs under `## Deferrals taken` in
  the first cell of a table row, as the first word of a list item (`- D-1-1:
  why`, `- [D-1-1] why`), or on a line of IDs alone (`D-1-1, D-1-2`).
  Blockquoted lines (the template's note) are not read.
- `pickup` and the closing-entry check in `decide` both use it.
- The gate's failure message for an unmet duty says how to name one: "a row
  of the table under `## Deferrals taken`, or a line listing its ID".

Tests in `core/tests/test_plan_gate.py`:

- a sentence under `## Deferrals taken` that mentions an eligible deferral
  does not meet the duty, and the gate names it as owed;
- the same sentence does not make the closing entry resolve it;
- a table row, a list item and a bare list of IDs each count as taken, as
  the existing tests already write them.

`spec/plans.md`: the line "Each owed deferral is **taken**, by naming it
under `## Deferrals taken`" says how it is named, and that a mention in a
sentence is not taking it.

The scorecard reads the duty through `pickup`, so a unit's score follows
the same reading. No row in this repository changes: H-5's plan takes
D-H-4-25 to 27 in table rows.

## C: A deferral is left only as an approval records it

`core/rig/plan_gate.py`:

- `left_ids(plan_text, cfg) -> set[str]`: the IDs of rows under
  `## Deferrals on the path` that read `leave (<owner role>)`, with the
  same reading of the ID cell as `taken_ids`.
- `pickup` counts a deferral as left when it is in `left_ids` and, where
  the approval carries a `left` list, in that list or in an amendment
  ruling's. A row that no ruling records is reported by the gate: "D-x is
  marked leave (owner), but no approval of the plan records it. The owner
  leaves a deferral by approving the plan, or an amendment, while the row is
  there."

`core/rig/approve.py`, `record`: the approval and each amendment ruling get
`left`, the sorted `left_ids` of the plan as it reads when the ruling is
recorded (an empty list when there are none). `FIELDS` gains `left`.
`--show` prints it. The fingerprint is unchanged.

Tests in `core/tests/test_plan_gate.py` and `core/tests/test_approve.py`:

- `rig approve` records the leave rows present at approval, and an
  amendment ruling records those present at its ruling;
- a `leave (owner)` row added after approval does not meet the duty, and the
  gate's message says no approval records it;
- an amendment approved after the row is added makes it count;
- an approval without a `left` list (recorded before this unit) reads its
  rows as before;
- editing another row of `## Deferrals on the path` after approval breaks
  nothing.

`spec/plans.md`: the paragraph on leaving a deferral says that the owner's
ruling is the approval or amendment that records it. `approve.py`'s
docstring says what the record carries.

## D: Scores

After the closing commit: `python core/rig scorecard --all --write`, then
read back what was appended. Expected: a new row for H-5 (pickup met) and
H-7's first row, and nothing else. Then `scorecard --check`. The scores and
this plan's verdicts are committed together in a commit of records only.

Commits, each shown before it is made: A, B and C; the closing entry with
the spec changes; the records commit.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | the tests listed under A | pass; the pickup, plan_cited and pattern cases fail before A | core/tests/test_self_eval.py 31 passed; the five unit tests (pickup met and missed, plan_cited, the unit's commits, pattern) fail on the scorecard before A; committed in 06e7be9 |
| A2 | auto | PASS | n/a | the tests listed under B | pass; the sentence cases fail before B | core/tests/test_plan_gate.py: the sentence case fails before B (the gate took both deferrals from a sentence); the row, list-item and line-of-ids cases pass after; committed in 06e7be9 |
| A3 | auto | PASS | n/a | the tests listed under C | pass; the added-row case fails before C | core/tests/test_approve.py: the added-row case fails before C (the gate accepted a leave row no ruling recorded); the recorded-left and old-approval cases pass after; full suite 611 passed; committed in 06e7be9 |
| A4 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at 8f086d7: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok |
| L1 | local | PASS | this repository | `python core/rig scorecard --unit "H-5:"` after A | `deferrals_picked_up` met: owed 3 of 8; took 2, left by the owner 6 | scorecard --unit H-5 after A: deferrals_picked_up yes, owed 3 of 8 on its files; took 2, left by the owner 6 |
| L2 | local | PASS | this repository | `python -m rig.plan_gate` on the commit of A, B and C | the pickup duty for this plan: owed 3 of 5, took 0, left by the owner 5; met (its approval carries no list, so its rows are read as before) | rig.plan_gate on 06e7be9: pickup: owed 3, took 0, left by the owner 5; passed (H-7's approval carries no left list, so its rows are read as before) |
| L3 | local | PASS | this repository | `scorecard --all --write`, then read back `adherence.jsonl`; `scorecard --check` | rows appended for H-5 and H-7 only; H-5's earlier row still present; check passes | scorecard --all --write after 8f086d7: appended H-5 (6636e0, 12/12, pickup met) and H-7 (51e4db, 11/11) only; 46 unchanged; H-5's earlier row kept; scorecard --check: current (48 units) |

## Post-implementation audit

Before the closing commit: the do-not-repeat lookup again on every changed
file; run the full suite; confirm `git status` shows nothing of another
session's. The record goes in the closing change-log entry.

## Release runbook: NONE

Nothing is deployed. Adopters receive the change with the next update.

## Rollout: NONE

## Deliberately not built

- **Card D's answerability** counts "code files in commit" against the graph
  at the parent. It is a measure of the graph, not a duty, and keeps
  reading the closing commit.
- **Marking a unit's commits explicitly**, for example with a unit id in each
  commit message (D-H-4-13 is the gate for that). The range between entries
  needs nothing new from the person committing.
- **A query server for scores** (D-H-4-19), left above.

## Deferred: NONE

## Appendix: decision history

- Using the entry's `files:` token as the unit's files was set aside: it is
  what the author declares, and the scorecard measures what was committed.
- Using the commits under the plan (any commit while the plan was open) was
  set aside: a plan is opened before its first commit and may be open across
  units' records commits, and the range between entries is already exact.
