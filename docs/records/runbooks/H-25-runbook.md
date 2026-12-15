---
librarian:
  class: record
  as_of: "2026-12-14"
---
# Release runbook: H-25

| | |
|---|---|
| Unit | `H-25` |
| Plan | `docs/records/plans/H-25-plan.md` |
| Commit | the H-25 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-14, when the code was complete |
| Run by, on | |

## What ships

- `rig roles`: declare a role (`--add`; product, marketing and design with
  defaults), list them, hold a pull request's merge to each role's ruling
  (`--ci`), and import a ruling given as a GitHub review into the rulings
  store (`--record`).
- `rig skills`: one skill per declared role under
  `.claude/skills/intellirig-<role>/`, compiled from the committed record;
  `--check` is a commit gate; `--channel` prints a Slack channel's
  instruction. `rig regen` writes them last.
- `roles:` on a rule (and an overlay), `role:` on a deferral.
- The CI workflow runs on pull-request reviews and runs `rig roles --ci`.
- The status page's roles section.
- The surface allows `.claude/skills/` only for declared roles' skills
  (Amendment 1).
- Version 0.19.0, no migration. `rig update` offers the skills gate.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-25-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Commit, with the owner's word | `git commit -s` | the release run passes | |
| 2 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes | |
| 3 | M2, with the owner's word: on the test repository, declare marketing for `src/alpha.py`, `rig regen`, push; then run `rig roles --ci` and `rig roles --record` on its open pull requests | `rig roles --add marketing`; `rig regen`; `rig roles --ci <base> <head> <n>`; `rig roles --record <n>` | the approved pull request passes, an unapproved one is refused naming marketing; one ruling recorded | |
| 4 | M3: the owner sets the test channel's instruction from `rig skills --channel marketing` and asks "as marketing" and as product | the channel's Configure page; a new thread | each answer leads with its role's questions and names its sources | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-25. Never
push past it. Nothing is pushed to the test repository and no Slack or GitHub
setting changes without the owner's word.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | `rig roles --ci` on the test repository's pull requests | the approved one passes, the unapproved one is refused naming marketing | |
| P3 | probe | The role answers in the test channel | each leads with its role's questions and names its sources | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-25 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** what was pushed to the test repository and
the test channel's instruction; a project that took the skills gate through
`rig update` keeps its manifest line until it is removed.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P3 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
