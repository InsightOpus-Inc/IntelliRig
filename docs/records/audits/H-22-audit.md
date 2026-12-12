---
librarian:
  class: record
  as_of: "2026-12-12"
---
# H-22: The test suite runs git with a neutral global configuration

**Date:** 2026-12-12
**Scope:** the personal-mode remove test compares with the clone as it was;
the root `conftest.py` runs git with a neutral global configuration; a
failing gate prints and records its exit code; the rule
`a-mode-variable-never-reaches-the-suite` widened to the person's git
configuration; H-21's M1 marked FAIL; 0.17.2, no migration.
**Verdict:** H-22 is complete. A1 to A4 and L1 to L3 pass; findings 3 and 7 are accepted
as built, findings 1 and 8 are deferred as D-H-22-2 and D-H-22-3, and L3 is accepted, in
the owner's words at 2026-12-12T21:23:44Z. M1 (a green tier 1 after the push) is the owner's after the release.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-12 | "yes, re-run the failed jobs" | The failed tier-1 jobs of run 48923476985 were re-run: the remove test failed again, the Windows sweep failure did not repeat |
| 2026-12-12 | "yes go ahead" | This fix is H-22; D-H-13-6 is H-23; the drafts once H-23 and H-24 are H-24 and H-25 |
| 2026-12-12T16:10:30Z | "ok H-22 approved with changes. go ahead" | The plan as reworded after `rig approve` refused the first approval (finding 1), sealed `725107cd44e1`, with D-H-13-6, D-H-19-10, D-H-20-6 and D-H-20-7 left |
| 2026-12-12T21:23:44Z | "findings 3 and 7 accepted as built; 1 and 8 deferred; L3 accepted" | Findings 3 and 7 accepted as built; findings 1 and 8 deferred as D-H-22-2 and D-H-22-3; L3 accepted with D-H-10-5 shown as called, the AGENTS.md and code-graph advisories, the canary WARN and the bench left outside H-22 |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh (rebuilt by `rig regen` before the lookup) | the do-not-repeat lookup at planning | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A3, each also run with its fix removed, and the suite in four shards | |
| `gh run view --log-failed`, `gh run rerun --failed` | available | reading tier 1's failures; re-running the failed jobs, with the owner's word | |

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `Runner._execute` | `Runner.gate` only (first run and its retry) | both calls take the exit code; a flaky run's detail is unchanged, a failed one's starts with `exit <code>: ` | A3, `test_gates.py` |
| `conftest.pytest_configure` | every pytest session in this repository, including each shard a gate starts | the `RIG_` clearing (H-21) and the neutral git configuration run together, before any test | A2, A3 of H-21 |

## Documentation sweep

Each living document the change touches, and each document
`release.docs_describe` maps to a changed file, read against 0.17.2.

| document | result |
|---|---|
| CONTRIBUTING.md | updated |
| spec/gates.md | updated |
| README.md | current |
| docs/history/change-log.md | updated |

Result: 3 updated, 0 deferred

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rig approve` refused the owner's first approval (2026-12-12T15:48:38Z): the plan's text named the H-20 test as `A26`, which the approval check reads as an acceptance row of this plan. `plan_gate --status` and `acceptance_table --check` had both passed before the plan was presented; neither runs that check (`plan_gate.acceptance_ref_problems`), so a plan can pass both and be refused at approval | process | the four mentions were reworded without changing a decision or a row, the check run directly (no problem), and the owner approved the reworded plan; deferred as D-H-22-2 in the owner's words (2026-12-12T21:23:44Z): `plan_gate --status` runs every check `rig approve` runs |
| 2 | The guard refused a heredoc carrying `\n` that was to edit `tests/test_remove.py`; nothing was written, and the edit was made with the file tool | process | no strike: nothing was written, as with H-20's finding 51 and H-21's finding 8 |
| 3 | Decision 4 says the rule's enforcement gains A2's test beside A1's; a rule's `enforcement.ref` names one test (`compiler.py:217-226`) | low | the ref stays on A1's test of H-21; the rule's text names A2's test under "How to apply"; accepted as built by the owner (2026-12-12T21:23:44Z) |
| 4 | With the neutral configuration in place, the old remove test fails on this machine with the assertion tier 1 showed (`'?? .claude/settings.local.json' == ''`): the configuration reproduces CI | info | evidence for A1 and A2 |
| 5 | Each fix was checked by removing it: the remove test fails when `rig remove` leaves the exclude block; A2 fails without `GIT_CONFIG_GLOBAL` set; A3 and the updated failure test fail without the exit code | info | evidence for A1 to A3; every file restored from its backup |
| 6 | `core/tests/test_gates.py::test_every_gate_runs_even_after_a_failure` asserted a failing gate's detail as `reason: broken`; it moves with decision 3 to `exit 3: reason: broken`, searched for before the change (`an-asserted-line-moves-with-its-test`). Status only displays a detail, so no reader of it parses the old form | info | changed in this unit |
| 7 | The first release run (L1, 2026-12-12T16:19:56Z) failed nine tests in four shards. `rig gates --ci` judges with every `GIT_CONFIG_*` variable removed (`gates.COMMIT_PREFIXES`, meant for a hook's `git -c` bindings), so a judgment inside a test read the owner's own global configuration while the test around it read the neutral one: a fixture's plan approval recorded under the neutral identity was refused by the judged plan gate (`test_ci.py`: four tests; scenarios m02, m09, m13), and `test_self_hosted`'s plan gate on this repository saw the neutral identity instead of the owner's approval | process | fixed within decision 2: the neutral configuration keeps the person's git name and email (a neutral pair when they have none) and nothing else of theirs; an identity hides no failure. The nine tests then pass but the self-hosted plan gate's refusal while L rows are open, as in every unit (2026-12-12, 22 tests); the identity accepted as built by the owner (2026-12-12T21:23:44Z) |
| 8 | The judgment dropping `GIT_CONFIG_GLOBAL`, `GIT_CONFIG_SYSTEM` and `GIT_CONFIG_NOSYSTEM`, which name where git reads its configuration and bind nothing to a commit, means `rig gates --ci` on a machine that sets them judges with another configuration than the person's git uses | low | deferred as D-H-22-3 in the owner's words (2026-12-12T21:23:44Z): the judgment keeps the variables that locate git's configuration and drops only a hook's bindings |
| 9 | A2's probe ran in shard 3 with `RIG_SHARD=3/4` inherited, and was deselected (pytest exit 5) | low | fixed: A2 starts the probe with `RIG_SHARD=1/1`, as A3 of H-21 does |
| 10 | The guard refused a second heredoc carrying `\n`, to edit `conftest.py`; nothing was written, and the edit was made with the file tool | process | no strike, as finding 2 |

## The H-21 post-release check (decision 5)

H-21's M1 is marked FAIL: the push of 2026-12-12 landed and the pre-push
check passed H-20 and H-21, but tier 1 (run 48923476985) failed three of
eight jobs, two failures the plan's context reads. This unit's M1 is the
green tier 1.

## Release run (L1)

2026-12-12T16:19:56Z, over the staged change with the drafts held out: every gate ok but the plan gate (L1 to L3 open, as before every commit) and the four test shards: nine tests failed on the identity the judgment and the suite disagreed on (finding 7) and A2's probe deselected by an inherited shard (finding 9). Both fixed; the failed tests pass (2026-12-12); the release run runs again. 2026-12-12T16:57:50Z, the second run over the staged change (21 files), drafts held out: every gate ok but the plan gate (L1 to L3 open, as before every commit), and in the four shards one failure, `test_self_hosted`'s run of that same plan gate; shards 1 to 3 passed whole.

## Fresh clone (L2)

2026-12-12T17:21:42Z, a fresh clone of 5dbc8e1 with the staged change applied (21 files): `rig join` exited 0 with its two known advisories (AGENTS.md and the memory index; no code-graph server). The release run: every gate ok but the plan gate (L2 and L3 open, as before every commit), and in the four shards one failure, `test_self_hosted`'s run of that same plan gate; shards 1 to 3 passed whole.

## Status and health after the last change (L3)

Run after the last change: `memory --health` passes every check but the WARN that no canaries
are named (M2). `status` shows the setup advisories (the AGENTS.md memory index; no code-graph
server), the stored results of the last release run (the plan gate's refusal while L rows were
open, and `test_self_hosted`'s run of it, both now carrying `exit 1:`), D-H-10-5 shown as called,
and the bench. None is caused by H-22 but the stored refusal, which the commit clears. Accepted
by the owner (2026-12-12T21:23:44Z): "findings 3 and 7 accepted as built; 1 and 8 deferred; L3 accepted".

## Deferrals recorded on the change-log entry

- D-H-22-1: the Windows-only sweep gate failure, unblocked by a failure whose
  record carries its exit code.
- D-H-22-2: `plan_gate --status` runs every check `rig approve` runs (finding 1).
- D-H-22-3: `rig gates --ci` keeps the variables that locate git's configuration (finding 8).

### Do-not-repeat lookup

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-12T16:57:35Z, over 21 paths changed since `5dbc8e152165`, the last commit that changed a log.

```
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
conftest.py:
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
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
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/gates.py:
  [OPEN ] D-H-13-6 blocked_by:owner cat:harness (declared 2026-12-07)
  [OPEN ] D-H-19-10 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-6 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-7 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-1 blocked_by:owner cat:harness (declared 2026-12-12)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as core/rig/gates.py)
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin (as core/rig/gates.py)
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once (as core/rig/gates.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/gates.py)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_gates.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-22-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-21-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-22-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-22-runbook.md (created): none (no entry, open deferral or rule has touched this file)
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/memory.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-mode-variable-never-reaches-the-suite.md:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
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
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_remove.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
tests/test_suite_environment.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-layout-change-ships-its-migration` | Does not apply: nothing a project holds moves or changes shape; 0.17.2 ships no migration (decision 6) |
| `a-mode-variable-never-reaches-the-suite` | Its third occurrence: widened to the person's git configuration (decision 4); the root conftest sets a neutral `GIT_CONFIG_GLOBAL`; A2 holds it, A1 of H-21 stays its enforcement (finding 3) |
| `harness-surface-is-declared` | No file on the surface changes: `conftest.py`, `gates.py` and the tests are not on it |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | `acceptance_table --check` and `plan_gate --status` passed before the plan was presented, yet `rig approve` refused it on a check neither runs (finding 1); the plan was reworded, that check run directly, and approved again |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Code, tests, the rule and this record written with the file tools; the one heredoc carrying `\n` was refused by the guard before it wrote anything (finding 2) |
| `an-asserted-line-moves-with-its-test` | Searched the tests for a failing gate's recorded detail and printed lines before decision 3: `test_every_gate_runs_even_after_a_failure` moved with it (finding 6); the status tests build their records directly; no test quotes the changed lines of `CONTRIBUTING.md` or `spec/gates.md` |
| `never-truncate-a-gate` | Every gate, test run and push in this unit kept its whole output |
| `the-catalog-is-rebuilt-after-the-last-edit` | `librarian --write` runs after the last document edit, acceptance marks and audit lines included, before each release run |
| `the-documents-are-swept-at-the-end-of-every-unit` | Swept: `CONTRIBUTING.md` and `spec/gates.md` updated, `README.md` current (its counts unchanged), recorded above |
| `the-rig-checks-itself-before-green` | L3: status and `memory --health` after the last change |
<!-- lookup:auto:end -->
