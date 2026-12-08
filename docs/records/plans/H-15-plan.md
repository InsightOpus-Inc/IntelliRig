---
name: H-15-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-08T18:17:35Z'
  message: H-15 plan approved as written
  fingerprint: 57cca5659f225452fb4b4eddc8ede033
  left: []
  acceptance:
    A1: 929260.a683c5.287971.d16e0d
    A2: 7085ce.a683c5.a364fd.f00b8c
    L1: 25bf8e.6a32ab.2b0dc1.57e47c
    L2: 25bf8e.cdc6b1.267a1d.3d640b
    L3: 25bf8e.6a32ab.8cdade.677d59
---
# H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9

## Deferrals taken: NONE

## Context

The owner had tier 1 started by hand on `main` (14c0ac8), 2026-12-08, run
48124150099, so that macOS would run for H-13's A1. A run started by hand,
like the nightly one and a pull request, uses the full matrix: Linux and
Windows on Python 3.10, and Linux and macOS on the newest Python (`3.x`).
The eight 3.10 jobs passed. All eight `3.x` jobs failed, on Linux and macOS
alike, before a single test ran:

```
Successfully set up CPython (3.15.2)
ImportError while loading conftest '.../IntelliRig/conftest.py'.
AttributeError: module 'ast' has no attribute 'Str'
```

`requirements-harness.txt` pins the environment that runs this
repository's gates: `pytest==7.3.1` and `PyYAML==6.0.1` (H-4). pytest 7.3.1
uses `ast.Str`, which Python removed in 3.14. So the suite cannot start on
Python 3.14 or later, though IntelliRig declares `requires-python = ">=3.10"`
(`pyproject.toml:10`) with no upper bound. Nobody knows whether IntelliRig
works on 3.14 or 3.15: its tests have never run there. PyYAML 6.0.1 has
wheels up to 3.12 only, so on 3.15 it was built from source.

The pin also carries a held finding. H-4's dependency sweep found
GHSA-6w46-j5rx-g56g (CVE-2025-71176, pytest 7.3.1, fixed in 9.0.3), and
`rig/supply-chain.json` holds it: "This pin records a single-user Windows
machine, so it does not apply here. Moving to pytest 9 is a separate unit
of work." The pin now also runs on GitHub's Linux runners. This is that
unit.

From PyPI, 2026-12-08: pytest 9.2.0 (2026-10-27) requires Python 3.10 or
later and lists 3.10 to 3.15; PyYAML 6.0.4 has wheels for 3.10 to 3.15.

A second matter, of the same kind: H-14's finding 5 was a test that did
`from conftest import Repo`, which passed with its own folder and failed in
the full suite, where another package's conftest held that module name. The
2026-11-29 incident ("The suite runs under older pytest") was the same: two
test files imported a constant from conftest. Two occurrences make a rule
(CLAUDE.md).

The drafts move up again at the owner's ruling (2026-12-08): personal mode
is H-16 and role skills H-17.

**What already exists, and is not built here.** The pins in
`requirements-harness.txt` and the sweep that reads them
(`core/intellirig/packs/supply_chain/sweep.py`, `rig/supply-chain.json`);
tier 1's full matrix (`.github/workflows/tests.yml:39-41`), started by hand
with `gh workflow run tests.yml --ref main`; the self-hosted tests
(`tests/test_self_hosted.py`); the test-run log.

## Locked decisions

1. 2026-12-08, owner: this is H-15; the drafts become H-16 and H-17.
2. `requirements-harness.txt` pins `pytest==9.2.0` and `PyYAML==6.0.4`, the
   newest releases, both supporting 3.10 to 3.15. They stay pins, so the
   sweep has true versions to look up.
3. **This machine's Python is moved to the pins.** The release run here is
   the environment the pins record, so after approval the agent runs
   `python -m pip install -r requirements-harness.txt` in the Python that
   runs the gates (3.10.7). It installs pytest and PyYAML, never
   `intellirig`. To go back: `pip install pytest==7.3.1 PyYAML==6.0.1`.
4. Whatever pytest 9 or Python 3.15 shows in the suite is fixed in this
   unit. A fault in IntelliRig's own code on 3.15 is fixed here too, and
   then the release is 0.12.3; if only tests and harness files change, the
   version stays 0.12.2, since nothing a project installs changes.
5. The hold on GHSA-6w46-j5rx-g56g is removed, because the pin it held is
   gone, and the sweep runs again on the new pins.
6. The rule: a test never imports from `conftest`. Its enforcement is a
   test that reads every test file in the suite.

## Do-not-repeat lookup

Run 2026-12-08 with `rig causal_graph --query-files` on
`requirements-harness.txt`, `rig/supply-chain.json`,
`.github/workflows/tests.yml`, `tests/live/scenarios.json`,
`tests/live/github_backend.py`, `core/intellirig/__init__.py`,
`seeds/seed.json`, `rig.config.example.json`. No open deferral on any of
them. Files the pytest move may change are found by the suite and run
through the lookup again at code complete.

Rules returned: `a-layout-change-ships-its-migration` (no layout change),
`the-plan-is-in-its-gate-form-before-the-owner-rules` (this plan is),
`write-escapes-with-the-file-tool-not-a-heredoc`. Also read:
`check-the-environment-the-person-runs` (a check proves the environment it
ran in, not another).

## Deferrals on the path: NONE

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- Do not install `intellirig` into the Python that runs the gates; install
  only what `requirements-harness.txt` pins (CLAUDE.md).
- Do not write a test or script that carries an escape through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- Do not make a test pass under pytest 9 by skipping it or loosening what it
  checks; fix the test or the code. A test removed or skipped is reported
  to the owner by name.
- Do not rewrite the released records of H-13 and H-14 to the new numbers.
- No commit and no push without the owner's word; no `--no-verify`.

## A: The pins

- `requirements-harness.txt`: `pytest==9.2.0`, `PyYAML==6.0.4`.
- This machine: `python -m pip install -r requirements-harness.txt`
  (decision 3).
- The full suite under pytest 9.2.0 here; each failure fixed, and listed in
  the audit with its cause.

## B: The sweep

- `rig/supply-chain.json`: the hold on GHSA-6w46-j5rx-g56g removed.
- `python -m intellirig.packs.supply_chain.sweep` on the new pins, which
  sends `pytest 9.2.0` and `PyYAML 6.0.4` to OSV.dev as H-4 approved; its
  record committed.

## C: The rule

- `rules/local/a-test-never-imports-from-conftest.md`, induced, occurrences
  2026-11-29 and 2026-12-08, enforcement `test`.
- `tests/test_self_hosted.py`: no test file in `core`, `adapters`, `packs`
  or `tests` imports from `conftest`.

## D: The new numbers where code names them

- `tests/live/scenarios.json`: the scenarios waiting for `rig gates --ci`
  say `(H-16)`.
- `tests/live/github_backend.py:37`: the comment says H-16.

## E: The release

- The change-log entry for H-15.
- After the push: tier 1 by hand on `main` with the full matrix; recorded
  in the test-run log; then H-13's A1 is settled from its macOS jobs, in a
  records-only commit with this unit's A2.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/test_self_hosted.py`: read every test file under `core`, `adapters`, `packs` and `tests`; and the same check over a folder holding a file with `from conftest import X` | no file in the suite imports from `conftest`; the planted file is named | 2026-12-08: tests/test_self_hosted.py::test_no_test_imports_from_conftest: no test file under core, adapters, packs or tests imports from conftest, after core/tests/test_commit_msg.py:12 was fixed; a planted from conftest import X is named by path and line, and a module of its own name is not |
| A2 | auto-post-release | PASS | n/a | push; then `gh workflow run tests.yml --ref main` | the push's run passes (8 jobs); the run started by hand passes all 16 jobs, Linux and Windows on 3.10 and Linux and macOS on the newest Python; both recorded with `python tests/live/run_log.py tier1 <run id>` | 2026-12-08: the push's run, tier1-48137544934 on 6cda82d, 8 of 8 passed; the run started by hand with the full matrix, tier1-48137631457 on 6cda82d, 16 of 16 passed: Linux and Windows on Python 3.10, Linux and macOS on Python 3.15 (3.x); both in rig/records/test-runs.jsonl. The late nightly run on 14c0ac8, before the fix, failed as expected (tier1-48132802831, 8 of 16) |
| L1 | local | PASS | this repo | `python -m pip install -r requirements-harness.txt`; `python -m pytest --version`; `rig regen`; the release run, `rig gates` with the change log staged | pytest 9.2.0 and PyYAML 6.0.4 in the Python that runs the gates; every gate and every shard passes | 2026-12-08: python -m pip install -r requirements-harness.txt (pytest 9.2.0, PyYAML 6.0.4 in Python 3.10.7); rig regen; the release run (rig gates, change log staged, PYTHONPATH=core) under pytest 9.2.0: 13 of 14 level-1 gates ok, guard lint ok, shards 1 to 3 ok, shard 4 249 passed; the only failures were L1 itself (the plan gate and its self-hosted test), as H-13 Amendment 9 point 4 expects |
| L2 | local | PASS | a temporary clone | a fresh clone of HEAD with the staged change applied and staged, `rig join`, the level-1 gates | every level-1 gate passes | 2026-12-08: a fresh clone of 8548fed with the staged change applied (16 files, nothing untracked) and rig join: 13 of 14 level-1 gates ok; the plan gate's only objection L1 and L2 themselves |
| L3 | local | PASS | this repo | `python -m intellirig.packs.supply_chain.sweep` on the new pins; then its `--check` | the record names pytest 9.2.0 and PyYAML 6.0.4; no finding is open, and none is held; the check passes | 2026-12-08T18:18:46Z: python -m intellirig.packs.supply_chain.sweep (osv-api) after the hold on GHSA-6w46-j5rx-g56g was removed: 0 findings, 2 package versions; --check: current, every finding answered. The record docs/records/supply-chain/sweep-2026-12-08.json names requirements-harness.txt by sha256 defbe4552f2c (the file pinning pytest 9.2.0 and PyYAML 6.0.4), not the versions by name |

## Post-implementation audit

Record at `docs/records/audits/H-15-audit.md`: run 48124150099; what the
move to pytest 9 changed in the suite, test by test; the sweep's result; the
rule; the release run; L2. Cited from the change-log entry.

## Release runbook: NONE

Nothing is set up by hand beyond decision 3, which is part of L1.

## Rollout: NONE

## Deliberately not built

- An upper bound on `requires-python`: nothing shows IntelliRig fails on
  3.15, and A2 tests it there.
- macOS on Python 3.10: the matrix runs macOS on the newest Python only, at
  ten times Linux's minutes (H-13 decision 14).
- Running the release run on several Pythons on this machine: CI does that.

## Deferred: NONE

## Appendix: decision history

- 2026-12-08: the owner found no nightly tier-1 run; GitHub had not started
  the 06:17 UTC schedule, and had started tier 2's 05:41 schedule eleven
  hours late, where it failed for want of the secrets. At the owner's word
  the agent turned the live workflow off until M1 (`gh workflow disable
  live`) and started tier 1 by hand on `main`. Its newest-Python jobs found
  this unit. The owner ruled it H-15, the drafts moving up to H-16 and H-17.
