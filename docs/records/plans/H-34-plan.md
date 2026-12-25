---
name: H-34-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-23T05:14:11Z'
  message: H-34 plan approved as written
  fingerprint: a42096c002439e2753b0f8b3c646ad0d
  left:
  - D-H-20-10
  - D-H-20-9
  - D-H-27-5
  - D-H-28-7
  proposed: []
  acceptance:
    A1: 929260.a683c5.f3b892.854fc2
    A2: 929260.a683c5.66eccf.00dbbc
    A3: 7085ce.a683c5.6c7eca.fa16d5
    L1: 25bf8e.718944.290773.88dcce
    P1: 7085ce.a30d4e.fc991e.45f4d0
---
# H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and the Windows check as they run (0.25.2)

## Deferrals taken: NONE

## Context

Tier 2's second run, run 51250579229 on `main` at `cb109d0` (2026-12-23T04:50:30Z to 05:04:50Z), failed with 6 of
15 scenarios passing: g01 to g04, g09 and g10. g11 to g15 were reported as waiting, as they should be. The run is
recorded in the main tree's test-run log as `tier2-51250579229`. Its four failing scenarios' repositories are kept
until 2026-12-30, and their Actions runs were read on 2026-12-23. Checked against the code on 2026-12-23, there are
five causes. One is in IntelliRig itself, and four are in the runner.

1. **The CI workflow IntelliRig writes is invalid YAML when IntelliRig was not installed from a wheel file.** This
   is a product defect. `_install` names the step `Install the pinned IntelliRig (by version: it was not installed
   from a wheel here, so there is no hash to pin)` (`core/intellirig/workflow.py:61-62`). YAML reads the `: ` after
   "by version" as a new key, so GitHub rejects the whole file. Parsed with PyYAML on 2026-12-23: the by-version
   variant fails ("mapping values are not allowed here"); the hashed and pyproject variants parse.
   - Who gets it: `wheel_hash` returns a hash only when `installed_from()` is `("wheel", <file>)`
     (`workflow.py:35-42`). An install from an index, PyPI included, is `("index", None)`
     (`core/intellirig/init.py:140-154`), so every project adopted from PyPI without a pyproject group gets it.
   - What it does: the server-side check, the one gate nobody skips, never runs. In the run, every demo
     repository's `intellirig.yml` run failed in 0 seconds on every push.
   - Why tier 1 missed it: `tests/test_ci.py` and `tests/test_bootstrap.py` read the written file as text and never
     parse it. The by-version wording dates from H-20 (0.17.0).
   - Why tier 2 missed it: the scenarios wait on the demo repository's own check, `rig.yml`, which the runner
     writes (`tests/live/github_backend.py:37-68`, `:209`), not on `intellirig.yml`.
2. **g05: the identity step refuses the squash merge of the fork's pull request.** `do_identity` accepts a commit
   whose email is the bot's, whose login ends in `[bot]`, or whose email is `noreply@github.com`
   (`github_backend.py:448-459`). The squash commit `aca54ced60`'s author is the fork account, login
   `chetakbalaji`. The pull request's own commit carries the bot's identity (read 2026-12-23), so GitHub credited
   the squash to the pull request's author. GitHub's pages on merges and commit email do not state who a squash made
   through the API is credited to (read 2026-12-23); this rests on the commit itself.
3. **g06: the App's commit subject names no unit.** The App makes its commit through the contents API, with
   `"message": "A change by the App"` in the request body (`github_backend.py:435`). The demo repository's check
   refused it: "the subject does not start with its unit". H-33 renamed the four subjects passed to `commit`, and
   its test finds subjects by `.commit(...)` calls and asserts there are four
   (`tests/live/test_live_offline.py:168-181`), so it could not see this one.
4. **g07: the direct push is stopped by the local pre-push hook.** g07 expects GitHub's branch protection to refuse
   a push to `main`, naming "protected branch". `do_direct_push` pushes through `rig join`'s pre-push hook
   (`github_backend.py:369`), which refused the commit first, as a checkpoint landing on the shared branch. Branch
   protection is there for the person who skips the local hooks, so the push skips them.
5. **g08: the demo check's judge step runs in PowerShell on Windows.** The step `run: rig gates --ci
   "$PR_BASE..$PR_HEAD"` (`github_backend.py:64-68`) has no `shell:`, so a Windows runner runs it in PowerShell,
   where `$PR_BASE` is not the environment variable. The check failed with "'..' is not a range". The install step
   above it already says `shell: bash` (`:58`).

**What already exists, and is not built here.**
- The fence on every write, the sweep and its keep days, and the run log (`tests/live/github_api.py`,
  `tests/live/live.py`, `tests/live/run_log.py`).
- `rig update` rewrites the workflow when the version changes (`core/intellirig/update.py:581-605`). A project
  that holds the invalid file gets a valid one at its next update, so no migration is written
  (`a-layout-change-ships-its-migration`).

## Locked decisions

1. 2026-12-23T05:06:47Z, owner: "yes, draft H-34 and resequence the drafts". The second round of fixes is H-34. The
   drafts move up one: the linter draft becomes H-35, and the guard and paper 0.9 draft becomes H-36 (done
   2026-12-23, in the main tree, untracked).
2. 2026-12-22T19:39:45Z, owner, ruling `tiers-2-and-3-pass-before-the-first-publication`. The first PyPI
   publication waits for this unit and a passing tier-2 run after it.
3. **The by-version step is named without a colon:** `Install the pinned IntelliRig by version (it was not installed
   from a wheel here, so there is no hash to pin)`. Nothing else in the step changes.
4. **The version becomes 0.25.2**, because `core/intellirig/workflow.py` is in the wheel. 0.25.1 was never
   published, so the first publication becomes 0.25.2. H-31's approved text is not edited; its records commit notes
   the tag as `v0.25.2`.
5. **The identity step accepts the fork account** by its login, `settings["fork_account"]`, as the author or the
   committer. It is the only other party a scenario brings in, and the fence already treats it as one
   (`tests/live/github_api.py:114`). An email is not matched: GitHub chooses which of the account's addresses it
   records.
6. The commit goes to `main` through a pull request, under H-31's rulesets. The owner merges it.

## Do-not-repeat lookup

Run 2026-12-23 with `python core/intellirig causal_graph --query-files core/intellirig/workflow.py
core/intellirig/__init__.py tests/live/github_backend.py tests/live/test_live_offline.py tests/test_ci.py
seeds/seed.json rig.config.example.json README.md BOOTSTRAP.md spec/README.md spec/distribution.md`. The open
deferrals it returned are in the table below. The rules it returned:

- `plan-vetted-against-the-codebase`: every cause above was read in the code, at the lines cited, and in the kept
  repositories' Actions runs.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: checked with `plan_gate --status` and
  `acceptance_table --check` before this plan is presented.
- `an-asserted-line-moves-with-its-test`: the tests were searched for the step's name, and none asserts it; H-33's
  subject test changes in the same commit as the subject it now finds.
- `a-mode-variable-never-reaches-the-suite`, `a-test-never-imports-from-conftest`, `normalise-before-converting-a-fixture`:
  the new tests set no mode variable, define what they need in their own file, and parse the workflow text as
  written.
- `a-layout-change-ships-its-migration`: the workflow's content changes; `rig update` rewrites it (Context).
- `the-rig-checks-itself-before-green`, `the-catalog-is-rebuilt-after-the-last-edit`, `never-truncate-a-gate`:
  `status` and `memory --health` after the last change; `regen` after the last document edit; no gate output is
  truncated.
- `write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`: code and tests are written with
  the file tool.
- The rest returned (`harness-surface-is-declared`, `a-change-the-guard-judges-by-leaves-every-repair-open`,
  `derive-conventions-from-the-corpus`, `scan-what-ships-at-the-start`, `a-records-commit-is-a-tested-commit`,
  `consult-the-operations-manual-first`, `a-requirement-added-after-approval-is-an-amendment`,
  `a-destructive-fixture-runs-first-where-nothing-can-be-lost`, `the-documents-are-swept-at-the-end-of-every-unit`):
  - no surface file or guard input changes;
  - no script holding a destructive command is written;
  - the scan runs at the start (E);
  - the version's carriers are the seven H-33 Amendment 2 found;
  - the sweep is recorded in the audit.

The lookup runs again at code complete, on the staged change.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-20-9 | harness | leave (owner) | A source the project names for CI to install IntelliRig from is not this unit; it changes only the by-version step's name |
| D-H-27-5 | harness | leave (owner) | The workflow installing ShellCheck itself is not this unit |
| D-H-28-7 | harness | leave (owner) | `--no-deps` on the hashed install step is not this unit; the hashed step does not change |
| D-H-20-10 | harness | leave (owner) | GitHub steps for the waiting scenarios g12 to g15 are not this unit; it fixes the steps that run today |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- Do not stage the uncommitted H-31 records (audit, plan, runbook, rulings, test-run log) or the drafts:
  `commit-only-the-work-units-files`.
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- Do not pass a failing gate with `--no-verify`: `never-bypass-a-gate`. g07's and g09's `--no-verify` are a demo
  repository's, played by the runner inside a run.
- Do not pipe a gate or the suite through `tail`, `head` or a filter: `never-truncate-a-gate`.
- The agent starts no run of `live.yml` and changes no GitHub setting: `state-the-precondition-with-the-instruction`.
- Do not read or print a secret's value: `no-secret-values-in-the-transcript`.
- Do not edit H-13's, H-31's, H-32's or H-33's approved text.

## A: The workflow's install step

- `core/intellirig/workflow.py` `_install`: the by-version step's name of decision 3.
- `tests/test_ci.py`: one new test. `workflow.text` is written for every install method in `init.REQUIREMENT_HOW`
  but `auto`, each with and without a hash, and each result parses with PyYAML into a mapping whose `jobs` has
  steps, each step a mapping. It fails on the name before the fix.

## B: The runner

All in `tests/live/github_backend.py`:
- **g05.** `do_identity` also accepts a commit whose author or committer login is `settings["fork_account"]`
  (decision 5).
- **g06.** The App's commit message is `Phase 1.0: a change by the App`.
- **g07.** `do_direct_push` pushes with `--no-verify`, so the push reaches GitHub's branch protection.
- **g08.** The judge step of `DEMO_WORKFLOW` says `shell: bash`.

## C: Its offline tests

In `tests/live/test_live_offline.py`:
- H-33's subject test also finds the subjects the backend sends to GitHub as a `"message"` in a request body, and
  every subject it finds names a unit. The count it asserts moves with it: five.
- `do_identity` against the fake GitHub: a commit by the fork account's login passes; a commit by another person is
  refused, naming them.
- `do_direct_push` pushes with `--no-verify`.
- Every `run:` step of `DEMO_WORKFLOW` that reads a `$` variable says `shell: bash`.

## D: Documents

- The version, 0.25.2, in the seven carriers H-33 Amendment 2 found: `core/intellirig/__init__.py`,
  `seeds/seed.json`, `rig.config.example.json`, `README.md:373`, `spec/distribution.md:5`, `spec/README.md` (the
  distribution row) and `BOOTSTRAP.md` (lines 79 and 878: PyPI starts at 0.25.2; 0.25.0 and 0.25.1 were never
  published).

## E: The release

- At the start: the dependency scan against what H-33 built (`scan-what-ships-at-the-start`).
- At code complete:
  - the lookup on the staged change;
  - the change-log entry for H-34 (0.25.2), with D-H-34-1;
  - the audit `docs/records/audits/H-34-audit.md` and the runbook `docs/records/runbooks/H-34-runbook.md`.
- `rig regen` after the last document edit. Then the release run, the commit on the owner's word, the push of the
  branch and the pull request.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/test_ci.py` and `tests/test_bootstrap.py`, run as the gates run them | the new test of A passes, and fails without the fix; every other test in both files passes | the new test run alone passed, and with core/intellirig/workflow.py stashed failed with yaml.scanner.ScannerError: mapping values are not allowed here; 2026-12-23, in the H-34 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_ci.py tests/test_bootstrap.py tests/live/test_live_offline.py: 113 passed in 1217.10s |
| A2 | auto | PASS | n/a | `tests/live/test_live_offline.py`, run as the gates run it | the new tests of C pass; every other test in the file passes | the four tests of C run alone: 4 passed, and with tests/live/github_backend.py stashed 4 failed; 2026-12-23, in the H-34 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_ci.py tests/test_bootstrap.py tests/live/test_live_offline.py: 113 passed in 1217.10s |
| A3 | auto-post-release | PASS | n/a | the pull request's tier-1 run | `tier 1` passes | 2026-12-23: pull request #4, tier 1 run 51387211943 (16:53:20Z), success |
| L1 | local | PASS | an H-34 worktree | `rig regen`; the release run (`rig gates` with the change log staged) | every gate and every shard passes; the staged files are the unit's only | 2026-12-23T06:35:33Z: rig regen, then release run 2 (release-ca66a0d2ffd8-20261223T063533Z) after the sweep's two rows were fixed: every commit gate ok but the plan gate, naming only L1; shards 1 to 3 ok, shard 4 893 passed, 1 failed, the self-hosted test that runs the plan gate, as H-13 Amendment 9 point 4 expects; release artifacts, memory health, mcp health, oracles due ok; staged files: this unit's only |
| P1 | auto-post-release | PASS | GitHub, after the owner merges | the owner starts `live.yml` on `main` (H-34 runbook); `python tests/live/run_log.py tier2 <run id>` | the run passes: g01 to g10 pass; g11 to g15 are reported as waiting; the cleanup leaves nothing in `intellirig-e2e`, the fourteen repositories kept from runs 51187403679 and 51250579229 included; the run is recorded in the test-run log | 2026-12-23: `live.yml` run 51394326979 on the merge `8afb44f`, 17:27:08Z to 17:41:16Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; the cleanup deleted 28 repositories, and `intellirig-e2e` and the fork account held none after it (test-runs: tier2-51394326979) |

## Post-implementation audit

The record is `docs/records/audits/H-34-audit.md`. It holds:
- the scan at the start;
- the lookup at code complete;
- A1, A2 and L1;
- the staged file list;
- the documentation sweep, with the result recorded;
- the standard passes that apply to the code: the callers of `_install` and `do_identity`
  (`signature-sweep-resolves-aliases`), and each test checked against the inputs production passes
  (`test-on-the-inputs-production-passes`);
- H-33's miss of the App's subject (cause 3), as a first occurrence of its shape.

The change-log entry cites the audit.

## Release runbook

`docs/records/runbooks/H-34-runbook.md`, written at code complete. The steps, each the owner's:
1. Merge the pull request once `tier 1` passes.
2. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`.
3. Read the result with the agent (P1).

If P1 fails on something this plan did not reach, it is reported to the owner as a new finding. It is not fixed
under this plan.

## Rollout: NONE

## Deliberately not built

- **A tier-2 step that reads the product's own workflow run.** With A built, `intellirig.yml` runs in each demo
  repository, and on pushes to `main` it judges commits the scenarios make as checkpoints, which a landing refuses.
  Reading it needs either demo commits that passed a release run or scenario expectations for that refusal. It is
  recorded as D-H-34-1 in the change-log entry.
- GitHub steps for g12 to g15 (D-H-20-10).

## Standing rulings

- `plans-progress-in-sequence`: the owner placed this unit ahead of the drafts, which moved up one (decision 1).
- `one-standard-throwaway-or-not`: no script is written in this unit.

## Deferred

- [D-H-34-1 blocked_by:owner cat:harness files:tests/live/github_backend.py,tests/live/scenarios.json] No tier-2 step reads the run of the workflow IntelliRig writes (`intellirig.yml`) in a demo repository, so a broken product workflow does not fail tier 2. Unblocked by: demo commits that pass a landing, or scenario expectations for the landing's refusal of a checkpoint.

## Appendix: decision history

- 2026-12-23: tier 2's second run passed 6 of 15. Reading the kept repositories' Actions runs, beyond the step
  lines, found the product workflow failing on every push (cause 1) and the reason for g08's failure (cause 5).
- 2026-12-23: renaming the pull requests' titles was considered, so that squash commits on `main` name a unit. It
  was dropped: those commits are checkpoints, which `intellirig.yml` refuses on a landing whatever their subject
  (D-H-34-1).

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-23T05:14:22Z: rules for the plan's work, and every rule tied to one of the 15 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 9c74e8d1c0058e0f502e0809edfd5022d81229404f61c55ec744ed1c92797fee |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | ea9d1869e42fdaddded4843d8bfc0a9ea123944c205f7f0d561917085b476979 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | ae80460c522176e3e148112f8178e8c69de9e3c5a5d39f1473e893606e4be7a9 |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| a-script-is-checked-before-it-runs | task (rules_for_task over the plan's work) | 648ab9521ea9e774302370ebff290d0b3c153718107eff2cabf3b7142888c9ce |
| a-picked-up-draft-leaves-the-drafts-folder | task (rules_for_task over the plan's work) | 51becbec12ee4c1d7d95b6a1e75f57bc32f03e44e9a7627e110d142657359a91 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| harness-surface-is-declared | file (the lookup, `tests/test_ci.py`) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| never-truncate-a-gate | file (the lookup, `tests/test_ci.py`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| the-catalog-is-rebuilt-after-the-last-edit | file (the lookup, `tests/test_ci.py`) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| a-one-off-script-is-a-file | file (the lookup, `tests/test_bootstrap.py`) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| normalise-before-converting-a-fixture | file (the lookup, `tests/test_bootstrap.py`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
| scan-what-ships-at-the-start | file (the lookup, `tests/test_bootstrap.py`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | file (the lookup, `tests/test_bootstrap.py`) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| the-rig-checks-itself-before-green | file (the lookup, `tests/test_bootstrap.py`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `tests/test_bootstrap.py`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| a-test-never-imports-from-conftest | file (the lookup, `tests/live/github_backend.py`) | 286e82f4327479559cda8fbc59800236384f9e5d19684b0ba08c1960c05902ce |
| consult-the-operations-manual-first | file (the lookup, `core/intellirig/__init__.py`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
<!-- refresh:auto:end -->
