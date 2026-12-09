---
librarian:
  class: record
  as_of: "2026-12-08"
---
# H-14: What tier 1's first run found: audit

**Date:** 2026-12-08
**Scope:** The causal graph's reading of paths in the records
(`core/intellirig/causal_graph.py`), the Windows wheel build in tier 1
(`.github/workflows/tests.yml`), the summary of a GitHub run in the test-run
log (`tests/live/run_log.py`, Amendment 1), the drafts' new numbers where
code names them, and the 0.12.2 release.
**Verdict:** 5 findings fixed in this change. H-13's A1 waits on this
unit's tier-1 run (A2), after the push.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-08 | "ok then we have to renumber the drafts to take up next plan number" | The fix is H-14; the personal-mode draft becomes H-15 and the role-skills draft H-16 |
| 2026-12-08T01:19:07Z | "H-14 plan approved as written" | The plan |
| 2026-12-08T01:43:43Z | "amendment 1 approved as written" | Amendment 1, and D-H-13-4 and D-H-13-7 left |

## What tier 1's first run found

The `tests` workflow, run 47958424507, on a884f5f (H-13, 0.12.1), the first
run of tier 1 on GitHub:

| job | result | why |
|---|---|---|
| Linux shards 1, 2, 4 | success | |
| Linux shard 3 | failure | `test_every_commit_gate_passes_on_this_repository[causal_graph --check]`: the graph is stale (finding 1) |
| Windows shards 1, 2, 4 | failure | 4, 4 and 3 package tests: the wheel would not build (finding 2) |
| Windows shard 3 | failure | the graph (finding 1) and 1 package test (finding 2) |

Recorded in `rig/records/test-runs.jsonl` as `tier1-47958424507`.

## Do-not-repeat lookup

At the plan, `rig causal_graph --query-files` on every path the unit
touches: no open deferral but D-H-11-1 and D-H-11-2 on `pyproject.toml`,
which the unit does not change. At Amendment 1, D-H-13-4 and D-H-13-7 on
`tests/live/run_log.py`, left by the owner. Rules returned:
`a-layout-change-ships-its-migration` (the graph's format does not change,
so no migration), `the-plan-is-in-its-gate-form-before-the-owner-rules`,
`write-escapes-with-the-file-tool-not-a-heredoc` (the tests were written
with the file tool).

## Acceptance

| row | status | evidence |
|---|---|---|
| A1 | PASS | `core/tests/test_causal_graph.py`, two tests |
| A3 | PASS | `tests/live/test_run_log_offline.py::test_a_summary_counts_githubs_success_as_a_pass` |
| L2 | at the release run | the level-1 gates on a fresh clone with the staged change applied |
| L1 | at the release run | below |
| A2 | after the push | tier 1 on the pushed commit, then H-13's A1 |

## Findings

| # | finding | severity | outcome |
|---|---|---|---|
| 1 | The causal graph counted a path named in a record when the file existed on disk, even if git ignores it. The D-H-13-4 deferral names `rig/reports/checks.jsonl`, which is on the owner's machine and ignored, so the graph built there differed from a clean checkout's by six lines, and `causal_graph --check` passed at every local run and failed in CI | high: in every project, a record naming an ignored file makes CI fail on a graph the machine that made it calls fresh | Fixed: a mentioned path counts only when git does not ignore it, asked once per build; outside git nothing is ignored. A file that is tracked though a pattern matches it still counts. Test: A1 |
| 2 | Tier 1 could not build the wheel on Windows. The SPDX license expression in `pyproject.toml` needs `setuptools>=77`; the package tests build with `--no-build-isolation`, so with the runner's own setuptools, and Windows' Python 3.10.11 has an older one. `live.yml` installed the newer one; `tests.yml` did not | medium: twelve package tests failed on Windows; Linux and the owner's machine had a new enough setuptools | Fixed: `tests.yml` installs `setuptools>=77`. Test: A2 |
| 3 | The fix for finding 1 first sent the paths to git in text mode. On Windows each line then ended in a carriage return, which git takes as part of the name, so nothing matched | medium: the fix would have done nothing on Windows | Found by A1's test before the commit; the paths now go NUL-separated, as bytes |
| 5 | A1's second test imported `Repo` with `from conftest import Repo`. Run with `core/tests` alone it passed; in the release run's full suite, the module named `conftest` was another package's (`packs/supply-chain/tests/conftest.py`), and the import failed | low: a test that passes only when its own folder is run alone | Found by the first release run of this unit; the test now defines the small class it needs. Run beside the supply-chain tests: 95 passed |
| 4 | `run_log show` summarised tier 1's run as "0 of 8 passed" when three jobs passed: `describe` counted only tier 3's word, `passed`, not GitHub's `success`. The log's lines were right | low: a misleading summary of every tier-1 and tier-2 run | Fixed (Amendment 1): both words count as a pass. Test: A3 |

The agent's part: it first proposed the fix as H-13 Amendment 10 and drafted
it, without checking that a released plan is closed and so cannot authorize
code. The plan gate's status showed it. The draft was taken out of the H-13
plan, leaving only the note on H-13's A1. First occurrence.

Findings 1 and 2 share a shape: the release run passed on the machine that
made the commit and failed on a clean one. That is Article 19's "tested as it
will land". This unit adds L2, the level-1 gates on a fresh clone with the
staged change applied; CI on the change combined with the shared branch is
D-H-13-5, in the H-15 draft.

## Beyond the plan

The version is also in `seeds/seed.json` and `rig.config.example.json`,
which carry it with `core/intellirig/__init__.py`; both say 0.12.2.

## Release run

The first release run, `rig gates` with the change log staged and
`PYTHONPATH=core`: shard 1 failed on finding 5, shard 4 on the plan gate
waiting for L1. The second, after the fix:

```
level 2 (release): 13 of 14 level-1 gates ok; FAIL plan_gate (acceptance still open for L1, local)
tests [1/4] ok   tests [2/4] ok   tests [3/4] ok
tests [4/4] 1 failed, 248 passed
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]
guard lint ok
```

Both failures are L1 itself, as H-13 Amendment 9 point 4 expects. L1 was
then marked PASS citing this run; the commit's own hook runs level 2 again
with L1 settled.

L2, before it: a fresh clone of a884f5f with the staged change applied and
`rig join`: 13 of 14 level-1 gates ok, `causal_graph --check` among them,
the plan gate objecting only to L1 and L2.

The wheel, built from the staged tree in a temporary folder
(`git checkout-index`, then `pip wheel --no-deps --no-build-isolation`):
`intellirig-0.12.2-py3-none-any.whl`, sha256
`de56be79b293d0188ef678bfb3fda0f3bca697d56575b8da9e3e2df1f2d88d45`. It
holds 186 files, 87 of them under `_shipped/seeds/`. Not published.
