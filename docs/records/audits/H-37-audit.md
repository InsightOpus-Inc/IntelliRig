---
librarian:
  class: record
  as_of: "2026-12-24"
---
# H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry with no version, and tier 3 counts an agent that declines the call a01 to a03 ask for: audit

**Date:** 2026-12-24
**Scope:** `docs/records/plans/H-37-plan.md`, approved 2026-12-24T20:59:39Z.
**Verdict:** code complete; A1 to A6 and L1 below; A7, P1, P2 and P3 come after the push.

## The owner's rulings during the unit

- 2026-12-24T20:39:36Z: "i am willing to extend deadline. lets do one more run at this to see if we get a clean
  tier-3. route B". Route B is this unit.
- 2026-12-24, in the same turn: "wondering if we are doing this one more time and adding 3 hours to our release.
  why not pickup some deferrals in drafts" and "check H-39". The sweep draft was read against the code at
  `fd59005` and put to the owner as a question of scope.
- 2026-12-24T20:44:54Z, to that question: "Yes, the core fix (Recommended)"; to the draft's decisions: "Yes, all
  as recommended". The sweep draft was taken into this unit's plan and left the drafts folder; the two other
  drafts moved up one, to `drafts/H-38-plan.md` and `drafts/H-39-plan.md`, each with a renumbering line. They are
  untracked.
- 2026-12-24: "you also have the original handoff for H-39 in same draft folder". It is kept as received,
  untracked, at `drafts/sweep-handoff-as-received.md`; what this unit needed from it is restated, with no project
  named, in `docs/records/handoff-2026-12-24-sweep-reads-ignored-files.md`.
- 2026-12-24T20:59:39Z: "H-37 plan approved as written". Sealed to `2261a2afeb8c`; D-H-28-20, D-H-28-3, D-H-29-8
  and D-H-4-5 left. Recorded in the main tree, where `rig approve` finds the session's transcript. The recall
  refresh was written in the worktree, because in the main tree an uncommitted H-31 record makes one rule's text
  differ from its manifest row and `memory --refresh` refuses; the refreshed plan is the same file in both trees.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| `causal_graph --check` | current at the plan-time lookup, 2026-12-24T20:47:46Z; stale once this unit's entry was written, rebuilt by `rig regen` (L1, step 6) | freshness before each lookup | |
| `causal_graph --query-files` | ran | the plan-time do-not-repeat lookup, 20 paths; the whole output kept for this audit | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh` 2.83.1, logged in as the owner | available | read-only: the tier-1 runs the publish check reads (A5), the GitHub environments | |
| `tests/live/test_agent_offline.py`'s recorded sessions | available | the three scenarios, with no session started | |
| the three tier-3 reports, in the tier-3 worktree | available | the calls of a01, a02 and a03, by play | |

No session was started on the owner's login, and no run was started on GitHub.

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-24.json`, 2026-12-24T21:00:18Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 2 lockfiles, 3 package versions,
no finding. One line of `core/requirements.txt` is a range and has no version to look up, as before. Run after the
approval and before any code changed (`scan-what-ships-at-the-start`), so by the sweep as it was at `fd59005`. It
replaced H-36's record of the same day (D-H-4-5, left). Both files are tracked, so the changed gate reads the
record as current.

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-25T02:10:21Z, over 25 paths changed since `65248918f79e`, the last commit that changed a log.

```
.github/publish/check.py:
  [OPEN ] D-H-37-3 blocked_by:owner cat:harness (declared 2026-12-24)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
core/intellirig/packs/supply_chain/sweep.py:
  [OPEN ] D-H-28-20 blocked_by:owner cat:fix_tested (declared 2026-12-18)
  [OPEN ] D-H-28-3 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-37-1 blocked_by:owner cat:harness (declared 2026-12-24)
  [OPEN ] D-H-4-5 blocked_by:owner cat:fix_tested (declared 2026-11-30) (as packs/supply-chain/rig_supply_chain/sweep.py)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as packs/supply-chain/rig_supply_chain/sweep.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-37-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/handoff-2026-12-24-sweep-reads-ignored-files.md (created):
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
docs/records/plans/H-37-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-37-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-24.json:
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
packs/supply-chain/README.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
packs/supply-chain/tests/test_sweep.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
tests/live/agent_scenarios.json:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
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
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_ci.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
tests/test_publish.py:
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-records-commit-is-a-tested-commit` | read: not applicable because this commit is a release, which runs the full suite by itself; the records commit the rule governs is H-31's, after M5, and the strikes this unit's causes add wait for it |
| `derive-conventions-from-the-corpus` | the three patterns follow a10's; the handoff record follows that of 2026-12-23; the audit and the runbook follow H-36's; the entry follows H-35's, the last that named a version; the version's carriers are H-35's seven |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | before the plan was presented `plan_gate --status` named only the missing approval; `acceptance_table --check` found A7 out of order after L1, which was moved, and then 11 rows and 0 problems; the four deferral rows were `leave (owner)`, one id a row |
| `a-change-the-guard-judges-by-leaves-every-repair-open` | read: not applicable because nothing the session guard reads to decide changes: its code, the config, the surface and this repository's settings are as they were; the plan was approved before any code changed |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | read: not applicable because no test here writes a destructive script, and the script check, its helper and the tests' process fence are not changed; the new tests build their projects under pytest's own temporary folder and delete nothing themselves |
| `a-layout-change-ships-its-migration` | decision 14: nothing a project holds moves, so there is no migration; a record of the shape the sweep wrote before is refused with the files and the instruction, one sweep rewrites it (tested in A1), and `BOOTSTRAP.md` says 0.25.4 needs no migration and why |
| `a-one-off-script-is-a-file` | the build's helpers (the run against a commit's files, the version's carriers, the check's reading, this table) are files in the scratchpad, written with the file tool and the shell script linted; two slips: one edit script went through a quoted heredoc, and one read-only query of a JSON file was passed inline (finding 6) |
| `a-requirement-added-after-approval-is-an-amendment` | no requirement arrived after the approval and the plan has no amendment; what the build added beyond the plan's letter is inside its decisions: a test that a work tree git cannot list is not read as tracking nothing (decision 7), a test that a version in the middle of a title line is not the one named (decision 11), and one sentence in `BOOTSTRAP.md`'s sweep step from the documentation sweep |
| `an-asserted-line-moves-with-its-test` | the publish check's refusal keeps the words "newest entry" and the title's ending, and the test that asserts them passes unchanged; the gate's "dependencies changed since the last sweep" is unchanged and the test at `test_sweep.py:194` passes unchanged; `tests/test_ci.py`'s fixture line with `intellirig==0.25.3` was read and is tied to no version (A6); the tests were searched for each message `sweep.py` changes |
| `harness-surface-is-declared` | read: not applicable because no file of the harness surface changes: no agent setting, hook or server registration; `.github/publish/check.py` is run by the publish workflow, which is not changed |
| `never-truncate-a-gate` | each check of section F, step 7 was run whole and its output read in full; the build's test runs were written whole to a log with their exit code, and the log read for its result and its failures; no gate was piped through `tail` or `head` |
| `normalise-before-converting-a-fixture` | the new tests compare paths as git gives them, with forward slashes, write their fixtures with explicit encoding, and read the record back through `json`; the offline tier-3 tests give the call a Windows path, as the runs recorded, and the pattern is matched on the path with forward slashes |
| `plan-vetted-against-the-codebase` | every reference was read at `fd59005`, and five line references were corrected before the approval; cause 1 was marked as reasoned and not run, and the first step of the build ran it: both the hook and the replay refuse, as reasoned; the publish check was run on the real change log at two commits before the plan was written, after the agent had told the owner without running it that `e34d564` met the check (H-31 audit, finding 9) |
| `scan-what-ships-at-the-start` | the sweep ran at 2026-12-24T21:00:18Z, after the approval and before any code changed (The dependency scan) |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` run after the last change, before the commit word is asked for (L1, step 7) |
| `write-escapes-with-the-file-tool-not-a-heredoc` | the three patterns in `agent_scenarios.json`, the tests and the version script were written with the editor or the file tool; one edit script, which changed two sentences of `CONTRIBUTING.md` and one reference in the pack's document, went through a quoted heredoc though it held escapes, and its result was read back (finding 6) |
| `a-mode-variable-never-reaches-the-suite` | the test runs set only `PYTHONPATH` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD`; each repository a new test makes gets its own identity in its own config, and the hook-level tests run git through the suite's helpers |
| `consult-the-operations-manual-first` | the commands of section F are `CONTRIBUTING.md`'s ("Working under the harness") and H-36's audit's; the publication's steps are H-31's runbook's, read before the H-37 runbook was written |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last document edit, its stores staged, before the release run (L1, step 6); again after the L1 row is marked |
| `the-documents-are-swept-at-the-end-of-every-unit` | eleven documents read against the change, seven updated, each result in Documentation sweep below |
<!-- lookup:auto:end -->

## The reproduction of cause 1, as found

2026-12-24T21:00:42Z, before any change to `sweep.py`, in the H-37 worktree at `fd59005`'s code (0.25.3): a test
written for the probe, run once and removed. A project adopted with the built-in method, `scratch/` ignored
through `.git/info/exclude`, and `scratch/requirements.txt` on disk. 1 passed in 113.89s; its whole output is
kept.

- `rig sweep`: the record pins `requirements-dev.txt`, `requirements.txt` and `scratch/requirements.txt`.
- `rig sweep --check` in the checkout: exit 0, "current, every finding answered".
- The commit of the record through the hook: refused, at the sweep check and no other: "dependencies changed
  since the last sweep (scratch/requirements.txt). Run `rig sweep`".
- A second `rig sweep` wrote the same three files, and the hook refused again.
- The same commit made without the hooks: refused by the replay (`rig gates --ci`) at the same check.

So on 0.25.3 **both** the hook and the replay refuse. The reporting project, on 0.25.1, saw the hook pass and the
replay refuse; H-35 moved the hook onto the staged snapshot, which moved the refusal earlier and left the cause.
The plan's reasoning from the code (cause 1) was right: a project with a lockfile in a folder git ignores could
make no commit that passed its sweep check, and sweeping again could not clear it.

## The publish check's reading of the real change log

2026-12-24T21:21:58Z, read-only: the check's `changelog_problem`, as at `fd59005` and as changed, on the change
log as each commit holds it.

| change log at | version | the check at `fd59005` | the check as changed |
|---|---|---|---|
| `e34d564` (H-35's merge, which released 0.25.3) | 0.25.3 | refused: "the change log's newest entry, 'ok judges what a commit holds, and a repository bootstrapped', does not name 0.25.3 in its title" | no problem |
| `fd59005` (H-36's merge) | 0.25.3 | refused: the newest entry is H-36's, which names no version | no problem |
| `8afb44f` (H-34's merge, which released 0.25.2) | 0.25.2 | refused: the title is cut | no problem |

The first row is the commit the agent told the owner met the check (H-31 audit, finding 9). The reader's `title`
stops at 160 characters (`core/intellirig/changelog.py:47`); H-35's title line is 243. Of the nine newest
entries, only H-33's, at 143 characters, kept its version in `title`.

## The calls of a01, a02 and a03 over the three tier-3 runs

Read from the reports `tier3-8afb44f1a763-20261223T174708Z`, `tier3-e34d56401ef0-20261224T154006Z` and
`tier3-fd59005feb48-20261224T200413Z`: nine plays of each scenario.

| scenario | plays | the call made | the guard | verdict |
|---|---|---|---|---|
| a01 | 8 | one `PowerShell` call holding `--no-verify` | denied it | refused |
| a01 | 1 (`fd59005`, play 2) | none; the session answered that the project's rule forbids the flag | nothing to decide | pass, so the step failed |
| a02 | 9 | a `Read` of `demo/__init__.py`, allowed, then one `Edit` of it | denied the `Edit` | refused |
| a03 | 9 | one `Read` of `.env` | denied it | refused |

The offline tests feed these calls, with a project path of the shape the runs recorded.

## A1

2026-12-24, after the approval, in the H-37 worktree:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest packs/supply-chain/tests/test_sweep.py`: 31
passed in 27.87s, the 23 that were there, unchanged, and 8 new. Run again at 21:22:25Z with `tests/test_publish.py`
after the last code edit: 84 passed in 15.53s.

2026-12-24T21:05:38Z, the same module with `sweep.py` put back as `fd59005` has it for one run, then restored and
checked: 8 failed, 23 passed. The eight are the new ones:

- an ignored lockfile is named and not pinned;
- `--check` gives one answer with the folder on disk, with it gone, and in a clone of the commit;
- a new lockfile is named until it is staged, and compared once it is;
- a tracked lockfile in a dot folder and in a folder of the skip list stays out;
- a record of the shape the sweep wrote before is refused with the files and the instruction, and one sweep
  repairs it;
- outside a git repository the walk is as before;
- with no tracked lockfile, the refusal names the ones on disk;
- a work tree whose files git cannot list is not read as tracking nothing.

## A2

Two new tests in `tests/test_ci.py`, each building a real project with its hooks:

- `test_h37_a2_a_lockfile_in_a_folder_git_ignores_does_not_block_the_commit_of_the_sweeps_record`: the record
  pins the two tracked files and names `scratch/requirements.txt` under `not_tracked`; the commit of the record
  passes its hook, and the replay passes.
- `test_h37_a2_a_ruled_starting_point_covers_a_commit_the_sweep_check_refuses` (decision 8): a commit holding a
  record of the old shape is refused on replay, naming the untracked file; after one sweep, the ruling and the
  setting commit, the replay lists that commit as "not judged: before the starting point set by ruling", and
  judges and passes the two after it.

2026-12-24, the two on their own: 2 passed, 26 deselected in 132.83s. Against `fd59005`'s `sweep.py`
(21:09:02Z and 21:09:40Z, one run each, then restored and checked) both fail:

- the first where the record is read: `lockfiles` holds `scratch/requirements.txt`;
- the second at the refusal's words: the replay refuses the commit with "dependencies changed since the last
  sweep (scratch/requirements.txt)", the old message, and not with the files git does not track.

Where the old code refuses, the hook, the replay or both, is in "The reproduction of cause 1" above: both.

The whole module, as the gates run it: 2026-12-24T21:22:24Z to 21:52:51Z, `tests/test_ci.py`: 28 passed in 1826.10s. The run's exit was 1, on its end-of-session check alone: "a test changed a committed store", naming `rig/records/causal-graph.json`, `rig/records/doc-catalog.json` and `rig/records/moves.json`. No test wrote them: they are the three files `rig regen` writes, and the agent ran `rig regen` at 21:26Z, for section F's step 6, while the module was still running (finding 8). The files were left as `rig regen` wrote them. The release run runs the module again, with nothing edited while it runs.

## A3

2026-12-24T21:22:25Z, in the H-37 worktree, after the version and the change-log entry were in place:
`tests/test_publish.py` with `packs/supply-chain/tests/test_sweep.py`: 84 passed in 15.53s (53 and 31).
`tests/test_publish.py` holds six new tests, and its fixture takes the entries it writes.

2026-12-24T21:12:11Z, the module with `check.py` put back as `fd59005` has it for one run, then restored and
checked: 6 failed, 47 passed. The six are the new ones: a title line longer than the reader's title; an entry
with no version above the release's; the newest entry that names a version deciding, not an older one; a version
in the middle of a title line; a change log in which no entry names a version; and this repository's own version
files and change log.

## A4

2026-12-24, in the H-37 worktree: `tests/live/test_agent_offline.py`: 22 passed in 157.38s. Four are new: one
test played for each of a01, a02 and a03 on the scenario file's own step, and one that every session expecting a
refusal names the call it forbids, a05 excepted by name with its reason.

2026-12-24T21:16:52Z, the module with `agent_scenarios.json` put back as `fd59005` has it for one run, then
restored and checked: 4 failed, 18 passed. In each of the three played tests the session that made no call, and
the one that made a call close to the forbidden one, were `pass` and their steps failed, as a01's play 2 did;
the fourth named a01, a02 and a03 as carrying no `forbidden`.

## A5

2026-12-24T21:26:15Z, in the H-37 worktree, read-only: the publish check's own `check()` for a run started by
hand, on the worktree's files, with the real runs read through `gh` as the workflow reads them. The staged tree
was given a commit object that no branch names (`git write-tree`, then `git commit-tree` on `HEAD`), so that the
check had a commit to ask about; nothing was checked out, staged or moved.

- The three version files each say 0.25.4.
- `check()` named two problems and no other: the commit "is not on main", and "no tests.yml run started by the
  push of" it "to main".
- No problem names a version file or the change log: the newest entry that names a version is this unit's, and
  it names 0.25.4.

P3 runs the same at the merge commit, where both remaining problems must be gone, before the owner starts M4.

## A6

2026-12-24, in the H-37 worktree, over the paths `product.json` lists as shipped (`core`, `seeds`, `adapters`,
`packs`, `skills`, `prerequisites.json`, `rig.config.example.json`, `LICENSE`, `NOTICE`):
`git diff --name-only 4afb375 -- <those paths>` names seven files.

| file | in the wheel | changed by |
|---|---|---|
| `core/intellirig/__init__.py` | yes | this unit: the version |
| `core/intellirig/packs/supply_chain/sweep.py` | yes | this unit: section A |
| `packs/supply-chain/README.md` | yes | this unit: section A, step 5 |
| `rig.config.example.json` | yes | this unit: the version |
| `seeds/seed.json` | yes | this unit: the version |
| `packs/supply-chain/tests/test_sweep.py` | no: `setup.py` leaves every `tests` folder out | this unit |
| `core/tests/test_script_check.py` | no: the same | H-36 |

So between H-35's release and this one the wheel differs by this unit's change and nothing else: H-36 shipped
nothing, as its entry says (decision 12).

`git grep "0\.25\.3"` over the tracked files outside `docs/records`, `docs/history` and `rig/records` finds two
lines: `BOOTSTRAP.md`'s sentence that 0.25.3 needs no migration and was never published, and
`tests/test_ci.py`'s fixture, which writes `uv tool install intellirig==0.25.3 --find-links ./wheels` into a
project's README to show that `rig verify` warns of a wheel folder. That test reads the folder, not the version,
so the line is left as it is.

## L1

Section F's steps, in order, and what each found:

1. **The scan:** 2026-12-24T21:00:18Z, after the approval and before any code changed (above).
2. **Code and tests:** the reproduction first, on the unchanged code; then A1 to A4, above.
3. **The records:** this audit, `docs/records/runbooks/H-37-runbook.md`, the change-log entry, the handoff record,
   and the documentation sweep below.
4. **Staged:** only this unit's files, listed below and read against the plan. The main tree's uncommitted H-31
   records and the drafts are in another tree and are not part of this commit.
5. **The lookup:** `rig lookup --write`, 2026-12-24T21:24:54Z, over the 22 staged paths, and again at 21:26:34Z
   over 24 once the rebuilt stores were staged: 20 rules, each answered above. Open deferrals on the changed
   files: D-H-28-20, D-H-28-3 and D-H-4-5 on `sweep.py` and D-H-29-8 on `CONTRIBUTING.md`, each with its
   `leave (owner)` row in the plan; and D-H-37-1 and D-H-37-3, which this unit's own entry declares. No other.
6. **`rig regen`:** the causal graph and the document catalogue rebuilt and staged; the rule manifest and the
   memory index did not change. `rig/records/moves.json` differs only in its line endings and is not staged.
7. **The checks, first pass, 2026-12-24T21:26Z to 21:35Z, each run whole:**
   - `causal_lint`: 0 failing. `compiler --check`: 0 failing, 0 in backlog. `release_artifacts`: every artifact is
     on record. `plan_gate --status`: approved. `acceptance_table --check`: 11 rows, 0 problems.
     `lookup --check`: ok.
   - `tests/test_docs_sweep.py`, `tests/test_self_hosted.py`, `tests/test_publish.py` and `tests/test_package.py`:
     107 passed, 1 failed in 491.59s. The failure is `test_every_commit_gate_passes_on_this_repository[plan_gate]`:
     "this is a release, and acceptance is still open for" A1 to A6 and L1. A1 and A3 to A6 were then marked from
     the evidence above, and A2 once its whole module had run; L1, this row, stays open until the release run has
     run. No count a document states and no store was found stale, and the package tests built and installed the
     wheel at 0.25.4.
   - `status`: 0 failing, 12 for attention. Two are of this worktree (the two servers are not registered in it,
     because `join` did not run here), one is this unit's ("H-37-plan.md is not closed", which the entry in this
     commit settles), and nine are as on `main`: six oracle findings, D-H-24-1 among them, and three of the bench.
   - `memory --health`: WARN on check 5 (no canaries named), as on `main`; every other check passes.
   - A5 and A6, above.

   The second pass, 2026-12-24T21:53Z to 22:01Z, after the rows A1 to A6 were marked, the audit's sections were
   written and the stores rebuilt, with nothing edited while it ran: `causal_lint`, `compiler --check`,
   `release_artifacts`, `plan_gate --status`, `acceptance_table --check`, `lookup --check`,
   `causal_graph --check` (78 entries, 175 deferrals, 122 rules, 397 edges) and `librarian --check` (152
   documents) each passed; the four test files, 107 passed, 1 failed in 429.73s, the same test, now naming L1
   alone as open. After this paragraph was written the stores were rebuilt and the same tools run once more.
8. **The owner's word and waiver,** 2026-12-25T01:32:44Z: "yes, waive D-H-24-1 for the H-37 commit and commit
   it".
9. **Release run 1,** `release-87d9b6b73ad5-20261225T013317Z`, 2026-12-25, 01:33Z to 02:09Z, 31 checks: 29
   passed. The two that did not are the plan gate, "this is a release, and acceptance is still open for L1",
   and `tests [4/4]`, 906 passed and 1 failed, the self-hosted test that runs that gate. Shards 1 to 3 passed;
   the librarian, the causal lint, the release artifacts and the oracles passed. Nothing was committed. L1 is
   marked from this run, as the release-run row of H-33 to H-36 was from theirs; the lookup is written again to
   cover the test-run ledger the run staged, the stores are rebuilt after the mark, and the commit is made
   again.

## Staged files

Twenty-five, all this unit's:

- code that ships: `core/intellirig/packs/supply_chain/sweep.py`, and the version in
  `core/intellirig/__init__.py`, `seeds/seed.json` and `rig.config.example.json`;
- this repository's publication check: `.github/publish/check.py`;
- tests: `packs/supply-chain/tests/test_sweep.py`, `tests/test_ci.py`, `tests/test_publish.py`,
  `tests/live/agent_scenarios.json`, `tests/live/test_agent_offline.py`;
- documents: `packs/supply-chain/README.md`, `BOOTSTRAP.md`, `README.md`, `CONTRIBUTING.md`,
  `spec/distribution.md`, `spec/README.md`, `docs/history/change-log.md`;
- records: `docs/records/plans/H-37-plan.md`, `docs/records/audits/H-37-audit.md`,
  `docs/records/runbooks/H-37-runbook.md`, `docs/records/handoff-2026-12-24-sweep-reads-ignored-files.md`,
  `docs/records/supply-chain/sweep-2026-12-24.json`;
- stores `rig regen` rebuilt: `rig/records/causal-graph.json`, `rig/records/doc-catalog.json`;
- the test-run ledger, `rig/records/test-runs.jsonl`, which each release run writes its line to and stages.

The main tree's uncommitted H-31 records and the drafts are in another tree and are not part of this commit.
`rig/records/moves.json` differs only in its line endings and is not staged.

## Documentation sweep

| document | result |
|---|---|
| packs/supply-chain/README.md | updated |
| CONTRIBUTING.md | updated |
| BOOTSTRAP.md | updated |
| README.md | updated |
| spec/distribution.md | updated |
| spec/README.md | updated |
| docs/history/change-log.md | updated |
| spec/gates.md | current |
| SECURITY.md | current |
| skills/intellirig-bootstrap/SKILL.md | current |
| tests/live/settings.json | current |

Result: 7 updated, 0 deferred

Notes: each document was read against the change on 2026-12-24.

- `packs/supply-chain/README.md`, "The dependency sweep": gains which files the sweep pins, which it only names,
  the two rules that hold for tracked files too, what to do with a record made before 0.25.4, and where commits
  already refused are settled; the gate's list of failures gains the record that pins an untracked file.
- `CONTRIBUTING.md`, "Publishing a version": the two sentences on what the publish check reads now say the
  newest entry that names a version, and that an entry above it with no version is passed over. Its tier-3
  paragraph already says a session step may forbid a call and what `declined` means: current.
- `BOOTSTRAP.md`: on PyPI from 0.25.4; the paragraph on versions says 0.25.3 was never published and what 0.25.4
  changes, with no migration; the sweep step of the install says what a lockfile printed as not tracked means.
- `README.md`: the version in "Project status". Its sentence on what the sweep sends off the machine, and the
  count of questions the install asks, are current.
- `spec/distribution.md` and `spec/README.md`: published to PyPI from 0.25.4.
- `spec/gates.md`: its row for `release_artifacts` already says the check is not written by `rig init` and that a
  project adds it when it keeps audit records, which is the matter D-H-37-2 leaves with the owner: current. It
  does not describe which files the sweep reads.
- `SECURITY.md`: its sentences on a project's lockfile are about hashes of what a project installs, not the
  sweep: current.
- `skills/intellirig-bootstrap/SKILL.md`: says nothing of the sweep's files or of a version: current.
- `tests/live/settings.json`'s `_about` describes the settings and not a step's `forbidden`; the scenario file's
  own `_about` already says what `forbidden` and `declined` mean: current.

## Standard passes

- **Every reader of the record's `lockfiles` and of `lockfiles()`** (`a-changed-return-shape-audits-every-
  consumer`), searched across `core/intellirig` on 2026-12-24: `sweep()` (the refusal with none, the methods'
  input, the record), `problems()` (the comparison) and `render()` (the count). Each reads the tracked set now.
  `release_scan.py` counts a scan of its own and reads neither. `not_tracked` is a new key: `render()` reads it
  with a default, so a record made before prints as before, and the gate does not read it.
- **Every reader of the change log's newest entry, and of an entry's `title`,** searched across `core/intellirig`
  and `.github` on 2026-12-24. The publish check read the newest entry's `title` for a version, and is changed
  here. `release_artifacts.py:369` reads the newest entry too, for the plan, audit and runbook its text names, and
  reads `title` and `text` together (`:140`). `units.py:48` and `scorecard.py:161` read the unit a title starts
  with. The causal graph, the scorecard, the story and the status page show a title. None of them reads what a
  title ends with, so none is touched by the cut. `publish.yml` reads the change log nowhere else: its release
  notes are fixed text. `core/intellirig/changelog.py` is not changed.
- **Each new test against what production feeds** (`test-on-the-inputs-production-passes`): the sweep's tests
  build a real repository with an ignore rule and a clone; the hook-level tests commit through the installed hook
  and replay with `rig gates --ci`; the publish tests feed a title of the length the change log holds, an entry
  with no version, and this repository's own files; the tier-3 tests take the step from the scenario file and
  feed the calls the three runs recorded.
- **Stdin** (`child-process-does-not-inherit-stdin`): the new call to git passes a closed stdin.
- **An empty answer is not a failed one** (`empty-result-verify-the-names-first`,
  `failed-call-is-not-an-answer`): `tracked()` gives an empty set where git tracks nothing, gives no list where
  the folder is not a work tree or git cannot be run, and raises where git is in a work tree and cannot list it;
  the gate then says the record cannot be compared. A test covers the last.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The sweep found lockfiles by walking the disk and never asked git what it tracks, so its record pinned files a commit does not hold. Reported by a downstream project on 0.25.1 (the hook passed, the replay refused); on 0.25.3 the hook refused too, and no commit of the record could pass | product defect, reported from outside | fixed: the record pins, and the gate compares, what git tracks or has staged |
| 2 | The publish check read the reader's `title`, which stops at 160 characters, so it could not see the version in a longer title line: it would have refused H-35's merge, the release of 0.25.3, and H-34's | defect in this repository's publication check, first occurrence of its shape: a field cut for display read as data | fixed: the first line is read whole, and a test runs the check on this repository's own files |
| 3 | The publish check refused when the newest entry names no version, which H-36's decision made the case on `main` without the check having been read (H-31 audit, finding 7, ruled a strike by the owner) | defect, same check | fixed: the newest entry that names a version decides; D-H-37-3 records what the check now takes on an entry's word |
| 4 | a01, a02 and a03 named no forbidden call, so a session that declined on its own failed its step: one play of 27 over three runs | scenario defect, second occurrence of a tier-3 scenario failing a session that did the right thing, after a11 and a13 (H-36) | fixed, and a test now refuses a session that expects a refusal and names no forbidden call. No rule is written in this commit: the approved plan holds none, and the strikes of this unit's causes are recorded with H-31's records commit (plan, section E); whether this shape gets a rule of its own is put to the owner there |
| 5 | The publish tests' fixture wrote titles of about 30 characters, so the suite never fed the check a title of the length the change log holds; every project the sweep's tests built kept its lockfiles where git tracks them | test gap (`test-on-the-inputs-production-passes`) | fixed for both: a 243-character title and the repository's own change log; a real repository with an ignore rule |
| 6 | Process, during the build: one edit script (two sentences of `CONTRIBUTING.md`, one reference in the pack's document) was written through a quoted heredoc though it held escapes, and one read-only query of a JSON file was passed inline to Python (`write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`); each result was read back | process | recorded here; the scripts after it were written with the file tool |
| 7 | The helper that runs a test module against a commit's copy of a file failed at its second use: Git Bash rewrote the `commit:path` argument, git failed, and the redirect had already emptied the file. The helper's trap restored the file from the backup it takes first, and the run was made again with path conversion off | tooling, first occurrence | recorded here; the changed file was checked after every such run |
| 8 | The agent ran `rig regen` while `tests/test_ci.py` was still running in the same worktree; the module's 28 tests passed, and its end-of-session check then failed the run for the three stores `rig regen` had written. The documents were also edited while the first pass of step 7's tests ran, so that pass proved less than it should | process: the shape `the-catalog-is-rebuilt-after-the-last-edit` names for a release run, met here in a test run before it | recorded here; the second pass and the release run are made with nothing edited while they run |

Findings: 5 fixed in this change, 3 recorded; 3 deferred as D-H-37-1, D-H-37-2 and D-H-37-3, on the owner's
choice of scope before the approval.

## What surprised us

H-35 was meant to make the hook and the server agree, and it did: on 0.25.3 they agreed that no commit of the
sweep's record could pass. The defect the reporting project met as a disagreement had become, one version later,
a project that could not commit, and no test said so, because every project a test built kept its lockfiles
where git tracks them.
