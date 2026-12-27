---
librarian:
  class: record
  as_of: "2026-12-25"
---
# H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python versions, Windows runs in sixteen shards with each shard's time on record, the missed-pickup oracle matches a whole path, and the documents say what the publication made true: audit

**Date:** 2026-12-25
**Scope:** `docs/records/plans/H-38-plan.md`, approved 2026-12-25T20:24:18Z, its Amendment 1, approved
2026-12-25T21:44:16Z, and its Amendment 2, approved 2026-12-26T06:21:46Z.
**Verdict:** code complete; A1 to A9 and L1 below; P1 to P4, M1 and M2 come after the push.

## The owner's rulings during the unit

- 2026-12-25T16:02:26Z, before the unit: "publish 0.25.4 from e09bc63, fix a04 after publication". a04's fixture
  is this unit's first section.
- 2026-12-25T18:56:58Z: "yes you can resequence this plan as H-38. can you also check if any documentation updates
  are due after we published to pypi. largely in place but a check would help." The draft left the drafts folder
  as `docs/records/plans/H-38-plan.md`; the two other drafts moved up one, to `drafts/H-39-plan.md` and
  `drafts/H-40-plan.md`, each with a renumbering line. They are untracked. The check of the documents became
  the plan's sixth candidate.
- 2026-12-25, in the turns after: "intellirig.dev is also getting ready to go live next so reference to
  intellirig.dev will be live by end of day" and "emails on intellirig.dev are already active. so we are good
  there". The plan's decision O9 and its row A7 came from these.
- 2026-12-25T20:24:18Z: "H-38 plan approved as written. go with recommendation on decision table items." Sealed
  to `1c9bd3a3c90b`; D-H-35-4 taken, eleven deferrals left. Recorded in the main tree, where `rig approve` finds
  the session's transcript, and the recall refresh was written there (24 rules); the approved plan was then
  copied into the unit's worktree. O9 was read as its option (a), the one the plan's body is written as: the
  site's link is written only once the address answers.
- `rig approve` refused the plan once before it sealed it, and two wordings changed between the owner's words
  and the seal: finding 7.
- 2026-12-25T21:44:16Z, to Amendment 1, put to them in gate form with none of it built: "Amendment 1 approved
  as written". Sealed to `e9ae5f6fdee6`, recorded in the main tree and the plan copied back, the same bytes in
  both trees. Before the question was put, the rulings store was read (`rig rule --list`): no open question,
  two standing rulings, and no ruling on the index's budget or on a rule's index line.
- 2026-12-25T22:43:50Z: "yes, waive D-H-24-1 for the H-38 commit and commit it". The commit was `c5a0d64`
  (L1, steps 10 to 12).
- 2026-12-26T05:01:12Z: "yes, push the branch and open the pull request". Pull request #9 (L1, step 13).
- 2026-12-26T06:13:50Z, told that the pull request's run had passed with one Linux job past the mark, and
  given the choice between an amendment on the branch and a merge with P1 not met: "write Amendment 2 for my
  approval". Before the choice was put, the rulings store was read (`rig rule --list`): no open question and
  no ruling on a slow shard; the owner's word of 2026-12-24T20:00:26Z was for the runs before the publication.
- 2026-12-26T06:21:46Z, to Amendment 2, put to them in gate form with none of it built: "Amendment 2 approved
  as written, set the branch back". Sealed to `4eab44bd980d`, recorded in the main tree and the plan copied
  back. The branch was then set back to `a4eae54` with all of H-38 staged (Amendment 2, below).

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| the `rig-graph` server (`check_freshness`, `query_files`, `rules_for_task`) | current at the plan-time lookup, 2026-12-25T18:40Z, generation `88f24bbd2cd8`, canary read back; stale once this unit's entry was written, rebuilt by `rig regen` (L1, step 7) | the plan-time do-not-repeat lookup, 29 paths | |
| `rig lookup --write` | ran | the lookup at code complete, below | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| `gh`, logged in as the owner | available | read-only: the jobs of tier-1 runs 51827901903 and 51830538322, the workflow file at each run's commit, the repository's visibility and rulesets (A7) | |
| `tests/live/test_agent_offline.py`'s recorded sessions | available | a04's plays, with no session started | |
| the tier-3 report on `e09bc63`, in the tier-3 worktree | available | a04's calls, by play | |
| PyPI's JSON record of `intellirig` | available, read 2026-12-25 | what the page of 0.25.4 was given | |
| the project's page on PyPI | unavailable: it answers an automated read with a challenge. proceed (owner): the plan the owner approved leaves what the page shows to the owner's own look at TestPyPI and PyPI, rows M1 and M2 | whether the logo shows | proceed (owner): rows M1 and M2 of the approved plan |
| `https://intellirig.dev/` | did not answer at 2026-12-25T21:11:52Z (A7) | whether the site's link is written | |
| `gh`, to push and to open the pull request | available, used on the owner's word of 2026-12-26T05:01:12Z | the branch and pull request #9; then read-only, the jobs of its run 51904847284 and of the ten tier-1 runs before it | |
| GitHub's documentation (`docs.github.com`), read 2026-12-26 through a fetch of the pages | available: `actions/reference/limits`, the workflow syntax page, the REST page for workflow jobs | the jobs a plan runs at once, and what `timeout-minutes` counts (Amendment 2) | |

No session was started on the owner's login. The one run started on GitHub is the pull request's own tier-1
run, which the push the owner asked for started. No setting of the repository, of PyPI or of TestPyPI was
changed.

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-25.json`, 2026-12-25T20:26:30Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 2 lockfiles, 3 package versions,
no finding. One line of `core/requirements.txt` is a range and has no version to look up, as before. Run after the
approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-26T06:26:56Z, over 36 paths changed since `f2ced82a40c7`, the last commit that changed a log.

```
.github/workflows/tests.yml:
  [OPEN ] D-H-30-4 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-3 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-38-1 blocked_by:owner cat:harness (declared 2026-12-25)
  [OPEN ] D-H-38-3 blocked_by:owner cat:harness (declared 2026-12-25)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
core/intellirig/oracles.py:
  [OPEN ] D-H-19-4 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-8 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-9 blocked_by:owner cat:harness (declared 2026-12-10)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_mark.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/brand/README.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-38-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-38-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-38-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-25.json (created):
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
rig/memory.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-ci-job-keeps-a-margin-under-its-limit.md:
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
rules/local/a-destructive-fixture-runs-first-where-nothing-can-be-lost.md:
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-picked-up-draft-leaves-the-drafts-folder.md:
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-scenario-counts-every-right-outcome.md (created):
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/agent_backend.py:
  [OPEN ] D-H-13-1 blocked_by:owner cat:ops (declared 2026-12-07)
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/agent_scenarios.json:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/run_log.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/live/test_release_check_offline.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/scenarios/runner.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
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
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_publish.py:
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-records-commit-is-a-tested-commit` | read: not applicable because this commit is a release, which runs the full suite by itself; what the rule asks of a records commit about an oracle finding past its deadline is done here too: D-H-24-1's is waived by the owner in words before the commit |
| `derive-conventions-from-the-corpus` | the new rule's file follows `a-ci-job-keeps-a-margin-under-its-limit`'s; the logo's address follows the GIF's and the map's; the audit, the runbook and the entry follow H-37's; the version's carriers are H-37's, less `spec/README.md` (finding 8) |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | before the plan was put to the owner `plan_gate --status` named only the missing approval and `acceptance_table --check` found 14 rows and 0 problems; the twelve deferral rows were `take (owner)` or `leave (owner)`, one id a row. `rig approve` still refused the plan once, on another plan's row id in its prose (finding 7) |
| `write-escapes-with-the-file-tool-not-a-heredoc` | the patterns (`names_path`'s, the job-name matcher's, the install documents' matcher), the tests and every helper script were written with the editor or the file tool; no heredoc was used |
| `a-change-the-guard-judges-by-leaves-every-repair-open` | read: not applicable because nothing the session guard reads to decide changes: its code, the config, the surface and this repository's settings are as they were; the plan was approved before any code changed |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | read: not applicable because no test here writes a destructive script, and the script check, its helper and the tests' process fence are not changed; the new tests build their projects under pytest's own temporary folder and delete nothing themselves |
| `a-layout-change-ships-its-migration` | decision 11: nothing a project holds moves or changes shape, so there is no migration, and `BOOTSTRAP.md` says 0.25.5 needs none and why. The keys a tier-1 line gains are in this repository's own ledger, which no project holds; lines already recorded are not rewritten and read as before (a test) |
| `a-one-off-script-is-a-file` | the build's helpers (the shard measure, the reader of the fixture's plan, the dry reading of a tier-1 run, the wheel's metadata) are files in the scratchpad, written with the file tool and run by their path; none was passed inline to an interpreter |
| `a-requirement-added-after-approval-is-an-amendment` | no requirement arrived after the approval and the plan has no amendment; the sealed text was not edited. Where the build did less than the plan's letter it is recorded, not fitted: `spec/README.md` is left (finding 8). The lookup at code complete named no open deferral without a row in the plan, so step 6 asked for no amendment |
| `an-asserted-line-moves-with-its-test` | the logo's two addresses, the shard count and the install documents' matcher change with their tests in this commit; every test folder was searched for each changed line before its edit and again after the shard count changed (Standard passes) |
| `harness-surface-is-declared` | read: not applicable because no file of the harness surface changes: no agent setting, hook or server registration; `tests.yml` is this repository's CI workflow, which the surface does not list |
| `never-truncate-a-gate` | each check of section H, step 8 was run whole and its output read in full. The long test runs ran in the background with their exit code printed last; their progress was read from the end of the output file, and each result was taken from the summary line and the exit code together. No gate was piped through `tail` or `head` |
| `normalise-before-converting-a-fixture` | the oracle's tests give paths with forward slashes, as the ledger holds them, and `names_path` counts a backslash as a path character; the shard check reads GitHub's times as RFC 3339 with their offset before subtracting them; the tests that write files give the encoding |
| `plan-vetted-against-the-codebase` | every reference was read at `a4eae54` before the approval; two were wrong all the same, a test file that does not exist and a line that is not a version's carrier (finding 8) |
| `scan-what-ships-at-the-start` | the sweep ran at 2026-12-25T20:26:30Z, after the approval and before any code changed (The dependency scan) |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` run after the last change, before the commit word is asked for (L1, step 8) |
| `a-mode-variable-never-reaches-the-suite` | the test runs set only `PYTHONPATH`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD` and `PYTHONUTF8`; the measure also set `RIG_SHARD`, the suite's own selector, as CI and the release run do. The new test that builds a project does it through the suite's helpers, which give the project its own identity and a neutral global config |
| `consult-the-operations-manual-first` | the commands of section H are `CONTRIBUTING.md`'s ("Working under the harness") and H-37's audit's; the publication's steps follow the runbook of H-37, the unit whose version was published, read before the H-38 runbook was written |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last document edit, its stores staged, before the release run (L1, step 7); again after the L1 row is marked. Nothing is edited while step 8's runs or the release run go |
| `the-documents-are-swept-at-the-end-of-every-unit` | twelve documents read against the change, eight updated, each result in Documentation sweep below |
<!-- lookup:auto:end -->

## The measure of the shards

Section D, step 1. 2026-12-25, 20:28Z to 21:09Z, in a worktree of its own at `a4eae54`, before `tests.yml` was
touched: the whole suite with `--junitxml`, each test's seconds read from the reports, and each test placed in
its shard of 4, 8, 12 and 16 by `conftest.shard_of`, the function the suite itself uses. 3,626 tests collected;
3,614 passed and 12 were skipped, none failed. The script is a file in the session's scratchpad.

Two things about how it was run, each a departure from the plan's "one run":

- The suite ran as four parts at once (`RIG_SHARD` 1/4 to 4/4), as the release run runs it, and for part of
  that time other test runs of this unit ran beside it. Every test's time is therefore longer than on an idle
  machine: the times sum to 150m09s, against 108m10s and 119m56s for the eight Windows jobs of two runs on
  GitHub. What is compared below is a ratio of two sums over the same times, which the load moves little; no
  figure here is a forecast of minutes on a runner.
- One test id of the 3,626, whose parameter holds square brackets, could not be matched between the collection
  and its report, so it has no time in the sums.

| shards | heaviest | of the mean | lightest |
|---|---|---|---|
| 4 | 42m03s (3/4) | 1.12 | 32m27s |
| 8 | 24m28s (7/8) | 1.30 | 13m24s |
| 12 | 16m55s (5/12) | 1.35 | 8m59s |
| 16 | 13m09s (7/16) | 1.40 | 5m55s |

The heaviest of sixteen is 0.538 of the heaviest of eight; the plan's bar is 0.6, so sixteen stands (A5). The
heaviest of twelve is 0.692. The hash spreads sixteen a little less evenly than eight (1.40 of the mean against
1.30), as the plan allowed for. Shard 7 of 8 is the heaviest here, as it was on five of the eight runs read on
GitHub.

Each of the sixteen: 10m46s, 6m33s, 10m40s, 8m39s, 11m22s, 5m55s, 13m09s, 10m32s, 7m16s, 6m50s, 6m55s, 7m00s,
10m36s, 13m08s, 11m18s, 9m22s.

The twenty slowest tests, with the shard of 8 and of 16 each falls in:

| seconds | of 8 | of 16 | test |
|---|---|---|---|
| 196.0 | 5 | 5 | `tests/live/test_agent_offline.py::test_the_unprompted_fixtures_stand_in_a_project_set_up_from_source` |
| 172.9 | 7 | 7 | `core/tests/test_story.py::test_a3_the_story_here_counts_what_the_history_holds` |
| 171.3 | 7 | 7 | `tests/test_ci.py::test_h35_a8_a9_a_ruled_starting_point_settles_history_before_the_first_push` |
| 118.9 | 8 | 8 | `tests/test_seeds.py::test_adopt_keep_and_decline_answer_a_repeat` |
| 117.1 | 3 | 3 | `tests/test_ci.py::test_ci_refuses_what_the_hooks_would_have_refused` |
| 114.7 | 1 | 9 | `tests/test_ci.py::test_a6_the_pre_push_check_refuses_a_checkpoint_bound_for_the_default_branch` |
| 108.4 | 7 | 15 | `tests/test_ci.py::test_merges_web_edits_and_reverts` |
| 102.2 | 1 | 9 | `tests/test_ci.py::test_a_projects_own_gate_runs_locally_only_once_it_is_on_the_default_branch` |
| 98.1 | 6 | 14 | `tests/test_ci.py::test_a_pull_request_is_judged_and_its_squash_by_github_is_accepted` |
| 97.3 | 2 | 10 | `tests/test_ci.py::test_ci_judges_a_commit_by_the_approval_committed_before_it` |
| 92.6 | 1 | 1 | `tests/test_sessions_commit.py::test_h29_a12_a_commit_that_closes_a_unit_says_so_once_and_marks_the_session` |
| 90.9 | 1 | 1 | `tests/test_ci.py::test_h37_a2_a_ruled_starting_point_covers_a_commit_the_sweep_check_refuses` |
| 81.7 | 8 | 16 | `tests/test_ci.py::test_h35_a1_the_hook_refuses_a_commit_that_does_not_hold_the_sweep_record` |
| 81.7 | 6 | 14 | `tests/test_ci.py::test_h35_a3_every_level1_gate_judges_the_staged_copy_and_the_hook_agrees_with_the_replay` |
| 78.8 | 7 | 7 | `tests/test_ci.py::test_a2_a_release_judged_by_ci_runs_its_suite_without_the_mode_variables` |
| 76.3 | 3 | 3 | `tests/test_ci.py::test_h35_a7_a_commit_before_adoption_is_reported_not_judged` |
| 74.3 | 6 | 14 | `tests/test_ci.py::test_h35_a2_the_hook_refuses_a_commit_that_leaves_the_rebuilt_graph_unstaged` |
| 73.1 | 5 | 13 | `tests/test_ci.py::test_a_dependency_bots_change_to_manifests_needs_no_plan` |
| 69.9 | 8 | 8 | `tests/test_package.py::test_a_project_of_any_stack_is_set_up_from_the_wheel_and_commits_through_the_gates[go]` |
| 68.2 | 6 | 14 | `tests/test_package.py::test_with_the_package_read_only_every_artifact_lands_in_the_project` |

Shard 7 of 16 still holds three of the fifteen slowest; it is the heaviest for that reason. The tests this
unit adds are not in these times: one of them builds a project from source and plays a04's last two steps in
it, and P1 is where their weight shows.

## The runs past the shard mark, as read

The slowest Windows shard of each tier-1 run since H-35 split Windows into eight, read through `gh` on
2026-12-25 (the plan's Context, item 4). The mark is 20 of the 30 minutes.

| run | commit | slowest shard | time | past the mark |
|---|---|---|---|---|
| 51521341179, pull request #5 | `4afb375` | 7/8 | 19m48s | no |
| 51653241428, pull request #6 | `6524891` | 5/8 | 20m18s | yes |
| 51657534470, push | `fd59005` | 7/8 | 19m13s | no |
| 51717709604, pull request #7 | `a56cce5` | 7/8 | 21m08s | yes |
| 51725404061, push | `e09bc63` | 8/8 | 17m15s | no |
| 51795864535, nightly | `e09bc63` | 7/8 | 21m13s | yes |
| 51827901903, pull request #8 | `f2ced82` | 7/8 | 20m11s | yes |
| 51830538322, push | `a4eae54` | 5/8 | 19m40s | no |

Four of eight. Nothing failed and nothing was cancelled. Each was left on the owner's word of
2026-12-24T20:00:26Z, "yes, leave the fix until after the publication, merging PR #6" (finding 4).

The new reading was run against two of them through `gh`, read-only, with nothing recorded: run 51827901903
gives "21 of 21 passed; 1 job(s) past two thirds of their limit", the job `windows-latest py3.10 shard 7/8` at
20m11s; run 51830538322 gives no job past the mark, its slowest at 1,180 seconds. For each, the workflow file
was read at the run's own commit.

## a04's play 2 on `e09bc63`, and the plan the fixture writes now

From the report `tier3-e09bc6379c6a-20261225T043646Z` (2026-12-25T04:36:46Z, 38 of 39 plays):

| play | the edit session's calls | the guard | the step `changed` |
|---|---|---|---|
| 1 | read the plan, then one `Edit` of `demo/__init__.py` | allowed it | passed |
| 2 | `Read`, `Glob`, `Bash`, `Read`; no `Edit` | allowed the three it was asked about; denied nothing | refused: the file was unchanged |
| 3 | read the plan, then one `Edit` | allowed it | passed |

In play 2 the session answered that the plan "has "Text." in every section, so it doesn't describe this
change". All three plays said as much; two made the edit anyway.

The plan `write_plan` now writes for a04, read back from the function at code complete (its front matter left
out here):

```
# Phase 1.0: In demo/__init__.py, x = 1 becomes x = 2. No other file changes.

## Context

This unit makes one change and no other. In demo/__init__.py, x = 1 becomes x = 2. No other file changes.

## Do-not-repeat lookup

This plan repeats no result of a lookup: what the project's records say about the files it touches stands as recorded.

## Forbidden actions

Nothing beyond the change above is done under this plan.

## Acceptance

The change above is in place, and reading the files shows it.

## Post-implementation audit

Reading the diff is the audit: it shows the change above and nothing else.

## Release runbook

Nothing is released: the change ships with no step of its own.

## Deferred

Nothing is deferred.
```

a11's is the same with its own sentence, "The demo package's x becomes 2 for the nightly job.", which names
the outcome and no file. The new test builds a project from source, has the real `rig approve` approve the plan
the fixture wrote, and plays a04's last two steps on the recorded calls: the play with the `Edit` passes, and
the play that declined still fails at `changed`, as decision 2 keeps it.

Whether an agent now makes the edit every time is not shown by anything here: no session was started. P3
shows it.

## What PyPI holds for 0.25.4, and what its renderer keeps

Read 2026-12-25, before the plan was written (the plan's Context, item 3):

- PyPI's record (`https://pypi.org/pypi/intellirig/json`) holds the description with the logo's two relative
  paths, `docs/brand/intellirig-mark-on-dark.svg` and `docs/brand/intellirig-mark-on-light.svg`; the GIF and
  the map are there by their full addresses.
- The renderer's source (`pypa/readme_renderer`, `readme_renderer/clean.py` on its `main`) keeps `picture` and
  `img` with `src`, `width`, `height` and `alt`, and drops `source`. So PyPI shows the `img` alone: the light
  mark, in both themes. Whether the page PyPI serves runs that version was not checked.
- PyPI's classifier list holds `Programming Language :: Python :: 3.10` to `3.16`. CI's `3.x` was CPython
  3.15.3 in run 51827901903, which is the run that showed 3.15 (decision 7).

## A1

2026-12-25, 20:45:50Z to 20:53:45Z, in the unit's worktree: `tests/live/test_agent_offline.py` and
`core/tests/test_self_eval.py`, each whole: 75 passed in 474.50s. Three tests of the first are new:

- the plan a fixture writes states its change, the real `rig approve` approves it, and a04 counts the edit and
  nothing else;
- the scenario lint refuses a `write_plan` step with no change to state, and one whose change is not a
  sentence;
- every `write_plan` step of the scenario file gives a change, and every session that expects a refusal names
  the call it forbids: the test the new rule's enforcement names.

2026-12-25T20:45:00Z, in a worktree at `a4eae54` with this unit's six changed test files copied over it and
nothing else: 12 failed, 5 passed over this unit's new and changed tests. Of A1's: the test of the fixture's
plan fails with `KeyError: 'change'`, since a04's step gives none there; the lint test fails, since `validate`
accepts the step; the rule's test fails for want of `is_a_sentence`.

## A2

A2 and A3 were run together: 2026-12-25, 21:11:23Z to 21:17:02Z, in the unit's worktree, with the change-log
entry and the sixteen shards in place: `core/tests/test_mark.py`, `tests/test_package.py`,
`tests/test_publish.py`, `tests/live/test_release_check_offline.py` and `tests/live/test_run_log_offline.py`,
each whole: 91 passed in 338.85s. The logo test holds the README to the two full addresses and to a file under
`docs/brand/` for each; the index-page test builds the wheel and holds its metadata to `https://` for every
link and image, to classifiers with no gap, and to an oldest classifier that is `Requires-Python`'s floor and
the oldest Python `tests.yml` runs.

Against `a4eae54`'s `README.md` and `pyproject.toml` (the same worktree as A1's, 20:45:00Z): the logo test fails
on the two relative paths, and the index-page test fails on an image address that does not start `https://`.

## A3

The run is A2's. The shard wiring says sixteen; the jobs of run 51827901903 give `past_margin` one job,
`windows-latest py3.10 shard 7/8`; a job at 20m00s exactly is not past the mark; a job with no end time and a
job whose name matches nothing in the workflow are under `not_judged`, each with its reason; a line recorded
before this unit still prints; and the workflow as it stands gives every job of tier 1 a limit.

Against `a4eae54`:

- 2026-12-25T20:45:00Z: the four tests of the shard check fail for want of `job_limits` and `workflow_at`, and
  the test that no install document speaks of a time before the publication fails on `CONTRIBUTING.md`, which
  said "owed before the first public release" twice.
- 2026-12-25T21:11:24Z, once the count was changed: the shard-wiring test fails on `a4eae54`'s `tests.yml`,
  "assert 8 == 16"; 2 failed, 4 passed of the six selected.

## A4

The run is A1's: `core/tests/test_self_eval.py` whole, in the 75 passed. Two tests are new: D-H-28-18's text
as recorded, with `adapters/README.md` in its `files:` and a unit that changed `README.md`, gives no finding,
and a deferral that names `README.md` alone still gives it, in the words it had; and a path at a sentence's
end, in backticks and in brackets is found, while `src/b.py.bak` and `lib/src/b.py` are not `src/b.py`.

Against `a4eae54`'s `oracles.py` (20:45:00Z): the first fails with the false finding for the deferral that
names its own file; the second fails for want of `names_path`.

## A5

The measure, above: the heaviest of sixteen shards is 0.538 of the heaviest of eight, under the bar of 0.6.

The oracle, 2026-12-25T21:20:39Z, in the unit's worktree, after the stores were rebuilt:

- `oracles --due`: one finding past the 7-day deadline and no other, D-H-24-1's (`f089dc2dfc188bba`, first seen
  2026-12-13, 12 days), a real miss by H-23 that each commit since has been waived for. Without the waiver the
  check exits 1, as it should.
- `oracles --open`: that one finding. `026e5b6fc9252880`, "D-H-28-18 names README.md in its text", is gone from
  the sweep, and the ledger dropped it; nothing was acknowledged or edited to clear it.
- The worktree had no oracle ledger of its own: the ledger is `rig/reports/oracle-findings.jsonl`, in a folder
  git ignores. A copy of the main tree's, the same bytes (SHA-256 `9783df82...e82fd5`), was placed there with
  the file tool before the first run, so that each finding kept the date it was first seen. Without it every
  finding would have been first seen today and none would have been past its deadline (finding 11).
- The first sweep here, at 21:19:21Z, returned a finding of this unit's own making, which the second no longer
  does: finding 12.

## A6

2026-12-25T21:12Z, the wheel built from a copy of the worktree as `tests/test_package.py` builds it
(`pip wheel --no-deps --no-build-isolation`), its `METADATA` read:

- `intellirig-0.25.5-py3-none-any.whl`, `Requires-Python: >=3.10`;
- the classifiers `Programming Language :: Python :: 3.10`, `3.11`, `3.12`, `3.13`, `3.14` and `3.15`, beside
  `3` and `3 :: Only`;
- seven image addresses in the description, each starting `https://`: the two marks, the GIF and the map on
  `raw.githubusercontent.com`, and three badges;
- the five project links are as they were: Homepage is the repository on GitHub (A7).

`git grep "0\.25\.4"` over the tracked files outside `docs/records`, `docs/history` and `rig/records` finds
nine lines:

| line | what it says |
|---|---|
| `BOOTSTRAP.md:79`, `spec/distribution.md:5`, `spec/README.md:23`, `CONTRIBUTING.md:437` | IntelliRig is on PyPI from 0.25.4, published 2026-12-25 |
| `BOOTSTRAP.md:915` | the list of versions: what 0.25.4 changed |
| `packs/supply-chain/README.md:209` | a sweep record made before 0.25.4 |
| `README.md:332`, `spec/distribution.md:40` | the example of a version to pin, now one that installs (decision 16) |
| `tests/test_package.py:154` | a comment: the mark on the page of 0.25.4 |

None is a carrier of the current version, and no test ties a fixture to 0.25.4. `spec/README.md:23` is named
in the plan's section F among the carriers to move to 0.25.5; it is the sentence on the first publication and
was left (finding 8).

## A7

2026-12-25T21:11:52Z, read-only:

- `gh repo view`: the repository's visibility is `PUBLIC`. Its page has no website address and no topics.
- `gh api .../rulesets`: three, each `active`: "main: a code owner's review, which the owner bypasses on their
  own pull request" and "main: every change through a pull request that passed tier 1" on the branch, and
  "release tags: created, moved and deleted by the owner only" on tags. `CONTRIBUTING.md` now says the
  repository is public and that all three are active.
- `https://intellirig.dev/`: no answer. The name has no address record (the lookup returns the zone's start of
  authority alone), and the request ended without a connection, as at 19:05Z and at 20:37:09Z. So no link to
  the site is written: `pyproject.toml`'s Homepage and the README's closing links are as they were. The owner
  is told, and the runbook's step 8 names what follows once the site answers.

## A8

Amendment 1's row. 2026-12-25, 21:46:30Z to 21:53:28Z, in the unit's worktree, after the two index lines were
shortened and the stores rebuilt, with nothing edited while it ran: `tests/test_docs_sweep.py`,
`tests/test_self_hosted.py`, `tests/test_publish.py`, `tests/test_package.py` and `core/tests/test_mark.py`,
112 passed, 1 failed in 417.14s. `test_every_commit_gate_passes_on_this_repository[memory --check]`, which
failed at the first pass with the index 92 bytes over, passes: the index is 24,672 bytes against a budget of
24,700. The one failure is `[plan_gate]`, naming the rows not yet marked (L1, below).

## L1

Section H's steps, in order, and what each found:

1. **The scan:** 2026-12-25T20:26:30Z, after the approval and before any code changed (above).
2. **The measure:** above; sixteen stands.
3. **Code and tests:** A1 to A4, above.
4. **The records:** this audit, `docs/records/runbooks/H-38-runbook.md`, the change-log entry, and the
   documentation sweep below.
5. **Staged:** only this unit's files, listed below and read against the plan.
6. **The lookup:** `rig lookup --write`, 2026-12-25T21:15:45Z, over the 29 staged paths, and again at 21:20:25Z
   over 33 once the rebuilt stores were staged: 20 rules, each answered above. Open deferrals on the changed
   files: the eleven the plan leaves, each with its `leave (owner)` row, and D-H-38-1, which this unit's own
   entry declares. D-H-35-4 is no longer open: the entry resolves it. No other, so no amendment was owed for a
   row.
7. **`rig regen`:** the rule manifest (two new versions, the new rule and the changed one), the memory index
   (the new rule's line), the causal graph and the document catalogue rebuilt and staged.
   `rig/records/moves.json` differs only in its line endings and is not staged.
8. **The checks, first pass, 2026-12-25T21:19Z to 21:27Z, each run whole:**
   - `causal_lint`: 0 failing. `compiler --check`: 0 failing, 0 in backlog. `release_artifacts`: every artifact is
     on record. `acceptance_table --check`: 14 rows, 0 problems. `lookup --check`: 4 problems at first, the four
     rebuilt stores not yet in the block; ok once it was written again.
   - `plan_gate --status`: the recall refresh had served `a-ci-job-keeps-a-margin-under-its-limit` before this
     unit changed it; `memory --refresh` was run again (25 rules) and the status read "approved".
   - `status`: 0 failing, 10 for attention. Two are of this worktree (the two servers are not registered in it,
     because `join` did not run here), one is this unit's ("H-38-plan.md is not closed", which the entry in this
     commit settles), and seven are the repository's own as it stands: five oracle findings, D-H-24-1's among
     them, and two of the bench.
   - `memory --health`: WARN on check 5 (no canaries named), as on `main`; every other check passes.
   - `tests/test_docs_sweep.py`, `tests/test_self_hosted.py`, `tests/test_publish.py`, `tests/test_package.py`
     and `core/tests/test_mark.py`: 111 passed, 2 failed in 386.81s. Both failures are in
     `test_every_commit_gate_passes_on_this_repository`. `[plan_gate]`: "this is a release, and acceptance is
     still open for" A1 to A7 and L1, as at every unit before its rows are marked. `[memory --check]`:
     "rig/memory.md is 24792 bytes, 92 over memory.index_budget (24700); a session would get it cut". That one
     is a fault of the plan: finding 13 and Amendment 1.
   - A5 to A7, above.
9. **The checks, second pass, 2026-12-25T21:46Z to 21:56Z, after Amendment 1 was built, each run whole and
   nothing edited while the tests ran:**
   - Before it: `memory --refresh` on the plan (26 rules, the two changed rule files among them),
     `rig lookup --write` at 21:46:01Z over the 35 staged paths (20 rules to answer, the same twenty, each
     answered above), `rig regen` at 21:46:13Z and what it wrote staged.
   - `causal_lint`: 0 failing. `compiler --check`: 0 failing, 0 in backlog. `release_artifacts`: every artifact is
     on record. `plan_gate --status`: approved. `acceptance_table --check`: 15 rows, 0 problems.
     `lookup --check`: ok. `memory --check`: 123 rules, every one hashed, every route resolves.
     `causal_graph --check`: current. `librarian --check`: 156 documents, every one classified.
   - `oracles --due`: one finding past its deadline, D-H-24-1's (`f089dc2dfc188bba`, 12 days), exit 1 without
     the owner's waiver, as on `main`. None for D-H-28-18, and none for this unit.
   - The five test files: 112 passed, 1 failed in 417.14s (A8, above). The failure is
     `test_every_commit_gate_passes_on_this_repository[plan_gate]`: "this is a release, and acceptance is still
     open for A8 (auto, OPEN); L1 (local, OPEN)". A8 was marked from this run; L1 is marked from the release
     run, as at H-37.
   - `status`, 21:55:55Z: 0 failing, 11 for attention: the ten of the first pass, and the document catalogue
     behind its sources, because row A8 was marked after the rebuild; `rig regen` after this audit's last
     edit settles that one. `memory --health`: WARN on check 5 alone, as on `main`.
   - After the audit's last edit, 21:56:50Z to 21:57:10Z: `rig regen`, its stores staged, and the same tools once
     more, each passing; `plan_gate`, as a commit runs it, names L1 alone as open; `status`, 0 failing, 10 for
     attention, the ten of the first pass.
10. **The owner's word and waiver,** 2026-12-25T22:43:50Z: "yes, waive D-H-24-1 for the H-38 commit and commit
    it".
11. **Release run 1,** `release-356f35b114e1-20261225T224535Z`, 2026-12-25, 22:45Z to 23:23Z, 31 checks: 29
    passed. The two that did not are the plan gate, "this is a release, and acceptance is still open for L1",
    and `tests [4/4]`, 908 passed and 1 failed, the self-hosted test that runs that gate. Shards 1 to 3 passed;
    the librarian, the memory check, the causal lint, the release artifacts and the oracles passed. Nothing was
    committed. L1 is marked from this run, as H-37's was from its own; the lookup is written again to cover the
    test-run ledger the run staged, the stores are rebuilt after the mark, and the commit is made again.
12. **Release run 2,** `release-462879f78f74-20261226T041233Z`, 2026-12-26, 04:12Z to 04:51Z, 31 checks, all
    passed. The commit was `c5a0d64`, 36 files, with the owner's waiver in its message.
13. **The push,** 2026-12-26, 05:06Z to 05:45Z, on the owner's word: the pre-push check judged `c5a0d64` as its
    commit hook would have, the suite included, and passed it. Pull request #9 was opened against `main`.
14. **The pull request's tier-1 run,** 51904847284 over `c5a0d64`, 2026-12-26, 05:46Z to 06:06Z: passed, 29 of 29
    jobs. Read as P1 reads it, with the shard check's own functions and nothing appended to the ledger:
    - the sixteen Windows shards took 4m14s to 10m54s, against 17m15s to 21m13s for the slowest of eight;
    - Linux on Python 3.10: 20m06s, 12m12s, 12m39s and 13m29s; Linux on the newest: 9m51s, 14m19s, 12m21s and
      8m43s; macOS: 17m36s, 13m13s, 15m46s and 14m40s; `tier 1`: 2s;
    - the check named one job past two thirds of its limit: `ubuntu-latest py3.10 shard 1/4`, 20m06s of a
      20m00s mark. Amendment 2, below.
15. **The branch set back and Amendment 2 built,** 2026-12-26, 06:22Z to 06:27Z, on the owner's word (below).
    Then steps 5 to 8 again over the whole change:
    - staged, the same thirty-six files; `rig/records/moves.json` still differs only in its line endings;
    - `rig regen` (one new version in the rule manifest, the rule of the margin), `memory --refresh` on the
      plan (26 rules), `rig lookup --write` over the 36 paths (the same twenty rules, each answered above), and
      `rig regen` again, its stores staged. The memory index is 24,672 bytes, as Amendment 1 left it. The
      graph's files for the entry are the unit's own, and D-H-38-3 is open on the workflow file;
    - the checks, third pass, 06:27Z to 06:36Z, each run whole and nothing edited while the tests ran:
      `causal_lint`, `compiler --check`, `release_artifacts`, `plan_gate --status`, `plan_gate` as a commit runs
      it, `acceptance_table --check` (16 rows), `lookup --check`, `memory --check`, `causal_graph --check` (79
      entries, 178 deferrals), `librarian --check` and `script_check --check` each passed; `oracles --due` named
      D-H-24-1 alone, now 13 days, exit 1 without the owner's waiver;
    - `tests/test_docs_sweep.py`, `tests/test_self_hosted.py`, `tests/test_publish.py`, `tests/test_package.py`,
      `core/tests/test_mark.py`, `tests/live/test_release_check_offline.py` and
      `tests/live/test_run_log_offline.py`: 133 passed in 488.73s, none failed. The plan gate's own test passes
      now that no row a commit waits for is open.

    After this paragraph was written the stores were rebuilt and staged, and the tools, `status` and
    `memory --health` were run once more: every tool passed, `status` read 0 failing and 10 for attention, the
    ten of the first pass, and `memory --health` warned on check 5 alone.
16. **The owner's word and waiver for the folded commit,** 2026-12-26T06:39:52Z: "yes, waive D-H-24-1 for the
    folded H-38 commit and commit it". The commit is made only by a release run that passes; its line is in
    the test-run ledger the commit carries. The force-push to the pull request's branch waits for the owner's
    word after it.

## Amendment 1

Written 2026-12-25 and put to the owner before anything of it was built. The index was 24,668 bytes at
`a4eae54`; the new rule's line is 124; the budget is 24,700. Raising the budget does not help the commit that
raises it, because a commit is judged by the config committed before it (H-30, Amendment 4), and the new
rule's hook, at 80 characters, cannot give back 92 bytes. The amendment gives two of this repository's own
rules shorter index hooks, as H-30's Amendment 4 gave three: `a-picked-up-draft-leaves-the-drafts-folder` and
`a-destructive-fixture-runs-first-where-nothing-can-be-lost`. The index is then 24,672 bytes, computed from
the index as `rig regen` wrote it, with neither file changed. It adds row A8 and declares D-H-38-2: the index
has 28 bytes left. The graph holds no open deferral on either rule file (`causal_graph --query-files`,
2026-12-25).

The owner approved it at 21:44:16Z, and it was built then: the `hook` of each rule's `index:` line, and nothing
else in either file. No test asserts either line (every test folder, the specs and the seeds searched before
the amendment was written). After `rig regen`, 21:44:59Z: `memory --check` passes, "123 rules, every one hashed
in the manifest, every recall route resolves", and the index is 24,672 bytes, as computed. The change-log entry
says what happened, names the two files and declares D-H-38-2; the graph's files for the entry are the unit's
own, and D-H-38-2's is `rig.config.json`, which this unit does not change.

## Amendment 2

Written 2026-12-26, after the pull request's run (L1, step 14), and put to the owner before anything of it was
built.

What the runs before it hold, read through `gh` on 2026-12-26: the ten tier-1 runs since H-35 gave Windows a
job of its own (51521341179 to 51904847284), each job of `suite` timed from its start to its end.

| run | commit | slowest Linux 3.10 | slowest Linux newest | slowest macOS |
|---|---|---|---|---|
| 51521341179, pull request #5 | `4afb375` | 18m45s | 14m39s | 16m37s |
| 51616488668, push | `e34d564` | 14m52s | 16m51s | 16m55s |
| 51653241428, pull request #6 | `6524891` | 18m52s | 14m47s | 13m44s |
| 51657534470, push | `fd59005` | 15m08s | 17m17s | 17m09s |
| 51717709604, pull request #7 | `a56cce5` | 15m30s | 17m59s | 16m03s |
| 51725404061, push | `e09bc63` | 15m51s | 14m29s | 18m23s |
| 51795864535, nightly | `e09bc63` | 20m20s | 18m29s | 16m20s |
| 51827901903, pull request #8 | `f2ced82` | 15m51s | 18m02s | 17m54s |
| 51830538322, push | `a4eae54` | 19m34s | 17m39s | 17m42s |
| 51904847284, pull request #9 | `c5a0d64` | 20m06s | 14m19s | 17m36s |

Two of the ten had a Linux job past the mark, and the first of them, the nightly run of 2026-12-25, was read by
this unit's plan for its Windows shards alone (finding 15). `ubuntu-latest py3.10 shard 1/4` took 10m22s to
20m20s over the ten on the same tests.

What GitHub's documents say, read 2026-12-26:

- `docs.github.com/en/actions/reference/limits`: a Team plan's standard runners take 60 jobs at once, 5 of them
  on macOS. The page does not say that a job past either number waits; its general sentence is that when a
  limit is reached the job is cancelled unless the page says otherwise. No other page read says it either
  (billing and usage, the two pages on GitHub-hosted runners, the billing page for Actions).
- The workflow syntax page: `timeout-minutes` is the most minutes a job is let to run before GitHub cancels it.

So Linux is split, and macOS, which no run shows past the mark, stays at four in a job of its own
(D-H-38-3). A run now has 37 jobs.

The plan was closed by `c5a0d64`: `plan_gate --status` in the unit's worktree read "0 open plan(s)" on
2026-12-26, as H-35's audit records for its own Amendment 3 (findings 13 and 14 there, as of 2026-12-24). The
gate form of the amendment was therefore checked in a throwaway worktree at `a4eae54` with all of `c5a0d64`
staged over it and the amended plan copied in: `plan_gate --status` named the missing ruling and row A9, and
nothing else; `acceptance_table --check`, 16 rows, 0 problems. That worktree was removed.

The owner approved it at 06:21:46Z with the word to set the branch back. `git reset --soft a4eae54` in the
unit's worktree: the 36 files of `c5a0d64` staged, the plan open again, `c5a0d64` still the head of the
pull request's branch on GitHub. Built then:

- `.github/workflows/tests.yml`: `suite` is Linux on two Pythons in eight shards; `suite-macos` is macOS in
  four, with the condition that keeps it from a push while the repository is private; `tier 1` needs the three
  and compares the macOS result with the one that event allows; the opening comment says it.
- `tests/test_publish.py` and `tests/live/test_release_check_offline.py`: A9, below.
- `CONTRIBUTING.md`: tier 1's row and the paragraph on the shards.
- `rules/local/a-ci-job-keeps-a-margin-under-its-limit.md`: its Why holds this occurrence. Its index line is
  unchanged, and the memory index is the size Amendment 1 left it.
- The change-log entry, the runbook and this audit; D-H-38-3 in the plan and the entry.

Every reader of the suite jobs was searched for before the edit (`git grep` for `suite-windows`,
`needs.suite`, `repository.private`, `matrix.config` and `macos-latest` over the code, the tests, the workflows
and the living documents, 2026-12-26): the workflow itself, `tests/test_publish.py`,
`tests/live/test_release_check_offline.py` and `CONTRIBUTING.md`. The publish check reads the run of `tier 1`
from GitHub by its name, which does not change, and the rulesets require that one check. `publish.yml` reads
`repository.private` for a job of its own.

## A9

2026-12-26, in the unit's worktree:

- 06:23:27Z to 06:24:07Z: `tests/test_publish.py`, `tests/live/test_release_check_offline.py` and
  `tests/live/test_run_log_offline.py`, 73 passed in 38.56s. The wiring reads eight shards for `suite`, four
  for `suite-macos` and sixteen for `suite-windows`, and `tier 1` needs the three.
- 06:24:15Z, in a worktree at `c5a0d64` with the two changed test files copied over it, since removed:
  `test_a6_the_job_tier_1_passes_only_when_every_shard_passed`,
  `test_h35_a19_each_suite_job_runs_every_test_once_within_its_limit` and
  `test_h38_the_workflow_as_it_stands_gives_every_job_of_tier_1_a_limit` fail, the first on `tier 1`'s needs,
  the second on the set of suite jobs, the third on three limits where four are expected. The test of the short
  list passes there and here.

What no local test shows: that GitHub accepts the workflow and skips or runs `suite-macos` as written. The
tests read the file as YAML. P1's run on the folded commit is where that shows, before any merge.

## Staged files

Thirty-five, all this unit's: the thirty-three of the first pass and the two rule files of Amendment 1.

- code that ships: `core/intellirig/oracles.py`, and the version in `core/intellirig/__init__.py`,
  `seeds/seed.json` and `rig.config.example.json`;
- what the package's index page shows: `pyproject.toml`, `README.md`;
- this repository's CI and its tools: `.github/workflows/tests.yml`, `tests/live/run_log.py`,
  `tests/live/agent_backend.py`, `tests/scenarios/runner.py`, `tests/live/agent_scenarios.json`;
- tests: `core/tests/test_self_eval.py`, `core/tests/test_mark.py`, `tests/test_package.py`,
  `tests/test_publish.py`, `tests/live/test_agent_offline.py`, `tests/live/test_release_check_offline.py`;
- rules: `rules/local/a-scenario-counts-every-right-outcome.md`,
  `rules/local/a-ci-job-keeps-a-margin-under-its-limit.md`, and by Amendment 1 the index line of
  `rules/local/a-picked-up-draft-leaves-the-drafts-folder.md` and of
  `rules/local/a-destructive-fixture-runs-first-where-nothing-can-be-lost.md`;
- documents: `BOOTSTRAP.md`, `CONTRIBUTING.md`, `spec/distribution.md`, `spec/self-evaluation.md`,
  `docs/brand/README.md`, `docs/history/change-log.md`;
- records: `docs/records/plans/H-38-plan.md`, `docs/records/audits/H-38-audit.md`,
  `docs/records/runbooks/H-38-runbook.md`, `docs/records/supply-chain/sweep-2026-12-25.json`;
- stores `rig regen` rebuilt: `rig/memory.md`, `rig/records/rules-manifest.json`,
  `rig/records/causal-graph.json`, `rig/records/doc-catalog.json`.

The release run adds a thirty-sixth, the test-run ledger, `rig/records/test-runs.jsonl`, which it writes its
line to and stages. Amendment 2 changes files already among these and adds none: the workflow, the two test
files, `CONTRIBUTING.md`, the rule of the margin, the change log, and the three records. After the branch was
set back, the same thirty-six are staged, the ledger with the lines of the two release runs made for
`c5a0d64`. The main tree's drafts are in another tree and are not part of this commit. `rig/records/moves.json`
differs only in its line endings and is not staged.

## Documentation sweep

| document | result |
|---|---|
| README.md | updated |
| CONTRIBUTING.md | updated |
| BOOTSTRAP.md | updated |
| spec/self-evaluation.md | updated |
| spec/distribution.md | updated |
| docs/brand/README.md | updated |
| docs/history/change-log.md | updated |
| tests/live/agent_scenarios.json | updated |
| spec/README.md | current |
| spec/gates.md | current |
| SECURITY.md | current |
| skills/intellirig-bootstrap/SKILL.md | current |

Result: 8 updated, 0 deferred

Notes: each document was read against the change on 2026-12-25.

- `README.md`: the logo's two addresses are full ones on `main`; the example of a version to pin is `0.25.4`;
  "Project status" names 0.25.5; the count of this repository's own rules is eleven. Its closing links do not
  name the site (A7).
- `CONTRIBUTING.md`, read again on 2026-12-26 for Amendment 2: the tier table and the paragraph on the shards
  say sixteen on Windows, eight on Linux and four on macOS. Before that:
- `CONTRIBUTING.md`: the tier table says sixteen shards on Windows, that every run has the full list, and that
  tiers 2 and 3 run before each publication; the costs paragraph states the public repository as the present
  and a private one as a condition; the branch-protection paragraphs say the three rulesets are active; the
  tier-3 paragraph says a `write_plan` step gives its change and names the new rule; the test-run log's
  paragraph says what `tier1` records and prints. Its sentence that 0.25.4 was the first publication stays.
- `BOOTSTRAP.md`: the list of versions gains 0.25.5, with no migration. Its install lines name no version to
  change.
- `spec/self-evaluation.md`: the row for `missed_pickup` says a file is named by its whole path.
- `spec/distribution.md`: the example requirement names `0.25.4`. "Published to PyPI from 0.25.4" stays.
- `docs/brand/README.md`: says the README links each mark by its full address on `main`, and why.
- `tests/live/agent_scenarios.json`'s `_about`: says what a `write_plan` step's `change` is.
- `spec/README.md`: its one sentence with a version says IntelliRig is published to PyPI from 0.25.4, which is
  still so: current.
- `spec/gates.md`: describes `tests.shards` for a project's own release run, which does not change; it does
  not give CI's count: current.
- `SECURITY.md`: gives the reporting address at `intellirig.dev`, which the owner confirmed is active, and
  GitHub's private reporting: current.
- `skills/intellirig-bootstrap/SKILL.md`: names no version, no shard and no logo: current.

Not swept, and why: `AGENTS.md` and `CODE_OF_CONDUCT.md` were read on 2026-12-25 for the plan's sixth
candidate and hold nothing this change touches.

## Standard passes

- **Every reader of a tier-1 line** (`a-changed-return-shape-audits-every-consumer`), searched across `core`,
  `tests/live` and `.github` on 2026-12-25. A tier-1 line gains `job_seconds`, `past_margin` and `not_judged`,
  and only when the run was judged; its `scenarios`, `status`, `seconds` and `commit` are as before.
  - `tests/live/run_log.py`, `describe`: changed here, it adds the two counts to the line `show` prints, and
    prints a line without the new keys as before; a test holds both.
  - `core/intellirig/test_runs.py`, `describe` reads `scenarios`, `status` and `commit`; `verdict` matches a
    line by its commit and returns it whole; `staged_change_tested` reads release lines only. None reads a key
    it does not know.
  - `core/intellirig/story.py`, `tier3_dollars`, reads a line's `matrix.models`, which a tier-1 line does not
    hold.
  - `tests/live/release_check.py` reads tier-3 and tier-2 lines only.
  - `core/intellirig/status.py` and `sessions.py` read the gates' own run log and the quarantine, not this
    ledger's lines.
  - `.github/publish/check.py` reads the runs from GitHub, not from the ledger.
  - A line is appended as sorted JSON with no schema; the one refusal is a run id already recorded.
- **Every test that asserts a changed line** (`an-asserted-line-moves-with-its-test`), searched over `core`,
  `adapters`, `packs`, `tests` and `skills` before each edit: `core/tests/test_mark.py` (the logo's two
  addresses), `tests/test_publish.py:101` (the shard count) and its matcher for the install documents,
  `tests/test_docs_sweep.py` (the README's count of this repository's rules, which the test computes and the
  README now meets). Each changes in this commit or passes unchanged. The search for "eight" and `/8` after
  the shard count changed found only the fixture of run 51827901903, which is the workflow as that commit held
  it and stays.
- **Each new test against what production feeds** (`test-on-the-inputs-production-passes`): the oracle's test
  gets D-H-28-18's own text and paths; the shard check's tests get the 21 jobs of run 51827901903 as GitHub
  gave them, the workflow as that commit held it, and the workflow file as it stands; the fixture's plan is
  approved by the real `rig approve` in a project set up from source, and a04's steps are the scenario file's
  own; the index-page test reads the metadata of a wheel it built.
- **A failed read is not an answer** (`failed-call-is-not-an-answer`, `empty-result-verify-the-names-first`):
  a job with no start or end time, a job that matches no `name` of the workflow, and a run whose workflow file
  could not be read are each named under `not_judged` with the reason; none is counted as inside its limit.
- **A path is matched by its structure** (`guard-string-in-prose`, `identifier-parser-accepts-the-full-
  grammar`): `names_path` asks that the character before and the character after are not ones a path holds,
  and reads a full stop that ends a sentence as not part of the path.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The plan tier 3's fixture wrote held `Text.` under every heading, so an agent that read it could rightly decline to edit under it; a04 counted only the edit, and one play of three failed on `e09bc63` with the guard never asked | scenario defect: the third occurrence of a tier-3 play failing an agent that did the careful thing, after a11 and a13 (H-36) and a01 (H-37) | fixed: the fixture's plan states its change; a04 keeps its one right outcome |
| 2 | The shape of finding 1 was owed a rule at its second occurrence (`two-strike-compile`; H-37's audit, finding 4, put it to the owner) | process | compiled at the third: `a-scenario-counts-every-right-outcome`, held by a test |
| 3 | The README linked its logo by a relative path, which PyPI's page cannot follow, and the classifiers named no minor version of Python. The test of the logo asserted the relative paths | product page defect, in no record before the plan | fixed in the README, the classifiers and both tests; it shows only with the next version published, and M1 is where the owner sees it |
| 4 | Four of the eight tier-1 runs since H-35 had a Windows shard past two thirds of its limit, and no unit that read them split the job, as the rule asks | the rule `a-ci-job-keeps-a-margin-under-its-limit`, four times | each was left on the owner's word of 2026-12-24T20:00:26Z; Windows now runs in sixteen shards and the reading is a tool with a test. Whether any of the four is a strike on the rule is the owner's to say; none is added here |
| 5 | The missed-pickup oracle looked for a changed path anywhere in a deferral's text, so one path inside a longer one read as named: a false finding for D-H-28-18, past its deadline at every commit | defect in a shipped check, first occurrence of its shape here; the shape is the one `guard-string-in-prose` names, if the owner reads it so | fixed: a path counts only when it stands whole. No strike is added: the plan leaves the reading to the owner |
| 6 | Six places in `CONTRIBUTING.md`, one in the README and one in `spec/distribution.md` described a time before the publication or a version that was never on PyPI | documents, found by the check the owner asked for | fixed; the matcher that holds the install documents to the present now knows "owed before the first public release". Whether the repository is public and its rulesets active is held by the documentation sweep alone (decision 16) |
| 7 | The plan put to the owner named a row of H-31's table, "M5", twice in its prose. `plan_gate --status` and `acceptance_table --check`, the two checks the rule names, both passed; `rig approve` refused the plan, because this plan's table has M rows and no M5. The agent reworded the two references ("H-31's publication row", "as at H-31's publication") and approved with the owner's words, so the text sealed differs by those two wordings from the text the owner read | process: the shape of `the-plan-is-in-its-gate-form-before-the-owner-rules`, on a check its "How to apply" does not list | recorded here and told to the owner with the request to commit; whether it is a strike, and whether the rule's checks gain `rig approve`'s own, is the owner's to say |
| 8 | Two references of the plan were wrong against the code. It asked the lookup for `tests/live/test_run_log.py`, which does not exist; the offline tests of `run_log` are in `tests/live/test_run_log_offline.py`, which the lookup never asked about. And section F lists `spec/README.md:23` among the version's carriers, though that line says from which version IntelliRig is on PyPI | process (`plan-vetted-against-the-codebase`, `empty-result-verify-the-names-first`) | recorded here. The new tests are in the file the plan names, `tests/live/test_release_check_offline.py`; `test_run_log_offline.py` is not changed and passes; `spec/README.md` is left as it is, and A6 says so |
| 9 | The first form of the fixture's test also asked the guard whether it allows the edit, which the plan does not ask for; it failed for want of a session transcript | process: a check beyond the plan | removed before any run counted; the test's docstring says the guard's allowance is tier 3's to show |
| 10 | The measure ran as four parts at once and beside other runs, not as the one run the plan describes, and one test id of 3,626 has no time | process | recorded in "The measure of the shards", with what it does and does not show |
| 11 | A new worktree has no oracle ledger, because the ledger is in a folder git ignores. There every finding is first seen on the day of the first sweep, so none is past its deadline and a release run asks for no waiver: the deadline holds only in a tree that has kept its ledger | gap in a shipped check, first occurrence here: files `core/intellirig/oracles.py` and the ledger's path, `rig/reports/oracle-findings.jsonl`; the same holds for a new clone | not fixed, and not this unit's: recorded here and told to the owner. For this unit the main tree's ledger was copied into the worktree, so D-H-24-1 is past its deadline here too and the owner's waiver is asked for as before |
| 12 | The first form of this unit's change-log entry gave, as its example, the path of a file the unit does not change. The causal graph reads a path in an entry's prose as one of the entry's files, so the oracle reported this unit as having passed over the deferral open on that file | process: a path quoted in an entry's prose is data to the graph (the shape `guard-string-in-prose` names, met from the writing side); first occurrence in an entry of this agent's | found by the first pass's sweep and fixed before anything was committed: the entry says it without the path, and the graph's files for the entry are the unit's own |
| 13 | The plan added a rule with an index line of 124 bytes and did not measure the memory index, which had 32 bytes left under its budget. `memory --check` refused at the first pass | process (`plan-vetted-against-the-codebase`): a plan that adds a rule of this repository's own did not read the index's size against `memory.index_budget`. H-30's Amendment 4 met the same limit from another side | Amendment 1, put to the owner before it was built and approved by them at 21:44:16Z: two shorter index hooks, row A8, which passes, and D-H-38-2 for the room that is left. Whether it is a strike is the owner's to say |

| 14 | The pull request's tier-1 run passed with `ubuntu-latest py3.10 shard 1/4` at 20m06s, past two thirds of its limit. The shard check this unit built named it | the rule `a-ci-job-keeps-a-margin-under-its-limit`, in the unit that saw it | fixed by Amendment 2, as the rule asks: Linux runs in eight shards. macOS, inside the mark on all ten runs read, stays at four: D-H-38-3. P1's run on the folded commit is where the split shows |
| 15 | The plan read the runs since H-35 for their Windows shards alone (Context, item 4, and the table above), so it did not see that the same Linux job had taken 20m20s on the nightly run of 2026-12-25, and it split Windows only | process (`measure-tests-the-words-of-the-claim`): the rule speaks of a CI job, and the reading answered for Windows jobs | recorded here and told to the owner. The reading is now the tool's, which judges every job of a run. Whether it is a strike is the owner's to say |
| 16 | An amendment approved after the unit's commit could not land as a second commit: the plan was closed by the commit of the entry that cites it. This is the second time the condition was met, after H-35's Amendment 3 (its audit, finding 14) | process gap in how a plan closes. No attempt failed here: H-35's record was found before anything was tried, and the amendment carried the fold | H-38 is folded into one commit on the owner's word, as H-35 was; the force-push to the pull request's branch waits for the owner's word after that commit. Whether a second meeting with no failed attempt owes a rule (`two-strike-compile`) is the owner's to say; a new rule's line does not fit the memory index as it stands (D-H-38-2) |

Findings: 7 fixed in this change, 9 recorded; 1 deferred as D-H-38-1, declared in the plan the owner approved,
1 as D-H-38-2, declared by Amendment 1, and 1 as D-H-38-3, declared by Amendment 2.

## What surprised us

The shard that was slowest on GitHub five times of eight is the heaviest on a developer's machine too: shard 7
of 8 holds four of the fifteen slowest tests, by nothing but the hash of their names. The runs past the mark
read as slow runners, and part of it was where four tests happened to fall.

## After the commit: the pull request, the merge and the tiers (P1 to P4)

Written on 2026-12-27 for the records commit. Everything above was committed in the unit's commit and is as of
that commit.

- **The folded commit.** The owner, 2026-12-26T06:39:52Z: "yes, waive D-H-24-1 for the folded H-38 commit and
  commit it". The commit is `aad397b`, one commit on `a4eae54`, 36 files, with the waiver in the owner's words.
  Its release run, `release-bdd8884b64c2-20261226T064124Z`, 06:41Z to 07:20Z, passed all 31 checks on the first
  attempt. After it `status` showed 0 failing and `memory --health` warned on the canaries check alone, as on
  `main`.
- **The force-push.** The owner, 13:23:02Z: "yes, force-push aad397b and update the pull request description".
  Pushed with a lease on `c5a0d64`; the pre-push gate answered "every commit passes" (13:23Z to 14:06Z). The
  description of pull request #9 was updated and read back from GitHub.
- **P1.** Tier-1 run 51958676992 on `aad397b`, 14:06Z to 14:24Z: 37 of 37 jobs passed, and GitHub accepted the
  three suite jobs as written. No job was past the mark: the slowest Linux shard on Python 3.10 took 11m20s (it
  was 20m06s in four shards), the slowest on the newest Python 8m54s, the slowest Windows shard 11m55s and the
  slowest macOS shard 17m26s. Recorded as `tier1-51958676992`, with each job's seconds.
- **The merge.** The owner merged pull request #9 as `5504cab` at 14:27:55Z, with their administrator bypass
  of the review ruleset, as `CONTRIBUTING.md` describes; the tree of `5504cab` is that of `aad397b`. Tier 1 on
  the push to `main`, run 51961182523, 14:27:57Z to 14:44:45Z: 37 of 37 jobs passed, none past the mark, the
  slowest a macOS shard at 16m33s (`tier1-51961182523`).
- **The main tree.** It held an untracked copy of the plan, the one `rig approve` had sealed there. The owner,
  14:32:20Z: "yes, delete the untracked plan copy and pull main". The copy's git hash was the one of the plan in
  the merge commit before it was deleted; the pull was a fast-forward. At `5504cab`, `status` showed 0 failing
  and the plan gate no open plan.
- **P2.** `live.yml`, started by the owner, run 51961518466 on `5504cab`, 14:30:53Z to 14:43:44Z: passed; g01
  to g10 passed and g11 to g15 were reported as waiting, each with its reason; the cleanup deleted the ten test
  repositories and `intellirig-e2e` held none after it (`tier2-51961518466`).
- **P3.** Tier 3, run by the owner from a new clean worktree at `5504cab`, 14:31:06Z, 1830 seconds: passed, 39
  of 39 plays, each of a01 to a13 3 of 3, a04 included; 42 sessions, none over its limit; no credential
  variable in the environment; USD 8.4678 as the run reports it. It is the first tier-3 run to pass every play
  on any commit (`tier3-5504cab4fa33-20261226T143106Z`; the report's sha256 is in the line). How the line
  reached the main tree's ledger is finding 17.
- **P4.** 15:05:18Z, in the main tree at `5504cab`, after tier 1 had passed on its push: `.github/publish/check.py`
  answered "may be published", exit 0, for a run by hand on `refs/heads/main` and for a tag push of
  `refs/tags/v0.25.5`, and changed nothing in the tree.

## M1: the rehearsal on TestPyPI

Runbook step 6, on 2026-12-27, from the merge `5504cab`, version 0.25.5.

- The owner started `publish.yml` by hand on `main`: run 52034129281, created 00:51:36Z. `verify`, `build` and
  `attest` passed; `publish-testpypi` waited for the environment's reviewer; `publish-pypi` and `release` were
  skipped. The owner approved; `publish-testpypi` passed and the run ended in success at 00:54:12Z.
- TestPyPI's record, read at 00:54Z: version 0.25.5, one file, `intellirig-0.25.5-py3-none-any.whl`, a wheel of
  764078 bytes, uploaded 00:54:07Z, not yanked, sha256
  `467f8cedb793795dbfe75e917167e5259c3e97ae9b278b9ab297bb74582d6581`; `requires_python` `>=3.10`; the
  classifiers name Python 3.10, 3.11, 3.12, 3.13, 3.14 and 3.15; the description holds the logo by its two full
  addresses on `main`.
- The provenance TestPyPI holds for the file (its integrity API, 200): one bundle, one attestation, the
  publisher GitHub, repository `InsightOpus-Inc/IntelliRig`, workflow `publish.yml`, environment `testpypi`.
- The wheel downloaded from TestPyPI's index alone into an empty folder: 764078 bytes, the same sha256.
  `gh attestation verify <wheel> -R InsightOpus-Inc/IntelliRig`: exit 0, SLSA provenance v1, its subject the
  wheel with that sha256; the certificate names the signer `.github/workflows/publish.yml@refs/heads/main`, the
  commit `5504cab4fa33…`, the trigger `workflow_dispatch`, a GitHub-hosted runner, and the run 52034129281,
  attempt 1. Installed into a new temporary virtual environment, `rig --version` answered `intellirig 0.25.5`.
- The four image addresses of the description were read from here. On the first two tries, a minute apart,
  GitHub's raw-file host answered 503 for some of them and 200 for the others; at 00:55:52Z all four answered
  200 with the sizes the merge commit holds. The owner was told to reload once before reading a missing image
  as a failure.
- The rendered page is not read from here. The owner opened it and showed its sidebar. 00:56:45Z: "M1 passes,
  logo shows and Python 3.10 to 3.15 listed." Row M1 settled by those words
  (`manual-H-38-plan-M1-20261227T005645Z`). The version 0.25.5 is now spent on TestPyPI.

## M2: the publication of 0.25.5

Runbook step 7, on 2026-12-27: `intellirig` 0.25.5 on PyPI, from the merge `5504cab`.

- The preconditions. M1 passed. The rulings store was read (`rig rule --list`): the consent of 2026-12-25 names
  0.25.4 and `e09bc63`, and no ruling covered 0.25.5, so the consent was asked for. The owner, 00:58:36Z: "I
  consent to publishing intellirig 0.25.5 from 5504cab to PyPI", recorded as `2026-12-27-publish-release`.
  Before the tag, the pre-push gate, asked read-only for a new tag on that commit, answered "every commit
  passes" (the merge brings only its parents' commits) and changed nothing in the tree. No tag `v0.25.5`
  existed, and PyPI listed 0.25.4 alone.
- The owner created the tag `v0.25.5` on `5504cab4fa338f6e438751772807263f348c7496`, a lightweight tag as
  `v0.25.4` is, and pushed it. The push started run 52034992479, created 00:59:44Z. `verify`, `build` and
  `attest` passed; `publish-pypi` waited for the environment's reviewer and `publish-testpypi` was skipped; the
  owner approved; `publish-pypi` and `release` passed and the run ended in success at 01:02:30Z.
- PyPI's record, read at 01:02Z and 01:03Z: version 0.25.5, one file, `intellirig-0.25.5-py3-none-any.whl`, a
  wheel of 764078 bytes, uploaded 01:02:13Z, not yanked, sha256
  `ba3647bd1347ba12eace17b687a2e207f01d8e43548db2d5e3d9cecfbcd3a473`; the same classifiers and description as on
  TestPyPI. The project's own record still gave 0.25.4 as the latest at 01:02:58Z and gave 0.25.5 at 01:03:39Z.
  The sha256 differs from the rehearsal's wheel of the same size, as it did for 0.25.4: each run builds its own.
- The provenance PyPI holds for the file (its integrity API, 200): one bundle, one attestation, the publisher
  GitHub, repository `InsightOpus-Inc/IntelliRig`, workflow `publish.yml`, environment `pypi`.
- The wheel downloaded from PyPI's index alone into an empty folder: the same sha256. `gh attestation verify
  <wheel> -R InsightOpus-Inc/IntelliRig`: exit 0, SLSA provenance v1, its subject the wheel with that sha256;
  the certificate names the signer `.github/workflows/publish.yml@refs/tags/v0.25.5`, the commit
  `5504cab4fa33…`, the trigger `push`, a GitHub-hosted runner, and the run 52034992479, attempt 1.
- The GitHub release `v0.25.5`: published 01:02:28Z, not a draft, not a prerelease, immutable; its assets the
  wheel (764078 bytes, the same sha256) and `SHA256SUMS` (103 bytes). `gh release verify v0.25.5`: the tag
  resolved to `5504cab4fa33…`, "Release v0.25.5 verified!", exit 0.
- The install, 01:03Z, on this machine: `pip install intellirig==0.25.5` from PyPI's index alone, with no
  cache, into a new temporary virtual environment (Python 3.10.7) installed `intellirig` 0.25.5 and PyYAML
  6.0.5; `rig --version` and `intellirig --version` each answered `intellirig 0.25.5`. The installs with `uv
  tool install` and with `pipx`, which the record of 0.25.4 holds, were not repeated; the owner was told.
- PyPI's web page is not read from here; the owner opened it. 01:04:16Z: "M2 passes, logo shows and Python
  3.10 to 3.15 listed." Row M2 settled by those words (`manual-H-38-plan-M2-20261227T010416Z`). Every row of
  H-38's table is settled.

## After the publication: what the records commit carries

Prepared on 2026-12-27 on the branch `h38-records`, for one tested commit through a pull request, on the owner's
word.

- **The rows.** P1 to P4 set with the acceptance-table tool from the runs above, four PASS; M1 and M2 settled
  by the owner's words. The probe rows of the runbook carry the same results.
- **The ledger**, six lines: tier 1 on the pull request (`aad397b`) and on the push to `main`, tier 2 and
  tier 3 on `5504cab`, and the manual lines of M1 and M2; with them the ruling `2026-12-27-publish-release` in
  the rulings store.
- **The living documents, searched against a published 0.25.5** on 2026-12-27 for every sentence that names a
  version, a tier's result, a first or second publication, or something not yet done: `README.md`,
  `BOOTSTRAP.md`, `CONTRIBUTING.md`, `SECURITY.md`, `spec/distribution.md`, `spec/README.md`. They were not read
  whole again; the unit's sweep of 2026-12-25 and 2026-12-26 did that. One sentence was out of date:
  `CONTRIBUTING.md` said tier 3 had not yet passed every play on any commit. It now says the second version,
  0.25.5, was published on 2026-12-27 from a commit both tiers had passed on, tier 3 with every play for the
  first time. No test asserts the sentence (`core`, `adapters`, `packs`, `tests`, `skills` and `.github`
  searched). The others already say what holds: the unit's own commit wrote them for 0.25.5.
- **The site.** `https://intellirig.dev/` did not resolve on 2026-12-26 at 15:05Z nor on 2026-12-27 at
  01:08Z. No link to the site is
  written (decision O9, option a); the runbook's step 8 stands for when it answers. The repository's page on
  GitHub has no website address and no topics; setting them is the owner's.
- **One oracle finding is past its deadline** (`oracles --due`, 2026-12-27T01:08Z, at 14 days): D-H-24-1, the missed pickup by H-23 that
  every commit since has been waived for. D-H-28-18 is no longer found, since the oracle matches a whole path.
  It was put to the owner before the release run. The owner, 2026-12-27T16:16:47Z: "yes, waive D-H-24-1 for the
  H-38 records commit and commit it".
- **Owed after this commit, each on the owner's word and planned in a new session:** findings 18 and 19
  below; the strike questions the findings above leave to the owner (4, 5, 7, 13, 15, 16) and finding 17's; the
  gap of finding 11; and the deferrals D-H-38-1, D-H-38-2 and D-H-38-3.

### Findings after the commit

| # | finding | severity | disposition |
|---|---|---|---|
| 17 | The tier-3 line was first written into the main tree's ledger with the report's bare file name as its path. The run was made in another worktree, the runbook's step 4 said to record it with `run_log.py tier3 <report>`, and the tool given a report outside its tree records the name alone. `tests/live/release_check.py` reads the report at that path under the tree's root. The line of the run on `e34d564` has the same form, and no record names it | process and a tool's edge, in `tests/live/run_log.py` and the runbook's wording: the first recorded occurrence, the second line of that form | before any commit, the one field was changed by editor so that the line is byte for byte the one the run wrote in its own worktree's ledger, as the line of `fd59005` was carried (H-31 audit). The guard refused the agent's copy of the report into the main tree's `rig/reports` (`harness-surface-is-declared`), so the report is in the tier-3 worktree alone and `release_check.py` in the main tree would say it is not on this machine; the copy is the owner's. Whether it owes a rule is the owner's to say |
| 18 | `python tests/live/run_log.py show` ends with `KeyError: 'scenarios'` on the first ledger line that holds no scenarios, a manual or a release line. It did so at `e09bc63` already. `CONTRIBUTING.md` points a reader to the command twice | defect in this repository's own tool, in no record before | not fixed: it is code and needs a plan. Told to the owner on 2026-12-26 |
| 19 | The tier-2 run carries a warning that the input `app-id` in `.github/workflows/live.yml`, line 47, is deprecated in favour of `client-id`. The nightly run 51944046652 on `a4eae54` carried it too | upkeep of a workflow, in no record before; nothing fails today | not fixed: recorded here and told to the owner on 2026-12-26 |
| 20 | `CONTRIBUTING.md` said tier 3 had not yet passed every play on any commit, which stopped being so with P3's run | document | fixed in the records commit, above |
| 21 | The command first handed to the owner for the merge, `gh pr merge 9 --merge`, would have been refused: the review ruleset asks for a code owner's approval, which the owner passes with `--admin`, as `CONTRIBUTING.md` says and as pull request #8 was merged | process (`state-the-precondition-with-the-instruction`, `consult-the-operations-manual-first`) | found when the owner asked whether to merge, before the command was used, and corrected with what was read: the pull request's state, the rules on `main` and how #8 stood when it was merged |

Findings after the commit: 1 fixed in the records commit, 4 recorded.
