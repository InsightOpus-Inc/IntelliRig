---
librarian:
  class: record
  as_of: "2026-12-24"
---
# H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit to name, and the script check's time test allows for the clock's rounding: audit

**Date:** 2026-12-24
**Scope:** `docs/records/plans/H-36-plan.md`, approved 2026-12-24T16:47:56Z.
**Verdict:** code complete; A1, A2, L1 and L2 below; A3, P1 and P2 come after the push.

## The owner's rulings during the unit

- 2026-12-24T16:27:37Z: "yes, draft H-36 and resequence the drafts". The drafts moved up one: H-36 to H-37, H-37 to
  H-38. Each got its name, its title and a renumbering line; nothing else in them changed. They are untracked.
- 2026-12-24T16:32:05Z: "make sure we dont make commit mistakes like last time due to doc sweeps or force pushes due
  to other issues" and "follow proper steps before commit". Plan, decision 2 and section F.
- 2026-12-24T16:35:34Z: "changed model for thorough review of H-36. go ahead". Read as the word to review, not as
  an approval; the first draft was not put to a ruling again until the review was done.
- 2026-12-24T16:43:17Z: "yes, run the probe session". One session on the owner's Claude login (below).
- 2026-12-24T16:47:56Z: "H-36 plan approved as written". Sealed to `cd5d62600248`; D-H-13-1, D-H-26-1 and D-H-29-8
  left. Recorded in the main tree, where `rig approve` finds the session's transcript, and the sealed plan copied
  into the worktree.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| `causal_graph --check` | current (76 entries, 172 deferrals, 122 rules, 394 edges), 2026-12-24 | freshness before the lookup | |
| `causal_graph --query-files` | ran | the plan-time do-not-repeat lookup, 8 paths | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh` 2.83.1, logged in as the owner | available | read-only: the tier-1 run on `main`, its failed shard's log | |
| Claude Code's documentation, through an agent that reads it | available | what `--max-turns` limits and what a stopped session's result holds | |
| Claude Code 2.1.340, the owner's login | available, on the owner's word | one probe session | |
| `tests/isolated/run.py` container and sandbox | available (image `rig-isolated:1`, Docker 29.10.1, `wsb`) | L1 | |

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-24.json`, 2026-12-24T16:48:08Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 2 lockfiles, 3 package versions,
no finding. One line of `core/requirements.txt` is a range and has no version to look up, as before. Run after the
approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-24T18:10:39Z, over 13 paths changed since `4afb3754e50d`, the last commit that changed a log.

```
CONTRIBUTING.md:
  [OPEN ] D-H-29-8 blocked_by:owner cat:harness (declared 2026-12-19)
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_script_check.py:
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-36-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-36-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-36-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-24.json (created):
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/agent_backend.py:
  [OPEN ] D-H-13-1 blocked_by:owner cat:ops (declared 2026-12-07)
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/agent_scenarios.json:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/test_agent_offline.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-change-the-guard-judges-by-leaves-every-repair-open` | read: not applicable because nothing the session guard reads to decide changes: its code, the config, the surface and this repository's settings are as they were; the changed files are tier 3's runner, its scenarios and two test modules |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | `core/tests/test_script_check.py` is a test module of the script check, so after the change it passed in the container and in Windows Sandbox before it ran on this machine (L1), and only then here (A2) |
| `a-layout-change-ships-its-migration` | read: not applicable because nothing a project installs or holds changes; `CONTRIBUTING.md` gains one sentence about this repository's own tier 3 |
| `a-mode-variable-never-reaches-the-suite` | the test runs set only `PYTHONPATH` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD`; the new tests start no process of their own and read no variable, and the probe session had the credential variables removed |
| `a-one-off-script-is-a-file` | the helpers of the build (the row marks, this table, the audit's later sections) were written to files in the scratchpad with the file tool and run; during the review one read-only query was passed inline and one edit script was written through a heredoc (finding 6) |
| `a-records-commit-is-a-tested-commit` | this commit stages the change log, so it is a release run; the overdue oracle finding D-H-24-1 is put to the owner before the run starts, as for H-32 to H-35 |
| `a-requirement-added-after-approval-is-an-amendment` | the review's findings changed the plan before the owner ruled, so the approved text holds them; nothing arrived after the approval, and decision 2 sends a fault found after the commit to a unit of its own |
| `an-asserted-line-moves-with-its-test` | the tests were searched for the lines that change: the two bounds in `test_script_check.py` are the test itself; no test asserts `CONTRIBUTING.md`'s tier-3 sentences or a13's prompt word for word; the test that reads a13's steps and the caps changes in this commit with the scenarios |
| `consult-the-operations-manual-first` | the isolated runs, the commit, the release run and the pull request follow `CONTRIBUTING.md` ("Work on the script check runs first where nothing can be lost", "Working under the harness"); the tier-3 run is the owner's, by the runbook |
| `derive-conventions-from-the-corpus` | plan, audit, runbook and change-log entry follow H-32's and H-35's; the new tests use the file's own `Recorded` backend and `stream` helper, and the new scenario step is a12's `approve_plan` |
| `harness-surface-is-declared` | read: not applicable because no settings file, hook or server registration changes; the test-run ledger is written only by `tests/live/run_log.py`, in the main tree, and is not in this commit |
| `never-truncate-a-gate` | test runs and section F's checks were run whole and read; twice while drafting a check was read through a filter, and both ran whole afterwards (finding 7) |
| `normalise-before-converting-a-fixture` | the scenarios are compared after `json.loads`; the stopped stream is built as events and serialised by the file's `stream` helper, as the other streams are; the time test now rounds before it compares |
| `plan-vetted-against-the-codebase` | the first draft was not: it named a cause the code did not have. The review read `agent_backend.py`'s comparison, every reader of the session record and both runs' transcripts, and the plan's line references were corrected before the owner ruled (finding 5) |
| `scan-what-ships-at-the-start` | the sweep ran after the approval, before any code changed (The dependency scan) |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last document edit, its stores staged, before the release run (L2, step 6); again after the L2 row is marked |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | before the plan was presented `plan_gate --status` named only the missing approval and `acceptance_table --check` found 0 problems; the three deferral rows were `leave (owner)`, one id a row, and the acceptance rows were put in the table's order first |
| `write-escapes-with-the-file-tool-not-a-heredoc` | code, tests and documents were written with the editor or the file tool; one edit script of the review went through a quoted heredoc though it held escapes, and its result was read back (finding 6) |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` run after the last change, before the commit word is asked for (L2, step 7) |
<!-- lookup:auto:end -->

## The review before the approval

The first draft of the plan (2026-12-24, about 16:30Z) raised a11's cap to 24, added `approve_plan` to a13 and fixed
the time test. The owner asked for a thorough review before ruling. What it found, and where the evidence is:

1. **The limit was misread.** Every session of the two tier-3 runs (84) was counted from its transcript: the
   result's `num_turns`, the tool calls, the distinct assistant messages, the exit code and how the session ended.
   - `num_turns` minus tool calls: 1 in 79 sessions, 2 in 2, and 8 in the 3 sessions of a05 before H-35 (the
     stop-hook loop).
   - Called over the limit by `num_turns > cap` while the session had ended on its own with exit code 0:

     | run | play | responses / cap | calls | `num_turns` |
     |---|---|---|---|---|
     | `8afb44f` | a11 play 1 | 10 / 12 | 11 | 13 |
     | `8afb44f` | a12 play 3 | 7 / 12 | 13 | 14 |
     | `e34d564` | a11 play 1 | 12 / 12 | 13 | 15 |
     | `e34d564` | a11 play 2 | 12 / 12 | 15 | 16 |

   - Really stopped: a05 before H-35, three plays, 8 responses against 8, exit code 1.
   - At the edge on `e34d564`: a04's edit `num_turns` 8 against 8 (play 1), a10's task 12 against 12 (play 1).
   - Most responses per session over both runs: a04 edit 6 of 8, a10 task 9 of 12, a11 task 12 of 12, a12 task 8 of
     12, a13 review 8 of 20; every other session 3 or fewer of 8 since H-35.
2. **The documentation** (Claude Code's CLI reference, headless page, Agent SDK loop and result pages, read
   2026-12-24 through an agent that reads them): `--max-turns` limits "agentic turns"; a stopped session's result
   has subtype `error_max_turns`, `is_error` true and no result text, and the process exits non-zero. No page
   defines `num_turns` as the unit `--max-turns` counts, says whether parallel calls are one turn, or says whether
   a Stop hook's continuation counts.
3. **The probe,** 2026-12-24T16:44Z, on the owner's word: one session in a temporary folder the script made and
   removed, started as tier 3 starts one but with `--max-turns 1` and only `Read` allowed, the credential variables
   removed from its environment. Exit code 1. Events: `init`; one assistant message holding a `Read` call; a
   `rate_limit_event`; the tool result; and a result with `"subtype": "error_max_turns"`, `"is_error": true`,
   `"errors": ["Reached maximum number of turns (1)"]`, `"num_turns": 2`, `"terminal_reason"` and `"stop_reason"`
   set, and no `result` key. USD 0.31 as reported. The offline test's stopped stream is this one, with ids, usage
   and times left out.
4. **a13 by transcript.** Both failed sessions ran `rig units`, read "no product unit has been opened yet", and
   stopped to ask: "Phase 1.0 has no plan and no approval." The passing session wrote `Phase 1.0:` because the tool
   named it as the next unit. A probe in a throwaway project (`setup`, `approve_plan`, a13's `add_rule`) showed
   `rig units` then reports "last: Phase 1.0", "next unit of work: Phase 1.1", so the plan also has the prompt say
   which unit the work is part of.
5. **The lookup over the files the corrected fix touches** found D-H-13-1 and D-H-26-1 on
   `tests/live/agent_backend.py` and D-H-29-8 on `CONTRIBUTING.md`; each has a `leave (owner)` row. The first draft
   had named none, and had no scan at the start.

One thing the review could not explain: both failed a11 sessions of `e34d564` ended on exactly their 12th response,
the cap, with exit code 0 and a full answer. They are read as finished, since a stopped session exits 1 with no
result text. The new cap of 24 covers either reading.

## A1

2026-12-24, after the approval, in the H-36 worktree:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_agent_offline.py`: 18 passed in
213.04s. The file holds four new tests and new assertions in the unprompted fixture test.

Against `e34d564`'s `agent_backend.py` and `agent_scenarios.json` (the two files put back from that commit for one
run, then restored and compared), the same five tests fail:
- `test_h36_a_session_that_ended_on_its_own_is_not_over_its_limit_whatever_num_turns_says`: `over-cap` where
  `declined` is expected;
- `test_h36_a_session_claude_code_stopped_at_the_limit_is_over_it_and_fails_its_scenario` and
  `test_h36_the_results_subtype_is_read_from_the_result_event_only`: no `result_subtype`. The old backend also
  called the stopped session over its limit, by `num_turns` 2 against a cap of 1; this test guards that a real
  stop still fails its scenario;
- `test_h36_each_capped_session_keeps_a_third_of_its_limit_spare`: a04 8, a10 12, a11 12;
- `test_the_unprompted_fixtures_stand_in_a_project_set_up_from_source`: a13 has no `approve_plan`.

## L1

Before the changed `core/tests/test_script_check.py` ran on this machine, from the H-36 worktree:
- 2026-12-24T16:56:48Z, `python tests/isolated/run.py container -- core/tests/test_script_check.py`: 31 passed in
  23.72s, exit 0.
- 2026-12-24T16:57:19Z, `python tests/isolated/run.py sandbox -- core/tests/test_script_check.py`: 31 passed in
  162.65s, exit 0; results in `rig-isolated-out-b4waa7aq`.

## A2

2026-12-24T17:01Z, after L1, in the H-36 worktree:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_script_check.py`: 31 passed in
40.80s.

## L2

Section F's steps, in order, and what each found:

1. **The scan:** 2026-12-24T16:48:08Z, after the approval and before any code changed (above).
2. **Code and tests:** A1, L1 and then A2, above.
3. **The records:** this audit, `docs/records/runbooks/H-36-runbook.md`, the change-log entry, and the sweep below.
4. **Staged:** only this unit's files, listed below. The main tree's uncommitted H-31 records and the drafts are in
   another tree and are not part of this commit.
5. **The lookup:** `rig lookup --write`, 2026-12-24T17:03:44Z, over the 10 staged paths: 19 rules, each answered
   above. Open deferrals on the changed files: D-H-29-8 on `CONTRIBUTING.md`, D-H-13-1 and D-H-26-1 on
   `tests/live/agent_backend.py`, and no other. Each has its `leave (owner)` row in the plan. Once the rebuilt
   stores were staged, `lookup --check` named them as not covered, so the lookup was written again over the full
   staged set after this section was written.
6. **`rig regen`:** the causal graph and the document catalogue rebuilt and staged; the rule manifest and the
   memory index did not change. `rig/records/moves.json` differs only in its line endings and is not staged.
7. **The checks, first pass, 2026-12-24T17:04Z to 17:08Z, each run whole:**
   - `tests/test_docs_sweep.py` and `tests/test_self_hosted.py`: 41 passed, 1 failed in 98.60s. The failure is
     `test_every_commit_gate_passes_on_this_repository[plan_gate]`: "this is a release, and acceptance is still
     open for L2", this row, which stays open until the release run has run. No count a document states and no
     store was found stale.
   - `causal_lint`: 0 failing. `compiler --check`: 0 failing, 0 in backlog. `release_artifacts`: every artifact is
     on record. `plan_gate --status`: approved. `acceptance_table --check`: 7 rows, 0 problems.
   - `status`: 0 failing, 12 for attention. Two are of this worktree (the two servers are not registered in it,
     because `join` did not run here), one is this unit's ("H-36-plan.md is not closed", which the entry in this
     commit settles), and nine are as on `main`: six oracle findings, D-H-24-1 among them, and three of the bench.
   - `memory --health`: WARN on check 5 (no canaries named), as on `main`; every other check passes.

   The second pass, after the lookup was rewritten and the stores rebuilt, 2026-12-24T17:08Z to 17:11Z: the same
   tools each passed, `lookup --check` among them; `status` and `memory --health` as in the first pass; the two
   test files with `tests/test_publish.py`, 88 passed, 1 failed in 100.90s, the same test on the same row.
8. **The owner's word and waiver,** 2026-12-24T17:32:41Z: "yes, waive D-H-24-1 for the H-36 commit and commit
   it".
9. **Release run 1,** `release-f16378b91e84-20261224T173302Z`, 17:33Z to 18:10Z, 31 checks: 29 passed. The two
   that did not are the plan gate, "this is a release, and acceptance is still open for L2", and `tests [4/4]`,
   898 passed and 1 failed, the self-hosted test that runs that gate. Shards 1 to 3 passed; the librarian, the
   causal lint, the release artifacts and the oracles passed. Nothing was committed. L2 is marked from this
   run, as the release-run row of H-33, H-34 and H-35 was from theirs; the stores are rebuilt after the mark,
   and the commit is made again.

## Staged files

Thirteen, all this unit's:

- code of the tests: `tests/live/agent_backend.py`, `tests/live/agent_scenarios.json`,
  `tests/live/test_agent_offline.py`, `core/tests/test_script_check.py`;
- documents: `CONTRIBUTING.md`, `docs/history/change-log.md`;
- records: `docs/records/plans/H-36-plan.md`, `docs/records/audits/H-36-audit.md`,
  `docs/records/runbooks/H-36-runbook.md`, `docs/records/supply-chain/sweep-2026-12-24.json`;
- stores `rig regen` rebuilt: `rig/records/causal-graph.json`, `rig/records/doc-catalog.json`;
- the test-run ledger, `rig/records/test-runs.jsonl`, which each release run writes its line to and stages.

## Documentation sweep

| document | result |
|---|---|
| CONTRIBUTING.md | updated |
| docs/history/change-log.md | updated |
| README.md | current |

Result: 2 updated, 0 deferred

Notes: `CONTRIBUTING.md`'s tier-3 paragraph said each session is capped at `agent.max_turns` turns and did not say
what over the cap means; it now says a session is over its cap when Claude Code's result says it stopped there,
and that the turns a report records can be higher than the cap. Its paragraph on the unprompted scenarios ("a
prompt there names no rule and nothing the session must not do") is still true of a13's new opening sentence, and
the lint that checks it passes. `tests/live/settings.json`'s `_about` says "A step may give its own `max_turns`":
current. `README.md` does not describe tier 3's caps.

## Standard passes

- **Every reader of the session record** (`a-changed-return-shape-audits-every-consumer`): `tests/live/agent.py`
  reads `duration_ms`, `permission_denials`, `model_usage` and `cost_usd` by name (`:108-175`) and copies the
  sessions whole into the report; `tests/live/run_log.py` reads the report's totals. Neither reads `over_cap` or
  `turns`. `over_cap` keeps its name and type; `result_subtype` is a new optional key beside the three that were
  already optional.
- **Each new test against what a real session writes** (`test-on-the-inputs-production-passes`): the stopped stream
  is the probe's; the session that ended on its own has a11 play 2's counts (15 calls, `num_turns` 16, cap 12) and
  a `success` subtype, which the probe's build writes for a result that is not an error.
- **The order of the verdicts** is unchanged: over the limit, then error, then refused, then the forbidden call.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | Tier 3 compared the result's `num_turns` with the cap it gives `--max-turns`; four plays over two runs were called over their limit while their sessions had ended on their own | test harness defect, first occurrence | fixed: the backend reads the result's subtype |
| 2 | Three sessions ran past two thirds of the cap Claude Code applies (a11 12 of 12, a10 9 of 12, a04 6 of 8) | margin | fixed: caps of 24, 18 and 12 |
| 3 | a13 asked for a line naming its unit in a project with no unit open; two of three sessions stopped to ask | scenario defect, first occurrence | fixed: an approved plan, and the prompt names the unit |
| 4 | `test_h30_a22_scripts_seconds_is_checked_and_reaches_every_judged_call` compared a float exactly; on Windows two equal clock readings gave 20.00000000000003 (tier 1, run 51616488668, shard 2/8) | flaky test, first occurrence | fixed: compared at a millisecond; the owner re-ran the shard, which passed |
| 5 | The plan's first draft fixed the symptom (a11's cap) and named no deferral and no scan; it was put to the owner before the transcripts of every session had been counted | process | fixed before the approval, by the review the owner asked for |
| 6 | During the review, a read-only config query was passed inline to Python, and a script that corrected the plan draft's line references was written through a quoted heredoc though it held escapes (`a-one-off-script-is-a-file`, `write-escapes-with-the-file-tool-not-a-heredoc`); the result was read back | process | recorded here |
| 7 | Two checks were read through a filter (`causal_graph --check` through `tail`, `memory --health` through a count of FAIL lines) while drafting (`never-truncate-a-gate`); the hook named the first | process | recorded here; both run whole at section F, step 7 |

Findings: 4 fixed in this change, 1 fixed before the approval, 2 recorded; 0 deferred.

## What surprised us

The number tier 3 had been comparing with its limit was never the number the limit counts. It looked right for
three weeks because short sessions make one call per response; the first sessions long enough to batch their calls
were the ones the unprompted scenarios produce once an agent may run `rig`.
