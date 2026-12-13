---
librarian:
  class: record
  as_of: "2026-12-13"
---
# Release runbook: H-23

| | |
|---|---|
| Unit | `H-23` |
| Plan | `docs/records/plans/H-23-plan.md` |
| Commit | the H-23 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-13, when the code was complete |
| Run by, on | |

## What ships

- A `tests` block in `rig.config.json` (off by default). With `select` on,
  an ordinary commit runs `tests (selected)`: the test files covering the
  code and test files it changes, from the declared map and, for Python, the
  tests that name a module, in shards of whole files, detached as a
  release's run is.
- A changed code file no test covers, and no exemption names, is refused by
  name, at every commit, a release included.
- `rig testmap <path>` and `rig testmap --check`.
- This repository switches selection on, with ten files mapped by hand.
- The commit hook reads a personal setup with the shell alone, without
  `grep`.
- Version 0.18.0, no migration.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-23-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 3 | Every code file has a test | `python core/intellirig testmap --check` | exit 0 | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-23. Never
push past it.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | The next nightly run | every job passes, macOS's personal hook test included | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-23 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** nothing outside this repository changes. A
project that set `tests.select` with 0.18.0 must remove the `tests` block
before an older IntelliRig reads its config.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 and P2 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
