---
librarian:
  class: record
  as_of: "2026-12-21"
---
# H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passed the suite, reviewed by a code owner when it is not the owner's own (0.25.0): audit

**Date:** 2026-12-21
**Scope:** `docs/records/plans/H-31-plan.md`, approved 2026-12-21T06:08:44Z, with Amendment 1.
**Verdict:** code complete; L1 to L3 below; M1 to M5 are the owner's, after the push.

## The owner's rulings during the unit

- 2026-12-21: "lets start with H-31 next". The draft was vetted against `817e035` and moved out of `drafts/`
  (`a-picked-up-draft-leaves-the-drafts-folder`); what the vetting changed is in the plan's appendix.
- 2026-12-21, about 05:28Z: decisions O1 to O8, each as recommended, in the session's question form.
- 2026-12-21: the owner registered `intellirig.dev`, then: "ok good conduct and security emails are ready to go".
  The code of conduct names `conduct@intellirig.dev`; `SECURITY.md` names `security@intellirig.dev`.
- 2026-12-21T06:07:28Z: "H-31 plan approved as written". Not recorded: `rig approve` refused the plan, whose text
  named H-13's row `A17`, which this plan's table lacks. Four mentions of H-13's rows were reworded.
- 2026-12-21T06:08:44Z: "H-31 plan approved as written", on the reworded text. Sealed to `9489feef07e1`; left
  D-H-11-2, D-H-13-1, D-H-20-9, D-H-29-8, D-H-30-4.
- 2026-12-21T06:23:57Z: "Amendment 1 approved". Not recorded: `rig approve` refused, Amendment 1's text naming
  H-27's row `A26`. Two mentions were reworded.
- 2026-12-21T06:24:34Z: "Amendment 1 approved", on the reworded text. Sealed to `421b90964334`.
- 2026-12-21T06:32:23Z: "Amendment 2 approved". Sealed to `1d977af60876`; left D-H-27-8.
- 2026-12-21T06:35:14Z: "yes, waive D-H-24-1 for the H-31 commit". The overdue oracle finding on D-H-24-1 is
  waived for this commit only; the commit message carries the words as `Waived-by:`.
- 2026-12-21T17:03:16Z: "yes amendment 3 approved." Sealed to `91634ff5dc8b`; D-H-11-1 and D-H-9-2 left, D-H-29-10
  left.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| rig-graph `check_freshness` | fresh, generation `b64cc590da24`, canary ok, 2026-12-21 | freshness before the plan-time lookup | |
| `causal_graph --check` | current (71 entries, 161 deferrals, 121 rules), 2026-12-21 | freshness before the lookup | |
| `causal_graph --query-files` | ran | the plan-time do-not-repeat lookup, 35 paths | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh` 2.83.1, logged in as the owner | available | read-only GETs: the repository's state, its check runs' app id, each action's release and commit | |
| GitHub's documentation, through a fetching agent | available | the ruleset fields and how rulesets combine, below | |
| `tests/isolated/run.py` container and sandbox | not used | no test of this unit writes or runs a destructive script | |

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-21.json`, 2026-12-21T06:09:06Z, by the built-in lookup (the OSV API) over
the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 3 package versions, no finding. One line
of `core/requirements.txt` is a range and has no version to look up, as before. Run at the start of the build,
before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-21T17:06:21Z, over 41 paths changed since `1af9c3637da4`, the last commit that changed a log.

```
.github/CODEOWNERS (created):
  [OPEN ] D-H-31-2 blocked_by:owner cat:ops (declared 2026-12-21)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/publish/check.py (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/rulesets/main-review.json (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/rulesets/main.json (created):
  [OPEN ] D-H-31-4 blocked_by:owner cat:ops (declared 2026-12-21)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/rulesets/release-tags.json (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/workflows/publish.yml (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
.github/workflows/tests.yml:
  [OPEN ] D-H-30-4 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-3 blocked_by:owner cat:harness (declared 2026-12-21)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
CODE_OF_CONDUCT.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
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
SECURITY.md:
  [OPEN ] D-H-9-2 blocked_by:owner cat:close (declared 2026-11-30)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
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
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/analysis/2026-12-21-paper-gap-register.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-31-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-31-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-32-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-33-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-31-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-21.json (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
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
rig/memory.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/rulings.json: none (no entry, open deferral or rule has touched this file)
rig/records/sessions.jsonl: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-destructive-fixture-runs-first-where-nothing-can-be-lost.md:
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-records-commit-is-a-tested-commit.md (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
rules/local/overlays/derive-conventions-from-the-corpus.md:
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/the-plan-is-in-its-gate-form-before-the-owner-rules.md:
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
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
skills/intellirig-bootstrap/SKILL.md:
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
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
spec/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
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
tests/isolated/run.py:
  [OPEN ] D-H-27-8 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/test_live_offline.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_package.py:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_publish.py (created):
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-records-commit-is-a-tested-commit` | Carried in from H-30 on the owner's word, the rule itself and its first entry. This commit is a release, so the full suite runs anyway; the records commit after it reads this commit's message first, waives what is due, and runs with `RIG_FULL=1` |
| `derive-conventions-from-the-corpus` | The check sits beside the workflow that runs it, as `.github/diagnose/windows_crash.py` does, and is loaded by its test the same way; the runs are read as `tests/live/release_check.py` reads them; this audit and the runbook follow H-30's |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | Struck twice (2026-12-21): the plan and Amendment 1 each cited another plan's row by its bare id; both checks the rule names passed and `rig approve` refused. Reworded, ruled again; strikes in the overlay; D-H-31-5 proposed. Amendment 2 was checked for every row id it names before it was put to the owner |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Every file of this unit, the workflow, the check, the rulesets and the tests, was written with the file tools; no heredoc ran |
| `a-change-the-guard-judges-by-leaves-every-repair-open` | Nothing the guard reads to decide changed: no settings, hook, surface or config. The approval's `at` field, which the guard reads, was corrected to the owner's message's time; the plan file stays editable, and `rig approve` and the file tool can both repair it |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | No test of this unit writes or runs a destructive script: the check's fixtures are version files and a git repository in pytest's temporary folder. Its own text changed by Amendment 1, its meaning kept |
| `a-layout-change-ships-its-migration` | Decision 19: nothing `rig init` writes changes and no project file moves; `BOOTSTRAP.md` "Updating" says 0.25.0 needs no migration |
| `a-one-off-script-is-a-file` | No one-off script was written; every probe was a single `gh` or `git` command |
| `a-requirement-added-after-approval-is-an-amendment` | Two, each approved before it was built: Amendment 1 (the route without Docker) and Amendment 2 (the row for D-H-27-8) |
| `an-asserted-line-moves-with-its-test` | Searched before each change: the triggers of `tests.yml` (no test), the documents' install lines (no test), the refusals of `tests/isolated/run.py` (no test), `README.md:98` (`test_docs_sweep.py`, a57, now "nine"), the code of conduct (`test_self_hosted.py:313-322` restores the contact before hashing; unchanged) |
| `harness-surface-is-declared` | No agent setting, hook, git hook or server registration changed; `rig/surface.json` is unchanged |
| `never-truncate-a-gate` | Every gate and test run in this unit ran bare; no output was piped through a filter |
| `normalise-before-converting-a-fixture` | The workflows are parsed with PyYAML and `on`, read as the boolean `True`, is brought back to its name before any comparison (`workflow()` in `tests/test_publish.py`); fixture files are written with `newline="\n"` |
| `plan-vetted-against-the-codebase` | Done before the plan was put to the owner, at `817e035`; the appendix lists what changed |
| `scan-what-ships-at-the-start` | `docs/records/supply-chain/sweep-2026-12-21.json`, before any code changed: no finding |
| `the-rig-checks-itself-before-green` | L3, below: `python core/intellirig status` and `memory --health` after the last change |
| `a-mode-variable-never-reaches-the-suite` | The tests were run with only `PYTHONPATH` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD` set, as tier 1 sets them; no `RIG_` variable |
| `consult-the-operations-manual-first` | The release follows `CONTRIBUTING.md` "To commit" and "How a release is made here"; the tools' own `--help` was read before `approve`, `lookup`, `sweep` and `acceptance_table` were run |
| `the-catalog-is-rebuilt-after-the-last-edit` | `python core/intellirig regen` runs after the last document edit, before L1; what it writes is staged |
| `the-documents-are-swept-at-the-end-of-every-unit` | The documentation sweep, below |
<!-- lookup:auto:end -->

## What the documentation says, and what a rehearsal settles

Read on 2026-12-21 for the files written; quotes as served.

- **Rulesets, the request body** (docs.github.com/en/rest/repos/rules, "Create a repository ruleset"): `name` and
  `enforcement` required; `target` one of `branch`, `tag`, `push`; `enforcement` one of `disabled`, `active`,
  `evaluate`, "evaluate" "only available with GitHub Enterprise". `bypass_actors[].actor_type` one of
  `Integration`, `OrganizationAdmin`, `RepositoryRole`, `Team`, `DeployKey`, `User`; for `OrganizationAdmin`,
  `actor_id` is ignored; `bypass_mode` one of `always`, `pull_request`, `exempt`: "`pull_request` means that an
  actor can only bypass rules on pull requests". `ref_name.include` "Also accepts `~DEFAULT_BRANCH`". The rule
  `pull_request` requires `dismiss_stale_reviews_on_push`, `require_code_owner_review`,
  `require_last_push_approval`, `required_approving_review_count`, `required_review_thread_resolution`;
  `allowed_merge_methods` one or more of `merge`, `squash`, `rebase`. `required_status_checks` requires
  `required_status_checks` (`context`, optional `integration_id`) and `strict_required_status_checks_policy`.
  `update` requires `update_allows_fetch_and_merge`. The test `tests/test_publish.py` holds the three files to
  exactly these fields (A7).
- **Layering** (about-rulesets, "About rule layering"): "A ruleset does not have a priority"; "If the same rule is
  defined in different ways across the aggregated rulesets, the most restrictive version of the rule applies." This
  is decision 5's design: `main.json`, which nobody bypasses, holds tier 1; `main-review.json` holds the review.
- **Not documented, settled by a rehearsal:** whether a bypass in one ruleset reaches the rules of another (M1:
  the owner's failing pull request must stay unmergeable with the bypass of `main-review.json`); how a tag ruleset's
  `ref_name` is written (the REST examples write branches as `refs/heads/...`; GitHub's own tag recipes use only
  `~ALL`), written `refs/tags/v*` and settled by M2 (the second account's tag is refused); whether a pull request's
  author satisfies the code-owner rule on their own pull request (M1, M2).
- **The GitHub Actions app id** is not in the documentation read. It was read from this repository: `gh api
  repos/InsightOpus-Inc/IntelliRig/commits/817e035/check-runs` gives `app_id` 15368, `app_slug` `github-actions`, on
  each of the 8 check runs. `main.json` requires `tier 1` from that app.
- **`actions/attest` v4.2.2** (its README and `action.yml` at the pinned commit): "No `sbom-path` or predicate
  inputs | Auto-generates SLSA build provenance"; the job needs `id-token: write` and `attestations: write`;
  "Artifact attestations are available in public repositories for all" plans, which is why `attest` runs only while
  the repository is public.
- **`pypa/gh-action-pypi-publish` v1.14.3** (its README at the pinned commit): trusted publishing needs `id-token:
  write` and "cannot be used from within a reusable workflow"; TestPyPI is `repository-url:
  https://test.pypi.org/legacy/`; attestations are generated by default; it runs in GNU/Linux jobs only.
- **`gh release verify`** and **`gh attestation verify -R`**, which `SECURITY.md` gives, exist in gh 2.83.1 with
  those arguments (`--help` read).

### Every action, its tag and its hash

Each read with `gh api repos/<action>/git/ref/tags/<tag>` (an annotated tag resolved to its commit) on 2026-12-21,
the tag being the action's latest release (`releases/latest`).

| action | tag | commit | used in |
|---|---|---|---|
| actions/checkout | v7.0.1 | 3d3c42e5aac5ba805825da76410c181273ba90b1 | tests.yml, publish.yml (already pinned) |
| actions/setup-python | v7.1.0 | 6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 | tests.yml, publish.yml (already pinned) |
| actions/upload-artifact | v7.0.2 | cf430e030ddbb5b0abf93d22962f4752f3646cd9 | live.yml, publish.yml (the same as live.yml's) |
| actions/download-artifact | v8.0.2 | 9000827ccba6bdab643e8b6fd33ac0654aef8333 | publish.yml |
| actions/attest | v4.2.2 | 1e69f48acb82d1966a394da916b4c1698aa569d6 | publish.yml |
| pypa/gh-action-pypi-publish | v1.14.3 (annotated) | 7245906fb61fa33a13554f9d5fb856fe61758086 | publish.yml |

## Sections A and B: `main`, and the code owners (decisions 1 to 7)

- `tests.yml`: the job `tier 1` needs `suite`, runs with `always()`, and passes only when `needs.suite.result` is
  `success`; `push` is limited to `main`; `cancel-in-progress` is false for `refs/heads/main`; the short matrix is
  taken only for a push to a private repository. The header comment says so, and the note to edit the matrix on the
  day of going public is gone.
- `.github/rulesets/main.json`, `main-review.json`, `release-tags.json` and `.github/CODEOWNERS` (the owner's login,
  `balajilx`, read with `gh api user`; the only collaborator).
- Tests: A6, A7, A8 in `tests/test_publish.py`; A1 in `tests/live/test_live_offline.py`, now over every workflow
  found by a glob, with a fixture holding two actions named by a tag and a branch.

### Audit pass after sections A and B

- A job that fails or is cancelled in the matrix gives `needs.suite.result` other than `success`, and `tier 1`
  fails; `always()` keeps it from being skipped and read as green.
- Searched before the triggers moved (`an-asserted-line-moves-with-its-test`): no test asserted them; the pin test
  and `tests/test_diagnose_windows.py` read `tests.yml` and still pass. The same search found the route for a
  machine without Docker relying on a pushed branch's run: Amendment 1.
- A miss, recorded where it happened: the plan's approval was recorded without `--at`, so it carried the time the
  tool ran, 06:08:51Z, not the owner's 06:08:44Z. The guard refused the first code edit for it. `rig approve`
  refuses a second approval of a sealed plan, so the field was set by hand to the time read from the session
  transcript, as the guard's message asks; the seal (`approve --show`) held. Amendment 1 was recorded with `--at`.

## Section C: the publication (decisions 8 to 14)

- `.github/workflows/publish.yml`: six jobs. `verify` (`contents: read`, `actions: read`) runs the check; `build`
  (`contents: read`) builds the wheel with the arguments `tests/test_package.py:86` uses, installs it into a fresh
  environment, compares the version, writes `SHA256SUMS`; `attest` (`id-token`, `attestations`) only while public;
  `publish-pypi` for a tag in `pypi`, `publish-testpypi` by hand in `testpypi`; `release` (`contents: write`) makes
  or completes the GitHub release. The jobs holding `id-token: write` check out nothing and run no script.
- `.github/publish/check.py`: standard library and the change log's one reader (`core/intellirig/changelog.py`);
  a malformed tag, a version file that differs, a change log naming another version, a commit not on `main`, and
  tier 1 not finished, failed, absent or unreadable are each their own refusal.
- Tests: A2, A3, A4, A5, A10 in `tests/test_publish.py`.

### Audit pass after section C

- The check reads the tagged commit's own tier 1 run, started by a push. With merge commits, a tag on the pull
  request's head commit finds only `pull_request` runs and is refused; the tag goes on the merge commit, whose push
  to `main` runs tier 1. `CONTRIBUTING.md` "Publishing a version" says so.
- `attest` is skipped while the repository is private, and the publish jobs need it, so nothing publishes from a
  private repository (O1). A run on TestPyPI therefore also waits for M3.
- `failed-call-is-not-an-answer`: a `gh` call that fails raises, and `check` turns it into its own refusal, never a
  pass (A5). `git merge-base` exiting other than 0 or 1 is a refusal too.
- `child-process-does-not-inherit-stdin`: every child the check starts has `stdin=DEVNULL`; A5 asserts it for `gh`.
- `test-on-the-inputs-production-passes`: A5 feeds `tier_1_problem` the fields the REST API returns for a workflow
  run (`event`, `head_sha`, `status`, `conclusion`, `created_at`), as the existing fake does for `live.yml`.
- A test written wrong at first, found by its own run: A5's list of other refusals spelled one more briefly than
  the parameter, so that case compared against itself. Fixed in the test; the check did not change.

## Sections D and E: tags, releases and the documents (decisions 15 to 21)

- No code for D: the tag rule is `release-tags.json`; release immutability is the owner's setting at M3.
- The documents of decision 17, and `tests/test_package.py:138` (decision 18). The version is 0.25.0 in the three
  files; `BOOTSTRAP.md` "Updating" says 0.25.0 needs no migration.
- One departure from decision 17's wording: `CONTRIBUTING.md` "To commit" keeps step 6, the pre-push gate, which
  `a-records-commit-is-a-tested-commit` cites, and the pull request is a new step 7, where the plan said step 6
  "becomes" it. Nothing the plan requires is lost.
- Tests: A9 and A11 in `tests/test_publish.py`. A9's matcher at first also matched "not yet on" in
  `BOOTSTRAP.md:401`, about a setting; it now names an index, and a test holds that case.

## Amendment 1: a branch's Windows jobs run on its pull request

The rule `a-destructive-fixture-runs-first-where-nothing-can-be-lost` ("How to apply"), `CONTRIBUTING.md:111-112`
and the two refusals of `tests/isolated/run.py` name the branch's pull request, or `gh workflow run tests.yml --ref
<branch>`. No test asserted the old refusals; the phrases H-27's test asserts stay. A11 holds it.

## Amendment 2: the row for D-H-27-8

Amendment 1 changed `tests/isolated/run.py`, on which D-H-27-8 is open. It has its row, `leave (owner)`.

## Release run 1, and Amendment 3

The first release run over the staged change, started as the hook starts it, 2026-12-21T06:34:36Z
(release-a05df8f7ae0f-20261221T063436Z): every commit gate ok but the plan gate; shards 1, 2 and 3 ok; shard 4 890
passed and 1 failed (the self-hosted test that runs the plan gate); memory health, mcp health and release artifacts
ok; the oracle deadline failed on D-H-24-1 alone, which the owner waived.

The plan gate named three things: the acceptance rows still open; D-H-29-10, which rides with
`derive-conventions-from-the-corpus`, struck by the carried-in overlay, had no row; and the plan took D-H-11-1 and
D-H-9-2, which the entry does not resolve, because the owner's steps M5 and M3 complete them after the push.
Amendment 3 leaves those two and D-H-29-10 to the owner; decision 20 already said the two close only when done.

## L1 to L3

- L1: release run 2, 2026-12-21T17:07:03Z to 17:42:39Z (release-f1dc014cb23e-20261221T170703Z), after
  Amendment 3, `lookup --write` (41 paths, 20 rules answered) and `regen`: every commit gate ok but the plan gate,
  which named only the open rows; shard 4 890 passed and 1 failed, the self-hosted test that runs the plan gate;
  the rest ok, the oracle deadline with the owner's waiver of D-H-24-1. A1 to A11 are marked from this run.
- L2: a fresh clone of `817e035`, the staged change applied with `git apply --index` (36 files, 0 untracked),
  `rig join`, then the release run, 2026-12-21T17:44:17Z to 18:18:55Z (release-0592d8706948-20261221T174417Z):
  the same result, the plan gate naming only L2 and L3. `git apply` warned of trailing spaces in 24 lines: the lines
  `lookup --write` copies from the tool's report into this audit; no gate reads them.
- L3: 2026-12-21T18:19:08Z to 18:20:05Z, after the last change. `memory --health` exit 0, every check passing but
  check 5 (WARN, no canaries named, as in H-27 to H-30). `status --json` exit 0, verdict failing for the plan gate's
  and the tests' last run, release run 2, while L1 to L3 were open. Its attention list holds only what was there
  before this unit (the oracles of 2026-11-30, D-H-11-2, D-H-24-1 waived, D-H-28-18 on `README.md`, which H-28 to
  H-30 also changed), the benches with no one to rule, and this plan, open until its entry is committed. Nothing
  failing that this unit made.

## After the commit

- 2026-12-21T18:28:29Z: "L3 accepted, commit H-31 with that message". Committed as `bf33e91`; its release run
  passed (release-8c4ae04ae5df-20261221T182917Z).
- "yes, push main to GitHub": the pre-push gate passed the commit; `817e035..bf33e91` pushed. Tier 1, run
  50883321062, passed, `tier 1` among its jobs (P1). A push to the private repository ran both systems on py3.10.
- The owner, on how this unit's records are committed: "yes, one records commit after M5". Each result below is
  written here as it happens and committed once, after M5; earlier only if H-32 must commit first. (Since: those up
  to M2 went in with the README, on the owner's word; see "The README, rewritten before the repository is public".)

## M1: the rehearsal of the rulesets

In `intellirig-e2e/h31-rulesets-rehearsal`, private, on the Team plan, the owner an active admin. Its content: a
one-step suite that fails when a file `FAIL` is at the root, `tests.yml`'s `tier 1` job as it is, this repository's
`CODEOWNERS`, and the three committed ruleset files, applied with `gh api .../rulesets --method POST --input`.

- A miss, recorded where it happened: the steps were first handed to the owner in bash, on a Windows machine whose
  shell is PowerShell 5.1. The owner: "ok i am on windows. need powershell equivalents. you should know by now".
  They were given again in PowerShell. A second occurrence compiles a rule.
- Step 3, the owner pushing straight to `main` after the rulesets: refused. GitHub answered `GH013: Repository rule
  violations found for refs/heads/main`, naming "Changes must be made through a pull request." and "Required
  status check "tier 1" is expected."; `! [remote rejected] main -> main (push declined due to repository rule
  violations)`.
- Step 4, pull request 1, whose suite fails (run 50924590683: `suite` fail, `tier 1` fail). Tried first while the
  check had not yet reported (`gh pr checks --watch` started before the run was registered): `gh pr merge --merge`
  answered "is not mergeable: the base branch policy prohibits the merge."; with `--admin`, "Repository rule
  violations found / Required status check "tier 1" is expected.". Tried again once it had failed: the same
  refusal without `--admin`; with `--admin`, "Required status check "tier 1" is failing.". Refused either way, the
  bypass included.
- Step 5, pull request 2, whose suite passes (run 50925030244: `suite` and `tier 1` success). `gh pr merge --merge`:
  "is not mergeable: the base branch policy prohibits the merge." (no code owner's review); with `--admin`:
  "Merged pull request ... #2". On GitHub: merged 2026-12-21T23:27:27Z by the owner as `b6d51b7`, "Merge pull
  request #2 from intellirig-e2e/m1-pass", two parents, so a merge commit. The rule suites of `refs/heads/main`:
  5999437000 at 23:27:26Z `bypass`, the merge; 5999403223, 5999380697 and 5999358277 `fail`, the refusals of
  steps 4 and 3.
- Step 6, the owner pushing `v0.0.1` on `b6d51b7`: created. Its rule suite, 5999458932 at 23:28:43Z on
  `refs/tags/v0.0.1`, is `bypass`: `release-tags.json`'s pattern `refs/tags/v*`, which the REST page does not
  document, applies to the tag, and the owner passed by the bypass list, not by the rule being absent. This settles
  what the documentation left open.

## M2: as an account that is not an administrator

The fork account of H-13's setup for tier 2, created by the owner on 2026-12-21, two-factor on, added to the
rehearsal repository as a direct collaborator with `write`, not a member of the organization. On the Team plan an
outside collaborator on a private repository takes a paid seat; the owner made the throwaway repository public for
M2 rather than buy one, its content (the rehearsal workflow, `CODEOWNERS`, the three ruleset files) all public at M3
anyway. The rulesets were unchanged (30167865, 30167866, 30167867, active). M2 was played in the browser, as the fork
account in a private window, so that no second credential was stored on the machine this repository is worked from.

- Step 2: the fork account edited `README.md` on a new branch `m2-pass` and opened pull request 3. Its merge box:
  "Review required / Code owner review required by reviewers with write access." and "Merging is blocked / Waiting
  on code owner review from balajilx.", the merge button disabled. GitHub had requested the owner's review as a code
  owner. Once both checks had passed ("All checks have passed", `tests / tier 1` marked Required), the merge was
  still blocked, on the review alone.
- Step 3: the owner approved pull request 3 from their own session. The merge box: "Changes approved", "All checks
  have passed", "No conflicts with base branch", the merge button enabled for the fork account.
- Step 4: the fork account merged it, 2026-12-21T23:59:35Z, as `725d0ff`, two parents (`b6d51b7`, `8d99c7e`), so a
  merge commit. Its rule suite on `refs/heads/main`, 5999975368, is `pass`: no bypass, every rule met.
- Step 5: the fork account, through "Draft a new release" with a new tag `v0.0.2` on `main`: refused. GitHub
  answered "Tag could not be created. Pre-receive hooks failed. Repository rule violations found / Cannot create ref
  due to creations being restricted." and, on the form, "published releases must have a valid tag". Its rule suite,
  6000006486 on `refs/tags/v0.0.2`, is `fail`; the repository's only tag is `v0.0.1`.
- The owner deleted the rehearsal repository, with it the fork account's access; GitHub no longer resolves it. The
  fork account is kept for tier 2. 2026-12-22T00:15:26Z: "repo deleted, M1 and M2 passed"; M1 and M2 settled.

## M3: this repository's settings, then public

- The scan of all history for secrets, 2026-12-22T00:16:31Z, with `HEAD` and `origin/main` at `bf33e91`: the script
  an earlier session left in its scratch folder (D-H-29-3), read whole before it ran; it reports where and what kind,
  never the matched text. 120 commits, 147,772 added lines: 0 secret-like files, 0 pattern hits. Its self-test is
  gone with that session, so it was written again: a new repository in this session's scratch folder with one fake
  of each of the 11 kinds and a `.env`; the scan found 11 of 11 and the file.
- A miss, recorded where it happened: H-29 scanned before each push, and the push of `bf33e91` went without that
  scan. The scan above covers that commit and found nothing. A tool for it is D-H-29-3, the owner's.
- The plan's own reading of GitHub says that on the Team plan required reviewers on an environment work on public
  repositories only, and M3 orders the environments before the repository is made public. While private they
  cannot hold their reviewer. The owner, 2026-12-22T00:29:30Z: "yes, set environments after making it public". M3
  runs: the rulesets, the repository public, the environments, the security settings. The window between is
  harmless: no publisher is registered on either index before M4 and M5, and only the owner can create a `v*` tag.
  The approved text is unchanged; what M3 expects is the same.
- The owner applied the three files: 30171489 (`main.json`), 30171491 (`main-review.json`), 30171494
  (`release-tags.json`), all active. P2, each read back and compared field by field with its file: names, targets,
  enforcement, conditions, bypass lists and rule types equal; every parameter the files set equal, but one. Two
  things the files do not say:
  - GitHub holds three `pull_request` parameters the files do not set: `required_reviewers: []`,
    `dismissal_restriction` off, and `require_extra_approval_for_unattributed_changes: true`. The last is documented
    (docs.github.com/en/rest/repos/rules, read 2026-12-22): "When Copilot opens a pull request without a human
    collaborator, require one more approving review if a non-zero approval count is required."; the rules page:
    "is enabled by default, for both new and existing rulesets" and "This setting has no effect if the ruleset
    requires zero approvals". So it does nothing in `main.json` (0 approvals) and asks two approvals of a pull
    request Copilot opens on its own under `main-review.json`. A public preview; stricter, never looser.
  - The tag rule `update` reads back as `{"type":"update"}`, without the `update_allows_fetch_and_merge: false`
    the file sets, which the REST schema marks required. The documentation does not say what its absence means.
    Moving a tag was not rehearsed in M1 or M2. Nobody but the owner can create a `v*` tag (M2), so nobody else has
    one to move.

## The README, rewritten before the repository is public

With the rulesets applied and before the step that makes the repository public, the owner held that step:
"hmm i think it needs a tuneup on readme before it is live" (2026-12-22T00:33:52Z). The README is the project's
front page on GitHub and, as the wheel's long description, on PyPI. It was drafted outside the repository and
reworked with the owner until they agreed the layout, then written in.

- What changed, in order on the page: the opening says what IntelliRig is for in plain words, a short story told
  as a GIF (one instruction becoming a rule, then a check, and `rig story` counting the drift it still catches), with
  the same story as text under it; why it matters; a real refusal; highlights; a map of the stages of work, what
  enforces each and the judgment that builds up; how the record spreads engineering know-how to people in every
  role; what is measured and what stays on the team's machines; the four ways in (try it, try it alone, set it up,
  join), once per machine and once per project; project status in three honest lines; links to the rest. The
  54-row table "What is built today" left the README: no README of the eight popular projects compared keeps one,
  and the same map is `spec/README.md`, linked.
- No code and no test changed. The draft was made to pass the tests that read the README as they stand: the title
  stays `# intellirig`; the section holding the install, the skill and the bootstrap in that order is still
  `## Quick start`; the rule counts stand in a two-row table; the questions sentence keeps its words. Those tests,
  150, passed against the draft in a worktree of `bf33e91` before it was written in: `test_bootstrap.py`'s quick
  start, `test_docs_sweep.py` a57 and H-28 A11, `test_docs_cover.py`, `test_publish.py` and `test_package.py`'s
  index page.
- A miss, recorded where it happened: that search for the tests reading the README covered `tests/` and not
  `core/tests/`. The commit's release run, release-706422d387f4-20261222T022543Z (2026-12-22T02:25Z to 02:59Z),
  passed every gate and three shards and failed one test in shard 4, 890 passed:
  `core/tests/test_mark.py::test_the_readme_opens_with_the_mark_for_each_theme`, which holds the logo at the
  top of the README to its relative paths under `docs/brand/`. The draft had pointed the logo at its full address.
  The logo is back on its relative paths, as before this change; the GIF and the map keep their full addresses,
  which no test reads. Every test folder was then searched (`tests/`, `core/tests/`, the adapters' and the pack's),
  and the 161 tests that read this repository's README passed against it. The commit was made again over a
  second release run. Finding 6.
- What a reader is told that is storyboard and not a recording: the GIF's conversation, rule text and test. Its
  memory-index line is in the format IntelliRig writes, its gate lines are the gates' words, and its year frame is
  `rig story --example`, an invented year, shortened; the text under it says so. Every claim in the measures and
  privacy section was read against the code: the network declaration `registry.py` requires, and the three tools
  that reach the network (the dependency sweep, the supply-chain pack, roles).
- Two images join `docs/brand/`, `intellirig-hero.gif` and `intellirig-map.svg`, each linked by its full address
  so that it shows on PyPI too; `docs/brand/README.md` lists them. The program that draws the GIF's frames stays out
  of the repository: it is code, and no test covers it. Until a unit brings it in, the GIF is rebuilt from the
  owner's copy or redrawn.
- The PyPI version and Python badges show "not found" until the first publication (M5).
- The owner, on carrying this unit's records: "yes, include the H-31 records in the README commit"
  (2026-12-22T02:23:45Z). This commit carries the records written since `bf33e91` (M1, M2, P1, P2 and this audit's
  sections since the commit), so they are committed before the repository is public; the records commit after M5
  carries M3 to M5. It goes in as a pull request under the rulesets, the first here, which the owner merges with
  the bypass.

## Documentation sweep

Each living document decision 17 names, each the map ties to a changed file, read against 0.25.0.

| document | result |
|---|---|
| README.md | updated |
| BOOTSTRAP.md | updated |
| CONTRIBUTING.md | updated |
| SECURITY.md | updated |
| CODE_OF_CONDUCT.md | updated |
| skills/intellirig-bootstrap/SKILL.md | updated |
| spec/distribution.md | updated |
| spec/README.md | updated |
| docs/history/change-log.md | updated |
| AGENTS.md | current |

Result: 9 updated, 0 deferred

Notes: `README.md` also carries the carried-in rule's count ("nine rules of its own"); `CONTRIBUTING.md` is the
document `release.docs_describe` ties to `.github/workflows/*`. `AGENTS.md` names no install line and no trigger.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `CONTRIBUTING.md:402-404` said `main` requires tier 1 and a review, administrators included; GitHub had no protection | doc false | fixed: "Branch protection" says what the rulesets hold and that they hold nothing until applied |
| 2 | The route for a machine without Docker relied on a pushed branch's run, which decision 2 removes | conflict with the plan | fixed by Amendment 1 |
| 3 | Twice, a plan citing another plan's row id passed both checks the rule names and was refused by `rig approve` | process | strikes recorded in the overlay; D-H-31-5 proposed |
| 4 | The approval recorded without `--at` carried the tool's time | process | corrected by hand to the owner's message's time; the seal held |
| 5 | The plan took two deferrals the owner's steps after the push complete, and missed the row for a deferral riding with a rule the carried-in overlay strikes; only the release run's plan gate named both | plan | fixed by Amendment 3 |

| 6 | After the release, the README's rewrite was said to change no test after a search of `tests/` only; `core/tests/test_mark.py` holds the logo's paths, and a release run of half an hour failed on it | process | fixed: the logo's paths restored, every test folder searched; a strike on `an-asserted-line-moves-with-its-test` ("search the tests before saying none change"), to be recorded on its overlay by the records commit after M5 |

Findings: 5 fixed in this change, 0 awaiting the owner. Finding 6, after the release: fixed in the README commit.

## What surprised us

The repository's own rule for where a destructive fixture first runs leaned on a workflow trigger nobody thought of
as part of it. A trigger is an interface: the search for what reads it found the rule.
