---
librarian:
  class: record
  as_of: "2026-12-08"
---
# H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9: audit

**Date:** 2026-12-08
**Scope:** The pins of the environment that runs this repository's gates
(`requirements-harness.txt`), this machine's Python moved to them, the
dependency sweep and its hold, the rule `a-test-never-imports-from-conftest`
and its test, and the drafts' new numbers where code names them.
**Verdict:** 3 findings fixed in this change. H-13's A1 and this unit's A2
wait on tier 1's full matrix after the push.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-08 | "go ahead with both" | Tier 1 started by hand on `main`; the live workflow turned off until M1 |
| 2026-12-08 | "write the plan as H-15 and renumber the drafts" | This unit's number; personal mode is H-16 and role skills H-17 |
| 2026-12-08T18:17:35Z | "H-15 plan approved as written" | The plan, decision 3 among it: this machine's Python moved to the pins |

## What the full matrix found

Run 48124150099, started by hand on 14c0ac8, the full matrix for the first
time. Recorded as `tier1-48124150099`, 8 of 16 passed.

| jobs | result |
|---|---|
| Linux and Windows, Python 3.10, shards 1 to 4 | success |
| Linux and macOS, Python 3.15.2 (`3.x`), shards 1 to 4 | failure: `AttributeError: module 'ast' has no attribute 'Str'` while pytest loaded the root conftest, before any test |

## The move to pytest 9

`python -m pip install -r requirements-harness.txt` in the Python 3.10.7
that runs the gates: pytest 7.3.1 to 9.2.0, PyYAML 6.0.1 to 6.0.4, and
pytest's own dependencies. pip warned that `openapi-python-client 0.13.4`,
installed in that Python by another project, wants older httpx, pydantic and
typer; none of them is a dependency of pytest, and none was changed.

The four shards under pytest 9.2.0, run in parallel: 984 tests, 981 passed.
The three failures were in `tests/test_self_hosted.py`, the checks of this
repository's own records, and came from the work in progress: the new rule
was added during the run and was not yet in the causal graph, the memory
index or the change log. After `rig regen` and the change-log entry they
pass. **The suite needed no change for pytest 9.**

## The sweep

The hold on GHSA-6w46-j5rx-g56g removed from `rig/supply-chain.json`. The
sweep on the new pins (osv-api, as H-4 approved: the names and versions sent
to OSV.dev): 0 findings across 2 files, 2 package versions; `--check`
passes. The record, `docs/records/supply-chain/sweep-2026-12-08.json`, names
`requirements-harness.txt` by its sha256 with the new pins
(`defbe4552f2c...`), not the versions by name; L3's evidence says so.

## Findings

| # | finding | severity | outcome |
|---|---|---|---|
| 1 | The pinned `pytest==7.3.1` cannot start on Python 3.14 or later (`ast.Str`), so IntelliRig, which declares Python 3.10 and later, was never tested past 3.10, and tier 1's newest-Python jobs could not run | high: the suite proved nothing about the newest Pythons IntelliRig claims | Fixed: `pytest==9.2.0`, `PyYAML==6.0.4`. Test: A2 |
| 2 | The pin carried GHSA-6w46-j5rx-g56g, held because the pin ran only on a single-user Windows machine; it had since gone to GitHub's Linux runners | medium: a hold whose reason no longer held | Fixed: the pin it held is gone, the hold removed, the sweep clean. Test: L3 |
| 3 | A test imported from `conftest` for a second time (2026-11-29; H-14 finding 5). The rule's test then found a third, `core/tests/test_commit_msg.py:12` (`from conftest import CORE`), passing only by the order pytest loads conftest files | medium: a test that can fail in a full run for a reason unrelated to what it tests | Fixed: rule `a-test-never-imports-from-conftest`; `CORE` computed in the file. Test: A1 |

While writing A1's test, its own pattern began with `^\s*`, which also
matches newlines, so it reported the line before a match that followed a
blank line. The planted case caught it; the pattern matches spaces and tabs
only.

## Release run

L2: a fresh clone of 8548fed with the staged change applied and `rig join`:
13 of 14 level-1 gates ok, the plan gate objecting only to L1 and L2.

The release run, under pytest 9.2.0, `rig gates` with the change log staged
and `PYTHONPATH=core`:

```
level 2 (release): 13 of 14 level-1 gates ok; FAIL plan_gate (acceptance still open for L1, local)
tests [1/4] ok   tests [2/4] ok   tests [3/4] ok
tests [4/4] 1 failed, 249 passed
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]
guard lint ok
```

Both failures are L1 itself. L1 was then marked PASS citing this run; the
commit's own hook runs level 2 again with L1 settled.

No wheel is recorded: nothing a project installs changed, and the version
stays 0.12.2 (decision 4).
