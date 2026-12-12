---
librarian:
  class: record
  as_of: "2026-12-12"
---
# Release runbook: H-22

| | |
|---|---|
| Unit | `H-22` |
| Plan | `docs/records/plans/H-22-plan.md` |
| Commit | the H-22 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-12, when the code was complete |
| Run by, on | |

## What ships

- This repository's test suite runs git with a neutral global configuration:
  the root `conftest.py` points `GIT_CONFIG_GLOBAL` at a file holding only the
  developer's git name and email and empty ignore and attributes files, so
  the rest of their git settings change nothing a test sees.
- The personal-mode remove test compares `git status` after `rig remove`
  with the status before the install, instead of expecting it empty.
- A failing gate prints `exit <code>` after its output, and its recorded
  detail starts with `exit <code>: `.
- The rule `a-mode-variable-never-reaches-the-suite` covers the person's git
  configuration as well.
- H-21's M1 is marked FAIL with the tier-1 run that failed.
- Version 0.17.2, no migration.

Not in this release: the cause of the Windows-only sweep gate failure
(D-H-22-1).

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-22-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-22. Never
push past it.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes, the personal-mode remove test included | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-22 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** nothing outside this repository changes.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 is `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
