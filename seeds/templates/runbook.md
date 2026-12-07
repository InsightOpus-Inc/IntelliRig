# Release runbook: \<unit of work>

> Copy to the project's records as `<unit>-runbook.md`, **when the code is
> complete and not on release day**. On release day the person running it is
> tired and the author's memory has moved on.
>
> A runbook is a script, not a description. Every step is something to run or
> something to look at, followed by what must be seen. A step that says
> "verify the deploy" is not a step.
>
> Fill the "Result" column while running it. The filled copy is the record of
> the release. Delete these notes from the copy.

| | |
|---|---|
| Unit | `<unit>` |
| Plan | `<path to the approved plan>` |
| Commit | `<sha>` (the one the full gates passed on) |
| Written by, on | |
| Run by, on | |

## What ships

One line per change a user or an operator can observe. Then what is
deliberately **not** in this release, so nobody looks for it.

## Before you start

Each row is checked, not assumed. A blank Result means it was not checked.

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | `git log -1` and the run log | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `rig acceptance_table <plan> --check` | no `OPEN` or `FAIL` in a blocking kind | |
| 3 | Someone with authority to roll back is reachable | ask | a name | |
| 4 | \<a backup, a quiet period, a dependency's status> | | | |

## Order of steps

Ordered so that each step is safe if the next one never happens: additive
changes first, the switch that exposes them last.

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | \<data change that the old code tolerates> | | | |
| 2 | \<deploy the code, dark> | | | |
| 3 | \<turn the feature on> | | | |

**Stop conditions.** State them before starting: what observation means stop
and roll back, with no discussion. For example: any step's "Must see" is not
seen; the error rate doubles; a probe below returns the wrong row.

## Checks after release

These are the plan's `auto-post-release`, `manual-post-release` and `prod`
acceptance rows, in the order to run them. Record each verdict in the plan's table with
`acceptance_table --set`, and here.

| id | Check | Must see | Result |
|---|---|---|---|
| P1 | \<read-only query in production> | \<the row> | |
| M9 | \<the screen and the gesture> | \<what is on screen, quoted> | |

## Rollback

Written and, where it can be, rehearsed before the release.

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | \<turn the feature off> | | |
| 2 | \<restore the previous version> | | |

**What rollback does not undo:** \<data already written, messages already sent>.
If that list is not empty, say what is done about each item.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] Every post-release row above is `PASS`, or is a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
