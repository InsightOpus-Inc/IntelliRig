---
name: H-14-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-08T01:19:07Z'
  message: H-14 plan approved as written
  fingerprint: 2252f619e27f3c9b3fbd9f7bceaccc4e
  left: []
  acceptance:
    A1: 929260.a683c5.a12c27.62af4c
    A2: 7085ce.a683c5.403e70.30f2b3
    L1: 25bf8e.6a32ab.d73331.9ac1f1
    L2: 25bf8e.cdc6b1.aa1175.5f2552
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-08T01:43:43Z'
    message: amendment 1 approved as written
    fingerprint: d62769393176ed629b210e5193a1df15
    left:
    - D-H-13-4
    - D-H-13-7
    acceptance:
      A1: 929260.a683c5.a12c27.62af4c
      A2: 7085ce.a683c5.403e70.30f2b3
      A3: 929260.a683c5.a803e9.323f98
      L1: 25bf8e.6a32ab.d73331.9ac1f1
      L2: 25bf8e.cdc6b1.aa1175.5f2552
---
# H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows

## Deferrals taken: NONE

## Context

H-13 was released as 0.12.1 in commit a884f5f and pushed on 2026-12-08. Its
push started tier 1's first run on GitHub: the `tests` workflow, run
47958424507. Linux shards 1, 2 and 4 passed. Linux shard 3 and all four
Windows shards failed. The release run on the owner's machine had passed
every shard. Two faults, and neither could be found on that machine:

- **The causal graph read a file git ignores.** The graph takes a path
  written in backticks in a record as a file if it exists on disk
  (`mine_paths`, `core/intellirig/causal_graph.py:69-73`). The D-H-13-4
  deferral names `rig/reports/checks.jsonl`. That file exists on the
  owner's machine, and git ignores it (`.gitignore:7`), so it is never
  committed. The graph built there names it; the graph built from a clean
  checkout does not. So `causal_graph --check` passed at every local run and
  failed in CI (`tests/test_self_hosted.py`, on Linux and Windows).
  Reproduced on a fresh clone of a884f5f: the graph rebuilt there drops six
  lines, all of them that path. The same happens in any project whose
  records mention a file it ignores.
- **On Windows the suite could not build the wheel.** `pyproject.toml`
  gives the license as an SPDX expression, which needs `setuptools>=77`
  (`pyproject.toml:2`). The package tests build with `--no-build-isolation`,
  so they use the runner's own setuptools. The Windows runner's Python
  3.10.11 comes with an older one, while the Linux runner's 3.10.22 and the
  owner's machine have a newer one. `live.yml` installs `setuptools>=77`
  (`.github/workflows/live.yml:40`); `tests.yml` does not
  (`.github/workflows/tests.yml:56`). Twelve package tests failed on
  Windows, as errors at setup.

Both are what constitution Article 19 means by a commit tested "as it will
land": the release run was on the working copy, with its ignored files and
its own Python. CI testing every change combined with the shared branch is
D-H-13-5, in the H-15 draft; this unit fixes the two faults and adds one
cheap local check of the same kind.

H-13 is released and its plan is closed, so the fix is a unit of its own.
The owner ruled that it takes the next number and the drafts move up: the
personal-mode draft is H-15 and the role-skills draft is H-16
(2026-12-08).

**What already exists, and is not built here.** `mine_paths` and its one
caller in `build` (`core/intellirig/causal_graph.py:95-180`); the graph's
tests in `core/tests/test_causal_graph.py`; `git check-ignore`, which asks
git the question; the `setuptools>=77` line in `live.yml`; the test-run log
and `tests/live/run_log.py tier1` (H-13 Amendment 7).

## Locked decisions

1. 2026-12-08, owner: the fix is H-14; the drafts become H-15 and H-16.
2. A mentioned path is a file in the graph when it exists and git does not
   ignore it. Git is asked once per build, with every candidate path. Outside
   a git repository, or if git cannot be run, nothing is ignored, as before.
3. A file that is neither committed nor ignored still counts: once staged it
   is part of the commit, and the commit's own gate checks the staged state.
4. The graph's format does not change, so no migration
   (`a-layout-change-ships-its-migration`). A project gets the fix with the
   package, and its next `rig regen` drops any ignored path from its graph.
5. The fix ships to every project: version 0.12.2.

## Do-not-repeat lookup

Run 2026-12-08 with `rig causal_graph --query-files` on
`core/intellirig/causal_graph.py`, `core/tests/test_causal_graph.py`,
`.github/workflows/tests.yml`, `core/intellirig/__init__.py`,
`pyproject.toml`, `tests/live/github_backend.py`, `tests/live/scenarios.json`.

| path | open deferrals | in this unit |
|---|---|---|
| `pyproject.toml` | D-H-11-1, D-H-11-2 | not changed: the version is in `core/intellirig/__init__.py` |
| every other path | none | |

Rules the lookup returned on these paths:
`a-layout-change-ships-its-migration` (no layout change, decision 4),
`the-plan-is-in-its-gate-form-before-the-owner-rules` (this plan is),
`write-escapes-with-the-file-tool-not-a-heredoc` (the test writes a regex
and paths).

## Deferrals on the path

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-13-4 | harness | leave (owner) | (Amendment 1) Every project's test-run log is in the H-15 draft; this amendment changes only how a line is summarised |
| D-H-13-7 | harness | leave (owner) | (Amendment 1) The flaky-test record is in the H-15 draft with D-H-13-5; this amendment changes only how a line is summarised |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- Do not write a test or script that carries an escape through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- Do not change the graph's format or where it is kept:
  `a-layout-change-ships-its-migration`.
- Do not edit `pyproject.toml`: its open deferrals are not this unit's.
- Do not rewrite the released records of H-13 to the new numbers: they say
  "the H-14 draft" because that is what it was called when they were
  written.
- No commit and no push without the owner's word; no `--no-verify`.

## A: The graph counts only what can be committed

- `core/intellirig/causal_graph.py`: `mine_paths` takes the set of ignored
  paths from its caller. `build` collects every backticked path the records
  mention, asks `git check-ignore --stdin` once, and passes the answer. A
  path is mined when it exists, here or where the moves record says it went,
  and is not in that set. If git fails, the set is empty.
- `core/tests/test_causal_graph.py`: the test of A1.
- `rig regen` on this repository: the committed graph drops
  `rig/reports/checks.jsonl`.

## B: CI builds the wheel on Windows

- `.github/workflows/tests.yml:56`: install `requirements-harness.txt` and
  `"setuptools>=77"`, as `live.yml` does.

## C: The new numbers where code names them

- `tests/live/scenarios.json`: the scenarios waiting for `rig gates --ci`
  say `(H-15)`.
- `tests/live/github_backend.py:37`: the comment says H-15.

## D: The release

- `core/intellirig/__init__.py`: 0.12.2.
- The change-log entry for H-14, with `[cause:incident ...]` and the plan
  and audit.
- `python tests/live/run_log.py tier1 47958424507`: tier 1's failed first
  run goes into the test-run log, so it can be traced.
- After the push, H-13's A1 is marked PASS citing the passing tier-1 run of
  this unit (A2), in a records-only commit.

## Amendment 1: The test-run log counts GitHub's passes

Found when tier 1's failed first run was recorded, 2026-12-08:
`python tests/live/run_log.py show` gave "tier1-47958424507: failure on
a884f5f27c58, 0 of 8 passed". Three of the eight jobs passed. The line in
`rig/records/test-runs.jsonl` is right: each job's result is kept as GitHub
gives it, `success` or `failure`. The summary is wrong: `describe`
(`tests/live/run_log.py:155-160`) counts only `passed`, tier 3's word, so
every tier-1 and tier-2 run would be shown with no passes. The offline tests
summarised only a tier-3 run.

1. **`describe` counts a scenario or job as passed when its result is
   `passed` or `success`,** the words tier 3 and GitHub use for a pass. The
   log's lines do not change: each result stays as its tier gave it.
2. **New row A3:** `tests/live/test_run_log_offline.py` summarises a tier-1
   run of eight jobs, three `success` and five `failure`, as "3 of 8
   passed", and a tier-3 run as before.
3. **Deferrals on the path.** `tests/live/run_log.py` carries D-H-13-4
   (every project traces its test runs) and D-H-13-7 (the flaky-test
   record). Both are left, as rows under "Deferrals on the path": they are
   in the H-15 draft, and this amendment changes only how a line is
   summarised.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `core/tests/test_causal_graph.py`: a git repository whose change log names, in backticks, a file git ignores and a file it tracks, both present; `causal_graph --write`; then the ignored file deleted; and the same records outside a git repository | the graph names the tracked file and not the ignored one; `causal_graph --check` passes before and after the deletion; outside git both files are named, as before | 2026-12-08: core/tests/test_causal_graph.py, test_a_file_git_ignores_is_never_in_the_graph (ignored file out, a tracked file a pattern matches in, --check passes before and after the deletion) and test_outside_git_nothing_is_ignored; 20 passed; core tests 449 passed 2026-12-08: core/tests/test_causal_graph.py, test_a_file_git_ignores_is_never_in_the_graph (ignored file out, a tracked file a pattern matches in, --check passes before and after the deletion) and test_outside_git_nothing_is_ignored; the second failed in the first release run (an import of another package's conftest, audit finding 5) and was fixed; run beside packs/supply-chain/tests, 95 passed; the release run below |
| A2 | auto-post-release | PASS | n/a | push the release commit; tier 1 runs (`tests.yml`) | all eight jobs pass, Linux and Windows shards 1 to 4; the run is recorded with `python tests/live/run_log.py tier1 <run id>` | 2026-12-08: tier 1 run 47971634920 on 14c0ac8, all eight jobs success (Linux and Windows shards 1 to 4); recorded as tier1-47971634920 in rig/records/test-runs.jsonl |
| A3 | auto | PASS | n/a | (Amendment 1) `tests/live/test_run_log_offline.py`: `describe` of a tier-1 line with eight jobs, three `success` and five `failure`; and of a tier-3 line | "3 of 8 passed" for the tier-1 run; the tier-3 summary as before | 2026-12-08: tests/live/test_run_log_offline.py::test_a_summary_counts_githubs_success_as_a_pass, 3 of 8 for tier 1 and the tier-3 summary as before; 12 passed; run_log show a884f5f gives tier1-47958424507: failure on a884f5f27c58, 3 of 8 passed |
| L1 | local | PASS | this repo | `rig regen`; the release run, `rig gates` with the change log staged | every gate and every shard passes | 2026-12-08, the second release run (rig regen; rig gates, change log staged, PYTHONPATH=core): 13 of 14 level-1 gates ok, guard lint ok, shards 1 to 3 ok, shard 4 248 passed; the only failures were L1 itself (the plan gate and its self-hosted test), as H-13 Amendment 9 point 4 expects. The first release run also failed audit finding 5, fixed |
| L2 | local | PASS | a temporary clone | a fresh clone of HEAD with the staged change applied and staged; `rig gates` at level 1 there | every level-1 gate passes, `causal_graph --check` among them: the records are right as they will land, without this machine's ignored files | 2026-12-08: a fresh clone of a884f5f with the staged change applied (git apply --index of git diff --cached --binary, 18 files, nothing untracked) and rig join: 13 of 14 level-1 gates ok, causal_graph --check among them; the plan gate's only objection L1 and L2 themselves. The first try without rig join failed surface (no core.hooksPath in a fresh clone), as expected |

## Post-implementation audit

Record at `docs/records/audits/H-14-audit.md`: the two faults as findings,
with run 47958424507; the do-not-repeat lookup again at code complete; the
release run; L2; the wheel's hash. Cited from the change-log entry.

## Release runbook: NONE

The unit ships through the package as every release does; nothing is set up
by hand. The push itself is A2.

## Rollout: NONE

## Deliberately not built

- CI testing each change combined with the shared branch, and a release run
  on a clean checkout inside `rig gates`: D-H-13-5, in the H-15 draft.
- Warning when a record mentions an untracked, unignored file: the commit's
  own gate judges the staged state, which is enough.
- Renumbering H-13's released records.

## Deferred: NONE

## Appendix: decision history

- 2026-12-08: tier 1's first run failed after H-13 was released. The agent
  first proposed the fix as H-13 Amendment 10 and drafted it, then found
  that a released plan is closed, so an amendment could not authorize code;
  the draft was taken out of the H-13 plan, leaving only the note on H-13's
  A1. The agent proposed H-16; the owner ruled that the fix takes the next
  number, H-14, and the drafts move up to H-15 and H-16.
