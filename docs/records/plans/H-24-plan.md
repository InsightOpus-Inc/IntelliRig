---
name: H-24-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-13T18:28:14Z'
  message: H-24 plan approved as written
  fingerprint: e863b7d8b76d94453a989d62dcf4b5be
  left:
  - D-H-12-5
  - D-H-13-3
  - D-H-20-9
  - D-H-22-3
  - D-H-4-1
  - D-H-4-5
  proposed: []
  acceptance:
    A1: 929260.a683c5.80a9ad.3d54a5
    A2: 929260.a683c5.28ff6a.e5f221
    A3: 929260.a683c5.aff44d.d6ba26
    A4: 929260.a683c5.189c23.7240c0
    A5: 929260.a683c5.27304d.e70986
    A6: 929260.a683c5.221c0d.0176b2
    A7: 929260.a683c5.761268.0bfab4
    L1: 25bf8e.6a32ab.892a4b.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.13d816
    M1: a823b9.6a32ab.89c517.f53028
    M2: a823b9.6a32ab.4c9007.c024fb
    M3: a823b9.6a32ab.203f6f.e5d717
---
# H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows crash is measured on the runner, and a checkpoint never reaches the default branch (0.18.1)

## Deferrals taken: 2

- D-H-19-14 (harness): `rig story` counts the rules this project learned and
  turned into checks across their move to the seeds. Taken whole: decisions 1
  and 2.
- D-H-22-1 (harness): the dependency sweep gate's process ends with an access
  violation on GitHub's Windows runner after printing its passing line.
  Taken whole: decisions 3 and 4 (a fix that is right whatever the cause, and
  the measurement on the runner that finds the cause).

## Context

**The story.** `rig story` reports "46 recorded mistake(s), 5 rule(s)
written here, 1 turned into a check". Two faults (D-H-19-14, found
2026-12-11):
- `collect` (`core/intellirig/story.py:116-122`) takes a rule's origin from
  its current file. In H-19 eight rules this project learned moved from
  `rules/local/` to `seeds/rules/` with an overlay each; the seed now says
  `origin: adopted`, so they count as adopted. Git does not follow the move:
  the files changed too much for its rename detection (38% similar for
  `read-back-what-a-tool-wrote.md`, below git's 50%).
- `rule_history` (`story.py:67-86`) counts a promotion only when the same file
  went from prose to a check. A rule written as a check, and one promoted in
  its overlay, never count.

A read-only prototype on 2026-12-13 that follows a rule by its name through
the project's own rule folder, its seed file and its overlay counts 13 rules
written here and 9 turned into a check.

**The Windows crash.** The owner folded D-H-22-1 into this unit on
2026-12-13 ("fold D-H-22-1 into H-24 and write the plan"), having said: "I am
ok to accept it as a flaky test for this run, but need to investigate why
this test had access violation. if it is a github vm issue, could it be
possible that our test uses up all the allocated memory". What is known, as
of 2026-12-13:
- Two occurrences in every GitHub run on record: run 48923476985 attempt 1
  (2026-12-12, no exit code kept) and run 49129597263 attempt 1
  (2026-12-13, `exit 3221225477`, which is `0xC0000005`, an access
  violation). Both on `windows-latest` shard 2/4, in
  `tests/test_bootstrap.py::test_the_chosen_method_binds_every_member_and_a_machine_without_it_is_told_at_joining`,
  at the dependency sweep gate of that test's first commit, after the gate
  printed the line that leads to `return 0` (`sweep.py:475`). Never on Linux
  or macOS; the re-runs passed.
- The runner: image `windows-2025-vs2026`, Python 3.10.11; the repository is
  private, so the runner is GitHub's smaller standard size (memory not yet
  measured on it).
- On this machine (Python 3.10.7), 600 runs of Python with and without the
  sweep's network imports never crashed.
- The gate's process does almost nothing on that path: parse arguments, read
  the config, one `git diff`, print, return 0. At module level it imports
  `urllib.request` (`sweep.py:33-34`), which loads `http.client` and `ssl`
  with OpenSSL's native DLLs, though `--check` never reaches the network (its
  own help: "reads the record, never the network"). The test's inner commit
  runs its gates one at a time (`release.parallel` defaults to 1), so no burst
  of processes is running at that moment.

Two causes fit and are not yet told apart: a crash on unloading a native
library at shutdown on that image, and memory starvation on the smaller
runner. Decision 3 removes the network libraries from the gate's path, which
is right in its own terms. Decision 4 measures on the runner which cause it is.

**The two findings of 2026-12-13.**
- The pre-push check never refuses a checkpoint: `ci.pre_push`
  (`core/intellirig/ci.py:166-180`) calls `judge_range` without `landing`, so
  the H-20 refusal of a checkpoint reaching the shared branch
  (`ci.py:155-159`) fires only on the server, and this repository's workflow
  does not run that judgment (D-H-20-9). The M1 record of H-23 (0b60a04) was a
  checkpoint the push would have let through.
- When that commit was re-made with `git commit --amend` and `RIG_FULL=1`, the
  release run recorded its change as the empty change (`e3b0c44298fc`, the
  hash of nothing) over the commit being replaced, not the change over its
  real parent. The suite ran on the right tree; the record names the wrong
  change.

**Three deferral records** name a file in their text that a unit changed
without it in `files:`, so the lookup misses them (status's oracle, 2026-12-13):
D-H-10-1 (`spec/sealed-mode.md`), D-H-16-2 (`AGENTS.md`), D-H-22-1
(`tests/test_bootstrap.py`).

## Locked decisions

1. **A rule's history is read across its move.** `story.rule_history` reads,
   oldest first, every committed version of:
   - the rule's own files as the reader returns them (`rule["files"]`: the
     project's rule, or the seed file and its overlay);
   - any file named `<slug>.md` that was ever under the project's own rule
     folder (`paths.rules`), found with a git pathspec over that folder, so a
     rule that left it for the seeds keeps its past.
   A rule is learned here when the oldest of those versions carries an origin
   other than `adopted` (or, with no history, when its current origin is not
   `adopted`). It was written on the day of the oldest version.
2. **A check counts from the first day the rule is held by one.** A learned
   rule was turned into a check on the first day any of those versions has an
   enforcement kind other than `prose`: the day it was written if it was
   written as a check. A prose rule with `planned:` or `decided:` is not a
   check. `summary` and the page read these fields unchanged.
3. **The sweep gate loads the network only to sweep.** `urllib.request` and
   `urllib.error` are imported inside the functions that reach the network
   (`_http`, `by_osv_api`), not at module level, so `--check`, `--ready` and
   `--show` never load `http.client` or `ssl`. Nothing else in the gate
   changes; its tests and messages stay as they are.
4. **The crash is measured on the runner.** A workflow,
   `.github/workflows/diagnose-windows.yml`, runs only when started by hand
   (`workflow_dispatch`), never on push, pull request or schedule, on
   `windows-latest` with the tier-1 job's Python and install steps. It
   prints the runner's total and free memory and processor count, then:
   - loops A to C, 500 runs each: `python -c "pass"`, `python -c "import
     ssl"`, `python -c "import urllib.request"`;
   - loop D, 300 runs of the sweep gate's `--check` on the commit that
     installs the harness, in a project the job sets up as the failing test
     does (method `osv-scanner`);
   - loop E, the failing test run alone 20 times;
   - loop F, shard 2/4 once, with free memory sampled every 2 seconds in the
     background.
   Each loop prints its count of non-zero exits by exit code; loop F prints
   the lowest free memory seen. Its log is the evidence; the audit records
   what each loop found and what it shows about the cause (M2). If it shows a
   cause that decision 3 does not remove, that cause is put to the owner as an
   amendment or a deferral; D-H-22-1 is then closed only by what the owner
   rules.
5. **The pre-push check refuses a checkpoint bound for the default branch.**
   `ci.pre_push` passes `landing=True` to `judge_range` when the remote ref is
   `refs/heads/<default branch>`, the branch `workflow.default_branch`
   names, so a push to it refuses a checkpoint as the server would. A push
   to any other branch is judged as today.
6. **Three deferral records name their files.** On the change-log entries
   that declare them, `files:` gains `spec/sealed-mode.md` (D-H-10-1),
   `AGENTS.md` (D-H-16-2) and `tests/test_bootstrap.py` (D-H-22-1, closed
   here). Only the `files:` lists change; the text stays as written.
7. **The amended commit's record is a deferral.** The release run's record of
   an amended commit naming the empty change (finding of 2026-12-13) is
   recorded on this unit's change-log entry as D-H-24-1, for the owner to
   place; nothing in this unit changes how the change is computed.
8. **Version 0.18.1**, no migration: no file moves and no config key is added.

## Do-not-repeat lookup

Run 2026-12-13 with `rig causal_graph --query-files` on
`core/intellirig/story.py`, `core/intellirig/packs/supply_chain/sweep.py`,
`core/intellirig/ci.py`, `core/tests/test_story.py`, `tests/test_ci.py`,
`packs/supply-chain/tests/test_sweep.py`, `.github/workflows/tests.yml`,
`docs/history/change-log.md`, `spec/gates.md`, `CONTRIBUTING.md`,
`README.md`. It runs again over the files actually changed, written by
`rig lookup --write` into the audit record at code complete, and every
deferral it names gets a row before L1
(`the-path-table-is-checked-against-what-changed`).

Rules returned:
- `a-layout-change-ships-its-migration`: no file moves and no key is added
  (decision 8).
- `a-mode-variable-never-reaches-the-suite`: the diagnosis job sets no
  IntelliRig mode variable; the suite's conftest still clears them.
- `an-asserted-line-moves-with-its-test`: the story's summary line and the
  pre-push output are searched for in the tests and changed with the code;
  `test_docs_sweep.py` counts are checked.
- `consult-the-operations-manual-first`: the gates run as the hook runs them,
  `PYTHONPATH=core python -m intellirig.gates`.
- `harness-surface-is-declared`: no agent setting, hook or server
  registration changes; the new workflow is this repository's CI, not
  harness surface.
- `never-truncate-a-gate`: every gate, run and push keeps its whole output.
- `the-catalog-is-rebuilt-after-the-last-edit`: the catalog is rebuilt after
  the last document edit, row marks included.
- `the-documents-are-swept-at-the-end-of-every-unit`: the sweep reads
  `spec/self-evaluation.md` (the story), `spec/gates.md` (the pre-push check),
  `CONTRIBUTING.md`, `README.md` and `BOOTSTRAP.md`.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: checked with
  `plan_gate --status`, `acceptance_table --check` and the approval's
  acceptance-reference check before the owner rules.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: code, tests and the
  workflow are written with the file tools.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-19-14 | harness | take (owner) | This unit's subject (decisions 1 and 2) |
| D-H-22-1 | harness | take (owner) | Folded in by the owner (decisions 3 and 4) |
| D-H-12-5 | harness | leave (owner) | Marking drills waits on the ruling of D-H-12-4 |
| D-H-13-3 | harness | leave (owner) | Recording each session's model is its own unit (the H-26 draft) |
| D-H-20-9 | harness | leave (owner) | A source for CI to install IntelliRig from is not this unit |
| D-H-22-3 | harness | leave (owner) | The CI judgment's git variables are their own fix |
| D-H-4-1 | fix_visual | leave (owner) | Plotting the story by order of events is not this unit |
| D-H-4-5 | fix_tested | leave (owner) | A second sweep on one day is not this unit |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- No `--no-verify`, and no switching the pre-push hook off:
  `never-bypass-a-gate`.
- No gate, run or push piped through `tail`, `head` or a filter:
  `never-truncate-a-gate`.
- No retry, skip or quarantine added to hide the crash: decision 3 removes a
  candidate cause, and decision 4 measures; nothing marks the test flaky.
- No text of a deferral record changed beyond its `files:` list (decision 6).
- No commit, no push and no dispatch of the diagnosis workflow without the
  owner's word.

## Release

0.18.1: `core/intellirig/__init__.py`, `seeds/seed.json`,
`rig.config.example.json` (`requires`); the change-log entry; `rig regen`.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next after H-23: "defer it as D-H-23-1; story fix is H-24"
  (2026-12-13T14:37:49Z) and "fold D-H-22-1 into H-24 and write the plan"
  (2026-12-13T18:09:04Z).

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | a fixture repository: a rule written in the project's own folder as induced prose, later moved to the seeds folder with `origin: adopted` and an overlay, the move too large for git's rename detection | `story.collect` counts it learned, written on the day of its first version | core/tests/test_story.py::test_a1_a_rule_moved_to_the_seeds_keeps_its_past passes 2026-12-13; fails on the code before H-24 |
| A2 | auto | PASS | n/a | fixture rules: one written as a check; one prose, later a check in its overlay; one prose with `planned:`; one prose with `decided:`; one adopted seed with strikes | promoted on the day written; promoted on the overlay's day; not promoted; not promoted; not learned | core/tests/test_story.py::test_a2_a_check_counts_from_the_first_day_a_rule_is_held_by_one passes 2026-12-13; fails on the code before H-24 |
| A3 | auto | PASS | n/a | `rig story` on this repository | its summary counts every rule the reader returns whose oldest version is not adopted as written here, and each of those first held by a check as turned into one; the counts equal an independent count of the same history done in the test | core/tests/test_story.py::test_a3_the_story_here_counts_what_the_history_holds passes 2026-12-13 (13 written here, 9 turned into a check); fails on the code before H-24 |
| A4 | auto | PASS | n/a | in a fresh process, the sweep gate's `--check`, `--ready` and `--show` on a fixture project | none loads `urllib.request`, `http.client` or `ssl`; each prints what it printed before | packs/supply-chain/tests/test_sweep.py::test_a4_the_gate_loads_no_network_library passes 2026-12-13; on the code before H-24 it shows http.client, ssl, urllib.error and urllib.request loaded |
| A5 | auto | PASS | n/a | the existing sweep tests, including the built-in sweep through an injected fetch and a failed lookup | all pass unchanged | packs/supply-chain/tests: 76 passed 2026-12-13, the built-in sweep through an injected fetch and the failed lookup included |
| A6 | auto | PASS | n/a | the pre-push hook in a project with a remote: a checkpoint pushed to the default branch; the same checkpoint pushed to another branch; a tested commit pushed to the default branch | refused, naming the checkpoint; judged as today; passes | tests/test_ci.py::test_a6_the_pre_push_check_refuses_a_checkpoint_bound_for_the_default_branch passes 2026-12-13 with the other 11 CI tests; on the code before H-24 the checkpoint passes |
| A7 | auto | PASS | n/a | read `.github/workflows/diagnose-windows.yml` | it runs only on `workflow_dispatch`, on `windows-latest`, and every loop of decision 4 is in it, each printing its exit codes | tests/test_diagnose_windows.py: 2 passed 2026-12-13; loop D smoke-run locally from outside the repository prints the gate's 'installs the harness' line, exit 0 |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record over the staged change, every deferral it names having a row, then the release run with the change log staged | every gate and shard passes | release runs over the staged change, drafts held out: 2026-12-13T19:18:01Z failed seven matrix scenarios (finding 8, fixed); 2026-12-13T19:51:05Z (`release-91f89a124f97`): every gate and shard ok but the plan gate (L1 to L3 open) and the self-hosted test that runs it (audit, L1) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | fresh clone of 38432df with the 23 staged files applied, `rig join` exit 0 (the two advisories), then the release run 2026-12-13T20:15:15Z (`release-c133b0c0f2cc`): every gate and shard ok but the plan gate (L2, L3 open) and the self-hosted test that runs it (audit, L2) |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner; status no longer names D-H-10-1, D-H-16-2 or D-H-22-1 as naming a file outside `files:` | status exit 0 and `memory --health` all PASS but the canary WARN, 2026-12-13; D-H-10-1, D-H-16-2, D-H-22-1 no longer named; what remains is in the audit (audit, L3) |
| M1 | manual-post-release | PASS | this repo | after the commit, with the owner's word: `git push origin main`, then tier 1 on GitHub | the pre-push check passes, the push lands, and every tier-1 job passes | pre-push judged 0a13c55 landing on main and passed it, 38432df..0a13c55 pushed 2026-12-14; tier 1 run 49186762716 on 0a13c55: attempt 1 started no job (GitHub refused every job for the account's Actions budget; no test ran), attempt 2 after the owner set a budget: all 8 jobs passed, windows-latest shard 2/4 included |
| M2 | manual-post-release | PASS | this repo | with the owner's word, start the diagnosis workflow on GitHub and read its log | each loop's count of non-zero exits by code, the runner's memory and the lowest free memory are recorded in the audit, with what they show about the cause | run 49354608949 on 0a13c55, 2026-12-14: 2121 process runs over loops A to F, no non-zero exit; 8186 MiB on the runner, lowest free 5471 MiB during shard 2/4; memory starvation not the cause on this run, the crash not reproduced (audit, M2) |
| M3 | manual-post-release | PASS | this repo | the next nightly run on GitHub after the push | every job passes | nightly run 49857828855 on c7621a9, 2026-12-16T17:20:34Z: all 16 jobs passed. It is the first nightly to pass after this unit's push: runs 49442822127 and 49701459419 failed in macos-latest shard 4 alone, on the test of the guard without the package, which H-26 fixed |

## Post-implementation audit

Record at `docs/records/audits/H-24-audit.md`, from
`seeds/templates/audit-record.md`: the lookup written by `rig lookup
--write`, every rule it surfaces answered; the standard passes; the "Tools
used" table; the documentation sweep (recorded even when nothing changes);
L1 to L3; M2's findings once the diagnosis has run.

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. With the owner's word: `git push origin main`; the pre-push check judges
   H-24.
3. With the owner's word: start `diagnose-windows` from GitHub's Actions tab
   or `gh workflow run diagnose-windows.yml`.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | The diagnosis workflow's log | every loop's exit codes and the memory lines | |
| P3 | probe | The next nightly run | every job passes | |

## Rollout: NONE

## Deliberately not built

- Retrying the gate or the test on `0xC0000005`: it would hide the crash the
  owner asked to have investigated.
- A larger runner: chosen, if at all, after M2 shows memory is the cause.
- Fixing how an amended commit's change is computed: recorded as D-H-24-1
  (decision 7).
- Plotting the story by order of events (D-H-4-1) and marking drills
  (D-H-12-5).

## Deferred

None yet.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-13T18:28:25Z: rules for the plan's work, and every rule tied to one of the 22 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 73e7e6c3ab6dffa1ae4abc0d06424cacc94dc8ea44eb66a43619a6491721233e |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | 112d24f4940695662c2f5882b4abfdb8ff42b6eab09d35b9775493a0353a8d96 |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | 9b5aa3e1c8abf9d79459e14fd65e867ffd9ba79e494d1b4e11c592afe93a1c5b |
| never-truncate-a-gate | task (rules_for_task over the plan's work) | ce79d1fa83d7dc0acbfe8943f9138bb20a27af961cde04d6e0db5713fd1683bd |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | b345fb96b9b36371b643460de6a0d654337bf1f127ba9778350f585ab431bec0 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 4cdaf16c171a9cd4fb63c12a30bf10e92418f10d179618bddeac391dfcf294bb |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | 8bc891477eb1bf0f0efcfbaa5c50d79ae0a48ba19caa06821c32ccb76e4d06b6 |
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `AGENTS.md`) | c5507883ced835ac93423bb9893bb5ea0b8ebf314a6e3f18aa009dd14b1db4f7 |
| consult-the-operations-manual-first | file (the lookup, `spec/gates.md`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
<!-- refresh:auto:end -->
