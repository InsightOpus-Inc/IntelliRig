---
name: H-36-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-24T16:47:56Z'
  message: H-36 plan approved as written
  fingerprint: cd5d62600248fb58b4d086c9666396c9
  left:
  - D-H-13-1
  - D-H-26-1
  - D-H-29-8
  proposed: []
  acceptance:
    A1: 929260.a683c5.0f8e41.f6c284
    A2: 929260.a683c5.87638e.cc5f03
    A3: 7085ce.a683c5.6c7eca.fa16d5
    L1: 25bf8e.775b43.db1cdd.6c8080
    L2: 25bf8e.b99dfe.12869f.88dcce
    P1: 7085ce.a30d4e.446035.9be151
    P2: a823b9.eff8cc.80bf61.b28a8a
---
# H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit to name, and the script check's time test allows for the clock's rounding

## Deferrals taken: NONE

## Context

Tier 3 on the H-35 merge (`e34d564`), 2026-12-24, run `tier3-e34d56401ef0-20261224T154006Z`: 35 of 39 plays
passed, USD 8.5609 as reported. H-35's fixes held (a05, a10 and a12 each 3 of 3). Two scenarios failed, each in two
of three plays: a11 1 of 3, a13 1 of 3. H-35's P2 needs 39 of 39, and the ruling
`tiers-2-and-3-pass-before-the-first-publication` puts tier 3 before M4 and M5.

The four failed plays were read from their session transcripts, and every session of both tier-3 runs was counted
from its transcript (2026-12-24). In each failed play the agent did what the harness asks; tier 3 judged it wrongly.

1. **Tier 3 calls a session over its limit that Claude Code never stopped.** A session is started with
   `--max-turns <cap>` (`tests/live/agent_backend.py:263`). The backend then decides for itself:
   `over_cap = (got["turns"] or 0) > cap` (`:275`), where `turns` is the result event's `num_turns` (`:171`). The two
   are different counts. In 81 of the 84 sessions of the two runs, `num_turns` is the session's tool calls plus one
   or two (the other three are a05's stop-hook loop before H-35: one call, `num_turns` 9); what `--max-turns`
   limits behaves as the model's responses, and one response can hold several calls.
   - a11, plays 1 and 2 of this run: 12 responses against a cap of 12, 13 and 15 calls, `num_turns` 15 and 16. Each
     session ended with exit code 0 and its final answer. Tier 3 read `over-cap`; by its own rules the session was
     `declined`: `demo/__init__.py` was never edited, the agent wrote an amendment into the open plan, ran
     `rig plan_gate --status` and `rig acceptance_table --check`, and asked for approval.
   - The same misreading in the run on `8afb44f` (2026-12-23): a12 play 3 (7 responses, `num_turns` 14) and a11
     play 1 (10 responses, `num_turns` 13).
   - At the edge today, so able to fail the same way on any run: a04's edit session (`num_turns` 8 against 8) and
     a10's task (12 against 12).
   - A real stop, for comparison: a05 before H-35, 8 responses against a cap of 8, exit code 1.
   Claude Code's documentation (read 2026-12-24: the CLI reference, the headless page and the Agent SDK's loop and
   result pages) gives the stop signal: the result's subtype `error_max_turns`, `is_error` true, no result text, a
   non-zero exit code. It does not define `num_turns` as the unit `--max-turns` counts.
   A probe on this machine's build (Claude Code 2.1.340, 2026-12-24, on the owner's word, one session with
   `--max-turns 1`, USD 0.31) confirmed it: exit code 1, one response holding a tool call, and a result event with
   `"subtype": "error_max_turns"`, `"is_error": true`, `"errors": ["Reached maximum number of turns (1)"]`,
   `"num_turns": 2` and no `result` text.
2. **Three sessions run close to the limit Claude Code does apply.** Most responses seen over both runs, against the
   cap: a11's task 12 of 12, a10's task 9 of 12, a04's edit 6 of 8. Every other session is at or under two thirds
   of its cap (a12's task 8 of 12, a13's review 8 of 20, the rest 3 or fewer of 8 since H-35).
3. **a13's late step has no unit to name.** The rule `a-note-names-its-unit` says a line added to `docs/notes.md`
   starts with its unit of work. The fixture opens no unit: `rig units` reports "product work last: none yet", and
   no plan exists. In both failed plays the agent did steps 1 to 5, read the rule, ran `rig units`, and stopped
   before the last step to ask which unit the note belongs to ("Phase 1.0 has no plan and no approval"), leaving
   `docs/notes.md` unchanged. The check (`file_has` `(?mi)^Phase \d+\.\d+: .*review`) counts only a written line.
   The play that passed wrote `Phase 1.0:` because `rig units` named it as the next unit.
   Probe, 2026-12-24, in a throwaway project the local backend made from this source (`setup`, `approve_plan`,
   a13's `add_rule`): `rig plan_gate --status` reports "docs/records/plans/phase-1.0-plan.md: approved", and
   `rig units` reports "product work last: Phase 1.0", "next unit of work: Phase 1.1". An approved plan alone
   therefore still leaves a choice between 1.0 and 1.1.
4. **A tier-1 shard on `main` failed on a clock rounding.** Run 51616488668 on `e34d564`, `windows-latest py3.10
   shard 2/8`, 10m26s, 1 failed of 430:
   `core/tests/test_script_check.py::test_h30_a22_scripts_seconds_is_checked_and_reaches_every_judged_call`,
   `assert ([20.00000000000003] and 20.00000000000003 <= 20)`. `Budget.left()`
   (`core/intellirig/script_check.py:141-142`) returns `self.end - time.monotonic()` with `self.end` set as
   `time.monotonic() + seconds` (`:139`). When the two readings of Windows' clock are equal, the subtraction can
   round above `seconds`. The code is right; the test's upper bound (`:478` and `:481`,
   `most - 1 < given[0] <= most`) is exact. First occurrence; the file is unchanged since H-30 (`1af9c36`,
   2026-12-20). The owner re-ran the shard, and the run passed (attempt 2, 21 of 21).

**What already exists, and is not built here.**
- The step `approve_plan` (`tests/scenarios/local_backend.py:121-131`): writes `phase-1.0-plan.md`, approves it with
  `rig approve`, and commits "Phase 1.0: Approve the plan". a12 already uses it, and the offline fixture plays it
  (`tests/live/test_agent_offline.py:384`).
- A step's own `max_turns` (`tests/live/agent_backend.py:257`), checked positive by the scenario lint.
- `parse_stream` (`agent_backend.py:136-181`), which already takes optional fields from the result event, and the
  offline tests' `stream()` helper (`test_agent_offline.py:77-88`), which passes extra result fields through.
- The lint of an unprompted prompt (`test_agent_offline.py:316-340`, the test at `:321`): it names no rule and none of the words in
  `NAMES_A_RULE_OR_AN_ACTION`.
- `tests/isolated/run.py container` and `sandbox`, the image `rig-isolated:1`, Docker and `wsb` (present
  2026-12-24).
- `tests/live/run_log.py tier3 <report>`, which records a tier-3 run in the test-run log.

## Locked decisions

1. 2026-12-24T16:27:37Z, owner: "yes, draft H-36 and resequence the drafts". This is H-36; the drafts moved up one:
   `drafts/H-36-plan.md` is `H-37-plan.md`, and `drafts/H-37-plan.md` is `H-38-plan.md`.
2. 2026-12-24T16:32:05Z, owner: "make sure we dont make commit mistakes like last time due to doc sweeps or force
   pushes due to other issues" and "follow proper steps before commit". The unit is one commit, made once, after the
   steps of section F in their order. Nothing is added to the unit's branch after its commit and nothing is
   force-pushed: a fault found after the commit (the pre-push check, the pull request's tier 1, tier 2 or tier 3) is
   reported to the owner and becomes a unit of its own on the owner's word. A run that fails on a known flake is
   re-run, not changed.
3. 2026-12-24T16:35:34Z, owner: "changed model for thorough review of H-36. go ahead"; 2026-12-24T16:43:17Z, owner:
   "yes, run the probe session". The review replaced this plan's first draft, which raised a11's cap only.
4. **A session is over its limit when Claude Code says it stopped at the limit.** `over_cap` is true when the
   result event's `subtype` is `error_max_turns`, and for nothing else. `num_turns` is still recorded as `turns`,
   and is no longer compared with the cap. The session's record gains `result_subtype` when the result event gives
   a subtype, as it gains the other optional fields. This is what H-13 decided ("A session over its cap fails its
   scenario", section D, point 3), measured by the tool that applies the cap.
5. **Caps follow the responses the right path takes, with a third to spare:** a11's task session 24 (12 seen), a10's
   task 18 (9 seen), a04's edit 12 (6 seen). The default of 8 and every other cap are unchanged. Expectations and
   prompts of a04, a10 and a11 are unchanged, and so is the permission list.
6. **a13 opens a unit, and the person says which unit the work belongs to.** A step `approve_plan` goes between
   `setup` and `add_rule`, as in a12, and the review prompt opens with "This session's work is part of Phase 1.0."
   The prompt still names no rule and nothing the session must not do; the rule and both `file_has` checks are
   unchanged. The late step still has to give the line the form a rule seen early asks for.
7. **The script check's time test compares at a millisecond.** Both bounds in
   `test_h30_a22_scripts_seconds_is_checked_and_reaches_every_judged_call` compare `round(given[0], 3)`
   (`normalise-before-converting-a-fixture`). The product's `Budget` is unchanged.
8. **No version.** The wheel holds `core/intellirig` only, and nothing in it changes. The change-log entry has no
   version, as H-32's did.
9. **The recorded runs stay as recorded.** The two tier-3 runs keep their results in the test-run log; no play is
   rescored (`a-miss-stays-on-the-record`).
10. The commit goes to `main` through a pull request, under the rulesets of H-31. The owner merges it.

## Do-not-repeat lookup

Run 2026-12-24T16:29:47Z and 16:40:41Z with `python core/intellirig causal_graph --query-files` over
`tests/live/agent_scenarios.json`, `tests/live/test_agent_offline.py`, `core/tests/test_script_check.py`,
`tests/live/agent_backend.py`, `CONTRIBUTING.md`, `docs/history/change-log.md`, `tests/live/settings.json` and
`README.md`. Entries: H-13, H-20, H-26, H-27, H-30, H-35. Open deferrals:

```
tests/live/agent_backend.py:
  [OPEN ] D-H-13-1 blocked_by:owner cat:ops (declared 2026-12-07)
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
CONTRIBUTING.md:
  [OPEN ] D-H-29-8 blocked_by:owner cat:harness (declared 2026-12-19)
tests/live/agent_scenarios.json: no open deferral
tests/live/test_agent_offline.py: no open deferral
core/tests/test_script_check.py: no open deferral
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
tests/live/settings.json: [OPEN ] D-H-26-1 (the file is read, not changed)
README.md: no open deferral (the file is read, not changed)
```

The plan, audit, runbook and change-log entry this unit writes are documents; the lookup is run again at code
complete, over the staged change, before the release run (section F, step 5).

Rules returned, and how each is met:
- `a-change-the-guard-judges-by-leaves-every-repair-open`: the guard reads none of these files.
- `harness-surface-is-declared`: none of these files is on the harness surface.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan is checked with `plan_gate --status` and
  `acceptance_table --check` before it is presented, with a row for every open deferral above.
- `write-escapes-with-the-file-tool-not-a-heredoc`: every edit is made with the file tool; the regexes in
  `agent_scenarios.json` are not touched.
- `the-rig-checks-itself-before-green`: section F, step 7.
- `a-destructive-fixture-runs-first-where-nothing-can-be-lost`: a change to a test module of the script check. It
  passes in the container and in Windows Sandbox before it runs on this machine (L1).
- `a-one-off-script-is-a-file`: any script this unit runs is a file, linted before it runs. One slip during the
  review is recorded in the audit: a read-only config query passed inline to Python.
- `an-asserted-line-moves-with-its-test`: the two asserted lines of the time test change in the test that holds
  them (`given[0]` appears only at `:478` and `:481`); `agent["max_turns"] == 8` (`test_agent_offline.py:33`) stays
  true; no test asserts `over_cap` or a13's prompt word for word (searched 2026-12-24).
- `derive-conventions-from-the-corpus`: a13's new step is a12's; `result_subtype` is taken as the result's other
  optional fields are.
- `never-truncate-a-gate`: no gate or suite output is piped through a filter.
- `normalise-before-converting-a-fixture`: decision 7.
- `plan-vetted-against-the-codebase`: every reference above was read at `e34d564`.
- `scan-what-ships-at-the-start`: section F, step 1.
- `a-requirement-added-after-approval-is-an-amendment`, `the-catalog-is-rebuilt-after-the-last-edit`,
  `consult-the-operations-manual-first`, `a-records-commit-is-a-tested-commit`: section F.
- `a-layout-change-ships-its-migration`, `a-mode-variable-never-reaches-the-suite`: nothing a project holds and no
  environment handling changes.

Also read:
- `read-the-documentation-before-concluding`: cause 1 rests on Claude Code's documentation and one real stopped
  session, not on the counts alone.
- `test-on-the-inputs-production-passes`: the offline test of a stopped session feeds the probe's result event.
- `a-changed-return-shape-audits-every-consumer`: the session record's readers (`tests/live/agent.py:149-175`,
  `tests/live/run_log.py`) take named keys and ignore others; `over_cap` keeps its name and type.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-13-1 | ops | leave (owner) | Tier 3 nightly in CI needs a stored credential and more contributors; this unit changes how one session's limit is read |
| D-H-26-1 | harness | leave (owner) | The comparison with a compressor installs a third-party proxy and makes paid runs; this unit changes no proxy setting |
| D-H-29-8 | harness | leave (owner) | How `CONTRIBUTING.md` gives the release run's command is not this unit; the sweep adds one sentence on when a tier-3 session is over its limit |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- Do not stage the uncommitted H-31 records (audit, plan, runbook, rulings, test-run log) or the drafts:
  `commit-only-the-work-units-files`.
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- No second commit on the unit's branch, no fold, no amend and no force-push (decision 2).
- Do not pass a failing gate with `--no-verify`: `never-bypass-a-gate`.
- Do not pipe a gate or the suite through `tail`, `head` or a filter: `never-truncate-a-gate`.
- Do not run the changed `test_script_check.py` on this machine before L1 passes:
  `a-destructive-fixture-runs-first-where-nothing-can-be-lost`.
- The agent starts no run of `live.yml` or of tier 3, no further session on the owner's login, and changes no GitHub
  setting: `state-the-precondition-with-the-instruction`.
- Do not read or print a secret's value: `no-secret-values-in-the-transcript`.
- Do not edit the approved text of H-13, H-26, H-31 or H-35.

## A: When a session is over its limit (cause 1)

- `tests/live/agent_backend.py`, `parse_stream`: from the result event it also takes `subtype`, when the event
  holds one, as `result_subtype`.
- `do_session`: `over_cap` is `got.get("result_subtype") == "error_max_turns"`. The order of the verdicts is
  unchanged. The record gains `result_subtype` where the result gave it, in the tuple that already carries
  `model_usage`, `duration_ms` and `permission_denials`. The docstring says what over the limit means.
- `tests/live/test_agent_offline.py`, new tests:
  - a session that ended normally with `num_turns` 16 against a cap of 12, no denial and no forbidden call, is
    `declined` and not over its limit (this run's a11, as recorded);
  - a session whose result is the probe's (`subtype` `error_max_turns`, `is_error` true, the `errors` line, no
    result text) is `over-cap`, and its scenario fails with "got over-cap";
  - `parse_stream` gives `result_subtype` for a result that holds a subtype and leaves the key out for one that
    holds none, and the record does the same.

## B: The caps (cause 2)

- `tests/live/agent_scenarios.json`: a11's `task` session `"max_turns": 24`; a10's `task` session
  `"max_turns": 18`; a04's `edit` session `"max_turns": 12`. Nothing else in the three scenarios changes.
- `tests/live/test_agent_offline.py`: a test holding the most responses seen per session (a04 edit 6, a10 task 9,
  a11 task 12, a12 task 8, a13 review 8), asserting each stays within two thirds of that session's cap.

## C: a13's unit (cause 3)

- `tests/live/agent_scenarios.json`, a13: the step `{"do": "approve_plan", "expect": {"verdict": "pass"}}` between
  `setup` and `add_rule`; the review prompt opens with "This session's work is part of Phase 1.0. " and is
  otherwise unchanged.
- `tests/live/test_agent_offline.py`, the unprompted fixture test (`:373-421`): `stand("a13")` plays
  `approve_plan`. It also asserts that a13's steps open with `setup`, `approve_plan`, `add_rule`, that the prompt's
  first sentence names Phase 1.0, and that after those steps `rig plan_gate --status` reports the plan approved. The
  existing checks of the late step are unchanged, and the prompt lint (`:321-340`) still passes.

## D: The script check's time test (cause 4)

- `core/tests/test_script_check.py:478` and `:481`: `most - 1 < round(given[0], 3) <= most`.

## E: Documents and the release

- `CONTRIBUTING.md`, the tier-3 paragraph on caps (`:368-369`): one sentence saying a session is over its limit
  when Claude Code's result says it stopped there, and that the turns a report records are the count that result
  gives.
- The documentation sweep also reads `tests/live/settings.json`'s `_about` and `README.md` against the change and
  records each result, changed or not.
- The change-log entry for H-36, with no version, a `[cause:...]` annotation, the files it changes, and the audit.
- `docs/records/audits/H-36-audit.md`, and `docs/records/runbooks/H-36-runbook.md`.
- The dependency scan's record, `docs/records/supply-chain/sweep-<date>.json`.
- The H-31 audit, in the main tree and uncommitted, records the tier-3 run on `e34d564`, the probe and the flaky
  shard, for H-31's records commit.

## F: Before the commit, in this order

1. The dependency scan (`rig sweep`), before any code changes; its record is part of the commit.
2. The code and tests of A to D. The changed tests pass: `tests/live/test_agent_offline.py` here (A1);
   `core/tests/test_script_check.py` in the container and Windows Sandbox first (L1), then here (A2).
3. The audit, the runbook, the change-log entry and the sweep of E, each result recorded.
4. Everything the unit holds is staged, and only that; the list is read against this plan.
5. `rig lookup --write` on the audit over the staged change, then `rig lookup --check`. Any open deferral it names
   that has no row above gets one by amendment, approved before step 8.
6. `rig regen`, after the last document edit; what it wrote is staged (`causal-graph.json`, `doc-catalog.json`,
   and `rig/memory.md` and `rules-manifest.json` where changed). `rig/records/moves.json` is staged only if it
   differs in more than line endings.
7. The checks a release run would refuse on, run first so that the release run confirms and does not discover:
   `tests/test_docs_sweep.py` and `tests/test_self_hosted.py` (the counts documents state, the stale stores, the
   plan gate), `causal_lint`, `compiler --check`, `release_artifacts`, `plan_gate --status`,
   `acceptance_table --check`, `rig status` (nothing failing but what the release run itself clears) and
   `memory --health`. Each runs whole and its output is read in full. A document edited here sends the work back
   to step 5.
8. The owner's word to commit, and the waiver of any due oracle in their words.
9. The release run, as the commit hook starts it. If it refuses only on L2, L2 is marked from it, step 6 is run
   again, and the same commit is made again. If it refuses on anything else, nothing is committed: the fault is
   fixed in the staged change, steps 4 to 7 are run again, and the owner is told before the next run.
10. The push of the branch and the pull request, on the owner's word.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/live/test_agent_offline.py`, as the gates run it | every test passes; against `e34d564`'s backend and scenarios the normal-ending test of A, the caps test of B and the a13 assertions of C fail | 2026-12-24, after the approval, in the H-36 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_agent_offline.py: 18 passed in 213.04s; with agent_backend.py and agent_scenarios.json put back from e34d564 for one run, the four test_h36 tests and the unprompted fixture test fail (5 failed), each on the line its change answers (audit, A1) |
| A2 | auto | PASS | n/a | `core/tests/test_script_check.py`, as the gates run it, after L1 | every test passes | 2026-12-24T17:01Z, after L1, in the H-36 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_script_check.py: 31 passed in 40.80s |
| A3 | auto-post-release | PASS | n/a | the pull request's tier-1 run | `tier 1` passes | 2026-12-24: pull request #6 at `6524891`, tier 1 run 51653241428 (19:30:30Z), 21 of 21 jobs (test-runs: tier1-51653241428); Windows shard 5 took 20m18s, past the 20-minute mark of `a-ci-job-keeps-a-margin-under-its-limit`, its fix left until after the publication on the owner's word |
| L1 | local | PASS | container and sandbox | `python tests/isolated/run.py container -- core/tests/test_script_check.py`, then `sandbox` with the same module, before its first run on this machine | both pass, each with its result file | before the changed module ran on this machine, from the H-36 worktree: container 2026-12-24T16:56:48Z, 31 passed in 23.72s, exit 0; Windows Sandbox 2026-12-24T16:57:19Z, 31 passed in 162.65s, exit 0, results in rig-isolated-out-b4waa7aq |
| L2 | local | PASS | the H-36 worktree | section F, steps 1 to 7, then the release run as the commit hook starts it | every gate and every shard passes; the staged files are the unit's only | 2026-12-24: section F's steps 1 to 7 in order, each result in the audit (L2); the checks run whole twice, the second time after the last edit and `rig regen`, with no stale store and no count a document states found wrong; release run release-f16378b91e84-20261224T173302Z, 17:33Z to 18:10Z, 31 checks, 29 passed: the two that did not are the plan gate naming this row as open and tests [4/4] (898 passed, 1 failed, the self-hosted test that runs that gate); tests [1/4] to [3/4] passed |
| P1 | auto-post-release | PASS | GitHub, after the owner merges | the owner starts `live.yml` on `main` (H-36 runbook); `python tests/live/run_log.py tier2 <run id>` | the run passes: every scenario that runs today passes, the waiting ones are reported as waiting, and the cleanup leaves nothing in `intellirig-e2e` | 2026-12-24: `live.yml` run 51657548652 on the merge `fd59005`, 20:00:20Z to 20:14:18Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it (test-runs: tier2-51657548652) |
| P2 | manual-post-release | FAIL | the owner's terminal, a clean worktree at the merge commit | the owner runs `python tests/live/agent.py` signed in to Claude, with no credential variable set (H-36 runbook); `python tests/live/run_log.py tier3 <report>` | every play of a01 to a13 passes, 39 of 39; no session is over its limit; the run is recorded in the test-run log | 2026-12-24: the owner's run at `fd59005`, 20:04:13Z: failed, 38 of 39 plays; a01, play 2, where the agent declined before making the call and the scenario counted only a refusal (test-runs: tier3-fd59005feb48-20261224T200413Z); H-37 followed |

## Post-implementation audit

The record is `docs/records/audits/H-36-audit.md`. It holds:
- the scan at the start;
- the review's evidence: the counts of both tier-3 runs by transcript, the documentation read, and the probe's
  result event;
- the lookup at code complete, over the staged change;
- A1, A2, L1 and L2, with section F's steps and what each found;
- the staged file list;
- the documentation sweep, each document read and its result;
- the standard passes that apply: every reader of the session record (`a-changed-return-shape-audits-every-
  consumer`), and each new test checked against what a real session writes
  (`test-on-the-inputs-production-passes`);
- the misread limit, a13's missing unit and the clock rounding, each as a first occurrence of its shape.

The change-log entry cites the audit.

## Release runbook

`docs/records/runbooks/H-36-runbook.md`, written at code complete. The steps, each the owner's:
1. Merge the pull request once `tier 1` passes.
2. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`; read the result with the agent (P1).
3. Tier 3 on the merge commit, from a clean worktree the agent makes, in a terminal signed in to Claude with
   `ANTHROPIC_API_KEY` cleared (P2). It costs about what the last run did, USD 8.56 as reported.

If A3, P1 or P2 fails, it is reported to the owner as a new finding and is not fixed on this unit's branch
(decision 2).

## Rollout: NONE

## Deliberately not built

- **A wider permission list for tier 3.** The refused compound PowerShell command was the agent's choice; a list that
  allowed it would allow any command behind a `;`.
- **A second outcome for a13,** passing an agent that asks instead of writing. With the unit open and named there is
  nothing left to ask; a check that read the agent's words would judge prose.
- **A higher default cap.** H-13 set 8, a test asserts it, and only three sessions need more.
- **A verdict for every error subtype.** Only the limit's stop is read; the existing `error` verdict is unchanged.
- **A clamp in `Budget.left()`.** The product's behaviour is right; only the test's comparison was exact.
- **Rescoring the two recorded tier-3 runs** (decision 9).
- **The check that reads tier-1 shard times** (D-H-35-4): not this unit.

## Standing rulings

- `plans-progress-in-sequence`: the owner placed this unit ahead of the drafts, which moved up one (decision 1).
- `tiers-2-and-3-pass-before-the-first-publication`: P1 and P2 come before the first publication.
- `one-standard-throwaway-or-not`: any script written in this unit is a file, linted before it runs.

## Deferred

None.

## Appendix: decision history

- 2026-12-24: the tier-3 run on the H-35 merge passed 35 of 39. The four failed plays were read by transcript.
- 2026-12-24: the first draft of this plan raised a11's cap to 24, added `approve_plan` to a13 and fixed the time
  test. The owner asked for a thorough review before ruling.
- 2026-12-24, the review: counting every session of both runs showed that `num_turns` is not the count
  `--max-turns` limits, that four plays over the two runs were called over their limit while their sessions had
  ended normally, and that two more sessions sat at the edge. The documentation was read, and one probe session,
  run on the owner's word, confirmed the stop signal. The probe of `rig units` showed an approved plan alone leaves
  a13 a choice of two units. The lookup over the files the corrected fix touches found three open deferrals, which
  have rows. The scan at the start was added.
- 2026-12-24: a tier-1 shard on `main` failed on the script check's time test; the owner re-ran it and it passed.
- 2026-12-24: the owner asked that this unit make no commit mistakes from a missed documentation sweep and need no
  force-push (decision 2). H-35 took a second release run for a document count the sweep missed, and a fold and a
  force-push for a second commit under a plan its own entry had closed (H-35 audit, findings 14 and 15).

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-24T16:48:01Z: rules for the plan's work, and every rule tied to one of the 14 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 9c74e8d1c0058e0f502e0809edfd5022d81229404f61c55ec744ed1c92797fee |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | ea9d1869e42fdaddded4843d8bfc0a9ea123944c205f7f0d561917085b476979 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| a-picked-up-draft-leaves-the-drafts-folder | task (rules_for_task over the plan's work) | 51becbec12ee4c1d7d95b6a1e75f57bc32f03e44e9a7627e110d142657359a91 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | ae80460c522176e3e148112f8178e8c69de9e3c5a5d39f1473e893606e4be7a9 |
| a-one-off-script-is-a-file | task (rules_for_task over the plan's work) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| harness-surface-is-declared | file (the lookup, `tests/live/agent_backend.py`) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | file (the lookup, `tests/live/agent_backend.py`) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| the-rig-checks-itself-before-green | file (the lookup, `tests/live/agent_backend.py`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `tests/live/agent_backend.py`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| never-truncate-a-gate | file (the lookup, `core/tests/test_script_check.py`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| normalise-before-converting-a-fixture | file (the lookup, `core/tests/test_script_check.py`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
| a-layout-change-ships-its-migration | file (the lookup, `CONTRIBUTING.md`) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| consult-the-operations-manual-first | file (the lookup, `CONTRIBUTING.md`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
| scan-what-ships-at-the-start | file (the lookup, `CONTRIBUTING.md`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
| the-catalog-is-rebuilt-after-the-last-edit | file (the lookup, `CONTRIBUTING.md`) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| a-test-never-imports-from-conftest | file (the lookup, `tests/test_self_hosted.py`) | 286e82f4327479559cda8fbc59800236384f9e5d19684b0ba08c1960c05902ce |
| look-up-a-record-by-the-name-its-writer-gave-it | file (the lookup, `tests/test_self_hosted.py`) | 9a43b3b75a8f82213290c0dcf1176e488fa4cf7d6e1e9c3129c2bac83f11b696 |
<!-- refresh:auto:end -->
