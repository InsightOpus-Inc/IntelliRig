---
librarian:
  class: record
  as_of: "2026-12-09"
---
# Release runbook: H-17

| | |
|---|---|
| Unit | `H-17` |
| Plan | `docs/records/plans/H-17-plan.md` |
| Commit | the H-17 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-09, when the code was complete |
| Run by, on | |

## What ships

- A commit whose subject does not start with its unit is refused, here and in
  every project `rig init` sets up; `rig update` offers the switch.
- This repository's release run adds `memory health`, `mcp health`,
  `oracles due` and `release artifacts`.
- The Claude Code session guard is sent publish-shaped MCP tool calls
  (`.claude/settings.json`, second `PreToolUse` matcher), and refuses one the
  person did not ask for in that turn.
- Version 0.14.0.

Not in this release: `release artifacts` as a default for other projects
(audit finding 15); the guard's publish refusal reading the person's message
in Cursor or Codex (D-H-17-1).

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-17-plan.md --check` | `0 problem(s)`, no `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word | `git push` | the tier-1 run on GitHub passes | |

**Stop conditions.** Any probe below does not show what it must: stop, and
treat it as a finding of H-17 before the next unit starts.

## Checks after release

Run in this repository after the commit. Each checks that a change to the
agent settings or to `rig.config.json` took effect, not that the file holds it.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | In a new Claude Code session in this repository, run `/hooks` and open `PreToolUse` | a matcher reading `mcp__rig-(graph\|docs)__.*\|mcp__.+__(publish\|upload\|share\|post\|deploy\|send)\w*`, running `rig guard claude-code` | |
| P2 | probe | In a scratch clone after `python core/intellirig join`: `git commit --allow-empty -m "no unit here"` | refused, naming `commit-names-its-work-unit`; then `git commit --allow-empty -m "H-18: a unit"` is not refused by the commit-msg gate for its unit | |
| P3 | probe | In the same clone: `RIG_FULL=1 python core/intellirig gates` with nothing staged | the level-2 lines include `memory health`, `mcp health`, `oracles due` and `release artifacts` | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-17 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** commits already made under the unit check keep
their subjects; nothing else is written outside this repository.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P3 are `PASS`, or each is a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
