---
name: H-5-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T18:08:36Z'
  message: go ahead with H-5. approved.
  fingerprint: 1d918ac8fdcf27f518606fd5f0d31793
---
# H-5: Every gate reads the config committed before the commit it judges

## Deferrals taken: 3 (3 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-25 | fix_tested | owner | `separation`, `librarian` and `memory` read their `enforce` switch from the committed config at commit | `core/tests/test_gates.py` | every commit that changes `rig.config.json` |
| D-H-4-26 | fix_tested | owner | every other key the gates read (`code.not_code`, `release.level2`, `paths`, ...) comes from the committed config at commit | `core/tests/test_gates.py`, `core/tests/test_plan_gate.py` | the same |
| D-H-4-27 | fix_tested | owner | the session guard's plan check reads `plan.enforce` and `code.not_code` from the committed config | `adapters/claude-code/tests/test_guard.py` | every code edit in a session |

## Context

H-3 ruled that a commit is judged by the rules in force before it, and made
the plan gate read `plan.enforce` from `HEAD:rig.config.json`. Every other
gate still reads the working copy, so a commit can loosen a rule and pass the
gate it loosened, and an unstaged edit to the config changes what the gates
do. H-4 recorded this as D-H-4-25 to 27, and the owner named their fix as
the next unit.

Scoring H-4 then showed the same fault in the scorecard. Its plan duty
decides whether plans were required from today's config
(`core/rig/scorecard.py:237`), so all 44 units committed while plans were off
scored a miss on `plan_cited`. The owner held those scores; they were deleted
before being committed, and the scoring is done here, after the fix.

**How the fix works.** The commit runner (`core/rig/gates.py`, `main`) loads
the config committed at `HEAD`, and every level-1 gate it starts does the
same. One loader decides this for all of them, so no gate keeps its own copy
of the rule. Run by hand, outside a commit, a gate keeps reading the working
copy, which is what a person editing the config wants to see.

**What already exists, and is therefore not built here.**

- `plan_gate.enforced` (`core/rig/plan_gate.py:318`) already reads `HEAD`,
  merges over `config.DEFAULTS` with `config._merge`, and lets the working
  copy decide only when there is no committed config. Its logic moves into
  `core/rig/config.py` and becomes the one loader; `enforced` calls it.
- `config.load` (`core/rig/config.py:340`) and `config.validate` keep their
  meaning; the new loader validates the committed config the same way.
- The runner already removes commit bindings from level-2 runs
  (`core/rig/gates.py:66-80`). The variable that tells a gate to read the
  committed config is removed there too, so the test suite, which builds its
  own repositories, never inherits it.
- `scorecard.at_commit` and `Scorer.level2_at` (H-4) read a file at a commit;
  the plan duty and the release duty both use them.
- `separation.py`, `librarian.py` and `memory.py` call `config.load` and need
  no change of their own.

## Locked decisions

- 2026-11-30 The owner ruled (H-3) that a commit is judged by the rules in
  force before it. This unit applies that to the whole config and to every
  gate, not only to `plan.enforce`.
- 2026-11-30 The owner named this unit: D-H-4-25 to 27 together, plus the
  scorecard's plan duty, and the H-4 scores are written after it.
- 2026-11-30 With no committed config (the commit that installs the harness),
  the working copy decides, as now.
- 2026-11-30 A committed config that cannot be read or does not validate is
  replaced by the working copy's config with every `enforce` switch on, and
  the runner prints that it did so. This extends H-3's "an unreadable
  committed config counts as enforcing" to every switch, and still lets the
  commit that repairs the config be made.
- 2026-11-30 Outside a commit, a gate reads the working copy.
- 2026-11-30 The scorecard requires a duty of a unit only when the config
  both before and at its commit required it: `plan.enforce` for
  `plan_cited`, and a level-2 run (by label) for `release_checks_passed`.
  Before this unit the gates read the commit's own config, after it they
  read the parent's; requiring both never scores a miss for a duty that was
  not in force in either era, and is lenient only on the one commit that
  changes the switch or the run.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files core/rig/config.py core/rig/gates.py core/rig/plan_gate.py core/rig/separation.py core/rig/librarian.py core/rig/memory.py core/rig/scorecard.py adapters/claude-code/rig_guard.py core/tests/test_config.py core/tests/test_gates.py core/tests/test_plan_gate.py core/tests/test_self_eval.py adapters/claude-code/tests/test_guard.py spec/plans.md BOOTSTRAP.md

core/rig/config.py:
  [OPEN ] D-H-4-26 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member
core/rig/gates.py:
  [OPEN ] D-H-4-13 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-30 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
core/rig/plan_gate.py:
  [OPEN ] D-H-4-12 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [OPEN ] D-H-4-26 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [OPEN ] D-H-4-30 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-6 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
core/rig/separation.py:
  [OPEN ] D-H-4-25 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes
  [ENTRY] 2026-11-29 audit: A project with history can be bootstrapped in one commit
core/rig/librarian.py:
  [OPEN ] D-H-4-25 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent
core/rig/memory.py:
  [OPEN ] D-H-4-17 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-25 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it
core/rig/scorecard.py:
  [OPEN ] D-H-4-19 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
adapters/claude-code/rig_guard.py:
  [OPEN ] D-H-4-11 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-27 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
core/tests/test_config.py: none (no entry, open deferral or rule has touched this file)
core/tests/test_gates.py: none (no entry, open deferral or rule has touched this file)
core/tests/test_plan_gate.py:
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
adapters/claude-code/tests/test_guard.py:
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
spec/plans.md:
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
BOOTSTRAP.md:
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
```

The H-3 entry is the ruling this unit extends. "The release run cannot be
failed by another project's pytest plugin" is why level-2 runs get a cleaned
environment; the new variable is cleaned the same way. Rules carried into the
forbidden actions: `a-miss-stays-on-the-record`,
`measure-tests-the-words-of-the-claim`, `never-test-a-tool-against-a-real-record`,
`read-back-what-a-tool-wrote`, `never-bypass-a-gate`,
`commit-only-the-work-units-files`, `approval-to-build-is-not-approval-to-commit`.

## Deferrals on the path

The three taken are listed above; the pickup duty owes 3. The owner's
approval of this plan is the ruling on each `leave` below.

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-6 | fix_tested | leave (owner) | amendments, not config |
| D-H-4-12 | fix_tested | leave (owner) | choosing among open plans, not config |
| D-H-4-13 | harness | leave (owner) | a new commit-msg gate, not config |
| D-H-4-30 | harness | leave (owner) | recording waivers, not config |
| D-H-4-19 | harness | leave (owner) | a query server for scores, not config |
| D-H-4-11 | harness | leave (owner) | the guard and shell writes, not config |
| D-H-4-17 | harness | leave (owner) | the memory index; `memory.py` is not changed |

## Forbidden actions

- Do not write any score before the plan-duty fix is committed: `a-miss-stays-on-the-record`
- Do not turn a failed or absent run, or a missing plan where plans were in force, into a pass: `measure-tests-the-words-of-the-claim`
- Do not run the new tests against this repository's own config or history; they build temporary repositories: `never-test-a-tool-against-a-real-record`
- Do not report the scores without reading back the records `--write` produced: `read-back-what-a-tool-wrote`
- Do not let a level-2 run inherit the variable that selects the committed config: `never-test-a-tool-against-a-real-record`
- Do not commit with a gate failing or waived, unless the owner waives it in words: `never-bypass-a-gate`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`

## A: One loader, and the runner judges by the committed config

`core/rig/config.py`:

- `committed(root) -> tuple[dict, str] | None`: the config at
  `HEAD:rig.config.json` merged over `DEFAULTS` and validated, with its
  source (`"committed"`). `None` when there is no committed config. When it
  cannot be read or does not validate: the working copy's config with every
  `enforce` switch set to true, source `"working copy, every switch on: the
  committed config cannot be read (<why>)"`.
- `load` reads the committed config when the environment variable
  `RIG_JUDGE_COMMITTED` is `1` and one exists; otherwise the working copy, as
  now.

`core/rig/gates.py`:

- `main` sets `RIG_JUDGE_COMMITTED=1` before loading, so the runner itself
  (manifest path, `release.level2`, `trigger_paths`) and every level-1 gate it
  starts read the committed config. It prints one line when the committed
  config differs from the working copy: "judged by the committed config;
  rig.config.json changes with this commit".
- `_run` removes `RIG_JUDGE_COMMITTED` from level-2 runs, with the commit
  bindings.

`core/rig/plan_gate.py`: `enforced` calls `config.committed`; behaviour and
messages unchanged.

Tests (`core/tests/test_gates.py`, `core/tests/test_plan_gate.py`,
`core/tests/test_config.py`), each in a temporary repository with the hook:

- a commit that sets `separation.enforce` false and stages a mixed change is
  refused by the separation gate; the same for `librarian.enforce` and
  `memory.enforce` with a change each gate refuses;
- a commit that turns `separation.enforce` on by itself passes;
- a commit that widens `code.not_code` to cover its own code file still needs
  a plan;
- an unstaged edit to the config does not change what the gates do;
- a commit whose committed config is broken is judged with every switch on,
  and says so;
- with no committed config, the working copy decides;
- a level-2 run does not see `RIG_JUDGE_COMMITTED`;
- outside a commit, `python -m rig.separation` reads the working copy.

## B: The session guard's plan check reads the committed config

`adapters/claude-code/rig_guard.py`, `check_plan`: take `plan.enforce` and
`code.not_code` from `config.committed`, falling back to the working copy
when there is none. Test in `adapters/claude-code/tests/test_guard.py`: with
plans on in the committed config, an edit to a code file is refused even
after the working copy sets `plan.enforce` false or adds the file to
`code.not_code`.

## C: The scorecard requires a duty only where it was in force

`core/rig/scorecard.py`:

- The plan duty: `plan_cited` is n/a with "plans were not enforced at the
  commit" unless `plan.enforce` is true both in the config before the commit
  and in the config at it. A first commit uses its own config.
- The release duty: a level-2 run is expected only when its label is in both
  configs. `level2_at` gains the parent's runs; the detail line is unchanged.

Tests in `core/tests/test_self_eval.py`: plans turned on in commit X, a code
commit Y after it without a plan: X is n/a, Y a miss; a commit before X is
n/a. The H-4 test "a unit is held to the release runs of its own commit"
gains a third commit, since the run added in "After lint" is now expected
from the next commit.

## D: Scores, and H-4's open rows

After the closing commit: `python core/rig scorecard --all --write`. Read
back the series and the records for H-1 to H-5 and two from before H-1:
`plan_cited` is n/a for every unit committed while plans were off, true for
H-4 and H-5. Then `scorecard --check`. The score files, and the verdicts for
H-4's A2 and L3 (held from H-4) and this plan's rows, are committed together
in a commit of records only. H-4's M2 is the owner's check of these scores.

Docs: `spec/plans.md` and `BOOTSTRAP.md` say that every gate, not only the
plan gate, judges a commit by the committed config, in the same paragraphs H-3
wrote.

Commits, each shown before it is made: A; B; C; the closing entry, with the
docs, citing this plan and settling D-H-4-25 to 27; then the records commit.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | the tests listed under A | pass; the separation, not_code and unstaged cases fail before A | 8 tests in core/tests/test_gates.py pass; the separation, not_code (unstaged) and unstaged-edit cases fail on the code before A; full suite 593 passed; committed in 0469e95 |
| A2 | auto | PASS | n/a | the test listed under B | passes; fails before B | adapters/claude-code/tests/test_plan_check.py::test_the_committed_config_decides_not_an_edit_to_it passes, fails before B (allow, not deny); placed beside the plan-check tests, not test_guard.py; committed in 31616fa |
| A3 | auto | PASS | n/a | the tests listed under C | pass; the plan-duty case fails before C | core/tests/test_self_eval.py 26 passed; the plan-duty case and the extended release case fail on the scorecard before C; committed in 557ab82 |
| A4 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at ccce2cb: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok |
| L1 | local | PASS | this repository | `python core/rig scorecard --unit "placed under its own harness"` | `plan_cited` n/a, "plans were not enforced at the commit" | scorecard --unit "placed under its own harness": n/a plan_cited: plans were not enforced at the commit |
| L2 | local | PASS | this repository | `python core/rig scorecard --check` after D | passes; one row per change-log entry | scorecard --check after D: scorecards current (46 unit(s)); one row per change-log entry (46) |
| L3 | local | PASS | this repository | read `adherence.jsonl` after D | `plan_cited` true for H-4 and H-5, n/a for every earlier unit | adherence.jsonl: plan_cited true for H-4 (a31b508) and H-5 (ccce2cb), n/a 'plans were not enforced at the commit' for the 44 earlier units |

No manual row: what a person sees of this unit is the scorecard row on the
status page, which is H-4's M2. A manual row here would hold this unit's code
commits until after its own scores are written (D-H-4-29).

## Post-implementation audit

Before the closing commit: the do-not-repeat lookup again on every changed
file; read back the scorecard records; run the full suite; confirm
`git status` shows nothing of another session's. The record goes in the
closing change-log entry.

## Release runbook: NONE

Nothing is deployed. Adopters receive the change with the next update.

## Rollout: NONE

## Deliberately not built

- **The gates manifest and other harness files read at `HEAD`.** The runner
  still reads `core/hooks/fast-gates.txt` (and adopters' manifest) from the
  working copy, so a commit can remove a gate's line and not be checked by
  that gate. Recorded as D-H-5-1.
- **Union of the two configs.** Judging by the stricter of the committed and
  the working config would refuse a commit that turns a switch on by itself,
  which the owner ruled must pass (H-3).
- **A change to `separation.py`, `librarian.py`, `memory.py`.** They read the
  config through `config.load`, which is where the fix is.
- **The guard's surface check.** It reads `rig/surface.json`, not the switches
  this unit is about.

## Deferred

- [D-H-5-1 blocked_by:owner cat:harness files:core/rig/gates.py,core/hooks/fast-gates.txt] The gates manifest is read from the working copy, so a commit that removes a gate's line is not checked by that gate; a change to the manifest needs no log entry.

## Appendix: decision history

- A per-gate change (each gate reading `HEAD` itself, as `plan_gate.enforced`
  does) was set aside: five copies of the same rule, and the runner's own
  `release.level2` would still come from the working copy.
- An environment variable set by the runner was preferred to a flag on every
  gate's command line: the manifest lines stay as they are, in this
  repository and in adopters'.
