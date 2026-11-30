---
name: H-6-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T21:01:23Z'
  message: i am good with the output of rig status and rig story so far. H-6 approved. go ahead and implement
  fingerprint: eb7dd80540fa4ef6ad4c50a82a40cd9b
---
# H-6: The status page reads a sharded release run as its shards, and the rule from its second occurrence

## Deferrals taken: 0

No open deferral is on the files this unit changes (see the lookup below), so
the pickup duty owes none.

## Context

The status page's level-2 table looks each configured run up in the run log
by the run's label (`core/rig/status.py:108`). A sharded run is recorded
under each shard's label, `tests [1/4]` to `tests [4/4]`
(`core/rig/gates.py`, `expand`), so the page never finds today's release
runs. What it finds instead is the last record under the bare label
`tests`, written on 2026-11-29 before the suite was sharded, and it shows
that as passed. On the page generated after H-5, the `tests` row reads
"OK, 2026-11-29 21:22:13, 267.13s", while the four shards of the release at
`ccce2cb` ran on 2026-11-30.

The page is therefore stale, and worse than stale: if a shard failed at the
next release, the page would still show `tests` as passed from 2026-11-29.
That breaks Article 5 of the constitution, "Not measured is never shown as
passing".

This is the second failure of this shape. H-4 found the scorecard looking for
`tests` while the run log held `tests [1/4]` ... `tests [4/4]`, and fixed it
there with `gates.expand`. `CLAUDE.md` says the second time a failure of the
same shape occurs, a rule is written in `rules/local/`. The owner asked for
the fix and the rule together, as H-6.

**What already exists, and is therefore not built here.**

- `gates.expand` (`core/rig/gates.py`) turns a configured run into the labels
  its records carry. The scorecard uses it since H-4 (`Scorer.a_gates`,
  `Scorer.level2_labels`); the status page will use the same function, so the
  label rule stays in one place.
- `status.last_runs` already keeps the newest record per label.
- The status page's other run-log readers do not look runs up by label:
  `receipts.integrity` counts records by time, and `verify` reads only
  whether the log is ignored. No other module reads the log by label.

## Locked decisions

- 2026-11-30 The owner asked for the status-page fix and its rule as H-6.
- 2026-11-30 A sharded run is one row on the page, named by its configured
  label, as the scorecard scores it as one run.
- 2026-11-30 A record under the bare label of a run that is now sharded is
  not read: it describes a run that is no longer configured.
- 2026-11-30 The rule is enforced by tests, not prose: it has two strikes on
  the day it is written, and a prose rule at the threshold would be due for
  promotion at once.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files core/rig/status.py core/tests/test_status.py core/rig/gates.py rules/local/README.md

core/rig/status.py:
  [ENTRY] 2026-11-29 owner: The rig command
  [ENTRY] 2026-11-29 owner: The status page says how firmly each article is held, in plain counts
  [ENTRY] 2026-11-29 owner: Leased enforcers: gates from an outside authority, under a recorded delegation
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed
  [ENTRY] 2026-11-29 owner: A status page for the rig
  [ENTRY] 2026-11-29 owner: The bench: who can rule on what
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install
  [ENTRY] 2026-11-29 incident: join registers the servers in this repository, and status says what would
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
core/tests/test_status.py: none (no entry, open deferral or rule has touched this file)
core/rig/gates.py:
  [OPEN ] D-H-4-13 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-30 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-5-1 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
rules/local/README.md: none (no entry, open deferral or rule has touched this file)
```

"A release commit runs the suite in four shards at once" is the change that
introduced the shard labels; it updated the runner and not the readers of
the log. "A status page for the rig" is where the level-2 table was written.
`core/rig/gates.py` is read here, not changed, so its open deferrals are not
on this unit's path. Rules carried into the forbidden actions:
`measure-tests-the-words-of-the-claim`, `never-test-a-tool-against-a-real-record`,
`read-back-what-a-tool-wrote`, `never-bypass-a-gate`,
`commit-only-the-work-units-files`, `approval-to-build-is-not-approval-to-commit`.

## Forbidden actions

- Do not show a sharded run as passed unless every shard's newest record passed: `measure-tests-the-words-of-the-claim`
- Do not fall back to a record under the bare label when a shard has no record: `measure-tests-the-words-of-the-claim`
- Do not test the page against this machine's run log; the tests write their own: `never-test-a-tool-against-a-real-record`
- Do not report the page as fixed without reading back the page `rig status` wrote: `read-back-what-a-tool-wrote`
- Do not commit with a gate failing or waived, unless the owner waives it in words: `never-bypass-a-gate`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`

## A: The status page reads a sharded run as its shards

`core/rig/status.py`, `s_gates`: each configured level-2 run is expanded with
`gates.expand`.

- One label (an unsharded run): the row is as now.
- Several labels: one row, named by the run's configured label.
  - A shard with no record: the row is not measured ("shard 2/4 has not run
    on this machine"); nothing else is read.
  - Every shard recorded: FAIL if any shard's newest record failed, with that
    shard's label and detail; otherwise OK, with "4/4 shards".
  - When: the newest of the shards' records. Took: the longest shard, since
    the shards run at once.

Tests in `core/tests/test_status.py`, each with a run log written by the
test:

- four shards passed: one OK row, "4/4 shards", the newest time and the
  longest shard;
- one shard's newest record failed: a FAIL row naming the shard, and the
  page's verdict says a gate failed;
- a shard with no record, and an older pass under the bare label: not
  measured, never OK;
- an unsharded run is shown as before.

## B: The rule

`rules/local/look-up-a-record-by-the-name-its-writer-gave-it.md`:

```
---
name: look-up-a-record-by-the-name-its-writer-gave-it
description: "Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record"
transfer: craft
origin: induced
enforcement:
  kind: test
  ref: "core/tests/test_status.py::test_a_sharded_run_is_shown_as_its_shards"
trigger:
  - "reading the run log, or any record a tool writes, by a name or label"
  - "changing how a tool names what it writes"
relates:
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences:
  - "2026-11-30"
  - "2026-11-30"
---

**The rule.** When code looks up entries in a record by name, it works the
names out with the function the writer uses, never from config or from what
the name used to be.

**Why.** The release suite was split into four shards, and the runner began
recording `tests [1/4]` to `tests [4/4]`. Two readers of the run log still
asked for `tests`. The scorecard (H-4) scored every release since as missing
its suite, though every shard passed. The status page (H-6) found a record
under `tests` from before the split and showed it as passed, so a failing
shard would have been shown as a pass.

**How to apply.**

- A reader of the run log expands level-2 runs with `gates.expand`, as the
  writer does.
- When a change renames what a tool writes, search for every reader of that
  record in the same change.
- A lookup that finds nothing is reported as not measured, never filled from
  an older record under another name.
```

Both occurrences are dated 2026-11-30: H-4's scorecard and H-6's status
page. The test named in `enforcement.ref` is the one A adds; the scorecard's
test is `core/tests/test_self_eval.py::test_a_sharded_run_is_expected_as_its_shards`.

The closing change-log entry carries `cause:incident pattern:look-up-a-record-by-the-name-its-writer-gave-it`.

Commits, each shown before it is made: A and B together, since the rule's
`enforcement.ref` names A's test; then the closing entry.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | the tests listed under A | pass; the four-shard, failed-shard and missing-shard cases fail before A | core/tests/test_status.py 15 passed; the four-shard, failed-shard and missing-shard cases fail on status.py before A (missing shard showed 'ok' from the old 'tests' record); the unsharded case passes before and after |
| A2 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at 441d2de: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok |
| L1 | local | PASS | this repository, this machine's run log | `python core/rig status` after the closing commit; read the page it wrote | the level-2 `tests` row: OK, "4/4 shards", at the closing commit's release run | rig status --no-open at 441d2de, page read back: tests OK, 2026-11-30 21:13:36, 136.37s, 4/4 shards (the newest and longest of the four shards at 441d2de); guard lint OK |
| L2 | local | PASS | this repository | `python -m rig.compiler --check`; `python -m rig.causal_lint` | both pass; the rule has 2 strikes and is promoted (kind test); the entry's `pattern:` token reaches it | rig.compiler --check: 0 failing, 0 in backlog; rig.causal_lint: 0 failing, 0 legacy; the rule has 2 strikes (2026-11-30, 2026-11-30), state promoted (kind test); the H-6 entry carries pattern:look-up-a-record-by-the-name-its-writer-gave-it |

## Post-implementation audit

Before the closing commit: the do-not-repeat lookup again on every changed
file; run the full suite; confirm `git status` shows nothing of another
session's. The record goes in the closing change-log entry.

## Release runbook: NONE

Nothing is deployed. Adopters receive the status-page fix with the next
update; the rule stays in this repository (`rules/local/` is not shipped).

## Rollout: NONE

## Deliberately not built

- **A check that finds every reader of the run log.** The rule's test covers
  the status page; the scorecard has its own. A third reader added later is
  caught only by the rule being recalled before the edit.
- **Rewriting old run-log records.** The 2026-11-29 record under `tests`
  stays in the local log; the page no longer reads it.
- **Promoting the rule to `rules/craft/`.** That ships it to adopters, and is
  the owner's decision once it has held here.

## Deferred: NONE

## Appendix: decision history

- Showing each shard as its own row was set aside: the scorecard scores a
  sharded run as one run, and four rows for one suite hide which suite they
  belong to.
