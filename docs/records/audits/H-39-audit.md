---
librarian:
  class: record
  as_of: "2026-12-28"
---
# H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what its hook adds, the story's bars stay inside their chart, a queued message is named wherever a person's words are proven, an update says what it replaces in the workflow and keeps what a project added to its surface, and the package names the site: audit

**Date:** 2026-12-28
**Scope:** `docs/records/plans/H-39-plan.md`, approved 2026-12-28T02:18:31Z, and its Amendment 1, approved
2026-12-28T14:24:26Z.
**Verdict:** code complete: sections A to I and Amendment 1 are built, A1 to A10, L2 and L3 pass, and M1 is
settled by the owner's words. L1 passes: section J's steps are below, and the row is marked from release run 1,
whose only failures are the plan gate naming that row and the test that runs the gate. After the commit
`bca8316` and the merge `a782626`: P1 to P4 pass, M2 and M3 are settled by the owner's words, and
`intellirig` 0.25.6 was published to PyPI on 2026-12-28 on the owner's consent. Every row of the plan's table
is settled.

## The owner's rulings during the unit

- 2026-12-28, at the start: the owner asked for the next unit's plan from five attached handoff documents and
  one fault they saw on the story page, saying one or two of the handoffs might repeat what earlier units took.
- 2026-12-28T02:04:57Z: "placement is next plan so H-39, you can resequence to bring it to front. all 8
  candidates. once you place it and create deferrals, you can cleanup the drafts folder of any duplicate content
  in the drafts. present the decisions to me made". The draft left the drafts folder as
  `docs/records/plans/H-39-plan.md`; the two older drafts moved up one, each with a renumbering line in the
  owner's words; the copy of the sweep handoff H-37 had answered was deleted. The drafts are untracked.
- The owner then asked what the labels O1 and O2 are, and whether past records use the same convention. They
  do: O for a decision that is the owner's since H-11, S for placement and scope since H-35, and `D-` only for
  deferrals. "ok no worries. just want it consistent." Nothing was relabelled. One draft labels four decisions
  P1 to P4, the letter of the post-release rows; that is for the unit that picks the draft up.
- Before the question of approval was put again, the rulings store was read (`rig rule --list`): 14 rulings, no
  question waiting, two standing rulings, and none that settles any of the plan's nine decisions. The two
  consents to publish on record each name one version, 0.25.4 and 0.25.5.
- 2026-12-28T02:18:31Z: "H-39 plan approved as written. go with recommendation on decision table items."
  Sealed to `d3ec046e69ec`; D-H-29-6 taken, 26 deferrals left. `acceptance_table --check` (19 rows, no problem)
  and `plan_gate --status` were run on the file before the approval was recorded
  (`the-plan-is-in-its-gate-form-before-the-owner-rules`). The recall refresh wrote 22 rules into the plan.

- 2026-12-28T14:24:26Z: "Amendment 1 approved as written". Sealed to `8c32b434176b`. Before it was recorded,
  `acceptance_table --check` read "20 row(s), 0 problem(s)" and `plan_gate --status` named the missing ruling,
  row A10 as added after the last ruling, and M1; after it, `plan_gate --status` reads "approved; acceptance
  open: M1".
- 2026-12-28T14:40:46Z, after the owner asked how the two pages for M1 are made and was given the two files
  already written and the command that writes this repository's page: "ok checked both story html files. M1
  passes". Recorded by `acceptance_table --settle` as `manual-H-39-plan-M1-20261228T144046Z` in the test-run
  log, proven against the session's record; `plan_gate --status` then read "approved".

One ruling was asked for during the build: Amendment 1, below. Nothing was committed or pushed.

## Amendment 1, as put to the owner and as built

The first run of the whole suite (2026-12-28, four shards at once, finished 03:56:02Z) had five failures. Four
are of a run started before the audit, the runbook and the entry existed: the document catalogue and the causal
graph were stale, and the plan gate names M1 as open. The fifth is this unit's:

- `tests/test_remove.py`, `test_h29_a24_an_update_moves_the_guard_from_precompact_to_postcompact`, in project
  mode: "assert ('PostCompact' in ['PostCompact', 'PreCompact', 'PreToolUse', 'SessionStart', 'Stop'] and
  'PreCompact' not in [...])". The personal-mode case passes.

H-29's Amendment 2 recorded that an update replaced what a surface says of a settings file, so `PreCompact`
went when the fragment stopped naming it, and it deferred the question as D-H-29-6. This plan's decision 13
answers D-H-29-6 by uniting at every depth, and O7 stated the cost in general. The plan did not name the entry
that stays, the test that asserts it goes, or the sentence of `BOOTSTRAP.md` that says so.

Nothing was changed for it. The amendment was written into the plan in its gate form (the section, row A10
marked `(Amendment 1)`, D-H-39-8 under "Deferred"), `acceptance_table --check` read "20 row(s), 0 problem(s)",
and `plan_gate --status` names the missing ruling and M1. It asks for the test and the guide to say what
decision 13 makes true, with no migration, and names two other courses it does not take: a migration in this
unit that takes the event out, and section G left out of the unit.

Built after the owner's approval, and not before:

- `tests/test_remove.py`: the test's last assertion is two, by mode. `PostCompact` is allowed in both; `PreCompact`
  is allowed in project mode and not in personal mode. Its text names the amendment. No other line of it changed.
- `BOOTSTRAP.md`, the note on 0.23.0: what was true of an update up to 0.25.5 is said of those versions, and one
  sentence says what is true from 0.25.6. The two sentences were searched for in every test folder and in the
  documents before the edit: no test quotes either.
- The change-log entry declares D-H-39-8 in the plan's own words, says the consequence in its change, and
  names rows A1 to A10.
- No code that ships changed, and no version.

The amended test was run on both trees on 2026-12-28 (A10, below): on the unit's tree both modes pass; on the
tree of `ab70887` with this test file, project mode fails, "assert ('PreCompact' in ['PostCompact',
'PreToolUse', 'SessionStart', 'Stop']) == ('project' == 'project')", and personal mode passes.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| the `rig-graph` server (`check_freshness`, `query_files`, `rules_for_task`) | current at the plan-time lookup, 2026-12-28, generation `8e8b8662fea5`, canary read back; stale once this unit's entry was written, rebuilt by `rig regen` (L1) | the plan-time do-not-repeat lookup over the plan's paths | |
| the `rig-docs` server (`check_freshness`) | current at plan time, `5f73400fd6d2` | which document is the authority on a topic | |
| `rig lookup --write` | ran | the lookup at code complete, below | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| a plain request to `https://intellirig.dev/` and `https://intellirig.dev/docs/` | available | whether each link is written (L3) | |
| Node.js on this machine | available | one read-only check of the written story pages' own arithmetic; no test depends on it | |
| the project's pages on TestPyPI and PyPI | not used in this unit: rows M2 and M3 are the owner's, after the merge | | |

No session was started on the owner's login, no run was started on GitHub, and no setting of the repository,
of PyPI or of TestPyPI was changed. The downstream project's repository was not read or edited from here: the
unit worked from the five documents the owner attached.

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-28.json`, 2026-12-28T02:18:56Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 2 lockfiles, 3 package versions,
no finding. One line of `core/requirements.txt` is a range and has no version to look up, as before. Run after the
approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-28T15:24:27Z, over 62 paths changed since `aad397b31329`, the last commit that changed a log.

```
BOOTSTRAP.md:
  [OPEN ] D-H-39-5 blocked_by:owner cat:harness (declared 2026-12-28)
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
README.md:
  [OPEN ] D-H-39-5 blocked_by:owner cat:harness (declared 2026-12-28)
  [OPEN ] D-H-39-7 blocked_by:owner cat:harness (declared 2026-12-28)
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/test_plan_check.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/transcripts.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-16-1 blocked_by:owner cat:harness (declared 2026-12-09)
  [OPEN ] D-H-20-3 blocked_by:owner cat:harness (declared 2026-12-11)
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_grammar.py:
  [OPEN ] D-H-39-1 blocked_by:owner cat:harness (declared 2026-12-28)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/causal_grammar.py)
  [ENTRY] 2026-11-29 owner: The bench: who can rule on what (as core/rig/causal_grammar.py)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
core/intellirig/causal_lint.py:
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so (as core/rig/causal_lint.py)
  [ENTRY] 2026-11-30 audit: A rule retired by ruling may still be named by the entries that struck it (as core/rig/causal_lint.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/ci.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-3 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/gates.py:
  [OPEN ] D-H-19-10 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-6 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-7 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-3 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-24-1 blocked_by:owner cat:harness (declared 2026-12-13)
  [OPEN ] D-H-29-8 blocked_by:owner cat:harness (declared 2026-12-19)
  [OPEN ] D-H-35-1 blocked_by:owner cat:harness (declared 2026-12-23)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as core/rig/gates.py)
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin (as core/rig/gates.py)
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once (as core/rig/gates.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/gates.py)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/personal.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/rulings.py:
  [OPEN ] D-H-16-1 blocked_by:owner cat:harness (declared 2026-12-09)
  [OPEN ] D-H-19-4 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-25-5 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-28-10 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-28-2 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-35-3 blocked_by:owner cat:sensitive (declared 2026-12-23)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/story_page.html:
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as core/rig/story_page.html)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/surface.py:
  [OPEN ] D-H-10-7 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/surface.py)
  [OPEN ] D-H-39-3 blocked_by:owner cat:harness (declared 2026-12-28)
  [OPEN ] D-H-39-8 blocked_by:owner cat:harness (declared 2026-12-28)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/test_runs.py:
  [OPEN ] D-H-24-1 blocked_by:owner cat:harness (declared 2026-12-13)
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/update.py:
  [OPEN ] D-H-39-8 blocked_by:owner cat:harness (declared 2026-12-28)
  [OPEN ] D-H-4-3 blocked_by:owner cat:decision (declared 2026-11-30) (as update.py)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for (as update.py)
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source (as update.py)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as update.py)
  [ENTRY] 2026-11-29 incident: An update does not mistake a document class for a change to the document (as update.py)
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry (as update.py)
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide (as update.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as update.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as update.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree (as update.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/verify.py:
  [OPEN ] D-H-29-2 blocked_by:owner cat:harness (declared 2026-12-19)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as core/rig/verify.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as core/rig/verify.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/workflow.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-27-5 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-28-7 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-39-2 blocked_by:owner cat:harness (declared 2026-12-28)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_bench.py:
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
core/tests/test_causal_graph.py:
  [ENTRY] 2026-11-29 incident: The suite runs under older pytest
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
core/tests/test_gates.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_rulings.py:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_story.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_surface_registry.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-38-audit.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-39-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/handoff-2026-12-23-product-links.md (created):
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
docs/records/handoff-2026-12-25-overturning-another-plan.md (created):
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
docs/records/handoff-2026-12-25-starting-point-commit-and-the-ledger.md (created):
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
docs/records/handoff-2026-12-26-requirement-program-missing.md (created):
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
docs/records/plans/H-38-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-39-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-40-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-41-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-38-runbook.md: none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-39-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-28.json (created):
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
pyproject.toml:
  [OPEN ] D-H-11-2 blocked_by:owner cat:harness (declared 2026-12-03)
  [OPEN ] D-H-31-1 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-31-2 blocked_by:owner cat:ops (declared 2026-12-21)
  [OPEN ] D-H-38-1 blocked_by:owner cat:harness (declared 2026-12-25)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/templates/log-entry.md:
  [ENTRY] 2026-11-29 owner: Formats for the artifacts of a unit of work (as templates/log-entry.md)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/bench.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/causal-grammar.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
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
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/gates.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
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
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/rulings.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/surface-and-registry.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/teams.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_ci.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
tests/test_package.py:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_personal.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_remove.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_update.py:
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-change-the-guard-judges-by-leaves-every-repair-open` | The guard of this repository imports `adapters/claude-code/transcripts.py` whenever it checks a plan's approval. The new file was written and run in the scratchpad against ten assertions, then put in place in one replace, and the guard answered the next call. `rig_guard.py`, the config, the surface and the plan's approval are not changed |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | No test of this unit writes a script that holds a destructive command, and the script check, its helper and the tests' process fence are not changed. The unit's own scripts delete nothing: one replaces one file, the others write into folders they make |
| `a-layout-change-ships-its-migration` | Read against the three changes a project meets at an update. The surface: the merge keeps more and takes nothing out, an entry no longer shipped among it (Amendment 1, D-H-39-8), and `rig init` writes the surface it wrote before. The workflow: two comment lines more, which the update itself writes. The starting-point commit: more is allowed, nothing asked. No file moves and none changes shape, so no migration; `BOOTSTRAP.md` says so for 0.25.6, and `tests/test_migrations.py` passed in the suite |
| `a-one-off-script-is-a-file` | The unit's scripts are files written with the file tool and linted before they ran: the five-day project, the three reproductions, the suite's four shards, the check against the code as it was, the run of the thirteen test files, and those that put text in place. Not held four times: finding 8. One of the files changed a file's line endings beside the line it added: finding 14 |
| `a-records-commit-is-a-tested-commit` | This commit is the release. The runbook's step 8 names the records commit after the publication as a tested commit, made on the owner's word |
| `a-requirement-added-after-approval-is-an-amendment` | One requirement arrived during the build, from the whole suite: a test of H-29 and a sentence of the guide said the opposite of decision 13. It was written as Amendment 1 and approved by the owner before the test or the guide was touched, and the approved sections are not edited. The removal commit's test showed no second defect, so decision 6's amendment was not owed. Two places where what was built differs from the plan's words are findings 4 and 6, for the owner to read before the commit |
| `an-asserted-line-moves-with-its-test` | The tests were searched for each sentence before it changed; one assertion moved, `test_plan_check.py:121`, and the index-page test's five links, both in this commit. Not held once: the searches were for sentences, and an assertion on what a merge leaves in a list was missed until the whole suite ran (finding 13); it moves in this commit under Amendment 1. The searches and what each found are under "Standard passes" |
| `derive-conventions-from-the-corpus` | The audit, the runbook and the entry follow H-38's; the four handoff records follow the two of H-35 and H-37 in name, class and front matter; the decision labels stayed O and S after the plans were read for the owner's question |
| `harness-surface-is-declared` | Nothing of this repository's own surface is staged: no file under `.claude/`, no git hook, no server registration, and not `rig/surface.json`. `core/intellirig/surface.py` is the product's merge, which this repository's surface does not pass through outside an update |
| `never-truncate-a-gate` | Each suite and each check wrote its whole output to a file, or was run bare, and was read whole. Where a count is given below it is from the run's own last line, with every failure line above it read |
| `normalise-before-converting-a-fixture` | `workflow.replaced` reads the file through universal newlines, so a workflow checked out with CRLF names no line for its ending; the queued records are tested in three forms with two spacings of the JSON; the update's fixture names its branch `main` before the workflow is written, since a branch line would otherwise be named as replaced |
| `plan-vetted-against-the-codebase` | The plan's references held at the build but for three: the starting-point commit of a fixture project lists four files, not five (finding 5); the removal commit's hook writes no ledger line (above); and the plan named neither the test nor the guide's sentence that said the opposite of decision 13 (finding 13), which the whole suite found and Amendment 1 answers. The first two change nothing that was built |
| `scan-what-ships-at-the-start` | The sweep ran at 2026-12-28T02:18:56Z, after the approval and before any code changed: no finding |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | Both checks ran on the file before the approval was recorded, with each deferral row as `leave (owner)`, one id a row. Amendment 1 was put in its form before it was put to the owner: its section, row A10 marked `(Amendment 1)` and D-H-39-8 under "Deferred"; both checks ran then and again before its approval was recorded |
| `the-rig-checks-itself-before-green` | `python core/intellirig status` and `memory --health` ran after the last edit and `rig regen`: L1, step 7 |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Every test that holds an escape was written with the edit tool. One edit was first tried as an inline script through a heredoc, and the hook refused it before it ran: finding 8 |
| `a-mode-variable-never-reaches-the-suite` | The script that runs the four shards removes the `RIG_` mode variables before it starts them, as does the one that runs the tests against the code as it was; the new tests start `rig` through the suite's own fixtures, which set a neutral git config |
| `consult-the-operations-manual-first` | `CONTRIBUTING.md`, "Working under the harness", was read for the order of `rig regen`, the staging and the release run, and the runbook's steps for the tiers and the publication are H-38's, which ran |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` ran after the last edit to this audit and the stores it wrote are staged: L1, step 6. Any later edit is followed by another. Its line "Nothing is edited while a run is going" was not held twice: findings 11 and 15 |
| `the-documents-are-swept-at-the-end-of-every-unit` | Twenty-one documents, fourteen updated, in the table below with what was read in each. Four of the fourteen are outside the plan's list: finding 6 |
<!-- lookup:auto:end -->

## Where the unit was built

In the main tree, on the branch `h-39` made from `main` at `ab70887`. H-35 to H-38 were each built in a worktree
of their own. The plan's rows L1 and L2 say "the unit's worktree": here that is the main tree on the unit's
branch. The two drafts under `docs/records/plans/drafts/` are in this tree, untracked; the document catalogue
excludes that folder (`librarian.exclude`), and they are not staged (finding 9).

## Each handoff's reproduction, before and after (L2)

One script, a file in the session's scratchpad, linted before it ran. It sets up three throwaway projects with
`rig init`, each with a bare repository as its remote, and drives each through the command line as a person
does: `rig verify`, a commit through the hook `rig join` wrote, `rig gates --ci`, `rig causal_lint`,
`rig bench --json`.

Run twice in its final form: against the tree of `ab70887`, exported into a folder of the scratchpad
(finished 2026-12-28T03:37:01Z, exit 1), and against the unit's tree (finished 2026-12-28T03:40:09Z, exit 0,
"L2: every step as expected").

| the handoff | what the person runs | before, at `ab70887` | after, on the unit's tree |
|---|---|---|---|
| a requirement whose program the machine lacks (2026-12-26) | a requirement added to `requires` whose check is `no-such-program-h39 --version`, then `rig verify --harness` | exit 1, no row, a traceback ending `FileNotFoundError: [WinError 2] The system cannot find the file specified` | exit 0, "0 missing, 2 advisory", and the row: "advisory  this machine has what the project requires: a program this machine lacks  (`no-such-program-h39` could not be started (The system cannot find the file specified) install it from where the project says)" |
| the same | `rig verify` | exit 1 by the same traceback, and no row | exit 1, the row MISSING, no traceback |
| the starting-point commit and the ledger (2026-12-25) | a session works; the commit that sets `ci.judged_after` is staged with its three files and made through the hook | the hook passes it; the commit holds four files, `rig/records/sessions.jsonl` the fourth | the same |
| the same | `rig gates --ci <the first commit>..HEAD` | the commit is REFUSED: "starting point: the commit that sets ci.judged_after holds nothing else but its harness-log entry; it also changes rig/records/sessions.jsonl" | the commit "passes"; the two commits before the starting point are "not judged: before the starting point set by ruling ..." |
| overturning another plan (2026-12-25) | an entry with `plan:` for its own plan and `overturns:` for another plan's path, then `rig causal_lint` | "1 failing, 0 legacy": "names docs/records/plans/h-2-plan.md in its text without citing it" | "0 failing, 0 legacy" |
| the same | `rig bench --json` | the other plan's approval holds one overturning, `because: judgment`, and the cited plan's none | the same |

Two rows read the same before and after, and say what was never broken: the hook has always staged the ledger,
and the bench has always scored the reversal against the plan `overturns:` names. The defects were in the check
that read the commit afterwards and in the lint.

The script was corrected three times before this form. Its first run failed because the project of step 1 had
left its hooks, which is a row of `rig verify --harness` in its own right: `rig join` first. Against `ab70887`
it stopped at step 1 on a line of its own that read the last line of an empty output. And its third step did
not tell the old code from the new: finding 12. The run first taken as L2, at 2026-12-28T03:10:49Z, was of the
form before the last two corrections and is not the one recorded here.

## What the removal commit's test showed (decision 6)

`tests/test_remove.py`, `test_h39_a4_a_removal_commit_made_with_a_session_row_pending_passes_its_replay`: a
session works, `rig remove --branch` prepares the removal, and the commit is made through the hook. The hook
prints "it is judged by the removal check" and judges the commit by that check alone, so it returns before the
step that writes the sessions ledger: the removal commit gets no ledger line, and its replay passes. The test
then puts the ledger into the commit as the hook of any other commit would, and the replay passes again, since
the removal check names what must be gone and does not limit what else the commit holds. No second defect, so
no amendment. The first form of the test expected the ledger in the commit and failed; the code was read and
the test corrected to what the plan's decision asks, a commit that passes its replay.

## A1 to A10

Each new test was also run against the code as it was: `git archive ab70887` into a folder of the scratchpad,
this unit's twelve test files put over it, and the new tests run there ("before"). "After" is each of the
thirteen test files the rows name, run whole on the unit's tree after Amendment 1 was built, one file after
another, each file's output read in full.

"Before": 2026-12-28, finished 03:23:30Z, the twelve changed test files over the tree of `ab70887`, the new
tests and the two changed ones selected by name: 22 failed, 5 passed in 401.96s. The five that pass are the
ones the plan expects to pass on the old code: the two refusals of A3 "in today's words", the bench's test of
A3, the removal commit's of A4, and A2's test that a gate which ran and failed gets no hint. A10's test was
run there on its own after Amendment 1 was built, at 2026-12-28T14:28:12Z.

"After": 2026-12-28, 14:48Z to 15:11:59Z for twelve of the files, in three groups at once, each file whole
and each exit 0;
`tests/test_ci.py` whole in four shards at once, 15:09:03Z to 15:22:04Z, each shard exit 0. 262 tests, 262
passed.

| row | the tests | before, at `ab70887` | after |
|---|---|---|---|
| A1 | `tests/test_ci.py`: a requirement whose program cannot be started is a requirement not met | fails: `rig verify` ends in a traceback, `FileNotFoundError` | `tests/test_ci.py`: 33 passed, as 10, 8, 9 and 6 in the four shards (661.53s, 620.40s, 780.87s, 385.04s) |
| A2 | `core/tests/test_gates.py`: a manifest line whose program is gone says where it is and what to do; a gate that ran and failed gets no such hint | the first fails: the output is "could not start: [WinError 2] ...", with no program named and nothing on the manifest; the second passes | 36 passed in 78.91s |
| A3 | `core/tests/test_causal_graph.py` (three) and `core/tests/test_bench.py` (one) | the first fails: "names docs/records/plans/unit-2-plan.md in its text without citing it"; the two refusals and the bench's pass | 23 passed in 5.19s; 13 passed in 6.63s |
| A4 | `tests/test_ci.py` (four), `tests/test_personal.py` (one), `tests/test_remove.py` (one) | the five of the starting point fail: the replay refuses the hooked commit for `rig/records/sessions.jsonl`; the check names the ledger and the test-run log as "also changes"; the refusal of an unrelated file and the replay from a local base lack the new sentences; `personal --check` says "no starting point set" with one staged. The removal commit's passes | `tests/test_ci.py`: as A1; `tests/test_personal.py`: 21 passed in 357.94s; `tests/test_remove.py`: 22 passed in 386.41s |
| A5 | `core/tests/test_story.py`: a bar and a mark stay between the plot's two edges | fails: the page's script has no `cut` | 15 passed in 171.45s |
| A6 | `core/tests/test_rulings.py` (three forms of a queued record, and the general sentences), `adapters/claude-code/tests/test_plan_check.py` (the same three forms, and the moved assertion), `tests/test_test_runs.py` | the eight of the first two files fail: a queued message reads "the ruling's words appears in the transcripts, but not in a user turn timestamped ...", and words in no record read "the ruling's words is in no user turn ...". `tests/test_test_runs.py` is not changed and was not run there | 14 passed in 4.63s; 12 passed in 16.45s; `tests/test_test_runs.py`: 10 passed in 369.07s |
| A7 | `tests/test_update.py`: an update names each line of the workflow it replaces; the lines are the file's own, each once, in its order | both fail: the dry run says nothing of the workflow, and `workflow.replaced` does not exist | 23 passed in 677.66s |
| A8 | `core/tests/test_surface_registry.py`: a merge only adds at every depth; `tests/test_update.py`: an update keeps the hook command a project allowed | both fail: the fragment's `allowed_keys`, `allowed_events` and `allowed_commands` replace the project's | 27 passed in 46.21s; `tests/test_update.py`: as A7 |
| A9 | `tests/test_package.py`: the wheel carries what its index page shows | fails on the two links, which were the repository's page and its `BOOTSTRAP.md` | 13 passed in 382.64s |
| A10 | (Amendment 1) `tests/test_remove.py`: an update moves the guard from `PreCompact` to `PostCompact`, in project mode and in personal mode | project mode fails: `PreCompact` is not among the surface's allowed events after the update, since that update replaced the entry; personal mode passes | both pass: `tests/test_remove.py`, 22 passed in 386.41s. In project mode the surface allows both events, in personal mode `PostCompact` alone, and `rig surface` passes in both |

The plan's rows say of A4 and A7 that "the first fails" against `ab70887`. More than the first does, because
the other tests of those rows assert sentences this unit wrote. Nothing passes there that a row expects to fail.

One run is not counted. `tests/test_ci.py` was first run whole on its own from 14:29Z: 33 passed in 2288.68s,
and the run's exit was 1, "a test changed a committed store: rig/records/causal-graph.json,
rig/records/doc-catalog.json, rig/records/test-runs.jsonl". No test wrote them: during that run the owner's
words for M1 were recorded in the test-run log and `rig regen` was run, by the agent (finding 15). The file was
run again with nothing touching the stores, and that run is the one in the table.

## L1: section J's steps

Section J's steps, in order, and what each found. L1 is open in the plan until the release run the commit hook
starts: it is marked from that run, as at H-37 and H-38.

1. **The scan:** 2026-12-28T02:18:56Z, after the approval and before any code changed (above).
2. **Code and tests:** sections A to H, each section's tests passing before the next started; Amendment 1 after
   the owner's approval of it. A1 to A10, above.
3. **The records:** this audit, `docs/records/runbooks/H-39-runbook.md`, the change-log entry, the four handoff
   records and the documentation sweep below.
4. **Staged:** fifty-four files, the unit's only, listed below and read against the plan.
5. **The lookup:** `rig lookup --write` at 2026-12-28T03:18:25Z over 61 paths; again at 14:42:33Z once
   Amendment 1's files were staged; and at 15:24:27Z over 62, once the rows were marked and the rebuilt stores
   staged. Twenty rules each time, each answered above; four answers were written again after the amendment,
   because what they said was no longer so. Open deferrals on the changed files: thirty-two. Twenty-six are
   the ones the plan leaves, each with its `leave (owner)` row. Six are declared by this unit's own entry:
   D-H-39-1, D-H-39-2, D-H-39-3, D-H-39-5, D-H-39-7, and D-H-39-8 by Amendment 1. D-H-29-6 is no longer open:
   the entry resolves it. No other, so no amendment was owed for a row.
6. **`rig regen`:** the causal graph and the document catalogue rebuilt and staged. The rule manifest has no new
   version and the memory index is unchanged: the unit writes no rule. `rig/records/moves.json` differs only
   in its line endings and is not staged.
7. **The checks, 2026-12-28T15:24:44Z to 15:32:27Z, each run whole, after the rows A1 to A10, L2 and L3 were
   marked and the stores rebuilt, and with nothing edited while the tests ran:**
   - `causal_lint`: 0 failing, 0 legacy. `compiler --check`: 0 failing, 0 in backlog. `release_artifacts`: every
     artifact is on record. `testmap --check`: 95 code files, none without a test or an exemption.
     `librarian --check`: 163 documents, every one classified. `causal_graph --check`: current, 80 entries.
     `memory --check`: 123 rules, every one hashed, every route resolves. `acceptance_table --check`: 20 rows,
     0 problems. `lookup --check`: ok. `plan_gate --status`: approved.
   - `plan_gate`, as a commit runs it: "this is a release, and acceptance is still open for L1 (local, OPEN)",
     and nothing else.
   - `oracles --due`: one finding past its deadline, D-H-24-1's (`f089dc2dfc188bba`, 15 days), exit 1 without
     the owner's waiver, as on `main`. None for this unit.
   - `status`: 0 failing, 8 for attention. One is this unit's ("H-39-plan.md is not closed", which the entry in
     this commit settles); seven are the repository's own as it stands: five oracle findings, D-H-24-1's among
     them, and two of the bench. `memory --health`: WARN on check 5 alone (no canaries named), as on `main`.
   - `tests/test_self_hosted.py`, `tests/test_docs_sweep.py`, `tests/test_publish.py`,
     `tests/test_migrations.py`, `tests/test_package.py` and `core/tests/test_mark.py`, in three groups at once,
     15:26:25Z to 15:32:27Z: 120 passed, 1 failed. The failure is
     `test_every_commit_gate_passes_on_this_repository[plan_gate]`, the gate's sentence above: L1 alone.
   - After this audit's last edit: `rig regen`, its stores staged, and the tools of the first bullet once more.
8. **Earlier runs, and what each is worth:**
   - The whole suite in four shards, 2026-12-28, finished 03:56:02Z, before Amendment 1: 3,654 passed, 1
     skipped, 5 failed. Four of the five are of a run started before the audit, the runbook and the entry
     existed and before M1 was settled: `test_self_hosted` for `librarian --check`, `causal_graph --check` and
     `plan_gate`, and the test that every session here is given the index, by the same stale catalogue
     (finding 11). Each of those four passes in step 7, but the plan gate's, which now names L1 alone. The
     fifth is the test Amendment 1 is about, which passes in A10.
   - The whole suite has not been run again since Amendment 1 was built. What changed after that run is one
     test's two assertions, documents and records. The thirteen files of A1 to A10 and the six of step 7 were
     run whole after it, 382 passed and 1 failed between them; the release run is the next run of the whole.
   - `tests/test_ci.py` on its own from 14:29Z: 33 passed, exit 1 by the store check, the agent's doing
     (finding 15); run again in four shards, 33 passed, each exit 0.
9. **The owner's word and waiver,** 2026-12-28T15:49:13Z, after the unit was put to them with what a commit
   would do, the two release runs included: "yes I waive D-H-24-1 for H-39. go ahead and commit".
10. **Release run 1,** `release-6a3755204b81-20261228T154958Z`, 2026-12-28, 15:49Z to 16:32Z, 31 checks: 29
    passed. The two that did not are the plan gate, "this is a release, and acceptance is still open for L1
    (local, OPEN)", and `tests [4/4]`, 915 passed and 1 failed, the self-hosted test that runs that gate.
    Shards 1 to 3 passed; the librarian, the memory check and its health, the causal lint, the surface, the
    script check, the release artifacts and the oracles passed. Nothing was committed, and nothing was edited
    while it ran. This is the first run of the whole suite since Amendment 1 was built, and no test fails in
    it but the one that reads the open row. L1 is marked from this run, as H-37's and H-38's were from their
    own; the stores are rebuilt after the mark, the checks run once more, and the commit is made again.
11. **Release run 2 and the commit** are in the commit's own record: `rig/records/test-runs.jsonl` holds the
    run's line, and the commit's message the owner's waiver. What followed is under "After the commit", below.

## L3: the two addresses at code complete

A plain request with no private header, to each address: `https://intellirig.dev/` answered 200 and
`https://intellirig.dev/docs/` answered 200, at 2026-12-28T02:52:39Z, when the links were written, and again
at 2026-12-28T03:51:32Z, before the unit was put to the owner. At the plan's writing both had answered 200 at
2026-12-28T01:29:16Z. Both links are written, in `pyproject.toml` and in the README.

## M1: the two pages for the owner

- `rig story --out <file> --no-open` on this repository: a record of thirty-one days.
- The same on a throwaway project a script builds (a file in the scratchpad, read before it ran): `rig init`,
  the bootstrap entry dated four days back, and a sessions ledger with one line on each of five days, the
  last of them today, three models among them. Its record is 2026-12-24 to 2026-12-28, the shape of the
  owner's screenshot.

The page's own `cut` function was read out of each written page and run over each day, read-only: on the
five-day page the first day's bar is drawn from 38 where it was -76, the last to 950 where it was 1064, and a
row's label starts at 960; on this repository's page the last bar ends at 950 where it was 965.2. No bar is
outside the plot on either. This checks the arithmetic, not the drawing: M1 is the owner's look.

The owner opened both pages and said, 2026-12-28T14:40:46Z: "ok checked both story html files. M1 passes".
The row is settled by those words.

## Staged files

Fifty-four, all this unit's, read against the plan one by one. The two drafts under
`docs/records/plans/drafts/` are untracked and not staged. The commit hook adds the sessions ledger,
`rig/records/sessions.jsonl`, as it does for every commit.

- code that ships (13): `core/intellirig/verify.py`, `gates.py`, `causal_grammar.py`, `causal_lint.py`, `ci.py`,
  `personal.py`, `story_page.html`, `rulings.py`, `test_runs.py`, `workflow.py`, `update.py`, `surface.py`, and
  `adapters/claude-code/transcripts.py`;
- the version and what the package's index page shows (5): `core/intellirig/__init__.py`, `seeds/seed.json`,
  `rig.config.example.json`, `pyproject.toml`, `README.md`;
- tests (12): `tests/test_ci.py`, `tests/test_personal.py`, `tests/test_remove.py`, `tests/test_update.py`,
  `tests/test_package.py`, `core/tests/test_gates.py`, `core/tests/test_causal_graph.py`,
  `core/tests/test_bench.py`, `core/tests/test_story.py`, `core/tests/test_rulings.py`,
  `core/tests/test_surface_registry.py`, `adapters/claude-code/tests/test_plan_check.py`;
- documents (12, `README.md` counted above): `BOOTSTRAP.md`, `spec/gates.md`, `spec/causal-grammar.md`,
  `spec/bench.md`, `spec/surface-and-registry.md`, `spec/distribution.md`, `spec/rulings.md`, `spec/plans.md`,
  `spec/teams.md`, `seeds/templates/log-entry.md`, `skills/intellirig-bootstrap/SKILL.md`,
  `adapters/claude-code/README.md`;
- the unit's records (9): the plan, this audit, the runbook, the change log, the four handoff records and the
  scan, `docs/records/supply-chain/sweep-2026-12-28.json`;
- stores (3): `rig/records/causal-graph.json` and `rig/records/doc-catalog.json`, which `rig regen` rebuilt,
  and `rig/records/test-runs.jsonl`, which holds the line that settles M1.

`rig/memory.md` and the rule manifest are not among them: the unit writes no rule. By Amendment 1 the list
gained no file: `tests/test_remove.py`, `BOOTSTRAP.md` and the change log were already in it.

## Documentation sweep

| document | result |
|---|---|
| README.md | updated |
| BOOTSTRAP.md | updated |
| spec/gates.md | updated |
| spec/causal-grammar.md | updated |
| spec/bench.md | updated |
| spec/surface-and-registry.md | updated |
| spec/distribution.md | updated |
| spec/rulings.md | updated |
| spec/plans.md | updated |
| spec/teams.md | updated |
| seeds/templates/log-entry.md | updated |
| skills/intellirig-bootstrap/SKILL.md | updated |
| adapters/claude-code/README.md | updated |
| docs/history/change-log.md | updated |
| CONTRIBUTING.md | updated |
| CLAUDE.md | current |
| AGENTS.md | current |
| spec/README.md | current |
| spec/self-evaluation.md | current |
| spec/threat-model.md | current |
| seeds/templates/README.md | current |

Result: 15 updated, 0 deferred

Notes: each document was read against the change on 2026-12-28.

- `README.md`: one line under the headline links the site; "Project status" names 0.25.6. Its example of a
  version to pin, `0.25.4`, is an example and stays.
- `BOOTSTRAP.md`: the commit that sets `ci.judged_after` may also hold the sessions ledger and the test-run
  log; the table under "Updating" says the update names each line of the workflow it replaces; the list of
  versions gains 0.25.6, with no migration. Its note on 0.23.0 said that what a project added to its surface
  has to be added again after any update, and that the surface no longer allows `PreCompact`: both are now said
  of an update up to 0.25.5, with what is true from 0.25.6 beside them (Amendment 1).
- `spec/gates.md`: item 5 says a command that cannot start names its program, and what a manifest line whose
  program is gone says; item 21 says the two files the starting-point commit may also hold, what a replay
  judges the last condition against, and that a passing one is said.
- `spec/causal-grammar.md`, `spec/bench.md`, `seeds/templates/log-entry.md`: the plan after `overturns:` may be
  another than the one the entry cites, and the reversal lands on that plan's approval.
- `spec/surface-and-registry.md`: a merge only adds at every depth; an entry no longer shipped is a
  migration's to take out.
- `spec/distribution.md`: the package's two links to the site from 0.25.6; the update names what it replaces
  in the workflow. Its example requirement, `0.25.4`, stays.
- `spec/rulings.md`, `spec/plans.md`, `adapters/claude-code/README.md`: a message queued while the agent
  worked is named in one sentence by the three tools that prove a person's words. These three are not in the
  plan's list of documents to sweep; each describes a file the change touches (`release.docs_describe`), was
  read for that reason, and said less than the code now does.
- `spec/teams.md`: a requirement's check whose program cannot be started is a failing check. Not in the plan's
  list either; it is where a project's machine requirements are described.
- `skills/intellirig-bootstrap/SKILL.md`: the starting-point commit may hold the two files its hook writes.
- `CONTRIBUTING.md`: its paragraph on settling a manual row says a queued message is refused, which is still
  so; its paragraphs on publication spoke of 0.25.4 and 0.25.5, the two versions published when the unit was
  committed: current then. Updated in the records commit, after the publication of 0.25.6: one sentence says
  the third version was published on 2026-12-28 from a commit both tiers passed on.
- `CLAUDE.md`: its line on `rule` gives the command, which is unchanged: current.
- `AGENTS.md`: sends an agent to the bootstrap skill and names nothing this change touches: current.
- `spec/README.md`: names no version and no behaviour this unit changes: current.
- `spec/self-evaluation.md`: describes the story page's charts by what they show, not by how a bar is drawn:
  current.
- `spec/threat-model.md`: describes the surface check and not the merge: current.
- `seeds/templates/README.md`: lists the templates, and the list is unchanged: current.

Not swept, and why: `adapters/README.md`, `packs/README.md` and the other two adapters' guides describe no
file this change touches. `SECURITY.md` and `CODE_OF_CONDUCT.md` name the site's mail addresses only.

## Standard passes

- **Every test that asserts a changed sentence** (`an-asserted-line-moves-with-its-test`), searched over
  `core`, `adapters`, `packs` and `tests` before each edit.
  - `could not start`: `core/tests/test_gates.py:57` asserts the sentence starts with those words and holds no
    "exit" before its colon; the new sentence, "could not start `<program>`: ...", meets it unchanged.
    `core/tests/test_self_eval.py:598` asserts the oracles' own sentence, which is not changed.
  - "the commit that sets ci.judged_after holds nothing else but its harness-log entry": no test asserted the
    first half; `tests/test_ci.py:868` and `:935` assert "also changes <file>", which the new sentence keeps.
  - "which the remote already had": asserted by no test before; one asserts the new sentence.
  - "is in no user turn of this project's transcripts": `adapters/claude-code/tests/test_plan_check.py:121`
    asserted it, and moves with the sentence in this commit. "but not in a user turn timestamped <at>" is
    asserted at two places there and is kept word for word. `tests/live/agent_backend.py:363` is another
    sentence of its own.
  - "queued" and "ordinary message": `tests/test_test_runs.py:216` passes as written.
  - The workflow's header: no test asserts its lines; `tests/test_ci.py:220` and `core/tests/test_roles.py:233`
    parse the file as YAML, which two more comment lines do not change.
  - The wheel's five links: `tests/test_package.py` asserted each began with the repository's address, and
    moves in this commit to the five addresses in full.
  - What a merge leaves behind (Amendment 1): this pass searched for sentences a test quotes and missed an
    assertion on a list's members, `"PreCompact" not in allowed["allowed_events"]`, which the whole suite
    found (finding 13). After the amendment the tests were searched for every assertion on a surface's
    `allowed_events`, `allowed_commands` and `allowed_keys`. After an update: `tests/test_remove.py:496-497`,
    the H-29 test, now amended; `:454-455` and `:541`, which assert only that entries are there; and
    `tests/test_update.py:233`, this unit's own. `tests/test_remove.py:371-373` asserts the exact lists after
    a first install, and `tests/test_self_hosted.py:174` this repository's own surface: neither is after an
    update, and both passed in the whole suite.
- **Every caller of the changed functions, found by import** (`signature-sweep-resolves-aliases`).
  - `surface.merge`: `init.surface_for` (imports the module as `rig_surface`), `update.apply` (the same
    alias), and `surface.main` for `--merge`. The personal surface is built by `personal.surface` and does not
    call it. The three shipped adapters' fragments, the pack's and the core example share no key below the top
    level, so `rig init` writes the surface it wrote before.
  - `find_approval`: `rulings.prove`, through the adapter module it loads by path, now with the name of what
    is proven; `rig_guard.py:615`, with three positional arguments, unchanged and not edited. `rulings.prove`
    is called by `rulings.record` and by `test_runs.prove`. `test_runs.queued` had one caller, `test_runs.prove`,
    and no other module or test named it or `QUEUED`.
  - `workflow.write`: `update.apply` and `promote`; `init` writes the same text through `workflow.text`. What
    each writes changed by the two header lines and nothing else. `workflow.replaced` is new and is called by
    `update.apply` and by the dry run.
  - `ci.start_problems`: `personal.main` alone. `ci.start_staged` is new, called by `start_problems` and
    `personal.main`.
  - `gates.Runner.gate` gains a keyword with a default; `level1` passes it, and `level2`, the selected tests
    and the harness runs do not.
- **Each new test against what production feeds** (`test-on-the-inputs-production-passes`). The starting-point
  commit is made by `git commit` through the hooks `rig join` wrote, with the pending row written by the
  session guard itself from the two payloads Claude Code sends. The queued records are in the three forms the
  reader knows, the two the reporting project saw at Claude Code 2.1.358 among them. The update's tests run
  `rig update` on a project `rig init` set up, with a person's answers. The requirement's test runs
  `rig verify` and a replay with a program name no machine has. The index-page test reads the metadata of a
  wheel it built. The story's test holds sentences of the script and runs nothing, as the plan says.
- **A change the guard judges by leaves every repair open**
  (`a-change-the-guard-judges-by-leaves-every-repair-open`): the session guard of this repository imports
  `adapters/claude-code/transcripts.py` at every check of the plan's approval. The new file was written to the
  scratchpad, compiled and run there against ten assertions, and put in place in one replace; the guard answered
  the next call.

## After the commit: the pull request, the merge and the tiers (P1 to P4)

Written on 2026-12-28 for the records commit. Every time is UTC, of that day.

- **The commit.** Release run 2, `release-09bface983df-20261228T163307Z`, 16:33Z to 17:15Z, 31 checks, all
  passed. The commit is `bca8316`, 55 files: the fifty-four staged and the sessions ledger the hook adds. Its
  message carries the owner's waiver. After it, `plan_gate --status` read "0 open plan(s)", `status` 0 failing
  and 7 for attention, the repository's own, and `memory --health` WARN on check 5 alone.
- **The push,** on the owner's word ("go ahead"), 17:50:50Z to 18:32:53Z: the pre-push check judged `bca8316`
  as its commit hook would have, the suite included, and passed it. Pull request #11 was opened against `main`.
- **P1.** The pull request's tier-1 run, 52359089611 over `bca8316`, 18:33Z to 18:52Z: passed, 37 of 37 jobs.
  `run_log.py tier1` named no job past two thirds of its limit and none it could not judge. The four macOS
  shards are the slowest, 14m55s to 18m33s of a 20-minute mark, which is what D-H-38-3 records.
- **The merge.** The owner merged pull request #11 as `a782626` at 19:25:26Z, with their administrator bypass
  of the code-owner review, as for #8 and #9. The command handed to them named it.
- **Tier 1 on `main`,** run 52368274326 on the push of the merge, 19:25:30Z to 19:42:09Z: passed, 37 of 37,
  no job past the mark, the slowest a macOS shard at 16m27s.
- **P2.** Tier 2, started by the owner, run 52368583049 on `a782626`, 19:27:18Z to 19:42:03Z, 847 seconds:
  passed. g01 to g10 passed; g11 to g15 are reported as waiting, the same five as in H-38's run
  (51961518466), read side by side from the ledger. `intellirig-e2e` held no repository after it.
- **P3.** Tier 3, run by the owner from a new clean worktree at `a782626`, 19:27:55Z, 1952 seconds: passed, 39
  of 39 plays, each of a01 to a13 3 of 3; 42 sessions, each ended with success and none over its limit; no
  credential variable in the environment; USD 8.3834 as the run reports it
  (`tier3-a7826264ed72-20261228T192755Z`; the report's sha256 is in the line). The report was read from the
  file, not from the owner's summary of it. The run's line was carried from that worktree's ledger into the
  main tree's byte for byte, by a script that appends the one line and changes no other byte, as H-38's was
  carried by editor (H-38 audit, finding 17). The report itself is in the tier-3 worktree alone.
- **P4.** 19:43:32Z, in the main tree at `a782626`, after tier 1 had passed on its push:
  `.github/publish/check.py` answered "may be published", exit 0, for a run by hand on `refs/heads/main` and
  for a tag push of `refs/tags/v0.25.6`, and changed nothing in the tree.
- **The two addresses of the site** answered 200 again at 20:01:35Z, before the rehearsal was handed over.

## M2: the rehearsal on TestPyPI

Runbook step 6, from the merge `a782626`, version 0.25.6.

- The owner started `publish.yml` by hand on `main`: run 52375297903, created 20:06:09Z. `verify`, `build`,
  `attest` and `publish-testpypi` passed, the last after the owner's approval; `publish-pypi` and `release`
  were skipped. The run ended in success at 20:10:53Z.
- TestPyPI's record, read at 20:11:26Z: version 0.25.6, one file, `intellirig-0.25.6-py3-none-any.whl`, a wheel
  of 766755 bytes, uploaded 20:10:48Z, not yanked, sha256
  `9fd9303e6dc6abf2f3ec2305f316d5b4502b00d0b76b9226efe76dc65f7387a7`. Its links: Homepage
  `https://intellirig.dev/`, Documentation `https://intellirig.dev/docs/`, and Source, Issues and Changelog on
  the repository as before.
- The provenance TestPyPI holds for the file (its integrity API, 200): one bundle, one attestation, the
  publisher GitHub, repository `InsightOpus-Inc/IntelliRig`, workflow `publish.yml`, environment `testpypi`.
- The wheel downloaded into a new empty folder: 766755 bytes, the same sha256.
  `gh attestation verify <wheel> -R InsightOpus-Inc/IntelliRig`: exit 0, SLSA provenance v1, its subject the
  wheel with that sha256; the certificate names the signer `.github/workflows/publish.yml@refs/heads/main`, the
  commit `a7826264ed72…`, the trigger `workflow_dispatch`, a GitHub-hosted runner, and the run 52375297903,
  attempt 1. Installed into a new temporary virtual environment, `rig --version` answered `intellirig 0.25.6`.
- The owner's words reached the session first while the agent was working, as a queued message. The agent did
  not give them to the tool, said why, and asked for them again. The owner sent them as an ordinary message at
  20:13:04Z: "verified home page and documentation links on testpypi for 0.25.6". Recorded by
  `acceptance_table --settle` as `manual-H-39-plan-M2-20261228T201304Z`.

## M3: the publication to PyPI

Runbook step 7.

- **The consent.** The rulings store was read first: its two consents name 0.25.4 and 0.25.5. The owner,
  20:13:48Z: "I consent to publishing intellirig 0.25.6 from a782626 to PyPI". Recorded as the ruling
  `2026-12-28-publish-release`, proven against the session's record.
- **The tag.** The owner tagged `a782626` as `v0.25.6` and pushed it: run 52376740411, 20:14:18Z to 20:16:27Z.
  `verify`, `build`, `attest`, `publish-pypi` (after the owner's approval) and `release` passed;
  `publish-testpypi` was skipped.
- **PyPI's record,** read at 20:16:55Z: version 0.25.6, one file, the wheel, 766755 bytes, uploaded 20:16:05Z,
  not yanked, sha256 `b04062a8d29fb1252d78303d3160e43182e016d23a61a649710fb42bb126c03d`; the same five links;
  `requires_python` `>=3.10`; the classifiers name Python 3.10 to 3.15. The provenance PyPI holds: one bundle,
  one attestation, the publisher GitHub, this repository, `publish.yml`, environment `pypi`.
- **The wheel,** downloaded into a new empty folder with the same sha256: `gh attestation verify`, exit 0,
  SLSA provenance v1; the certificate names the signer `.github/workflows/publish.yml@refs/tags/v0.25.6`, the
  commit `a7826264ed72…`, the trigger `push`, a GitHub-hosted runner, and the run 52376740411, attempt 1.
- **The GitHub release** `v0.25.6`: published 20:16:25Z, not a draft, immutable, with the wheel and
  `SHA256SUMS`. `gh release verify v0.25.6`: verified, the tag resolved to `a782626`, the wheel's sha256 the
  one PyPI holds.
- **An install from PyPI** into a new temporary virtual environment, `intellirig==0.25.6` from PyPI's index
  alone, 20:17:24Z: `rig --version` answered `intellirig 0.25.6`.
- **The owner,** 20:16:38Z: "pypi lists 0.25.6 now and verified documentation and homepage links that lead to
  intellirig.dev". Recorded by `acceptance_table --settle` as `manual-H-39-plan-M3-20261228T201638Z`.

## The records commit

- **The rows.** P1 to P4 set with the acceptance-table tool from the runs above, four PASS; M2 and M3 settled
  by the owner's words. Every row of the plan's table is settled, twenty of twenty.
- **The runbook's probe rows** carry the same results.
- **`CONTRIBUTING.md`:** one sentence says 0.25.6 was published on 2026-12-28 from a commit both tiers passed
  on. Swept again for this commit: `README.md` names 0.25.6 under "Project status" since the unit's commit, and
  its example pin and `spec/distribution.md`'s stay 0.25.4, an example; `BOOTSTRAP.md` lists 0.25.6: current.
- **The handoff,** `docs/records/handoff-2026-12-28-0.25.6-published.md`: what shipped and what the reporting
  project runs, `rig update --to 0.25.6` and then the lists of its own reports, with what is not in 0.25.6.
  That project's repository was not read or edited from here.
- **Step 9 of the runbook,** the repository page's website address and social preview, is the owner's on
  GitHub and is not recorded here.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rig verify` started a requirement's check with no guard on the start, so a check that names a program the machine lacks ended the run in a traceback, at the machine level and at the harness level alike; and a line of a gate manifest whose program was gone said only that it could not start, with nothing on where the line is or how a commit can get past it | defect in a shipped tool, reported by a downstream project at 0.25.5 | fixed: A1, A2; restated in `docs/records/handoff-2026-12-26-requirement-program-missing.md` |
| 2 | The causal lint refused an entry whose `overturns:` names a plan other than the one the entry cites, as a plan named in the entry's text and not cited, while the grammar parses the token and the bench scores it: two readers of one token that disagreed | defect in a shipped tool, reported by a downstream project | fixed: A3; an overturning of one amendment or of a ruling is D-H-39-1 |
| 3 | The commit hook writes the sessions ledger into a commit after the gates judged it, so the commit that sets `ci.judged_after` held a file the starting-point check does not allow and failed its own replay; a replay given a range by hand said "which the remote already had" of a commit no remote held, and `rig personal --check` said no starting point was set while one was staged | defect in a shipped tool, reported by a downstream project; a gate that limits what a commit holds was tested without the hook | fixed: A4, with tests that commit through the hook; decision 6's test of the removal commit found no second case |
| 4 | Section E says `test_runs.py` keeps its sentence `QUEUED`, reworded. As built, the sentence is in the reader alone (`transcripts.QUEUED`, with the name of what is proven), `test_runs.queued` and `test_runs.QUEUED` are gone, and the sentence ends "Send the words again as an ordinary message, and give that message's time", so that it reads the same for an approval, a ruling and a row's settlement. This is what decision 10 asks, one reader and one sentence, and differs from section E's line | a difference between the plan's words and what was built | for the owner to read before the commit; `tests/test_test_runs.py:216` passes as written, as section E says it must |
| 5 | The plan says the starting-point commit of A4's test lists five files. A project `rig init` sets up has no document catalogue, so the commit lists four: the config, the harness-log entry, the causal graph and the sessions ledger | a reference of the plan wrong against the code (`plan-vetted-against-the-codebase`) | the test asserts the four by name; the behaviour the row asks for is unchanged |
| 6 | Four documents were edited that the plan's list of documents to sweep does not name: `spec/rulings.md`, `spec/plans.md`, `spec/teams.md` and `adapters/claude-code/README.md`. Each describes a file the change touches and said less than the code now does. The lookup at code complete names no open deferral on any of the four that the plan does not already give a row | a sweep wider than the plan's list | for the owner to read before the commit; each edit is one or two sentences, listed in the sweep's notes |
| 7 | The first form of the new reader looked for a queued record inside the loop that reads user turns, behind the same quick test of the raw line, and missed a queued record written with other spacing | defect caught before it was put in place | the reader calls `queued` after the loop; the test gives the record in three forms |
| 8 | Scripts and the rules for them. At the plan's writing, an edit script went to the scratchpad through a shell heredoc (told to the owner then). During the build, one edit was first tried as an inline script through a heredoc, which the hook refused; a heredoc that held no text got through; and read-only queries were passed inline to Python several times, the scan record's fields among them (`a-one-off-script-is-a-file`, `write-escapes-with-the-file-tool-not-a-heredoc`) | process, and the fourth unit running to record it | recorded here, as at H-35 to H-37; every script that wrote anything after the refusal is a file, linted before it ran. The check that would refuse a heredoc to a file outside the repository is D-H-29-4, open |
| 9 | The unit was built in the main tree, where the two drafts are, and not in a worktree of its own as H-35 to H-38 were | process: a departure from the last four units | the drafts are untracked, excluded from the catalogue and not staged; the staged list was read against the plan. The plan's words "the unit's worktree" in L1 and L2 are read as this tree |
| 10 | Three tests were wrong at their first writing and were corrected against the code, not the code against them: one staged a document catalogue a fixture project does not have; one asserted that a passing gate prints its line in a commit's output, which it does not; one expected the removal commit to hold the ledger. Two runs failed because the project had left its hooks in an earlier step, so `rig verify --harness` had a row of its own to report | process | each corrected before its section was called done; the last by `rig join` first, in the test and in the reproduction |
| 11 | The first run of the whole suite was started before the audit, the runbook and the change-log entry existed, and the unit's files were staged while it ran | process: a run whose result on the tests that read the documents and the index says nothing | its five failures are read one by one in L1: four are the rebuilt stores and the manual row, which that run could not have had, and one is real (finding 13). The tests that read the documents and the index were run again after `rig regen` |
| 12 | The third step of L2's reproduction dated its entry before the day the throwaway project adopted the grammar. The old lint counts a problem of such an entry as legacy and prints "0 failing", so the step passed on the old code and on the new alike, and the run first taken as L2 showed nothing for it | a check that could not fail, found only because the reproduction was run against `ab70887` | the entry is dated the day of adoption and cites `audit:waived`, so the one refusal left is the one under test: "1 failing" before, "0 failing, 0 legacy" after. A3's unit test was not affected: it fails on the old code |
| 13 | One test of H-29 asserts that an update takes `PreCompact` out of a project's surface, which is the replacement decision 13 ends. The plan stated that cost in general and named neither the entry nor the test nor the guide's sentence, and the searches under "Standard passes" looked for sentences a test quotes, not for an assertion on what a merge leaves behind | a reference of the plan missed against the code (`plan-vetted-against-the-codebase`) and a search too narrow (`an-asserted-line-moves-with-its-test`); found by the whole suite, not before it | Amendment 1, written and put to the owner before the test, the guide or the merge was touched; approved 2026-12-28T14:24:26Z and built: A10. That nothing takes such an entry out is D-H-39-8 |
| 14 | The script that added D-H-39-8 to the change log read the file as text and wrote it back with LF endings, where the working copy had CRLF. What git stores did not change: the diff was the one added line | process: a script that changed more of a file's form than it was written to change | the working copy's endings were put back by a second script, a file, and the diff read again: one line added. The same shape as `normalise-before-converting-a-fixture`, in a tool and not a test |
| 15 | While `tests/test_ci.py` was running whole, the agent recorded the owner's words for M1 in the test-run log and ran `rig regen`. The suite's own check that no test changes a committed store then failed the run, with all 33 tests passed. The second time in this unit that a run was started and the tree changed under it (finding 11) | process: a run whose exit says nothing of the tests, by the agent's doing. Not a new shape: `the-catalog-is-rebuilt-after-the-last-edit` says "Nothing is edited while a run is going" and that no check holds that part; here the suite's own store check did | the file was run again whole, in four shards, with nothing touching the stores until it finished; that run is the one A1 and A4 cite. Two occurrences against one rule in one unit, told to the owner before the commit |
| 16 | After the commit the agent passed a script inline to Python once more, to read the form of an earlier pull request, and in the last pass of checks before the commit it trimmed the output of `memory --health` and of `status` with a filter | process: `a-one-off-script-is-a-file` and `never-truncate-a-gate`, each once more | the two checks were run again whole before anything was reported from them; every script after the inline one is a file. Recorded here, as finding 8 is |
| 17 | To bring the main tree to the merge commit the agent chained `git checkout main` and a fast-forward in one command, with the first one's output through a pipe. The checkout was refused, because the tier-1 line in the test-run log was uncommitted, the pipe hid its exit, and the fast-forward moved the local branch `h-39` to the merge commit | process: a pipe between two steps discards the first one's failure, the shape `never-truncate-a-gate` names for a gate, here on a git command | local `main` was fast-forwarded by a command that refuses anything else, the checkout made, and local `h-39` put back at `bca8316`, the commit the remote branch holds. No remote ref was touched and the uncommitted line was intact; told to the owner at once |
| 18 | `python tests/live/run_log.py show` ends in a `KeyError` on a ledger line that holds no scenarios, as a manual row's settlement does. H-38's audit recorded it as its finding 18 and left it for a unit; it was met again here, reading the ledger back after tier 3's line was carried | defect in a tool of this repository's tests, the second time on record; `CONTRIBUTING.md` names the command | not fixed in a records commit, which changes no code. For the owner: it is owed a unit, or a deferral with an id, since no deferral names it today |
| 19 | Preparing the records commit, the agent ran `rig lookup --write` on this audit as it had before the unit's commit. The tool wrote the block over what had changed since the unit's commit, ten paths and eighteen rules, in place of the unit's own lookup over sixty-two paths, 838 lines of this record. H-38's records commit added to its audit and rewrote nothing, and its message was read for its waiver and its staging but not its diff for this | process: a step of the unit's commit repeated at a records commit, where it replaces a record (`derive-conventions-from-the-corpus`, `a-miss-stays-on-the-record`) | caught in the staged diff before any commit: the block was put back from the committed audit by a script, a file, and the diff read again, 108 lines added and 7 changed, each intended. The lookup over the records commit's ten paths was then run on a copy of this audit in the scratchpad and read there: one open deferral, D-H-29-8 on `CONTRIBUTING.md`, which the plan leaves, and eighteen rules, each already answered in the unit's block. With the unit's block back, `rig lookup --check` on this audit names the new handoff as a path the block does not cover, exit 1. No gate reads that: the commit gate asks the lookup over the files the change-log entry names, and `causal_lint` passes. The records commits of H-31 and H-38 were made the same way |

## What surprised us

- All three defects a downstream project reported sit where two parts meet: a hook that writes after the gates
  have judged, a lint and a grammar reading one token, a caller that trusted a start to succeed. Each part's own
  tests passed. Only a test that goes the way a person goes, a commit through the hook, sees the first.
- The removal commit was expected to be the second case of the ledger defect and is not: its hook returns
  before the ledger is written.
- Of the five handoffs the owner attached, two had been answered by earlier units, and the copy kept in the
  drafts folder was one of them.
- Bringing three tools to one sentence removed more than it added: a constant, a function and a `replace`.
- The one failure the unit caused was in a test of an earlier unit that asserted the behaviour this unit ends.
  The plan stated the cost of its decision and did not look for what relied on the old behaviour; the unit's
  own tests could not show it, and the whole suite did.
