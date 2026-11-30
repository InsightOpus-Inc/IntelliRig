---
name: H-4-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T14:24:07Z'
  message: 'Approved. Implement H-4 as written, including the pinned requirements-harness.txt. After H-4, the next unit is D-H-4-25 to 27 together: every gate reads the committed config.'
  fingerprint: 563d6d96d4a81092a2420c5ee5cc1e28
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-11-30T16:31:30Z'
    message: Approved, Amendment 1 as written. Go on to D.
    fingerprint: 4abd67c703df89ff842b0dc881640d4c
  '2':
    by: balajilx <balajilx@gmail.com>
    at: '2026-11-30T16:33:50Z'
    message: 'Approved, Amendment 2 as written.


      On the finding: hold it. Reason: "CVE-2025-71176 affects pytest on UNIX hosts where other local users share /tmp. This pin records a single-user Windows machine, so it does not apply here. Moving to pytest 9 is a separate unit of work."'
    fingerprint: 8c62673a128188d91361a6c360bd5a9d
---
# H-4: Score every unit, record the known gaps as deferrals, and sweep this repository's dependencies

## Deferrals taken: NONE

## Context

The owner chose, on 2026-11-30, which of this repository's own practices to
turn on. H-1 to H-3 turned on the session guard and plans. This unit turns on
the rest: each unit scored (row 4), the known gaps kept as deferrals rather
than in handoff notes (row 5), and a dependency sweep by the built-in lookup
(row 9). Approval on the record (row 2) and acceptance rows the owner verifies
(row 3) are this plan's own approval record and acceptance table. Units are
numbered H-N (row 6), as they have been since H-1.

Preparing it showed two things that change the work:

1. **The scorecard misreports release checks, in two ways.**
   - A sharded level-2 run is recorded under each shard's label
     (`tests [1/4]` ... `tests [4/4]`, `core/rig/gates.py:110`), while the
     scorecard looks for the run's own label (`tests`,
     `core/rig/scorecard.py:282-289`). Since the suite was sharded
     (2026-11-29), no release here has scored `release_checks_passed`, though
     every shard passed: the run log on this machine holds 25 passes of each
     shard. A dry run on H-2's last commit reads "1/2 level-2 run(s) passed".
   - The labels come from today's config, not the config at the scored
     commit, so every unit before H-2 would miss `guard lint`, a run that did
     not exist when it was committed. The rule
     `a-miss-stays-on-the-record` says scoring reads each artifact as it was
     at the commit being scored.

   Writing the scores before fixing this would put false misses in an
   append-only series. So the fix comes first.

2. **The built-in sweep has nothing to look up here, and refuses.** It reads
   pinned versions only (`packs/supply-chain/rig_supply_chain/sweep.py:111-123`).
   This repository's one dependency file is `core/requirements.txt`, with one
   unpinned line (`PyYAML>=6.0`), and the sweep stops with "found no locked
   package version to look up" (`sweep.py:216-218`). What runs this
   repository's gates is a definite environment, though: on this machine,
   Python 3.10.7 with PyYAML 6.0.1 and pytest 7.3.1. Pinning that
   environment in a file of this repository's own gives the sweep something
   true to check. `core/requirements.txt` stays a range, because adopters
   install from it.

**What already exists, and is therefore not built here.**

- `at_commit` reads a file as committed (`core/rig/scorecard.py:73`). The fix
  reads `rig.config.json` at the scored commit through it.
- `gates.expand` writes a sharded run out as its shards' labels
  (`core/rig/gates.py:110`). The fix uses it, so the scorecard and the runner
  cannot disagree on what a shard is called.
- `config._merge` with `config.DEFAULTS` turns a committed config into a full
  one, as the plan gate already does since H-3.
- The sweep, its record format and its settings reader, unchanged
  (`packs/supply-chain/rig_supply_chain/`).
- The deferral grammar and its lint (`spec/causal-grammar.md`,
  `core/rig/causal_lint.py`). Deferrals are declared in the change-log entry
  that closes this unit.

## Locked decisions

- 2026-11-30 The owner turned on rows 2, 3, 4, 5, 6 and 9; row 7 (separation)
  stays off; row 10 (the constitution) is the owner's to ratify.
- 2026-11-30 Units are numbered H-N, in commit order. The entries before H-1
  stay unnumbered: a number is never reused, and numbering them now would
  rewrite the record.
- 2026-11-30 The scores record the misses as they are. No plan is backfilled
  for the units before H-1.
- 2026-11-30 Each item under "Known gaps" in `docs/records/handoff-2026-11-30.md`
  becomes a deferral with a category, plus the gaps this session found. The
  owner asked that this repository's inability to have guard entries of its
  own without shipping them be among them.
- 2026-11-30 The sweep uses the built-in lookup (`osv-api`). It sends the name
  and version of each pinned dependency to OSV.dev.
- 2026-11-30 Commit only on the owner's word, one commit per item, and stop
  before each to show what is staged.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files core/rig/scorecard.py core/tests/test_self_eval.py docs/records/scorecards docs/history/change-log.md requirements-harness.txt rig/supply-chain.json docs/records/supply-chain product.json

core/rig/scorecard.py:
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work
core/tests/test_self_eval.py: none (no entry, open deferral or rule has touched this file)
docs/records/scorecards: none (no entry, open deferral or rule has touched this file)
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
requirements-harness.txt: none (no entry, open deferral or rule has touched this file)
rig/supply-chain.json: none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain: none (no entry, open deferral or rule has touched this file)
product.json:
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
```

The scorecard entry of 2026-11-28 added the deferral pickup duty; this unit
does not change it. Rules carried into the forbidden actions:
`a-miss-stays-on-the-record`, `measure-tests-the-words-of-the-claim`,
`never-test-a-tool-against-a-real-record`, `read-back-what-a-tool-wrote`,
`deferrals-are-not-scheduled`, `local-state-is-not-evidence`,
`commit-only-the-work-units-files`, `no-outward-publish-without-asking`.

## Deferrals on the path: NONE

The causal graph holds no deferral yet.

## Forbidden actions

- Do not write any score before the scorecard fix is committed: `a-miss-stays-on-the-record`
- Do not change what counts as a miss, only what the scorecard reads: the fix must not turn a failed or absent run into a pass: `measure-tests-the-words-of-the-claim`
- Do not backfill a plan, a token or an entry for any earlier unit to raise its score: `a-miss-stays-on-the-record`
- Do not run the scorecard's tests against this repository's own records; they build their history in a temporary repository: `never-test-a-tool-against-a-real-record`
- Do not report the scores without reading back the records `--write` produced: `read-back-what-a-tool-wrote`
- Do not give any deferral a date, a slot or a unit to be done in: `deferrals-are-not-scheduled`
- Do not cite the run log as evidence for a unit without saying it is this machine's log: `local-state-is-not-evidence`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`
- Do not send anything to OSV.dev other than the pinned names and versions the plan names: `no-outward-publish-without-asking`

## A: The scorecard reads release checks as they were at the scored commit

In `core/rig/scorecard.py`, `a_gates`:

- Read `rig.config.json` at the entry's commit through `at_commit`, merged
  over the defaults. Take its `release.level2` runs. With no config at that
  commit, or one that cannot be read, `release_checks_passed` is `n/a` with
  that reason, not a miss.
- Expand the runs with `gates.expand`, so a run with `"shards": N` is
  expected as its N shard labels. `release_checks_passed` is true when every
  expected label has a pass within the window, as now.
- The detail line names the counts per run, for example "2/2 level-2 run(s)
  passed within 10 min (tests: 4/4 shards)".

Tests in `core/tests/test_self_eval.py`, in the temporary history the file
already builds:

- a sharded run whose shards all pass scores true; one failing shard scores
  false;
- a run added to the config after the scored commit is not expected of it;
- the existing test at line 139 still passes.

## B: Every unit scored

After A is committed: `python core/rig scorecard --all --write`. It appends a
row per entry to `docs/records/scorecards/adherence.jsonl` and renders a
record for each. Read back the series and a sample of records, H-1 to H-3 and
two from before H-1, and confirm that each miss is what happened: the earlier
units miss `plan_cited`, and H-1 to H-3 miss it too, because they had no plan.
Then `scorecard --check`. The scores are written after the closing entry is
committed, so that the closing entry itself is scored.

## C: The known gaps, as deferrals

The deferrals listed under "Deferred" below are declared in the change-log
entry that closes this unit, under `**Deferred:**`, with ids `D-H-4-1` to
`D-H-4-28`. Then regen, so the causal graph and the do-not-repeat lookup
carry them, and `causal_lint`. The handoff file itself is not edited.

## D: A dependency sweep by the built-in lookup

- `requirements-harness.txt` at the top of the repository, listed in
  `product.json` as this repository's own, pins what runs this repository's
  gates: `PyYAML==6.0.1` and `pytest==7.3.1`, with a comment saying it is the
  harness environment and not what adopters install. The sweep finds it
  because its name starts with `requirements`. A file under `rig/` would not
  be found, since the sweep skips that folder.
- `rig/supply-chain.json`: the pack's defaults with `sweep.method` set to
  `osv-api`, `images` empty.
- Run the sweep by hand: `PYTHONPATH="core;packs/supply-chain" python -m rig_supply_chain.sweep`.
  It sends `PyPI pyyaml 6.0.1` and `PyPI pytest 7.3.1` to OSV.dev. Its
  record goes under `docs/records/supply-chain/`. `core/requirements.txt` is
  listed in the record as not covered (unpinned). Each finding is answered as
  the pack requires: fixed, or held with a reason the owner gives.
- The sweep's commit gate is not wired here: see "Deliberately not built".

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `core/tests/test_self_eval.py` | the new shard and committed-config cases pass; they fail on the scorecard before A | core/tests/test_self_eval.py 25 passed; the 2 new cases fail on the scorecard at 709c6fb (assert release_checks_passed is True); committed in 0187108 |
| A2 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at a31b508: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok |
| L1 | local | PASS | this repository, this machine's run log | `python core/rig scorecard --unit 709c6fb` | `release_checks_passed` yes, 2/2 runs (tests 4/4 shards) | this machine's run log: H-2 709c6fb release_checks_passed yes, 2/2 level-2 run(s) passed within 10 min (tests: 4/4 shards) |
| L2 | local | PASS | this repository, this machine's run log | `python core/rig scorecard --unit "release run cannot be failed"` | `guard lint` is not expected of it | this machine's run log: 680ee2d release_checks_passed yes, 1/1 level-2 run(s): guard lint not expected |
| L3 | local | PASS | this repository | `python core/rig scorecard --check` after B | passes; one row per change-log entry | scorecard --check after H-5 D: scorecards current (46 unit(s)); adherence.jsonl 46 rows, 46 records, 46 change-log entries |
| L4 | local | PASS | this repository | `python -m rig.causal_lint`, then `python -m rig.causal_graph --check` | 0 failing; the graph holds 30 open deferrals (Amendments 1, 2) | causal_lint 0 failing, 0 legacy; causal_graph --check current: 45 entries, 30 deferrals; --open lists D-H-4-1 to D-H-4-30 |
| L5 | local | PASS | this repository | `PYTHONPATH="core;packs/supply-chain" python -m rig_supply_chain.sweep --show` | a record dated 2026-11-30 or later, method osv-api, 2 packages, `core/requirements.txt` not covered, every finding answered | sweep-2026-11-30.json at 2026-11-30T16:32:00Z, osv-api, 2 packages, core/requirements.txt not covered; GHSA-6w46-j5rx-g56g held by the owner; sweep --check: current, every finding answered |
| M1 | manual | PASS | the owner's browser | run `rig story`; on the page, look at the deferrals by category | 30 open deferrals, in the categories listed under "Deferred" and in Amendments 1 and 2 (Amendments 1, 2) | owner, 2026-11-30T21:01:23Z: "i am good with the output of rig status and rig story so far"; story page after d584a66: 28 open (27 from H-4 after D-H-4-25..27 settled by H-5, plus D-H-5-1): harness 16, decision 5, fix_tested 4, close 1, dependency 1, fix_visual 1 |
| M2 | manual | PASS | the owner's browser | run `rig status`; read the scorecard row | every unit scored; the misses before H-4 are shown, not hidden | owner, 2026-11-30T21:01:23Z: "i am good with the output of rig status and rig story so far"; story page: 46 of 46 units scored; misses shown: 'Findings from the first full unit...' 5/6 and H-4 10/11; status page: last adherence 11/11 (H-5) and both misses as oracle findings |

## Post-implementation audit

Before the closing commit: run the do-not-repeat lookup again on every file
the unit changed; read back the scorecard records and the sweep record; run
the full suite; confirm `git status` shows nothing of another session's
staged. The record of these passes goes in the closing change-log entry. This
repository requires no `audit:` token.

## Release runbook: NONE

Nothing is deployed. The scorecard fix ships to adopters with the closing
change-log entry, as every change here does.

## Rollout: NONE

## Deliberately not built

- **The sweep's commit gate here.** `python -m rig_supply_chain.sweep --check`
  needs the pack on the hook's import path. The hook puts only `core/` there
  (`core/hooks/pre-commit:28`), and `rig sweep` finds packs only under the
  tools folder (`core/rig/__main__.py:48`). Wiring it is a change to the
  harness's layout, recorded as D-H-4-28.
- **Fixes to the known gaps.** This unit records them; it fixes none.
- **Numbers for the entries before H-1.**
- **A pin for what adopters install.** `core/requirements.txt` stays a range.
- **The verification gaps in the handoff's "What has been verified" table**
  (Trivy, OSV-Scanner, macOS, Codex, Cursor and others). They are claims not
  yet tested, not known faults, and the handoff keeps them.

## Deferred

The handoff's known gaps, from the live runs:

- [D-H-4-1 blocked_by:owner cat:fix_visual files:core/rig/story.py] The story page plots by calendar day, so a project a few days old shows a flat line with one step and a rule's whole life carries one date; plot by order of events when the record is short.
- [D-H-4-2 blocked_by:owner cat:harness files:update.py,install.py] No command adds a pack to a project bootstrapped without it; the update refreshes only what was installed.
- [D-H-4-3 blocked_by:owner cat:decision files:update.py] An update switches on nothing a project did not choose: sealing (`plan.sealed_from`) and the sweep stay off until set by hand.
- [D-H-4-4 blocked_by:owner cat:fix_tested files:install.py] The installer's default for `agents` does not detect that it runs under Claude Code, so an answer of "defaults" can install no guard.
- [D-H-4-5 blocked_by:owner cat:fix_tested files:packs/supply-chain/rig_supply_chain/sweep.py] A second sweep on the same day overwrites the first record file.
- [D-H-4-6 blocked_by:owner cat:fix_tested files:core/rig/plan_gate.py,core/rig/approve.py] A deferred amendment is not policed: the gate checks that it names a deferral, not that the deferral exists or that the work was left unbuilt.
- [D-H-4-7 blocked_by:owner cat:decision files:core/rig/approve.py] The acceptance table is outside the seal, so a requirement could be added as a row without an amendment.
- [D-H-4-8 blocked_by:owner cat:harness files:update.py] The resemblance check between a shipped rule and a local one is by shared words, and covers only rules the update is adding.
- [D-H-4-9 blocked_by:owner cat:harness files:adapters/codex/codex_guard.py,adapters/cursor/cursor_guard.py] The guard entry refusing a write to the agent's memory folder covers Claude Code only.
- [D-H-4-10 blocked_by:owner cat:dependency files:packs/supply-chain/rig_supply_chain/currency.py] The report of newer versions without a container is not built; the pack's currency report still needs a pinned image.

The handoff's standing gaps:

- [D-H-4-11 blocked_by:owner cat:harness files:adapters/claude-code/rig_guard.py] The guard does not stop a shell command that writes a harness file; it is caught at commit.
- [D-H-4-12 blocked_by:owner cat:fix_tested files:core/rig/plan_gate.py] The open plan is chosen by file time when several are open. With two sessions in one repository, the newest plan judges both sessions' code commits.
- [D-H-4-13 blocked_by:owner cat:harness files:core/rig/gates.py] No gate checks that a commit message names its unit of work; `commit-msg` is a declared firing point with nothing on it.
- [D-H-4-14 blocked_by:owner cat:harness files:core/rig/enforcers.py] Leased enforcers have run only against a fake engine; the pin detects a changed engine and does not verify a signature.
- [D-H-4-15 blocked_by:owner cat:harness files:core/rig/bench.py] The bench has never seen a repository with two real contributors; shadow rulings, the privacy split and scoring bench depth are not built.
- [D-H-4-16 blocked_by:owner cat:harness files:core/rig/approve.py] The rules a plan's scope recalls are not written into the plan after approval.
- [D-H-4-17 blocked_by:owner cat:harness files:core/rig/memory.py] There is no always-loaded memory index; every rule without a route is resident instead.
- [D-H-4-18 blocked_by:owner cat:decision] There is no code-graph server; the originating one's source was never read.
- [D-H-4-19 blocked_by:owner cat:harness files:core/rig/scorecard.py,core/rig/graph_server.py] Scorecard and oracle findings are not a queryable server; they are on the command line and the status page only.
- [D-H-4-20 blocked_by:owner cat:harness files:core/rig/contribute.py] A strike on an adopted rule cannot be reported upstream by a command.
- [D-H-4-21 blocked_by:owner cat:harness files:adapters/codex/codex_guard.py,adapters/cursor/cursor_guard.py] Plan approval is proven from transcripts only under Claude Code.
- [D-H-4-22 blocked_by:vendor cat:harness files:adapters/cursor/cursor_guard.py] Cursor does not document the input of a file-write tool call.
- [D-H-4-23 blocked_by:owner cat:close files:paper/judgment-compiler.md] The paper's revision-history section still describes the old Word workflow.

Found in this session, 2026-11-30:

- [D-H-4-24 blocked_by:owner cat:decision files:adapters/claude-code/guard-rules.json,rig.config.json] The guard here reads the registry beside it, which is the shipped one, so this repository cannot have a guard entry of its own without shipping it to every adopter; one naming a rule in `rules/local/` would fail every adopter's guard lint.
- [D-H-4-25 blocked_by:owner cat:fix_tested files:core/rig/separation.py,core/rig/librarian.py,core/rig/memory.py] `separation.enforce`, `librarian.enforce` and `memory.enforce` are read from the working copy, so a commit that turns one off is not checked by that gate, nor is anything else in the same commit; even an unstaged edit to the config changes what the gates do.
- [D-H-4-26 blocked_by:owner cat:fix_tested files:core/rig/config.py,core/rig/plan_gate.py] Everything else in the config is read from the working copy too: a commit could widen `code.not_code` to take its own code out of the plan gate.
- [D-H-4-27 blocked_by:owner cat:fix_tested files:adapters/claude-code/rig_guard.py] The session guard's plan check reads `plan.enforce` and the not-code globs from the working copy; the commit gate catches what it lets through.
- [D-H-4-28 blocked_by:owner cat:harness files:core/rig/__main__.py,core/hooks/pre-commit] In this repository the supply-chain pack is not on the hook's import path and `rig sweep` does not find it, so the sweep runs only by hand and its gate does not run here.

## Amendment 1: The commit-time hold on manual rows becomes a deferral, and the waiver is recorded

The first code commit of this unit (A) was refused by the plan gate:
acceptance rows M1 and M2 are manual and open, and both can be checked only
after the unit's closing entry and its scores. The plan gate holds every code
commit of a unit until all its manual rows are settled.

The owner waived the hold in words, for the A and D commits only, with
`RIG_ALLOW_UNVERIFIED=1`. A was committed under it as `0187108`; the gate
recorded "WAIVED by RIG_ALLOW_UNVERIFIED=1: ... acceptance still open for M1,
M2". M1 and M2 stay open until the owner checks them in the browser.

This amendment adds:

- The closing change-log entry says the waiver was used, on which commits
  (A and D), and why.
- One more deferral, declared in the closing entry with the others:
  - [D-H-4-29 blocked_by:owner cat:decision] The plan gate holds every code commit of a unit until all its manual acceptance rows are settled, so a unit with several commits cannot commit its first one when a manual row depends on a later one.
- The expected count in L4 and M1 becomes 29, marked (Amendment 1) in the
  acceptance table.

## Amendment 2: A waiver of the plan gate leaves no trace in the repository

The waiver used for commit A shows only in this machine's run log
(`rig/reports/checks.jsonl`, which git ignores) and in the commit message,
because the commit message happened to say so. Nothing in the gate makes the
waiver part of the repository's record.

This amendment adds one more deferral, declared in the closing entry with
the others:

- [D-H-4-30 blocked_by:owner cat:harness files:core/rig/plan_gate.py,core/rig/gates.py] A waiver of the plan gate is recorded only in the local run log; nothing in the repository shows it unless the commit message or the log entry says so.

The expected count in L4 and M1 becomes 30, marked (Amendments 1, 2) in the
acceptance table.

## Appendix: decision history

- The scorecard fix was not in the rows the owner chose. It is here because
  scoring is, and scores written by the faulty reader could not be corrected
  afterwards without editing an append-only record.
- For the sweep, the alternative was to record row 9 as a deferral, since
  there was nothing pinned to sweep. Pinning this repository's harness
  environment was chosen because it gives the sweep a true input; the owner
  may prefer the deferral.
- The deferrals were first going to be written one entry each. A single
  closing entry keeps the plan open across the unit's commits: the first
  entry citing a plan closes it.
