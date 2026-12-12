---
librarian:
  class: record
  as_of: "2026-12-11"
---
# Release runbook: H-21

| | |
|---|---|
| Unit | `H-21` |
| Plan | `docs/records/plans/H-21-plan.md` |
| Commit | the H-21 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-11, when the code was complete |
| Run by, on | |

## What ships

- A level-2 run that is not one of IntelliRig's own tools starts without
  `RIG_CI`, `RIG_JUDGED_AUTHOR` and the release's force variable (`RIG_FULL`),
  as it already started without `RIG_JUDGE_COMMITTED`. IntelliRig's tools keep
  them. A release judged by `rig gates --ci` (CI, or the pre-push hook) runs
  its test suite as its own release run did.
- This repository's suite clears every `RIG_` variable but `RIG_SHARD` when it
  starts.
- The rule `a-mode-variable-never-reaches-the-suite` in `rules/local/`.
- Version 0.17.1, no migration.

Not in this release: nothing deferred by this unit.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-21-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push H-20 and H-21, with the owner's word, the output kept whole | `git push origin main` | the pre-push check passes both commits; the tier-1 run on GitHub passes | |

**Stop conditions.** The pre-push check refuses either commit: stop, read its
whole output, and treat it as a finding of H-21. Never push past it.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The push of H-20 and H-21 | `rig gates --ci` passes both commits; tier 1 green on GitHub | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-21 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** nothing outside this repository changes.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 is `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
