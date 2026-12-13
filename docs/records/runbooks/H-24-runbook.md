---
librarian:
  class: record
  as_of: "2026-12-13"
---
# Release runbook: H-24

| | |
|---|---|
| Unit | `H-24` |
| Plan | `docs/records/plans/H-24-plan.md` |
| Commit | the H-24 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-13, when the code was complete |
| Run by, on | |

## What ships

- `rig story` reads a rule's life across every file it has had, so the rules
  this project learned and moved to the seeds count as written here, and a
  rule counts as a check from the first day any version was held by one.
- The dependency sweep gate imports the network libraries only where it
  reaches the network; `--check`, `--ready` and `--show` never load them.
- The pre-push check refuses a checkpoint pushed to the default branch.
- `.github/workflows/diagnose-windows.yml` and
  `.github/diagnose/windows_crash.py`: the Windows crash measured on
  GitHub's runner, started by hand only.
- Three deferral records name the files their text names.
- Version 0.18.1, no migration.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-24-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes | |
| 3 | Start the diagnosis, with the owner's word | `gh workflow run diagnose-windows.yml`, then `gh run watch` and `gh run view --log` | every loop's line, `LOOP ...: N runs, exit codes {...}`, and the memory lines | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-24. Never
push past it. The diagnosis decides nothing on its own: its numbers go to the
owner.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | The diagnosis workflow's log | every loop's exit codes and the memory lines | |
| P3 | probe | The next nightly run | every job passes | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-24 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** a diagnosis run already started keeps its
log on GitHub; nothing else outside this repository changes.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P3 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
