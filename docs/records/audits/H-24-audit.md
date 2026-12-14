---
librarian:
  class: record
  as_of: "2026-12-13"
---
# H-24: The story counts what was learned, the sweep gate stops loading the network, the Windows crash is measured, and a checkpoint never reaches the default branch

**Date:** 2026-12-13
**Scope:** `rig story`'s rule history across a move to the seeds; the sweep
gate's network imports; the Windows crash diagnosis workflow; the pre-push
check's refusal of a checkpoint bound for the default branch; three deferral
records' `files:`; 0.18.1, no migration.
**Verdict:** PASS for commit: A1 to A7 and L1 to L3 pass, every finding is
fixed, accepted or deferred by the owner; M1 to M3 follow the push.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-13T14:37:49Z | "defer it as D-H-23-1; story fix is H-24" | The `rig story` fix, D-H-19-14, is this unit |
| 2026-12-13T17:10:02Z | "I am ok to accept it as a flaky test for this run, but need to investigate why this test had access violation" | The crash is investigated, not hidden |
| 2026-12-13T18:09:04Z | "fold D-H-22-1 into H-24 and write the plan" | D-H-22-1 is taken here |
| 2026-12-13T18:28:14Z | "H-24 plan approved as written" | The plan, sealed `e863b7d8b76d`, taking D-H-19-14 and D-H-22-1, the other deferrals on the path left |
| 2026-12-13T23:07:34Z | "findings 1, 2 and 8 accepted as built; 3 add now; 9 deferred as D-H-24-2; L3 accepted" | Findings 1, 2 and 8 accepted as built; finding 3 fixed in this unit; finding 9 recorded as D-H-24-2; L3 accepted |
| 2026-12-14T18:37:50Z | "keep D-H-22-1 closed, commit the M2 record and push" | M2 found no cause; D-H-22-1 stays closed (decision 4) |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh (rebuilt by `rig regen` before the lookup) | the do-not-repeat lookup at planning | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A7; A1 to A4 and A6 also run with their fixes removed | |
| `gh run view`, the GitHub jobs API | available | reading both occurrences of the crash, attempt by attempt | |

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `story.rule_history` | `story.collect` only | one function reads a rule's life for the summary, the page and the JSON, so they cannot disagree | A1 to A3 |
| `ci.judge_range` | `rig gates --ci` (the workflow passes `--landing` for a push), `ci.pre_push` | both now refuse a checkpoint reaching the default branch; neither else changes | A6, and the existing CI tests |

## Documentation sweep

Each living document the change touches, and each document
`release.docs_describe` maps to a changed file, read against 0.18.1.

| document | result |
|---|---|
| spec/gates.md | updated |
| spec/self-evaluation.md | updated |
| spec/teams.md | current |
| CONTRIBUTING.md | updated |
| README.md | current |
| BOOTSTRAP.md | current |
| docs/history/change-log.md | updated |

Result: 4 updated, 0 deferred

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | Decision 4 lists loops A to F. The diagnosis also runs loop D2: the gate's `--check` with `urllib.request` loaded first, the code as it was before decision 3. Without it, the run on the runner tests only the fixed gate and cannot show whether the network import was the trigger. | info | accepted as built (owner, 2026-12-13T23:07:34Z) |
| 2 | Decision 4 names the workflow; the loops are in a script beside it, `.github/diagnose/windows_crash.py`, which the workflow runs, so they can be read and tested (A7 reads it). | info | accepted as built (owner, 2026-12-13T23:07:34Z) |
| 3 | `rig testmap core/intellirig/ci.py` names only `tests/test_test_runs.py`: `tests/test_ci.py` runs the module as `rig gates --ci` and never names it, so an ordinary commit changing `ci.py` would not select the CI tests. A release runs them all, so this unit is covered; the map lacks an entry. | low | fixed: `core/intellirig/ci.py: tests/test_ci.py` added to `tests.map` in `rig.config.json` (owner, 2026-12-13T23:07:34Z); `rig testmap core/intellirig/ci.py` now names `tests/test_ci.py` |
| 4 | Smoke-running the diagnosis script locally found two faults before it ever reached GitHub: the workflow's `PYTHONPATH: core` is relative, so every process the script started inside the scratch project failed to import IntelliRig; and `rig init` exits 1 there, as it does in the failing test, because the runner has no OSV-Scanner. Fixed: the script passes an absolute path to every process; the exit is expected and says so. | info | fixed |
| 5 | A3's first version counted `kind:` lines from the `relates:` entries as well as from `enforcement`, and found 12 checks where the history holds 9. Fixed: the test parses each version with the rule parser. | info | fixed |
| 6 | Two test runs were started writing to the same output file; the second overwrote the first's lines. The first run's verdict was read from its exit code, and every run was repeated with its own file. | info | no strike: nothing was cut and no verdict was misread |
| 7 | The guard refused two heredocs carrying an escape (`\"`, `\n`); nothing was written through them, and both were written with the file tools. | info | no strike, as in H-20 to H-23 |
| 8 | The first L1 run failed seven matrix scenarios (m02, m03, m04, m07, m09, m12, m13): each pushes a commit the hooks marked a checkpoint (approving the plan, or an ordinary commit) to `main` and expected the push to pass. Decision 5 refuses it, as the server already did: the workflow `rig init` installs runs `rig gates --ci --landing` on a push to the default branch, which the local backend never runs. Fixed in `tests/scenarios/pairwise.py`: such a push now expects a refusal naming `checkpoint`; `matrix.json` regenerated (`pairwise.py --write`); 13 of 13 matrix scenarios and the matrix checks pass (18 passed). The plan did not name these files. | medium | accepted as built (owner, 2026-12-13T23:07:34Z) |
| 9 | Scenario m08 shows that a commit made with `--no-verify` carries no `Rig-Tested: no (checkpoint)` line, because the commit-msg hook adds it; neither the pre-push hook nor the server's `--landing` check then sees a checkpoint, and the untested commit lands. Not caused by H-24 (H-20's design). | medium | deferred as D-H-24-2 (owner, 2026-12-13T23:07:34Z) |

## Release run (L1)

First run (2026-12-13T19:18:01Z, `release-f1a4b0780a63`): failed. The plan gate's refusal while L1 to L3 are open and the self-hosted test that runs it (expected), and seven matrix scenarios (finding 8, fixed).

Second run (2026-12-13T19:51:05Z, `release-91f89a124f97`, the lookup rewritten over the 25 changed paths and the catalog rebuilt last): every gate and every shard passes but the plan gate, refusing while L1 to L3 are open, and the self-hosted test that runs it. L1 passes.

## Fresh clone (L2)

A fresh clone of 38432df with the 23 staged files applied and staged; `rig join` exit 0, with the two advisories (`AGENTS.md` and the code-graph server). The release run (2026-12-13T20:15:15Z, `release-c133b0c0f2cc`, no untracked file): every gate and every shard passes but the plan gate, refusing while L2 and L3 are open, and the self-hosted test that runs it. L2 passes.

## Status and health after the last change (L3)

Run 2026-12-13 after the last change, before the test-map line of finding 3 (a config line, read again below):
- `memory --health`: every check passes but check 5, a WARN: no canaries are named. Left outside H-24 (owner, L3 accepted).
- `python core/intellirig status`, exit 0. It no longer names D-H-10-1, D-H-16-2 or D-H-22-1 as naming a file outside `files:` (decision 6). What it still shows:
  - the stored results of the release runs: the plan gate refused while L1 to L3 were open, and the self-hosted test that runs it; both clear with L3 marked;
  - the plan not closed, no log entry citing it; clears at the commit;
  - D-H-10-5 shown as called (its consent is the 2026-12-01 ruling), the `AGENTS.md` and code-graph advisories, and the bench: all as before this unit, left outside H-24.
- After finding 3's line: `rig testmap core/intellirig/ci.py` names `tests/test_ci.py`; the config parses.

Owner, 2026-12-13T23:07:34Z: "findings 1, 2 and 8 accepted as built; 3 add now; 9 deferred as D-H-24-2; L3 accepted".

## The diagnosis on the runner (M2)

Run 49354608949, `diagnose-windows` on 0a13c55, started by hand on the
owner's word, 2026-12-14T17:59:46Z to 18:29:50Z, conclusion success. The
runner: Python 3.10.11 on win32, 2 processors, 8186 MiB of memory, 5614 MiB
free at the start (commit limit 10106 MiB, 7828 MiB free).

| loop | what ran | runs | non-zero exits | free memory after (MiB) |
|---|---|---|---|---|
| A | `python -c "pass"` | 500 | 0 | 5609 |
| B | `import ssl` | 500 | 0 | 5621 |
| C | `import urllib.request` | 500 | 0 | 5640 |
| D | sweep gate `--check`, this commit's code | 300 | 0 | 5796 |
| D2 | sweep gate `--check` with the network loaded first (the code before decision 3) | 300 | 0 | 5833 |
| E | the failing test alone | 20 | 0 | 5905 |
| F | shard 2/4 once (320 passed in 16 min 31 s) | 1 | 0, no line naming exit 3221225477 | lowest 5471 (commit free 7306), at 18:27:12 |

The project for loops D and D2 was set up with `rig init` exiting 1, as
expected (finding 4: the runner has no OSV-Scanner).

What it shows:
- **Memory starvation is not the cause on this run.** Free memory never fell
  below 5471 MiB of 8186 MiB, also while shard 2/4 ran: two thirds of the
  machine stayed free.
- **The crash did not occur once in 2121 process runs**, including 300 runs of
  the gate as it was before decision 3 (D2) and 20 runs of the failing test.
  The unload-at-shutdown cause is therefore neither confirmed nor ruled out:
  the crash is rarer than this run could catch (2 occurrences in the tier-1
  runs on record, each once in a shard of several hundred tests).
- Decision 3 stays the fix; it removes the network libraries from the gate's
  path whatever the cause.

Owner, 2026-12-14T18:37:50Z: "keep D-H-22-1 closed, commit the M2 record and
push". D-H-22-1 stays closed by this unit; a crash in a later run is recorded
as a new occurrence against it.

## Deferrals recorded on the change-log entry

- D-H-24-1: a release run started by `git commit --amend` records its change
  against the commit being replaced, not the real parent (decision 7).
- D-H-24-2: a commit made with `--no-verify` carries no checkpoint line and
  is not seen as untested; a commit is a checkpoint unless the test-run log
  holds a passing release run over its change (finding 9).

### Do-not-repeat lookup

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-13T23:08:48Z, over 26 paths changed since `248287cfacf9`, the last commit that changed a log.

```
.github/diagnose/windows_crash.py (created):
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
.github/workflows/diagnose-windows.yml (created):
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/__init__.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/ci.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-3 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
core/intellirig/packs/supply_chain/sweep.py:
  [OPEN ] D-H-4-5 blocked_by:owner cat:fix_tested (declared 2026-11-30) (as packs/supply-chain/rig_supply_chain/sweep.py)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as packs/supply-chain/rig_supply_chain/sweep.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
core/intellirig/story.py:
  [OPEN ] D-H-12-5 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-13-3 blocked_by:owner cat:harness (declared 2026-12-07)
  [OPEN ] D-H-4-1 blocked_by:owner cat:fix_visual (declared 2026-11-30) (as core/rig/story.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as core/rig/story.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_story.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-24-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-23-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-24-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-24-runbook.md (created): none (no entry, open deferral or rule has touched this file)
packs/supply-chain/tests/test_sweep.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
rig.config.example.json:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig.config.json:
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-11-30 owner: H-2: Code changes in this repository need a plan the owner approved
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/seed.json:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/gates.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
tests/scenarios/matrix.json:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/scenarios/pairwise.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_ci.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
tests/test_diagnose_windows.py (created):
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-layout-change-ships-its-migration` | No file a project holds moves and no config key is added (decision 8); no migration |
| `a-mode-variable-never-reaches-the-suite` | The diagnosis script sets no IntelliRig mode variable; its shard run sets only `RIG_SHARD`, which the suite keeps |
| `consult-the-operations-manual-first` | Every gate run here is started as the hook starts it, `PYTHONPATH=core python -m intellirig.gates` |
| `harness-surface-is-declared` | No agent setting, hook or server registration changes; the new workflow is this repository's CI |
| `never-truncate-a-gate` | Every test run's whole output went to its own file and was read whole (finding 6 records the one shared file) |
| `the-catalog-is-rebuilt-after-the-last-edit` | `librarian --write` runs after the last document edit, row marks and audit lines included, before L1 and the commit |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | Before the owner ruled: `acceptance_table --check`, `plan_gate --status`, and the approval's path-row and acceptance-reference checks run without approving |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Code, tests, the workflow and these records were written with the file tools; the two heredocs the guard refused wrote nothing (finding 7) |
| `an-asserted-line-moves-with-its-test` | The story's summary line is asserted in `core/tests/test_story.py`, kept and extended; the pre-push output asserted in `tests/test_ci.py` is unchanged; `tests/test_docs_sweep.py` counts no rule this unit adds |
| `the-documents-are-swept-at-the-end-of-every-unit` | The sweep above: `spec/gates.md`, `spec/self-evaluation.md` and `CONTRIBUTING.md` updated, `spec/teams.md`, README and BOOTSTRAP read and current |
| `the-rig-checks-itself-before-green` | L3: `status` and `memory --health` after the last change |
<!-- lookup:auto:end -->
