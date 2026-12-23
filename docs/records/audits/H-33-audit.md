---
librarian:
  class: record
  as_of: "2026-12-22"
---
# H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity: audit

**Date:** 2026-12-22
**Scope:** `docs/records/plans/H-33-plan.md`, approved 2026-12-22T23:20:46Z, Amendment 1 approved
2026-12-22T23:31:57Z.
**Verdict:** code complete; A1, A2, A4 and L1 below; A3 and P1 come after the push.

## The owner's rulings during the unit

- 2026-12-22T23:08:38Z: "yes, draft H-33 and resequence the drafts". The drafts moved up one: H-33 (the linter) to
  H-34, H-34 (the guard and paper 0.9) to H-35. Each got its name, its title and a renumbering line; nothing else in
  them changed. They are untracked.
- 2026-12-22T23:20:46Z: "H-33 plan approved as written". Sealed to `cec364e3c417`, nine deferrals left. Recorded in
  the main tree, where `rig approve` finds the session's transcript, and copied into the worktree.
- 2026-12-22T23:31:57Z: "Amendment 1 approved". Sealed to `5f97e79b315d`, five more deferrals left. Recorded and
  copied the same way; the two copies compared identical.
- 2026-12-23T00:22:25Z: "yes, waive D-H-24-1 for the H-33 commit and commit it". The commit message carries the
  words as `Waived-by:`.
- 2026-12-23T00:59:43Z: "Amendment 2 approved". Sealed to `34be4d771c81`. Recorded and copied as before.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| `causal_graph --check` | current (73 entries, 167 deferrals, 121 rules), 2026-12-22 | freshness before the lookup | |
| `causal_graph --query-files` | ran | the plan-time lookups, and Amendment 1's on `approve.py`, `tests/test_ci.py`, `core/tests/test_approve.py`, `tests/live/test_live_offline.py` | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh` 2.83.1, logged in as the owner | available | read-only reads of the failed run, its report and the demo repositories | |
| `tests/isolated/run.py` container and sandbox | not used | no test of this unit writes or runs a destructive script | |

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-22.json`, 2026-12-22T23:21:46Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 3 package versions, no finding.
One line of `core/requirements.txt` is a range and has no version to look up, as before. `--check`: current. Run
after the approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-23T01:08:52Z, over 23 paths changed since `6fb6e49c3170`, the last commit that changed a log.

```
BOOTSTRAP.md:
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
README.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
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
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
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
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/approve.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-10-9 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-12-4 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-20-3 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-4 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-2 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-30-3 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-5 blocked_by:owner cat:harness (declared 2026-12-21)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/approve.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it (as core/rig/approve.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/plan_gate.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/plan_gate.py)
  [OPEN ] D-H-19-11 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-8 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-22-2 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-29-9 blocked_by:owner cat:harness (declared 2026-12-19)
  [OPEN ] D-H-31-5 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-32-1 blocked_by:owner cat:harness (declared 2026-12-22)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it (as core/rig/plan_gate.py)
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused (as core/rig/plan_gate.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_plan_gate.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-33-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-33-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-33-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-22.json:
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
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
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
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
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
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
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/distribution.md:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/plans.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/github_backend.py:
  [OPEN ] D-H-20-10 blocked_by:owner cat:harness (declared 2026-12-11)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-08 incident: H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/test_live_offline.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_ci.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-change-the-guard-judges-by-leaves-every-repair-open` | the change adds a branch the plan gate takes only with `RIG_CI=1`, which no session sets; locally the gate decides as before, and `rig approve` and the editor still repair a plan |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | read: not applicable because no test or script of this unit deletes anything |
| `a-layout-change-ships-its-migration` | read: not applicable because no harness file a project holds moves or changes; 0.25.1 changes only how the plan gate judges |
| `a-one-off-script-is-a-file` | the one helper script of the unit (filling this table) was written to a file in the scratchpad and run |
| `a-records-commit-is-a-tested-commit` | this commit stages the change log, so it is a release run; the overdue oracle finding is put to the owner before the run starts |
| `a-requirement-added-after-approval-is-an-amendment` | the amendment comparison in `approve.py` and the CI test's file were found while building; written as Amendment 1 and approved before they were built |
| `an-asserted-line-moves-with-its-test` | the tests were searched for the identity message (`core/tests/test_plan_gate.py:101`); the mismatch message is unchanged, the new one has its own test |
| `derive-conventions-from-the-corpus` | plan, audit and runbook follow H-32's; the new tests follow the files they join (`tests/test_ci.py` helpers, the fake transport of `tests/live/test_live_offline.py`) |
| `harness-surface-is-declared` | read: not applicable because no surface file changes |
| `never-truncate-a-gate` | the gates, the release run and the test files were read whole |
| `normalise-before-converting-a-fixture` | the fakes return JSON bytes as the transport does, and the identity is compared stripped on both sides |
| `plan-vetted-against-the-codebase` | every cause was read in the code at the lines the plan cites before it was presented; the second comparison in `approve.py` was found while building and went to Amendment 1 |
| `scan-what-ships-at-the-start` | the sweep ran after the approval, before any change (The dependency scan) |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | `plan_gate --status` named only the missing ruling and `acceptance_table --check` 0 problems before the plan and before Amendment 1 were presented; Amendment 1's first check caught a row order, fixed before it was presented |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` run after the last change, before the commit word is asked for |
| `write-escapes-with-the-file-tool-not-a-heredoc` | code, tests and documents were written with the editor; the hook refused one heredoc carrying an escape, and the edit was made with the editor instead |
| `a-mode-variable-never-reaches-the-suite` | the new tests set `RIG_CI` with `monkeypatch` inside the test only, and A4 judges with an environment of its own; the files ran with only `PYTHONPATH` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD` |
| `consult-the-operations-manual-first` | the commit, the release run and the pull request follow `CONTRIBUTING.md`, "Working under the harness" |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last document edit, before the release run |
| `the-documents-are-swept-at-the-end-of-every-unit` | Documentation sweep, below |
| `a-test-never-imports-from-conftest` | the new tests use the `project` and `repo` fixtures and import nothing from conftest; what they need is defined in their own file |
<!-- lookup:auto:end -->

## The worktree

The unit is built in a worktree, `D:\NLQ-DATA-PROJECT\IntelliRig-h33`, on branch `h33-tier2-runner` from
`origin/main` at `8e39e8b`. The main tree holds H-31's uncommitted records, which wait for H-31's records commit;
none of them can be staged here by mistake (`commit-only-the-work-units-files`). The merged H-32 worktree was
removed first: its only change was the line endings of `rig/records/moves.json`, which `git diff
--ignore-cr-at-eol` showed as nothing.

## What the code check found before the plan

Vetting the runner's failures against the code (`plan-vetted-against-the-codebase`) found the identity cause to be
a product defect as well: `rig gates --ci` compares the approval with `git config user.name` of the machine
judging, which a GitHub runner does not have. Tier 1 never met it: its tests set an identity in every repository
they make, and IntelliRig's own workflow sets a global one. Finding 1.

## A1

2026-12-22, in the worktree, after Amendment 1 was built:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_plan_gate.py
core/tests/test_gates.py core/tests/test_approve.py`: 137 passed in 107.58s. The new tests: a repository with no
git identity is named as such; judged in CI, the approver is not compared with the machine and a plan changed after
its approval is still refused; the same for an amendment's ruling and its seal (Amendment 1).

## A2 and A4

A4's test, `tests/test_ci.py::test_h33_ci_judges_an_approved_plan_on_a_machine_with_no_git_identity`, run alone
before the full files: passed with the fix; with `core/intellirig/plan_gate.py` stashed, failed with "`approved.by`
is 'Owner <owner@example.com>', but the repository's git identity is …", then the stash restored.

The three files run as the gates run them, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest
tests/live/test_live_offline.py tests/live/test_agent_offline.py tests/test_ci.py`: 60 passed in 1044.07s.

## L1

- Release run 1, 2026-12-23T00:22:54Z (release-d68f744e7131-20261223T002254Z), on the commit with the owner's
  waiver of D-H-24-1. Every commit gate ok but the plan gate, which named L1 and A4. A4's evidence had been
  written and its status left OPEN; it is now PASS. `memory health`, `mcp health` and `oracles due` ok.
  - The four shards: 861, 889, 903 and 914 passed; 7 failed. One is the self-hosted test that runs the plan gate,
    as H-13 Amendment 9 point 4 expects. The six others are seed, update and example-config tests: the version was
    0.25.1 in `core/intellirig/__init__.py` and 0.25.0 in `seeds/seed.json` and `rig.config.example.json`.
  - `release artifacts`: `spec/README.md` and `spec/plans.md` describe files this change touches, and the sweep
    did not list them.

  Finding 4 and Amendment 2. After it was built, the six tests run alone: 6 passed in 265.65s.
- Release run 2, 2026-12-23T01:09:37Z (release-b0cadf463398-20261223T010937Z), after Amendment 2. Every commit
  gate ok but the plan gate, which named only L1. Shards 1 to 3 ok. Shard 4: 892 passed and 1 failed, the
  self-hosted test that runs the plan gate. `release artifacts`, `memory health`, `mcp health` and `oracles due`
  ok. L1 is marked from this run; the commit's own hook runs level 2 again with L1 settled.

## Documentation sweep

| document | result |
|---|---|
| CONTRIBUTING.md | updated |
| README.md | updated |
| spec/distribution.md | updated |
| docs/history/change-log.md | updated |
| spec/README.md | updated |
| spec/plans.md | updated |
| BOOTSTRAP.md | updated |

Result: 7 updated, 0 deferred

Notes: `CONTRIBUTING.md`'s tier-2 paragraph named the admin token and not what it needs; it now lists its
permissions, Variables included, and says the check is read from the workflow run because a fine-grained token has
no Checks permission. `README.md` and `spec/distribution.md` say 0.25.1. `CONTRIBUTING.md`'s "no tier 2 run is on
record yet" stays true for a passing run until P1.

## The standard passes

| pass | result |
|---|---|
| Call sites (`signature-sweep-resolves-aliases`) | `plan_problems` keeps its signature; its callers (`plan_gate.py` `approval` and `main --status`) are unchanged. `approve.problems` keeps its signature; its callers (`plan_gate.plan_problems`, `approve.show`) are unchanged. `do_wait_check` and `do_branch_change` keep theirs; the runner calls them by step name |
| Inputs production passes (`test-on-the-inputs-production-passes`) | A4 judges with `rig gates --ci` in a process whose git has no global or system config, as on a runner. The check test feeds the shapes the Actions API returns (`workflow_runs` with `name`, `status`, `conclusion`; `jobs` with `conclusion`) |
| Asserted lines (`an-asserted-line-moves-with-its-test`) | the identity message for a mismatch is unchanged and its test still passes; the empty-identity message is new and asserted by its new test |

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rig gates --ci` refused every code commit under an approved plan, and under an approved amendment, on a machine with no git identity: the comparison of approver and machine ran in CI | product defect | fixed: decision 3 and Amendment 1 |
| 2 | Tier 2's runner had fallen behind the gates it plays: no git identity in the demo repositories, subjects with no unit, the check read through an API a fine-grained token cannot read, and g09 pushed through the pre-push hook | test defect | fixed: B |
| 3 | The plan's recall refresh was written after the code started, not before; the plan gate named it when Amendment 1 was checked | process | fixed: written; recorded here |
| 4 | The version was raised in the three files the plan named, while four more carry it (`seeds/seed.json`, `rig.config.example.json`, `BOOTSTRAP.md`, `spec/README.md`), as H-31's bump showed; and the sweep missed two specs that describe the changed code | process | fixed: Amendment 2 |

Findings: 4 fixed in this change, 0 deferred.

## What surprised us

The runner's failure that looked like the runner's own was also the product's. A check that compares the approver
with the person at the terminal has no meaning on a machine with no person, and tier 1 could not see it, because
every repository a test makes has an identity.
