---
librarian:
  class: record
  as_of: "2026-12-11"
---
# Release runbook: H-20

| | |
|---|---|
| Unit | `H-20` |
| Plan | `docs/records/plans/H-20-plan.md` |
| Commit | the H-20 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-11, when the code was complete |
| Run by, on | |

## What ships

- Personal mode: `rig init` asks whether the harness is the project's or one
  member's; in personal mode nothing git tracks changes, and the unit check is
  off. `rig promote` moves a personal install into the project.
- `rig remove` is the one way to take IntelliRig out, in either mode; the
  guard refuses deleting `rig/` or `.git/info/` by other means.
- The session guard has a third decision, `ask`: the agent's own `git commit`
  and `git push` are put to the person. The heredoc entry now refuses.
- `rig gates --ci <range>`, a pinned CI workflow `rig update` offers, and a
  `pre-push` hook `rig join` installs; a commit that reaches the shared branch
  without a passing release run carries `Rig-Tested: no (checkpoint)` and is
  refused on landing.
- A committed test-run log (`rig/records/test-runs.jsonl`): each release run,
  each CI run read back, and each manual row settled in a person's proven words.
- Flaky level-2 runs (one retry) and quarantined tests are named on the status
  page.
- The plan gate reports every failing check in one run.
- `rig init` asks how long the agent's transcripts are kept.
- Version 0.17.0, migration `0.17.0-ci`.

Not in this release: the deferrals D-H-20-1 to D-H-20-8 recorded on the
change-log entry.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-20-plan.md --check` | `0 problem(s)`, no `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word | `git push` | the tier-1 run on GitHub passes | |
| 3 | Build the 0.17.0 wheel into the wheel folder (the owner, for M1) | as for 0.16.0 | `rig --version` shows 0.17.0 after `uv tool install --force` | |

**Stop conditions.** Any probe below does not show what it must: stop, and
treat it as a finding of H-20 before the next unit starts.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | In a new Claude Code session in a scratch clone of this repository: ask the agent to commit a change | Claude Code asks before the commit, citing `approval-to-build-is-not-approval-to-commit` | |
| P2 | probe | In a scratch project on 0.17.0: `rig init` in personal mode, then `git status` | nothing changed in what git tracks | |
| P3 | probe | In a scratch project on 0.17.0: `rig remove` in personal mode with `--discard-records` | `git status` clean and no IntelliRig hooks | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-20 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** a personal install already made in another
project stays until `rig remove` runs there; commits already marked
`Rig-Tested: no (checkpoint)` keep their trailer; lines already written to the
test-run log stay.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P3 are `PASS`, or each is a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
