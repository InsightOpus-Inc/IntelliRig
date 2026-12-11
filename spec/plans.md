# Plans and acceptance

No code changes without a plan the owner approved, and no code is committed
before the person accountable has verified it. Reference:
`core/intellirig/plan_gate.py`, `core/intellirig/acceptance_table.py`, and the templates in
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
5. **A plan deferral is the only exemption.** The owner may defer the plan for
   one change. That is recorded the same way, with `kind: plan_deferral` and the
   deferral under which the full plan is owed.
6. **A plan has every required section.** A section may answer with a verdict
   in its heading; it may not be absent.
7. **Acceptance cases are enumerated** in one table with a fixed header, and
   the status cell holds the verdict alone.
8. **Approval to build is not approval to commit.** A commit that stages code
   is held while an acceptance row of a blocking kind is unsettled. The escape
   is an environment variable, and the gate prints that it was used.
9. **A manual row is settled by its person, never for them** (H-20). `rig
   acceptance_table <plan> --settle <row> --message "<their words>" --at
   <time>` proves the words against the session transcript, as `rig approve`
   does, records who, when, their words and the commit tested as a line in
   the test-run log (`spec/gates.md`), and the row's evidence cites it. A
   message queued while the agent was working cannot be proven, and the tool
   says so.
10. **Every failing check is reported in one run** (H-20). Once the plan
    allows code at all, the commit gate runs every check (acceptance, path
    rows, ride-along, pickup, standing rulings, amendments) and prints every
    failure before it exits non-zero, so a missing path row shows while the
    acceptance rows are still open.

## Two tiers

| Tier | Sees | Checks |
|---|---|---|
| Commit gate (`python -m intellirig.plan_gate`) | the staged files | An open plan exists; its record is complete and names the git identity; sections and table are well formed; blocking acceptance rows are settled |
| Session guard (an agent adapter) | the tool call and the session transcript | Before an edit to code: an open plan exists, and its approving message is in a user turn at the recorded time |

Only the session tier can show that the approving words were typed by a
person. A project without an adapter has the commit tier alone.

## What varies

Whether the gate is enforced (`plan.enforce`, off by default), the not-code
globs, the required sections, which acceptance kinds block a commit, which
kinds may stay open through a release, and where plans live.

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

## The seal, and amendments

An approval names a text. The record therefore carries a fingerprint of the
plan as it read when the owner approved it, written by `rig approve`:

```
rig approve docs/records/plans/phase-3.2-plan.md --message "<the owner's words>"
```

The fingerprint covers every section except the amendments and the sections
filled in as the work goes (config `plan.free_sections`: the acceptance
table, the audit, the deferral sections, the appendix). The plan gate refuses
a plan whose sealed sections no longer match.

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
free or unruled.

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

## The plan a change belongs to (H-17)

With one plan open, the commit gate judges a change against it. With several,
the change belongs to the plan of the unit its commit's subject names
(`H-17: ...` judges against `H-17-plan.md`). Only the commit-msg gate can read
the subject, so pre-commit leaves the judgement to it and says so. A subject
that names no unit, or a unit with no open plan, is judged against the newest
plan, and the gate says which one it chose and why.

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

A lint that every released unit has all of its artifacts.
