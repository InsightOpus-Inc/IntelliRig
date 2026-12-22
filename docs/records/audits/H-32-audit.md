---
librarian:
  class: record
  as_of: "2026-12-22"
---
# H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories: audit

**Date:** 2026-12-22
**Scope:** `docs/records/plans/H-32-plan.md`, approved 2026-12-22T19:22:58Z.
**Verdict:** code complete; A1 and L1 below; A2 and P1 come after the push.

## The owner's rulings during the unit

- 2026-12-22T18:21:33Z, ruling `demo-repositories-stay-private`: "lets proceed with keeping private and no issues
  with traceability of fork account". How it was reached is in H-31's audit, "Step 5: tier 2's setup".
- 2026-12-22: "added second seat. lets proceed." Read back: Team, 2 seats, 1 filled.
- 2026-12-22, the owner's word to commit the two files as an H-31 commit. The plan gate refused it (below), and
  nothing was committed.
- 2026-12-22T19:12:23Z: "option b. small plan, resequence the drafts". The drafts moved up one: H-32 to H-33, H-33
  to H-34. Each got its name, its title and a renumbering line; nothing else in them changed. They are untracked.
- The owner could not read the plan in the worktree: "i wont be able to read and approve until draft is moved out
  to plans". A copy, identical to the worktree's, was put in the main tree's `docs/records/plans/`.
- 2026-12-22T19:22:58Z: "H-32 plan approved as written". Sealed to `271884d94b6d`; D-H-26-1 left. Recorded in the
  main tree, where `rig approve` finds the session's transcript, and the sealed frontmatter carried into the
  worktree by the editor; the two files were compared and are identical.
- 2026-12-22T19:31:10Z: "yes, waive D-H-24-1 for the H-32 commit and commit it". The commit message carries the
  words as `Waived-by:`.
- 2026-12-22T19:39:45Z, ruling `tiers-2-and-3-pass-before-the-first-publication`: "lets go with plan. i am ok with
  tier-2 and 3 before publish. just wanted clarification". Recorded in the main tree's store; it is H-31's, and goes
  with H-31's records commit.
- 2026-12-22T20:14:58Z: "Amendment 1 approved". Sealed to `a5f304770542`; D-H-26-1 and D-H-29-8 left. Recorded in
  the main tree and carried into the worktree as before.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| `causal_graph --check` | current (72 entries, 166 deferrals, 121 rules), 2026-12-22 | freshness before the lookup | |
| `causal_graph --query-files` | ran | the plan-time do-not-repeat lookup, 2 paths | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh` 2.83.1, logged in as the owner | available | read-only GETs of the organization, its installations, the repository's secret names | |
| GitHub's documentation, through a fetching agent | available | forks at deletion, seats for outside collaborators (H-31 audit, "Step 5") | |
| `tests/isolated/run.py` container and sandbox | not used | no test of this unit writes or runs a destructive script | |

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-22.json`, 2026-12-22T19:23:39Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 3 package versions, no finding.
One line of `core/requirements.txt` is a range and has no version to look up, as before. `--check`: current. Run
after the approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-22T20:15:32Z, over 19 paths changed since `bf33e9116b93`, the last commit that changed a log.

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
docs/brand/README.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (3 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/brand/intellirig-hero.gif (created): none (no entry, open deferral or rule has touched this file)
docs/brand/intellirig-map.svg (created): none (no entry, open deferral or rule has touched this file)
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-31-audit.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-32-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-31-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-32-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-31-runbook.md: none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-32-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-22.json (created):
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rulings.json:
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
rig/records/sessions.jsonl: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/settings.json:
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-change-the-guard-judges-by-leaves-every-repair-open` | read: not applicable because the guard reads neither `tests/live/settings.json` nor the rulings store to decide |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | read: not applicable because no test or script of this unit deletes anything |
| `a-layout-change-ships-its-migration` | read: not applicable because no harness file a project holds moves or changes |
| `a-mode-variable-never-reaches-the-suite` | A1 ran with only `PYTHONPATH` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, as the gates set them; no `RIG_` variable |
| `a-one-off-script-is-a-file` | read: not applicable because no script was written |
| `a-records-commit-is-a-tested-commit` | this commit stages the change log, so it is a release run; the overdue oracle finding is put to the owner before the run starts |
| `a-requirement-added-after-approval-is-an-amendment` | no requirement arrived after the approval |
| `an-asserted-line-moves-with-its-test` | the tests that load `tests/live/settings.json` were searched (`tests/`, `core/tests/`); none asserts `fork_account`; A1 passed |
| `consult-the-operations-manual-first` | the commit, the release run and the pull request follow `CONTRIBUTING.md`, "Working under the harness" |
| `derive-conventions-from-the-corpus` | plan, audit and runbook follow H-15's and H-31's; the drafts' renumbering lines follow the earlier ones |
| `harness-surface-is-declared` | the guard refused a shell copy of the rulings store; it was changed through the editor (The worktree) |
| `never-truncate-a-gate` | the gates and A1 were read whole |
| `normalise-before-converting-a-fixture` | read: not applicable because no fixture was written |
| `plan-vetted-against-the-codebase` | the plan's line references were read in the code before it was presented: `github_backend.py:318-320`, `live.py:155-158`, `rig.config.json:16` |
| `scan-what-ships-at-the-start` | the sweep ran after the approval, before any change (The dependency scan) |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last document edit, before the release run |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | `plan_gate --status` named only the missing ruling and `acceptance_table --check` 0 problems before the plan was presented |
| `write-escapes-with-the-file-tool-not-a-heredoc` | every file was written with the editor; the commit message carries no escape |
| `the-documents-are-swept-at-the-end-of-every-unit` | Documentation sweep, below |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` run after the last change, before the commit word is asked for |
<!-- lookup:auto:end -->

## The worktree

The unit is built in a worktree, `D:\NLQ-DATA-PROJECT\IntelliRig-h31-tier2`, on branch `h32-fork-login` from
`origin/main` at `636958a`. The main tree holds H-31's uncommitted records (its audit, plan, runbook and the
test-run log), which wait for H-31's records commit after M5; in the worktree none of them can be staged by
mistake (`commit-only-the-work-units-files`).

- The guard refused a shell copy of `rig/records/rulings.json` into the worktree ("a harness file is changed
  through the editor"). The ruling was recorded there with `rig rule`, which found no transcript for the
  worktree's path and wrote `"proof": "unproven"`; the two proof lines were set by the editor to the main tree's,
  and the two files compared identical.
- The first try at the commit, as H-31, refused by the plan gate: "tests/live/settings.json is code, and there is
  no open plan". `rig testmap tests/live/settings.json` had said "(not code)". Finding 1.

## A1

2026-12-22, after the approval, in the worktree with `fork_account` set:
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_live_offline.py
tests/live/test_agent_offline.py`: 43 passed in 147.76s. Without `PYTEST_DISABLE_PLUGIN_AUTOLOAD`, both files
fail to collect on this machine: a `pytest_asyncio` installed in its Python breaks against pytest 9. The gates set
the variable for that reason (`core/intellirig/gates.py:26`).

## L1

- Release run 1, 2026-12-22T19:31:28Z (release-e979a081280d-20261222T193128Z), on the commit with the owner's
  waiver of D-H-24-1: every commit gate ok but the plan gate, which named only L1; shards 1 to 3 ok; shard 4 890
  passed and 1 failed, the self-hosted test that runs the plan gate; `memory health`, `mcp health` and `oracles
  due` ok. One more failure: `release artifacts`, "the change touches the living document
  `docs/history/change-log.md`, and the sweep does not list it". The sweep's table now lists it, as H-31's did.
  Finding 2. L1 is marked from this run; the commit's own hook runs level 2 again with L1 settled.

## Documentation sweep

| document | result |
|---|---|
| CONTRIBUTING.md | updated |
| docs/history/change-log.md | updated |
| README.md | current |

Result: 2 updated, 0 deferred

Notes: `CONTRIBUTING.md`'s tier-2 paragraph listed the four secrets and not the fork account; it now names
`fork_account` and the seat a private demo repository needs. Its line "no tier 2 run is on record yet" is true
until P1. `README.md` does not describe tier 2's settings.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rig testmap` calls `tests/live/settings.json` "(not code)"; the plan gate calls it code and refused the commit without an open plan | tool disagreement | deferred: D-H-32-1 |
| 2 | The sweep did not list the change log, which the change touches; `release artifacts` refused release run 1 | process | fixed: the row added before the second run |
| 3 | After release run 1, `rig status` named two oracle findings this unit made: D-H-29-8, open on `CONTRIBUTING.md`, which the sweep changed, with no row in the plan (a missed pickup the plan gate did not refuse); and D-H-32-1 naming tier 2's settings file in its text and not in `files:` | process | fixed: Amendment 1 gives D-H-29-8 its row, `leave (owner)`; D-H-32-1 reworded |

Findings: 2 fixed in this change, 1 deferred.

## What surprised us

A file of settings that names an account is code to the plan gate, though the tool that says which tests cover a
file calls it not code. The gate is the one that decides, and it was right that no plan covered the change.
