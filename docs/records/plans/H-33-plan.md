---
name: H-33-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-22T23:20:46Z'
  message: H-33 plan approved as written
  fingerprint: cec364e3c4175ae448b6ed51a68d7e1e
  left:
  - D-H-10-2
  - D-H-19-11
  - D-H-19-8
  - D-H-20-10
  - D-H-22-2
  - D-H-29-8
  - D-H-29-9
  - D-H-31-5
  - D-H-32-1
  proposed: []
  acceptance:
    A1: 929260.a683c5.a912e3.f3c893
    A2: 929260.a683c5.10cdc6.2fab00
    A3: 7085ce.a683c5.6c7eca.fa16d5
    L1: 25bf8e.c8c652.290773.88dcce
    P1: 7085ce.a30d4e.75f25e.1123d7
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-22T23:31:57Z'
    message: Amendment 1 approved
    fingerprint: 5f97e79b315d4b47950aab4191e176f4
    left:
    - D-H-10-2
    - D-H-10-9
    - D-H-12-4
    - D-H-19-11
    - D-H-19-8
    - D-H-20-10
    - D-H-20-3
    - D-H-20-4
    - D-H-22-2
    - D-H-29-8
    - D-H-29-9
    - D-H-30-3
    - D-H-31-5
    - D-H-32-1
    proposed: []
    acceptance:
      A1: 929260.a683c5.a912e3.f3c893
      A2: 929260.a683c5.10cdc6.2fab00
      A3: 7085ce.a683c5.6c7eca.fa16d5
      A4: 929260.a683c5.70a518.38c44d
      L1: 25bf8e.c8c652.290773.88dcce
      P1: 7085ce.a30d4e.75f25e.1123d7
  '2':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-23T00:59:43Z'
    message: Amendment 2 approved
    fingerprint: 34be4d771c815e221cd7e92c33c081c2
    left:
    - D-H-10-2
    - D-H-10-9
    - D-H-12-4
    - D-H-19-11
    - D-H-19-8
    - D-H-20-10
    - D-H-20-3
    - D-H-20-4
    - D-H-22-2
    - D-H-29-8
    - D-H-29-9
    - D-H-30-3
    - D-H-31-5
    - D-H-32-1
    proposed: []
    acceptance:
      A1: 929260.a683c5.a912e3.f3c893
      A2: 929260.a683c5.10cdc6.2fab00
      A3: 7085ce.a683c5.6c7eca.fa16d5
      A4: 929260.a683c5.70a518.38c44d
      L1: 25bf8e.c8c652.290773.88dcce
      P1: 7085ce.a30d4e.75f25e.1123d7
---
# H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)

## Deferrals taken: NONE

## Context

Tier 2's first run, run 51187403679 on `main` at `8e39e8b` (2026-12-22T22:32:52Z to 22:38:51Z), failed with 0 of
15 scenarios passing. g11 to g15 were reported as waiting, as they should be. The run is recorded in the main
tree's test-run log as `tier2-51187403679`, and its failures are in the H-31 audit, "Step 5". Checked against the
code on 2026-12-22, there are five causes. One is in IntelliRig itself, and four are in the runner.

1. **`rig gates --ci` refuses every approved plan on a machine with no git identity.** This is a product defect.
   `plan_problems` compares `approved.by` with `git_identity(root)` (`core/intellirig/plan_gate.py:222-223`), and
   `git_identity` reads `git config user.name` and `user.email` (`:204-205`). `judge_range` sets the judged commit's
   author and committer as `GIT_AUTHOR_*` and `GIT_COMMITTER_*` variables, not as config, and sets `RIG_CI=1`
   (`core/intellirig/ci.py:110-112`). A GitHub runner has no `user.name`. So a project whose check runs
   `rig gates --ci` refuses every code commit under an approved plan. The comparison is also lopsided: it strips
   `approved.by` but not the identity, so an empty identity reads `' <>'` against `'<>'`. The message then names two
   values that look the same: "`approved.by` is ' <>', but the repository's git identity is ' <>'".
   Tier 1 never caught this. Its tests set a git identity in every repository they make
   (`core/tests/conftest.py:29-30`), and IntelliRig's own workflow sets a global one (`.github/workflows/tests.yml:64-65`).
2. **The demo repositories have no git identity.** The runner gives the bot's identity only as variables
   (`bot_env`, `tests/live/github_backend.py:70-73`). So the demo plan's approval records an empty `approved.by`,
   and the plan gate refuses it locally (g02 to g04, g10).
3. **Four commit subjects name no unit.** The commit-msg gate requires one (`core/intellirig/commit_msg.py:87-101`,
   `commit-names-its-work-unit`, added after H-13 wrote the runner). The subjects are:
   - "A change" (`github_backend.py:275`);
   - "A change after the merge" (`:296`);
   - "A change pushed to main" (`:310`);
   - "A change from the fork" (`:352`).

   They fail g05, g07, g09 and g10. g07 expected GitHub's "protected branch" refusal and met the local refusal
   instead.
4. **The check is read from the check-runs API, which a fine-grained token cannot read.** `do_wait_check`
   (`github_backend.py:220-241`) reads `/commits/{sha}/check-runs`, and GitHub answered 403 for the admin token
   (g01, g06). Fine-grained tokens offer no Checks permission (the owner's token page, 2026-12-22). The same function
   already reads `/actions/runs?head_sha=` with that token, to approve a waiting run (`:232-237`). The token has
   Actions: read.
5. **g09's commit made without hooks is stopped by the local pre-push hook.** g09 plays a person who commits with
   `--no-verify`, for the demo repository's check to refuse. The runner pushes through `rig join`'s pre-push hook,
   which judges the commit and refuses it before it reaches GitHub ("push blocked"). A person who skips the commit
   hook skips that one too. g09 also expects the check's refusal to name "plan" (`tests/live/scenarios.json` g09).
   The outcome text today is only the conclusion and a link (`github_backend.py:240`), so even a correct refusal
   would not match.

The admin token's other 403 (g08, creating an Actions variable) was fixed by the owner on 2026-12-22, who gave it
Variables: read and write. The token's permissions are listed only in H-13's plan, a record, without Variables.
`CONTRIBUTING.md:262` names the secret but not what it needs.

**What already exists, and is not built here.**
- The fence on every write (`tests/live/github_api.py`), the sweep and its keep days (`tests/live/live.py:64-80`,
  `:137-178`), and the run log (`tests/live/run_log.py`).
- The offline tests of the runner (`tests/live/test_live_offline.py`), with a fake GitHub (`Fake`, `:21-36`).
- `judge_range`'s worktree per commit (`core/intellirig/ci.py:100-125`).

## Locked decisions

1. 2026-12-22T23:08:38Z, owner: "yes, draft H-33 and resequence the drafts". The runner's fixes are H-33. The
   drafts move up one: the linter draft becomes H-34, and the guard and paper 0.9 draft becomes H-35 (done
   2026-12-22, in the main tree, untracked).
2. 2026-12-22T19:39:45Z, owner, ruling `tiers-2-and-3-pass-before-the-first-publication`. The first PyPI
   publication waits for this unit and a passing tier-2 run after it.
3. **When `RIG_CI=1`, the plan gate does not compare `approved.by` with the machine's git identity.** That
   comparison asks whether the approver is the person at this terminal, and on a CI runner nobody is. The comment
   on `CI_ENV` already says "the local-only checks stand aside" (`ci.py:37`). Everything else about the approval
   is still judged in CI: the record, the seal and fingerprint (`approve.problems`), the sections, and the rows.
4. **Both sides of the comparison are stripped, and an empty identity is named as such.** The message becomes:
   "this repository has no git identity (`user.name` and `user.email` are unset), so the approval cannot be matched
   to the person committing". This applies to local commits; decision 3 covers CI.
5. **The version becomes 0.25.1**, because `core/intellirig/plan_gate.py` is in the wheel. 0.25.0 was never
   published, so the first publication becomes 0.25.1. H-31's runbook names `v0.25.0` for M5. H-31's approved text
   is not edited; its records commit notes the tag as `v0.25.1`, and `README.md` and `spec/distribution.md` say
   0.25.1.
6. **The check is read through the Actions API with the admin token.** The workflow run of the head commit named
   `rig` gives the conclusion. On a failure, the outcome carries the failing job's log, so a scenario's expected
   names can match the refusal. Ruled out: Checks: read on the App, which is one more setting for the owner, and a
   classic token, which reaches every organization the owner holds.
7. The commit goes to `main` through a pull request, under H-31's rulesets. The owner merges it.

## Do-not-repeat lookup

Run 2026-12-22 with `python core/intellirig causal_graph --query-files core/intellirig/plan_gate.py
tests/live/github_backend.py core/tests/test_plan_gate.py tests/live/test_live_offline.py CONTRIBUTING.md
core/intellirig/__init__.py` (graph current: 73 entries, 167 deferrals, 121 rules, 387 edges). The open deferrals
it returned are in the table below. The rules it returned:

- `plan-vetted-against-the-codebase`: every cause above was read in the code, at the lines cited.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: checked with `plan_gate --status` and
  `acceptance_table --check` before this plan is presented.
- `an-asserted-line-moves-with-its-test`: `core/tests/test_plan_gate.py` asserts the identity message, and it
  changes in the same commit.
- `a-mode-variable-never-reaches-the-suite`: the new CI test sets `RIG_CI` only in the process it judges with, and
  removes the identity with a neutral global config of its own.
- `a-test-never-imports-from-conftest`: the new tests define what they need in their own file.
- `the-rig-checks-itself-before-green`, `the-catalog-is-rebuilt-after-the-last-edit`, `never-truncate-a-gate`:
  `status` and `memory --health` after the last change; `regen` after the last document edit; no gate output is
  truncated.
- `write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`: code and tests are written with
  the file tool.
- The rest returned (`harness-surface-is-declared`, `a-change-the-guard-judges-by-leaves-every-repair-open`,
  `normalise-before-converting-a-fixture`, `derive-conventions-from-the-corpus`, `scan-what-ships-at-the-start`,
  `a-records-commit-is-a-tested-commit`, `consult-the-operations-manual-first`, `a-layout-change-ships-its-migration`,
  `a-requirement-added-after-approval-is-an-amendment`, `a-destructive-fixture-runs-first-where-nothing-can-be-lost`,
  `the-documents-are-swept-at-the-end-of-every-unit`):
  - no surface file, guard input or project layout changes;
  - no script holding a destructive command is written;
  - the scan runs at the start (E);
  - the sweep is recorded in the audit.

The lookup runs again at code complete, on the staged change.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-10-2 | harness | leave (owner) | Signed approvals through an owner-authority interface are not this unit; it changes only which comparison runs in CI |
| D-H-19-11 | harness | leave (owner) | Comparing the path table with the changed files at code complete is not this unit |
| D-H-19-8 | harness | leave (owner) | The register's smaller oracle items are not this unit |
| D-H-22-2 | harness | leave (owner) | Running the acceptance-reference check in `plan_gate --status` is not this unit |
| D-H-29-9 | harness | leave (owner) | Promoting `plan-vetted-against-the-codebase` to a check is not this unit |
| D-H-31-5 | harness | leave (owner) | Reading a plan's text for row ids its table lacks is not this unit |
| D-H-32-1 | harness | leave (owner) | Making `rig testmap` and the plan gate classify a file the same way is not this unit |
| D-H-20-10 | harness | leave (owner) | GitHub steps for the waiting scenarios g12 to g15 are not this unit; it fixes the steps that run today |
| D-H-29-8 | harness | leave (owner) | How `CONTRIBUTING.md` gives the release run's command is not this unit; the sweep adds one sentence on the admin token's permissions |
| D-H-10-9 | sensitive | leave (owner) | (Amendment 1) Tests that need secrets are not this unit; `approve.py` changes only which comparison runs in CI |
| D-H-12-4 | harness | leave (owner) | (Amendment 1) Setting a rule aside as a ruling is not this unit |
| D-H-20-3 | harness | leave (owner) | (Amendment 1) Keeping an approval's proof without its transcript is not this unit |
| D-H-20-4 | harness | leave (owner) | (Amendment 1) Approvals for teams at scale are not this unit |
| D-H-30-3 | harness | leave (owner) | (Amendment 1) `rig approve` naming a stale catalog is not this unit |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- Do not stage the uncommitted H-31 records (audit, plan, runbook, rulings, test-run log) or the drafts:
  `commit-only-the-work-units-files`.
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- Do not pass a failing gate with `--no-verify`: `never-bypass-a-gate`. g09's `--no-verify` is a demo repository's,
  played by the runner inside a run.
- Do not pipe a gate or the suite through `tail`, `head` or a filter: `never-truncate-a-gate`.
- The agent starts no run of `live.yml` and changes no GitHub setting: `state-the-precondition-with-the-instruction`.
- Do not read or print a secret's value: `no-secret-values-in-the-transcript`.
- Do not edit H-13's, H-31's or H-32's approved text.

## A: The plan gate in CI, and an empty identity

- `core/intellirig/plan_gate.py` `plan_problems`: when `RIG_CI` is `1`, skip the comparison of `approved.by` with
  `git_identity(root)` (decision 3). Otherwise compare both sides stripped, and when the identity is empty, give the
  message of decision 4.
- `core/tests/test_plan_gate.py`: the asserted message moves with it. One new test for an empty identity, and one
  showing that `RIG_CI=1` no longer refuses on the identity while a broken seal is still refused.
- `core/tests/test_gates.py`: one new test. `judge_range` judges a commit under a plan approved by one identity, in a
  repository and global config holding no identity at all, as a GitHub runner does, and passes it.

## B: The runner

All in `tests/live/github_backend.py`:
- **Identity.** A helper writes `git config user.name` and `user.email` as the bot (`settings["bot"]`). It runs
  after `git init` in `do_create_repo`, and after each clone in `do_clone_commit` and `do_fork_pr`.
- **Subjects.** The four subjects name the demo plan's unit: `Phase 1.0: a change`, `Phase 1.0: a change after the
  merge`, `Phase 1.0: a change pushed to main` and `Phase 1.0: a change from the fork`. This matches
  `local_backend.MESSAGE` and the demo plan's approval commit (`tests/scenarios/local_backend.py:43`, `:131`).
- **The check.** `do_wait_check` reads `/actions/runs?head_sha=` and takes the latest run whose name is
  `settings["check"]`. While it waits, it approves any run marked `action_required`, as today. When the run fails,
  it reads that run's jobs and the failing job's log (`/actions/jobs/{id}/logs`). That endpoint redirects, and the
  redirect is followed without the token. The outcome text is the conclusion, the link and the log.
- **g09.** With `how: no-verify`, `do_branch_change` commits and pushes with `--no-verify`, as a person who skips
  the hooks does.

## C: Its offline tests

In `tests/live/test_live_offline.py`:
- Every subject the GitHub backend commits under the hooks names a unit, judged by `commit_msg.unit_problem` with a
  project's default config.
- The identity helper leaves a repository whose `git config user.name` and `user.email` are the bot's.
- `do_wait_check` against the fake GitHub:
  - a successful `rig` run passes;
  - a failed one is refused with its log's text;
  - a run marked `action_required` is approved;
  - no request goes to `/check-runs`.

## D: Documents

- `CONTRIBUTING.md`: one sentence after line 262 naming the admin token's permissions, Variables included. It also
  says the runner reads the check through the Actions API, because a fine-grained token has no Checks permission.
- `README.md:373` and `spec/distribution.md:5`: 0.25.1.
- `core/intellirig/__init__.py`: `__version__ = "0.25.1"`.

## E: The release

- At the start: the dependency scan against what H-32 built (`scan-what-ships-at-the-start`).
- At code complete:
  - the lookup on the staged change;
  - the change-log entry for H-33 (0.25.1);
  - the audit `docs/records/audits/H-33-audit.md` and the runbook `docs/records/runbooks/H-33-runbook.md`.
- `rig regen` after the last document edit. Then the release run, the commit on the owner's word, the push of the
  branch and the pull request.

## Amendment 1: an amendment's ruling in CI, and where the CI test lives

Found 2026-12-22 while building A. `plan_problems` also passes the machine's git identity to `approve.problems`
(`core/intellirig/plan_gate.py:229`). That function compares it with each amendment's ruling
(`core/intellirig/approve.py:242-243`): "Amendment N: its ruling is by …, but the repository's git identity is …".
It is the same comparison decision 3 stands aside in CI, made for amendments. Left as it is, `rig gates --ci` would
still refuse every plan with an approved amendment on a runner.

1. **`core/intellirig/approve.py` `problems`:** when `RIG_CI` is `1`, an amendment's ruling is not compared with
   the machine's git identity. The ruling's record and its seal are still judged.
2. **A test** in `core/tests/test_plan_gate.py`: judged with `RIG_CI=1`, a plan whose amendment was approved by
   another identity is not refused on the identity, and an amendment changed after its ruling still is.
3. **The test of A that judges a commit with `rig gates --ci`** lives in `tests/test_ci.py`, beside the other tests
   of `judge_range`, and not in `core/tests/test_gates.py`, which tests the gate runner, not `--ci`.
4. **Nothing else changes.** A1 still runs `core/tests/test_gates.py`, where nothing is added.

## Amendment 2: the version's other carriers, and the two specs the sweep must read

Found 2026-12-23 by release run 1 (release-d68f744e7131-20261223T002254Z). Decision 5 makes the version 0.25.1,
and the plan named only `core/intellirig/__init__.py`, `README.md` and `spec/distribution.md`. Four more files
carry the version, as H-31's bump changed them, and six tests failed on the mismatch (`tests/test_seeds.py`,
`tests/test_update.py`, `core/tests/test_config.py::test_example_config_loads`). `release artifacts` also named
two specs that describe files this change touches, which the sweep did not list.

1. **`seeds/seed.json`** `version` and **`rig.config.example.json`** `requires`: 0.25.1.
2. **`BOOTSTRAP.md`:** line 79, "on PyPI from 0.25.1"; line 878, 0.25.1 needs no migration and is the first
   version on PyPI, and 0.25.0 was never published.
3. **`spec/README.md`** (the distribution row): published to PyPI from 0.25.1.
4. **`spec/plans.md`** line 67: the commit gate names the git identity locally, and `rig gates --ci` does not
   compare it (decision 3, Amendment 1).
5. **The sweep** lists `spec/README.md` and `spec/plans.md`.
6. **Nothing else changes.** The failed tests are not changed: they pass once the carriers agree, which L1 shows.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `core/tests/test_plan_gate.py` and `core/tests/test_gates.py`, run as the gates run them | the new tests of A pass; every other test in both files passes | 2026-12-22, in the H-33 worktree after Amendment 1 was built: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_plan_gate.py core/tests/test_gates.py core/tests/test_approve.py: 137 passed in 107.58s |
| A2 | auto | PASS | n/a | `tests/live/test_live_offline.py` and `tests/live/test_agent_offline.py`, run as the gates run them | the new tests of C pass; every other test in both files passes | 2026-12-22, in the H-33 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_live_offline.py tests/live/test_agent_offline.py tests/test_ci.py: 60 passed in 1044.07s |
| A3 | auto-post-release | PASS | n/a | the pull request's tier-1 run | `tier 1` passes | 2026-12-23: pull request #3, tier 1 run 51234615157 (03:07:37Z), success |
| A4 | auto | PASS | n/a | (Amendment 1) `tests/test_ci.py` and the amendment test in `core/tests/test_plan_gate.py`, run as the gates run them | the test judging an approved plan with `rig gates --ci` on a machine with no git identity passes, and fails without the fix; the amendment test passes; every other test in both files passes | 2026-12-22, in the H-33 worktree: the test run alone passed with the fix, and failed with core/intellirig/plan_gate.py stashed (approved.by 'Owner <owner@example.com>' against the machine's identity); tests/test_ci.py in the 60 passed of A2's run; the amendment test in A1's 137 passed |
| L1 | local | PASS | an H-33 worktree | `rig regen`; the release run (`rig gates` with the change log staged) | every gate and every shard passes; the staged files are the unit's only | 2026-12-23T01:09:37Z: rig regen, then release run 2 (release-b0cadf463398-20261223T010937Z) after Amendment 2: every commit gate ok but the plan gate, naming only L1; shards 1 to 3 ok, shard 4 892 passed, 1 failed, the self-hosted test that runs the plan gate, as H-13 Amendment 9 point 4 expects; release artifacts, memory health, mcp health, oracles due ok; staged files: this unit's only |
| P1 | auto-post-release | FAIL | GitHub, after the owner merges | the owner starts `live.yml` on `main` (H-33 runbook); `python tests/live/run_log.py tier2 <run id>` | the run passes: g01 to g10 pass, g05 included; g11 to g15 are reported as waiting; the cleanup leaves nothing in `intellirig-e2e`, the ten repositories kept from run 51187403679 included; the run is recorded in the test-run log | 2026-12-23: `live.yml` run 51250579229 on the merge `cb109d0`, 04:50:30Z to 05:04:50Z: failed, 6 of 15 passed (test-runs: tier2-51250579229); the workflow IntelliRig writes was invalid YAML in every demo repository, and four causes in the runner (H-31 audit, step 5); H-34 followed |

## Post-implementation audit

The record is `docs/records/audits/H-33-audit.md`. It holds:
- the scan at the start;
- the lookup at code complete;
- A1, A2 and L1;
- the staged file list;
- the documentation sweep: `CONTRIBUTING.md`, `README.md` and `spec/distribution.md` read against the change, with
  the result recorded;
- the standard passes that apply to the code: call sites of `plan_problems` and of `do_wait_check`
  (`signature-sweep-resolves-aliases`), and each test checked against the inputs production passes
  (`test-on-the-inputs-production-passes`).

The change-log entry cites the audit.

## Release runbook

`docs/records/runbooks/H-33-runbook.md`, written at code complete. The steps, each the owner's:
1. Merge the pull request once `tier 1` passes.
2. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The workflow is already enabled, and the
   nightly run at 05:41 UTC plays the same code once the merge is in.
3. Read the result with the agent (P1).

If P1 fails on something this plan did not reach, for example further along g05's fork steps, it is reported to the
owner as a new finding. It is not fixed under this plan.

## Rollout: NONE

## Deliberately not built

- Checks: read on the App, or a classic admin token (decision 6).
- A refusal in `rig approve` when the machine has no git identity. Today it records an empty `approved.by`, which
  the gate then refuses with the message of decision 4. Refusing at the approval itself would be a change to
  `approve.py`, which this unit does not need.
- GitHub steps for g12 to g15 (D-H-20-10).

## Standing rulings

- `plans-progress-in-sequence`: the owner placed this unit ahead of the drafts, which moved up one (decision 1).
- `one-standard-throwaway-or-not`: no script is written in this unit.

## Deferred: NONE

## Appendix: decision history

- 2026-12-22: tier 2's first run failed 0 of 15. The admin token's two 403s were read against GitHub's
  permissions; the owner added Variables, and found no Checks permission to add (H-31 audit, "Step 5").
- 2026-12-22: while vetting this plan against the code, the runner's identity cause turned out to also be a
  product defect in `rig gates --ci` (cause 1), so this unit changes the wheel and the version.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-22T23:30:12Z: rules for the plan's work, and every rule tied to one of the 16 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 9c74e8d1c0058e0f502e0809edfd5022d81229404f61c55ec744ed1c92797fee |
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | ea9d1869e42fdaddded4843d8bfc0a9ea123944c205f7f0d561917085b476979 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| a-picked-up-draft-leaves-the-drafts-folder | task (rules_for_task over the plan's work) | 51becbec12ee4c1d7d95b6a1e75f57bc32f03e44e9a7627e110d142657359a91 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | ae80460c522176e3e148112f8178e8c69de9e3c5a5d39f1473e893606e4be7a9 |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| a-test-never-imports-from-conftest | file (the lookup, `tests/live/scenarios.json`) | 286e82f4327479559cda8fbc59800236384f9e5d19684b0ba08c1960c05902ce |
| harness-surface-is-declared | file (the lookup, `tests/live/scenarios.json`) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-rig-checks-itself-before-green | file (the lookup, `tests/live/scenarios.json`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `tests/live/scenarios.json`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| a-layout-change-ships-its-migration | file (the lookup, `CONTRIBUTING.md`) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| a-one-off-script-is-a-file | file (the lookup, `CONTRIBUTING.md`) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| consult-the-operations-manual-first | file (the lookup, `CONTRIBUTING.md`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
| never-truncate-a-gate | file (the lookup, `CONTRIBUTING.md`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| normalise-before-converting-a-fixture | file (the lookup, `CONTRIBUTING.md`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
| scan-what-ships-at-the-start | file (the lookup, `CONTRIBUTING.md`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
<!-- refresh:auto:end -->
