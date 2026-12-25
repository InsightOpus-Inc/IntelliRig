---
name: H-32-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-22T19:22:58Z'
  message: H-32 plan approved as written
  fingerprint: 271884d94b6ddd1def4f59008990f9df
  left:
  - D-H-26-1
  proposed: []
  acceptance:
    A1: 929260.a683c5.f9c2fe.dfaca5
    A2: 7085ce.a683c5.6c7eca.fa16d5
    L1: 25bf8e.4b0361.290773.88dcce
    P1: 7085ce.a30d4e.c563ca.591931
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-22T20:14:58Z'
    message: Amendment 1 approved
    fingerprint: a5f304770542decc0212d2cc0e6f72ea
    left:
    - D-H-26-1
    - D-H-29-8
    proposed: []
    acceptance:
      A1: 929260.a683c5.f9c2fe.dfaca5
      A2: 7085ce.a683c5.6c7eca.fa16d5
      L1: 25bf8e.4b0361.290773.88dcce
      P1: 7085ce.a30d4e.c563ca.591931
---
# H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories

## Deferrals taken: NONE

## Context

H-31's runbook step 5 is tier 2's first pass: H-13's setup for tier 2, then a passing run of
`.github/workflows/live.yml`. On 2026-12-22 the owner did the setup in GitHub (H-31 audit, "Step 5: tier 2's
setup"):

- the organization `intellirig-e2e` keeps its demo repositories private, with a second seat bought for the fork
  account;
- workflows from fork pull requests to private repositories are allowed, without write tokens or secrets;
- the App `intellirig-e2e-tier2-app` is installed on all of the organization's repositories;
- the four secrets are set on this repository.

One part of H-13's setup is a file in this repository. H-13 Amendment 1, point 7: "The fork account's login,
written in `tests/live/settings.json`. It is not a secret." The file still says `"fork_account": null`, so the fork
scenario g05 cannot be played: `do_fork_pr` raises `Unplayable("tests/live/settings.json names no fork account")`
(`tests/live/github_backend.py:318-320`). The cleanup also reads the login to remove the fork account as a
collaborator (`tests/live/live.py:155-158`, `:170-175`).

The owner's ruling `demo-repositories-stay-private` (2026-12-22T18:21:33Z) is recorded in the main tree's
`rig/records/rulings.json` and is not yet committed.

A commit of these two files was refused by the plan gate, 2026-12-22: "tests/live/settings.json is code, and there
is no open plan". `code.not_code` lists documents and records only (`rig.config.json:16`), and H-31's plan is cited
by the change log, so no plan is open. This is the plan the gate asks for.

**What already exists, and is not built here.**
- Tier 2's runner and its fork scenario (`tests/live/github_backend.py:316-345`, `tests/live/scenarios.json`
  g05).
- The cleanup, which removes the fork account's access and deletes the demo repositories
  (`tests/live/live.py:136-178`). GitHub deletes a private fork when its parent is deleted, and when the person's
  access to the private repository is removed (H-31 audit, read 2026-12-22).
- `live.yml`, which reads the four secrets by name.
- `tests/live/run_log.py tier2 <run id>`, which records a tier-2 run in the test-run log (H-13 Amendment 7).

## Locked decisions

1. 2026-12-22T18:21:33Z, owner, ruling `demo-repositories-stay-private`: "lets proceed with keeping private and no
   issues with traceability of fork account". The demo repositories stay `private`
   (`tests/live/settings.json` `visibility`, unchanged). The fork account's login may be committed and so tied
   publicly to IntelliRig.
2. 2026-12-22, owner: "added second seat. lets proceed." The fork account takes the second seat of
   `intellirig-e2e`'s Team plan. The fork scenario runs as written.
3. 2026-12-22T19:12:23Z, owner: "option b. small plan, resequence the drafts". This change is a full plan, H-32;
   the drafts in `docs/records/plans/drafts/` move up one: H-32 becomes H-33, and H-33 becomes H-34.
4. The version stays 0.25.0. The wheel holds `core/intellirig` only (`pyproject.toml`
   `[tool.setuptools.packages.find]`), and nothing a project installs changes.
5. The commit goes to `main` through a pull request, under the rulesets of H-31. The owner merges it.

## Do-not-repeat lookup

Run 2026-12-22 with `python core/intellirig causal_graph --query-files tests/live/settings.json
rig/records/rulings.json`:

```
tests/live/settings.json:
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test)
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook)
rig/records/rulings.json: none (no entry, open deferral or rule has touched this file)
```

The plan, audit, runbook and change-log entry this unit writes are documents. They are run through the lookup
again at code complete.

Rules returned:
- `a-change-the-guard-judges-by-leaves-every-repair-open`: the guard does not read `tests/live/settings.json`.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan is checked with `plan_gate --status` and
  `acceptance_table --check` before it is presented.
- `write-escapes-with-the-file-tool-not-a-heredoc`: no escape is written.

Also read:
- `an-asserted-line-moves-with-its-test`: `tests/live/test_live_offline.py:17` and
  `tests/live/test_agent_offline.py:11` load the file. Run as the gates run them, with the login set: 43 passed
  (2026-12-22, before this plan). No test asserts `fork_account`.
- `no-personal-data-in-committed-artifacts`: the login is a public handle, committed on the owner's ruling
  (decision 1).

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-26-1 | harness | leave (owner) | The comparison with a compressor changes `agent.proxy` and runs paid tier-3 sessions; this unit changes only the fork account's login |
| D-H-29-8 | harness | leave (owner) | (Amendment 1) How `CONTRIBUTING.md` gives the release run's command is not this unit; the sweep adds one sentence on what tier 2's fork scenario needs |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- Do not stage the uncommitted H-31 records (audit, plan, runbook, test-run log) or the drafts. They wait for the
  records commit after M5: `commit-only-the-work-units-files`.
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- Do not pass a failing gate with `--no-verify`: `never-bypass-a-gate`.
- Do not pipe a gate or the suite through `tail`, `head` or a filter: `never-truncate-a-gate`.
- The agent turns on no workflow, starts no run of `live.yml` and changes no GitHub setting. The owner does, and
  each step is given with what must already be true: `state-the-precondition-with-the-instruction`.
- Do not read or print a secret's value: `no-secret-values-in-the-transcript`.
- Do not stage the catalog before the last document edit: `the-catalog-is-rebuilt-after-the-last-edit`.
- Do not edit H-13's or H-31's approved text.

## A: The fork account's login

- `tests/live/settings.json`: `"fork_account": "chetakbalaji"`. Nothing else in the file changes.

## B: The ruling

- `rig/records/rulings.json`: the ruling `demo-repositories-stay-private`, as recorded in the main tree with its
  transcript proof.

## C: The drafts

- `docs/records/plans/drafts/H-32-plan.md` becomes `H-33-plan.md`, and `H-33-plan.md` becomes `H-34-plan.md`, in
  the main tree. Each gets its `name:` and its title changed, and a line saying it was renumbered, as earlier
  renumberings did. References inside them keep their old numbers. The drafts are not tracked and stay out of
  the commit.

## D: The release

- The change-log entry for H-32, with no version. The audit `docs/records/audits/H-32-audit.md` and the runbook
  `docs/records/runbooks/H-32-runbook.md`.
- `rig regen` after the last document edit. The release run, then the commit on the owner's word, the push of
  the branch, and the pull request.

## Amendment 1: a row for the deferral on the document the sweep changed

Found 2026-12-22 after release run 1, by `rig status`, which named a missed pickup. The documentation sweep added
one sentence to `CONTRIBUTING.md` (what tier 2's fork scenario needs), and one open deferral names that file:
D-H-29-8, `CONTRIBUTING.md` giving the release run as `python core/intellirig gates`, which is not how the commit
hook starts it. It has no row.

1. **One row** under `## Deferrals on the path`, `leave (owner)`: how the document gives the release run's command
   is not this unit; the sweep's sentence is about tier 2's settings.
2. **Nothing else changes.**

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/live/test_live_offline.py` and `tests/live/test_agent_offline.py`, which load `tests/live/settings.json`, run as the gates run them | every test passes with the fork account's login set | 2026-12-22, after the approval, in the H-32 worktree with fork_account set: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_live_offline.py tests/live/test_agent_offline.py: 43 passed in 147.76s |
| A2 | auto-post-release | PASS | n/a | the pull request's tier-1 run | `tier 1` passes | 2026-12-22: pull request #2, tier 1 run 51178999225 (21:50:46Z), success |
| L1 | local | PASS | the H-32 worktree | `rig regen`; the release run (`rig gates` with the change log staged) | every gate and every shard passes; the staged files are the unit's only | 2026-12-22T19:31:28Z: rig regen, then release run 1 (release-e979a081280d-20261222T193128Z) on the staged change: every commit gate ok but the plan gate, naming only L1; shards 1 to 3 ok, shard 4 890 passed, 1 failed, the self-hosted test that runs the plan gate, as H-13 Amendment 9 point 4 expects; release artifacts refused for the sweep's missing change-log row (audit, finding 2), fixed before the commit's own run; staged files: this unit's only |
| P1 | auto-post-release | FAIL | GitHub, after the owner merges | the owner turns `live.yml` on and starts it on `main` (H-32 runbook); `python tests/live/run_log.py tier2 <run id>` | the run passes: every scenario that runs today passes, g05 included; the waiting scenarios are reported as waiting; the cleanup leaves nothing in `intellirig-e2e`; the run is recorded in the test-run log | 2026-12-22: `live.yml` run 51187403679 on the merge `8e39e8b`, 22:32:52Z to 22:38:51Z: failed, 0 of 15 passed, g11 to g15 reported as waiting (test-runs: tier2-51187403679); the admin token lacked permissions and the runner met the gates added since H-13 (H-31 audit, step 5); H-33 and H-34 followed |

## Post-implementation audit

The record is `docs/records/audits/H-32-audit.md`. It holds:
- the lookup at code complete;
- A1 and L1;
- the staged file list;
- the documentation sweep, with each living document that describes tier 2's settings (`CONTRIBUTING.md`) read
  against the change and its result recorded;
- the disagreement between `rig testmap` and the plan gate (Deferred).

The change-log entry cites the audit.

## Release runbook

`docs/records/runbooks/H-32-runbook.md`, written at code complete. The steps, each the owner's:
1. Merge the pull request once `tier 1` passes.
2. `gh workflow enable live.yml -R InsightOpus-Inc/IntelliRig`.
3. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`.
4. Read the result with the agent (P1).

## Rollout: NONE

The nightly schedule of `live.yml` starts when the owner turns the workflow on (runbook, step 2).

## Deliberately not built

- Public demo repositories, the cleanup order they would need (forks deleted before their parents) and the
  merge-queue scenario (D-H-20-8): ruled out by decision 1.
- Reading the login from the fork token at run time: the owner allows the login to be committed (decision 1).
- `tests/live/settings.json` added to `code.not_code`: that would weaken the plan gate for a file the runner
  reads.

## Standing rulings

- `plans-progress-in-sequence`: this unit is placed by the owner ahead of the drafts, which move up one
  (decision 3).
- `one-standard-throwaway-or-not`: no script is written in this unit.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-22T19:23:13Z: rules for the plan's work, and every rule tied to one of the 10 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 9c74e8d1c0058e0f502e0809edfd5022d81229404f61c55ec744ed1c92797fee |
| a-picked-up-draft-leaves-the-drafts-folder | task (rules_for_task over the plan's work) | 51becbec12ee4c1d7d95b6a1e75f57bc32f03e44e9a7627e110d142657359a91 |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | ea9d1869e42fdaddded4843d8bfc0a9ea123944c205f7f0d561917085b476979 |
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| a-one-off-script-is-a-file | task (rules_for_task over the plan's work) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | file (the lookup, `.github/workflows/live.yml`) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `.github/workflows/live.yml`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| a-layout-change-ships-its-migration | file (the lookup, `rig.config.json`) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| a-requirement-added-after-approval-is-an-amendment | file (the lookup, `rig.config.json`) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| consult-the-operations-manual-first | file (the lookup, `rig.config.json`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
| never-truncate-a-gate | file (the lookup, `rig.config.json`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| normalise-before-converting-a-fixture | file (the lookup, `rig.config.json`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
| scan-what-ships-at-the-start | file (the lookup, `rig.config.json`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
| the-rig-checks-itself-before-green | file (the lookup, `rig.config.json`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| a-test-never-imports-from-conftest | file (the lookup, `tests/live/scenarios.json`) | 286e82f4327479559cda8fbc59800236384f9e5d19684b0ba08c1960c05902ce |
<!-- refresh:auto:end -->

## Deferred

[D-H-32-1 blocked_by:owner cat:harness files:core/intellirig/testmap.py,core/intellirig/plan_gate.py] `rig testmap` says tier 2's settings file is "(not code)" while the plan gate calls the same file code and refuses it without an open plan (2026-12-22). The two classifications could come from one function, so the tool an agent asks before a commit says what the gate will decide.

## Appendix: decision history

- 2026-12-22: the owner weighed public demo repositories, which cost nothing and leave forks behind, against
  private ones, which need a seat for the fork account. GitHub refused to invite the fork account to a private
  repository without a seat ("You must purchase at least one more seat to add this user as a collaborator."). The
  owner bought the seat and kept the repositories private (H-31 audit, "Step 5").
- 2026-12-22: the commit of the two files, prepared as an H-31 commit, was refused by the plan gate. The owner
  chose a full plan over a plan deferral.
