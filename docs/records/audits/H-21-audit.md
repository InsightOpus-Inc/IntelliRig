---
librarian:
  class: record
  as_of: "2026-12-11"
---
# H-21: IntelliRig's own mode variables never reach a test suite

**Date:** 2026-12-11
**Scope:** a level-2 run that is not an IntelliRig tool starts without
`RIG_CI`, `RIG_JUDGED_AUTHOR` and the release's force variable; this
repository's suite clears every `RIG_` variable but `RIG_SHARD`; the rule
`a-mode-variable-never-reaches-the-suite`; the strike on
`never-truncate-a-gate`; 0.17.1, no migration.
**Verdict:** ready to release. A1 to A4 and L1 to L4 pass; findings 5, 7 and 9
accepted by the owner (2026-12-12T01:08:00Z); M1 follows the push.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-11 | "it is ok for now. just wanted to know what was going on." | The pre-push check re-running a change the local test-run log already records as passed is left as built, with no deferral |
| 2026-12-11 | "yes, write the small H-21 plan" | This fix is H-21; D-H-13-6 is H-22; the drafts once H-21 and H-22 are H-23 and H-24 |
| 2026-12-12T01:08:00Z | "accept findings. accept l3." | Findings 5, 7 and 9 accepted (the two strikes and the rule the plan does not name); L3 accepted with D-H-10-5 shown as called, the AGENTS.md and code-graph advisories, the canary WARN (M2) and the bench left outside H-21 |
| 2026-12-11T22:09:35Z | "H-21 plan approved as written" | The plan (sealed `c85c5206a672`), with D-H-13-6, D-H-19-10, D-H-20-6, D-H-20-7 and D-H-20-9 left |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh (rebuilt by `rig regen` before the lookup) | the do-not-repeat lookup at planning | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A3, each also run with its fix removed, and the suite in four shards | |

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `gates._run` | `Runner._execute` (every gate and level-2 run), `Runner.blocked` (a run's `requires` checks), `Runner.level2` (a run's `runtime_cmd`) | only `_execute` starts detached runs, and it passes the mode variables; `blocked` and `runtime_cmd` run attached, keeping the hook's environment as before | read; A1 |
| `ci.judge` | `judge_range`, from `rig gates --ci` and `pre_push` | both reach the gates through the same subprocess and environment | A2 |

## Documentation sweep

Each living document the change touches, and each document
`release.docs_describe` maps to a changed file, read against 0.17.1.

| document | result |
|---|---|
| CONTRIBUTING.md | current |
| spec/gates.md | updated |
| docs/history/change-log.md | updated |
| README.md | updated (first listed `current`, wrongly: finding 5) |

Result: 3 updated, 0 deferred

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The pre-push check H-20 built refused the push of H-20: `rig gates --ci` sets `RIG_CI` and `RIG_JUDGED_AUTHOR` for the gates it judges with, the commit is a release, and the gates started the suite with them. Eight tests failed that the commit's own release run passed (`test_a_trailer_the_hooks_add_joins_the_sign_off_and_never_pushes_it_out`, `test_exit_code_and_fix_line`, `test_a_commit_without_the_release_run_is_a_checkpoint_and_a_tested_one_is_found_by_its_hash`, `test_verify_names_what_is_missing`, `test_a_harness_change_runs_the_harness_level`, `test_a_projects_own_gate_runs_locally_only_once_it_is_on_the_default_branch`, `test_no_servers_declared_is_not_a_failure`, `test_verify_reports_a_local_layer_not_in_force`) | bug | fixed: decisions 1 and 2, A1 to A3; the rule compiled at the second occurrence |
| 2 | The agent piped the push through `tail -3`; the lines naming the failing tests were cut, and the commit was judged again, about twenty minutes, to read them | process | a strike on `never-truncate-a-gate`, recorded in its overlay and as `pattern:` on the entry |
| 3 | A2 first asserted the release level from the judgment's output, which prints a passing commit's gates not at all; the probe now leaves a marker outside the worktree, and the test fails with decision 1 removed | test | fixed |
| 4 | Each of A1 to A3 was run with its fix removed (the drop list emptied in `gates._run`; the clearing in `conftest.py` replaced by `pass`) and failed, then passed with the fix restored | verification | recorded |
| 5 | The sweep listed `README.md` as `current`, though `release.docs_describe` maps it to `rules/local/*` and this unit adds a local rule and an overlay: the README's counts (three rules of its own, ten overlays) were stale, and A57 failed in the first release run. H-20's finding 56 was the same count, missed the same way | process | fixed: the README says four rules and twelve overlays; a strike on `the-documents-are-swept-at-the-end-of-every-unit`, recorded in an overlay (the twelfth) and as `pattern:` on the entry; accepted by the owner (2026-12-12T01:08:00Z) |
| 6 | The first release run's plan gate refused: the overlay on `never-truncate-a-gate` changed that rule's text after the recall refresh had served it | process | the refresh run again after the last rule change; the gate worked as designed |
| 7 | The second release run (2026-12-11T23:19:09Z) failed the librarian gate and three self-hosted tests: the agent marked L4 in the plan after rebuilding the document catalog, and started the run on the stale catalog. H-20's first release run failed the same way the same day, after an audit edit made during the run | process | the second occurrence compiles `the-catalog-is-rebuilt-after-the-last-edit` in `rules/local/` (gate: `librarian --check`), tagged `pattern:` on the entry; the README counts five rules of its own; accepted by the owner (2026-12-12T01:08:00Z) |
| 8 | The guard refused two of the agent's heredocs carrying an escape while this unit was built; each was rewritten with the file tool before anything was written | guard caught | no strike: nothing was written through them (as H-20's finding 51) |
| 9 | The fresh-clone run (L2, 2026-12-11T23:46:55Z) failed `core/tests/test_graph_server.py::test_rule_tools`, which asserts how many rules a gate enforces: `the-catalog-is-rebuilt-after-the-last-edit` (finding 7) is enforced by a gate, and the agent added it without searching the tests for that count. H-20 had to move the same count | process | fixed: the test counts six; a strike on `an-asserted-line-moves-with-its-test`, recorded in an overlay (the thirteenth) and as `pattern:` on the entry; A57's number words reach twenty; accepted by the owner (2026-12-12T01:08:00Z) |

## Release run (L1)

First run, 2026-12-11T22:20:01Z over the staged change (drafts held out):
every gate ok but the plan gate (finding 6) and two test shards, one failure
each: A57 (finding 5) and the self-hosted plan-gate test, the same refusal.
Its line stays in the test-run log. Second run, 2026-12-11T23:19:09Z: every gate ok but the plan gate (L1 to L3 open, as before every commit) and the librarian gate, and two shards with the failures that follow from those two (`test_every_commit_gate_passes_on_this_repository` for `librarian --check` and `plan_gate`, and the self-hosted catalog test); shards 1 and 3 passed whole (finding 7). Every test that does not read the catalog or the open rows passed.

## Fresh clone (L2)

2026-12-11T23:46:55Z, a fresh clone of b895eea with the staged change applied (23 files): `rig join` exited 0 with its two known advisories (AGENTS.md and the memory index; no code-graph server). The release run: every gate ok but the plan gate (L2 and L3 open, as before every commit) and two shards, one failure each: `test_rule_tools` (finding 9, fixed) and the self-hosted plan-gate test, the same refusal; shards 2 and 3 passed whole. After the fix, the two test files that count rules (`core/tests/test_graph_server.py`, `tests/test_docs_sweep.py`) pass; the commit's release run runs the whole suite again.

## Status and health after the last change (L3)

2026-12-12, after the last change: `memory --health` passes every check but the WARN that no canaries are named (M2). Status: results stored from runs before the last fixes (the plan gate refusing on open L rows, shard 2's `test_rule_tools` failure, finding 9, and a stale catalog, rebuilt as the last step before the commit) clear with the commit; not caused by H-21: D-H-10-5 shown as called, the AGENTS.md and code-graph advisories, the bench. Accepted by the owner: "accept findings. accept l3." (2026-12-12T01:08:00Z).

## The H-20 commit judged with this change (L4)

With the fix in the working tree, `python -m intellirig.gates --ci e35b0a5..b895eea`, its whole output kept: "commit b895eeae2407 H-20: ... (0.17.0): passes", "every commit passes", exit 0. The judgment the pre-push hook refused now passes.

## Deferrals recorded on the change-log entry

None.

### Do-not-repeat lookup

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-12T00:13:57Z, over 26 paths changed since `b895eeae2407`, the last commit that changed a log.

```
README.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
conftest.py:
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as core/rig/gates.py)
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin (as core/rig/gates.py)
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once (as core/rig/gates.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/gates.py)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_graph_server.py:
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-21-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-21-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-21-runbook.md (created): none (no entry, open deferral or rule has touched this file)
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
rules/local/a-mode-variable-never-reaches-the-suite.md (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
rules/local/overlays/an-asserted-line-moves-with-its-test.md (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
rules/local/overlays/never-truncate-a-gate.md (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
rules/local/overlays/the-documents-are-swept-at-the-end-of-every-unit.md (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
rules/local/the-catalog-is-rebuilt-after-the-last-edit.md (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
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
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_ci.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
tests/test_docs_sweep.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
tests/test_suite_environment.py (created):
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [RULE ] a-mode-variable-never-reaches-the-suite (2 strikes, test): A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures 
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (1 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (2 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (1 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-mode-variable-never-reaches-the-suite` | Born in this unit at its second occurrence (decision 3); decisions 1 and 2 apply it, A1 to A3 hold it |
| `an-asserted-line-moves-with-its-test` | Struck in this unit (finding 9). Then searched every test for an asserted count of rules or overlays: only `core/tests/test_graph_server.py` (gate-enforced count, line 96) and `tests/test_docs_sweep.py` (README counts) assert one that this unit moves; both were changed with it and pass. The others compute their counts from the folders |
| `harness-surface-is-declared` | No file on the surface changes: `conftest.py`, `gates.py`, the tests and the rules are not harness surface |
| `never-truncate-a-gate` | Struck in this unit (finding 2). Every gate, test and judgment since has been run with its whole output kept in a file and read in full; L4 keeps the judgment's output whole |
| `the-catalog-is-rebuilt-after-the-last-edit` | Born in this unit at its second occurrence (finding 7). From then on: every row marked and every audit line written, then `regen` and `librarian --write`, staged, as the last step before L2 and before the commit |
| `the-documents-are-swept-at-the-end-of-every-unit` | Struck in this unit (finding 5): the README was listed `current` without its counts checked. The sweep was then done again, each document the map names read against what this change adds: `README.md` and `spec/gates.md` updated, `CONTRIBUTING.md` current |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | The plan was checked with `acceptance_table --check` (9 rows) and `plan_gate --status` before it was presented; its five leave rows one id per row |
| `the-rig-checks-itself-before-green` | L3: `python core/intellirig status` and `memory --health` after the last change and the last manual step |
| `write-escapes-with-the-file-tool-not-a-heredoc` | The code, tests, rule, overlay and records were written with the file tools or script files; the one test appended through a shell heredoc (A1's two tests) holds no backslash escape |
| `a-layout-change-ships-its-migration` | Nothing a project holds moves or changes shape: 0.17.1 ships no migration (decision 5) |
<!-- lookup:auto:end -->
