# Plans and acceptance

No code changes without a plan the owner approved, and no code is committed
before the person accountable has verified it. Reference:
`core/intellirig/plan_gate.py`, `core/intellirig/approve.py`,
`core/intellirig/acceptance_table.py`, and the templates in
`seeds/templates/`.

## Contract

1. **Size is never weighed.** "Small" is the judgement that failed each time
   this rule was broken. Every change to code needs a plan.
2. **Code is everything not listed as not-code.** Config `code.not_code` holds
   globs for documents and records. An unknown file is code.
3. **A plan is open until the change log cites it.** An entry's annotation
   names the plan it carried out (`plan:<path>`). Citations are read from the
   change log as committed, so the commit that closes a plan still counts as
   under it.
4. **An approval is a record, in the plan's frontmatter:** who (`by`, the
   repository's git identity), when (`at`, UTC to the second) and the approving
   message, verbatim.
5. **The owner may defer the plan for one change.** That is recorded the
   same way, with `kind: plan_deferral` and the deferral under which the full
   plan is owed. Two commits need no plan at all: the commit that installs
   the harness ("What varies", below), and a dependency bot's commit that
   changes only dependency manifests and lock files, which the supply-chain
   checks judge. The bot is Dependabot or Renovate, known by the author
   `rig gates --ci` names for the commit it judges; a commit made on a
   member's machine is never the bot's.
6. **A plan has every required section.** A section may answer with a verdict
   in its heading; it may not be absent.
7. **Acceptance cases are enumerated** in one table with a fixed header, and
   the status cell holds the verdict alone ("The acceptance table", below).
8. **Approval to build is not approval to commit.** A commit that stages code
   is held while an acceptance row of a blocking kind is unsettled. The escape
   is an environment variable (`plan.allow_unverified_env`, by default
   `RIG_ALLOW_UNVERIFIED`, set to `1`), and the gate prints that it was used.
9. **A manual row is settled by its person, never for them** (H-20). `rig
   acceptance_table <plan> --settle <row> --message "<their words>" --at
   <time>` proves the words against the session transcript, as `rig rule`
   does, records who, when, their words and the commit tested as a line in
   the test-run log (`spec/gates.md`), and the row's evidence cites it. A
   message queued while the agent was working cannot be proven, and the tool
   says so, in the sentence `rig rule` and the session guard's check of an
   approval give (`spec/rulings.md`).
10. **Every failing check is reported in one run** (H-20), in two steps.
    First the plan itself: its approval record, its required sections, the
    seal and any amendment without a ruling, the form of its acceptance
    table, its standing rulings and its recall refresh. A plan that fails
    one of these does not yet allow code: the gate prints each of those
    failures and stops there. Once the plan allows code, the commit gate
    runs every other check (a finished plan left unclosed, acceptance,
    pickup, path rows, ride-along, deferred amendments, the taken set,
    settlement evidence) and prints every failure before it exits non-zero,
    so a missing path row shows while the acceptance rows are still open.
11. **A plan names the standing rulings its work touches, and carries the
    rules the work needs** (H-16). A plan approved on or after
    `plan.standing_from` has a `## Standing rulings` section, naming each
    one or answering NONE. A plan approved on or after `memory.refresh_from`
    carries a current recall refresh, written by `rig memory --refresh
    <plan>` after the approval (`spec/memory.md`). Both dates are unset by
    default, and nothing is asked until a project sets them.

## Two tiers

| Tier | Sees | Checks |
|---|---|---|
| Commit gate (`python -m intellirig.plan_gate`) | the staged files | An open plan exists; its record is complete and names the git identity (at a commit; `rig gates --ci` judges with no person at the terminal and does not compare it, nor an amendment's ruling's: H-33); sections and table are well formed; blocking acceptance rows are settled |
| Session guard (an agent adapter) | the tool call and the session transcript | Before an edit to code: an open plan exists, and its approving message is in a user turn at the recorded time |

Only the session tier can show that the approving words were typed by a
person. A project without an adapter has the commit tier alone.

## What varies

Whether the gate is enforced (`plan.enforce`, off by default), the not-code
globs, the required sections, which acceptance kinds block a commit, which
kinds may stay open through a release, and where plans live. Also the day
from which an approval must carry its seal (`plan.sealed_from`; `rig init`
sets the day the project adopted the grammar), the days from which a plan
carries its standing rulings and its recall refresh (rule 11), how many
deferrals a plan owes at most (`plan.pickup_max`, 3), and the name of the
waiver variable (`plan.allow_unverified_env`).

At a release, every acceptance row must be settled, whatever its kind, except
the kinds in `plan.post_release_kinds` (by default `auto-post-release`,
`manual-post-release` and `prod`): the checks that can only run once the
commit leaves the machine. A commit that is not a release is judged by
`plan.blocking_kinds` alone, so a person can still make a checkpoint on their
own branch. This holds the constitution's tested-commit article (Article 9 of the template a project receives; Article 19 of this repository's own): every commit that reaches the
shared branch is a tested commit. Such a checkpoint carries `Rig-Tested: no
(checkpoint)` in its message, written by the commit-msg hook, and `rig gates
--ci --landing` refuses one that reaches the default branch without being
squashed into a tested commit (H-20; `spec/gates.md`).

The gate reads `plan.enforce`, the not-code globs and the rest of its config
from the config committed at HEAD, not from the working copy: a commit is
judged by the rules in force before it. So is every other gate the commit
runner starts, and the session guard's plan check. A commit may turn plans on
by itself; a commit that turns them off, or widens the not-code globs, needs a
plan. Only the commit that installs the harness, with no config committed yet,
is judged by the working copy, and it is exempt while it only adds files. A
committed config that cannot be read is judged as the working copy's with
every `enforce` switch on, so the commit that repairs it can be made. The
scorecard holds a commit to the plan duty only when plans were on both before
it and at it.

## The acceptance table

```
| id | kind | status | workspace | steps | expected | evidence |
```

| column | holds |
|---|---|
| `id` | a letter and a number, grouped by letter in the order A, L, P, M, others after; numbers ascending, none twice |
| `kind` | one of `auto`, `auto-post-release`, `local`, `probe`, `manual`, `manual-post-release`, `prod` |
| `status` | one of `PASS`, `FAIL`, `OPEN`, `N/A`, `SKIP`, `WAIVED`, and nothing else in the cell |
| `evidence` | when, who, what was seen, why a row was reopened |

A row is settled when its status is `PASS`, `N/A`, `SKIP` or `WAIVED`;
`OPEN` and `FAIL` are not. Rows are edited with the tool, which refuses a
status outside the list and a `|` inside a cell:

```
rig acceptance_table <plan> --check
rig acceptance_table <plan> --set M4 PASS --evidence "<what was seen>"
rig acceptance_table <plan> --add M9 manual --workspace "..." --steps "..." --expected "..."
rig acceptance_table <plan> --settle M4 --message "<their words>" --at <UTC time>
```

`--check` lists what is wrong with the table's form. `--set` writes the
verdict and appends the evidence. `--add` inserts the row in its place as
`OPEN`, and on a plan whose ruling records its rows says that the row waits
for an amendment. `--settle` is rule 9.

## The seal, and amendments

An approval names a text. The record therefore carries a fingerprint of the
plan as it read when the owner approved it, written by `rig approve`:

```
rig approve docs/records/plans/phase-3.2-plan.md --message "<the owner's words>"
```

`--at <UTC time>` records when the owner's message was sent; without it the
record takes the time the command runs.

The fingerprint covers every section except the amendments and the sections
filled in as the work goes (config `plan.free_sections`: the acceptance
table, the audit, the deferral sections, the appendix, the recall refresh).
The plan gate refuses a plan whose sealed sections no longer match.

An acceptance row is a verdict and a requirement. Its status and evidence
are written as the work goes and stay free. Its id, kind, workspace, steps
and expected result say what must be shown, so each ruling, the approval and
every amendment ruling, records them as `acceptance:` (a short fingerprint
per column, by row). The table is held to the latest ruling: a row added,
removed or changed after it is refused, with the row and the column named,
until an amendment is approved with the table as it then reads. The rows an
amendment adds go in the one table, marked `(Amendment N)`. A plan approved
before rulings carried `acceptance:` has its table read as before.

A requirement added after approval is an amendment. It has a section of its
own, `## Amendment N: <title>` (`1`, `1a`, `2`), and a ruling of its own in
the frontmatter under `amendments:`, with the same fields as an approval:

| The owner says | Recorded with | Effect |
|---|---|---|
| yes | `rig approve <plan> --amendment N --message "..."` | It is part of the unit and may be built |
| later | `... --amendment N --defer D-<unit>-<n> --message "..."` | It is owed under that deferral and is not built now |
| nothing yet | | Nothing is committed under the plan |

An amendment's section is sealed by its ruling, so a change to an amendment
is a further amendment. A change of direction is an amendment too: it says
what it replaces, and the original text stays as approved.

Rulings do not change once committed. The gate compares each record with the
first sealed version in the plan's git history, so a plan cannot be edited
and sealed again. `rig approve <plan> --show` lists each section as sealed,
free or unruled, and prints a `PROBLEM:` line for each thing wrong between
the plan and its seals. It exits 1 when it printed such a line and 0
otherwise, so a script may read its answer.

Each amendment ruling is attributed on the bench to the person who made it,
as an approval or a deferral.

What this does not prove: that the message was typed by the owner. The
record takes the repository's git identity and the words the agent passes
in, as plan approval always has. Approvals given before `plan.sealed_from`
are legacy: checked only if they carry a seal.

## Closing a unit

A unit of work is closed by its log entry: the entry cites the plan inside
its annotation (`plan:<path>`), in the change log for the product or the
harness log for a change to the harness. Until then the plan is open. In
personal mode nothing of the harness is committed, so the gate reads which
plans are closed from the logs in the working tree (H-20).

1. **Naming the plan in the sentence does not close it.** The lint refuses an
   entry that names a plan file without citing it.
2. **A finished unit is closed before the next is committed.** A commit of
   code is refused while another plan is approved, has its acceptance
   settled, and is cited by no entry. An unclosed unit is never scored, and
   an approved plan with nothing left to verify would go on allowing code.
3. **A unit still being verified blocks nothing.**
4. **The status page lists every open plan** as awaiting approval, in
   progress, or not closed.
5. **The next unit starts best in a new session** (H-29, rule
   `a-new-unit-starts-in-a-new-session`). The commit that closes a unit says
   so in one line, and a session that goes on to write the next plan is put
   to the person by the session guard, once per new plan file: a `*.md`
   directly in the plans folder that does not exist yet, not `README.md` and
   not a file in a folder under it, such as a draft. Allowing the prompt is
   the waiver, and nothing is typed. Nothing is refused: where an agent
   cannot ask, it is told the reminder and the write goes on. In personal
   mode the closing commit is not seen (D-H-29-5).
   `spec/self-evaluation.md`, "The sessions ledger", says what is recorded.

## The plan a change belongs to (H-17)

With one plan open, the commit gate judges a change against it. With several,
the change belongs to the plan of the unit its commit's subject names
(`H-17: ...` judges against `H-17-plan.md`). Only the commit-msg gate can read
the subject, so pre-commit leaves the judgement to it and says so. A subject
that names no unit, or a unit with no open plan, is judged against the newest
plan, and the gate says which one it chose and why.

A plan's file is named for its unit: `H-<n>-plan.md` for a change to the
harness, and for the product the project's word for a unit of work (config
`work_unit`, `phase` by default) with its number, as in `phase-3.2-plan.md`.
`rig units` prints the next number of each kind and the plan file's name;
`spec/gates.md`, "The commit-msg gate", gives the label's form.

The session guard sees no commit subject: it allows an edit against the
newest open plan, as before.

Every plan is presented to the owner, and the agent then stops. The
instruction section `rig init` writes says so for every plan, not only for an
amendment.

## The pickup duty

Deferred work is debt, and a ledger that only records debt lets it grow. So
every plan pays some of it down.

- The **eligible** deferrals for a change are the open ones, of a category
  listed in `grammar.defer_eligible`, that name a file the change touches.
- A plan **owes** the smaller of that number and `plan.pickup_max` (3).
- Each owed deferral is **taken**, by naming it under `## Deferrals taken`:
  as the first cell of a table row, the first word of a list item, or on a
  line of IDs alone. An ID mentioned in a sentence is not taken.
- Or it is **left by the owner**, in a row under `## Deferrals on the path`
  that names it and reads `leave (<owner role>)` with the reason. An agent
  cannot leave one on its own say-so: the owner's ruling is the approval, or
  an amendment's ruling, that records it. `rig approve` writes into each
  ruling, as `left:`, the deferrals the plan marks `leave (<owner role>)`
  when the ruling is recorded, and the gate counts a row only when a ruling
  records it. A row added after approval counts once an amendment is
  approved with the row there. An approval recorded before rulings carried
  `left:` has its rows read as they stand.
- A deferral the plan took is settled by the change-log entry that closes the
  plan: the entry's `resolves:` must name it.
- Or it is **proposed by the owner** for a unit of its own, in a row reading
  `propose (<owner role>)`, which counts as left does. `rig approve` records
  it as `proposed:` beside `left:` (H-18).

What H-18 adds around the duty:

- **Every open deferral on the path has a row**, whatever its category: one
  id per row, reading `take`, `leave` or `propose (<owner role>)`. A leave or
  propose row counts once a ruling records it. A deferral the staged entry's
  strikes carry along (the `enforcement.planned` deferral of a rule the entry
  strikes) needs a row too, whatever files it names.
- **One taken set.** The entry that closes the plan resolves exactly the
  plan's `## Deferrals taken`, with deferrals the entry itself declares left
  out; another id fails, named.
- **A deferral settles on evidence.** At a release, each deferral the closing
  entry resolves has evidence for its category among the files the unit
  changed: `fix_tested` a changed test file (`settlement.evidence.tests`),
  `harness` a file the deferral names or a harness file, `fix_visual` a
  `manual` acceptance row reading PASS, `dependency` a changed dependency
  manifest. Without it the release fails, "closed without evidence", with
  what was looked for.
- **A deferred amendment stays owed.** At a release, an amendment ruled
  `kind: deferred` has its deferral declared and still open after the commit,
  and none of its `(Amendment N)` acceptance rows reads PASS.
- **`rig approve` refuses what the gate cannot read**: a path row naming more
  than one deferral, a row reading none of the three dispositions, and text
  naming an acceptance id the table lacks. Nothing is written.

These checks are made at commit time, never by the session guard's question
of whether code may be edited at all, so no new check can lock a session.

The commit gate refuses a commit that falls short, and names the deferrals.
The scorecard scores the same duty for every unit (`plan.deferrals_picked_up`),
so a missed pickup is also an oracle finding.

Ideas are a separate ledger. `[R-<slug>-<n>]` in a `**Roadmap:**` block is an
idea: nothing schedules it and nothing scores it; the owner picks. An idea
declared in the Deferred block, or a deferral declared in the Roadmap block,
fails the change-log lint.

## Pending

A lint that every released unit, sub-units included, has each of its
artifacts under its own identifier. What exists today reads one release at
a time: `rig release_artifacts` (`spec/gates.md`) checks that the release's
entry cites an audit; that the audit holds its tools table, its
parallel-paths row where the change calls for one, and its documentation
sweep; that the plan's acceptance table or the runbook holds a probe row
where the change calls for one; and, with the supply-chain pack on, the
release's scan record. Nothing checks that a plan, an audit and a runbook
exist for every unit by name.
