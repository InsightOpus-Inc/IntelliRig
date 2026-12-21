---
librarian:
  class: record
  as_of: "2026-12-20"
---
# Release runbook: H-30

| | |
|---|---|
| Unit | `H-30` |
| Plan | `docs/records/plans/H-30-plan.md` |
| Commit | the H-30 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-20, when the code was complete |
| Run by, on | |

## What ships

- **The script check's time is the project's to set.** `scripts.seconds` in
  `rig.config.json`, default 7, from 1 to 120, is the time the child
  processes of one judged call share. A refusal for time says how many
  seconds the check had, and names the setting where the time came from it;
  the commit gate's refusal says 300. PowerShell is started with its
  telemetry and its update check off.
- **An update checks before it writes.** It stops, writing nothing, when the
  machine holds a newer `rig` than the one running, and names the command
  that runs the newer one by its path. `--to <version>` names every copy the
  machine holds when it refuses, and the session guard lets an agent pass
  it. At the version running, with nothing to add, the update writes
  nothing and says so; `--refresh` runs it anyway.
- **Work in progress is the person's to place.** With work not committed, a
  person at a terminal is asked whether to set it aside (`git stash`, new
  files included) or go on with it in place; with no terminal the update
  stops and lists the paths.
- **An update is one transaction.** A journal in the clone's git directory,
  never in the tree, records the tree the update found and what it wrote.
  `rig update --stage` stages exactly that; `rig update --undo` puts back
  the tree it found, and the work set aside; `rig update --restore` brings
  the work back after the commit, a generated store in conflict taking the
  committed copy, and `--restore --done` ends a conflict settled by hand.
  While a journal is kept, `rig update` refuses to run again, naming the
  step that remains, and `rig verify` carries an advisory row.
- **The update's commit passes the gates it meets.** The `dev`-list edit
  takes out only the requirement's line, or its item in a list on one line,
  which the separation gate now accepts (Amendment 1); the classification
  file is not code; two articles offered in one run are numbered in turn;
  `rig regen` runs last; a tracked `uv.lock` the update made stale is named.
- **The documents** give the update with `--to`, the three new commands, and
  closing every editor and agent session before `uv tool install --force`,
  with the Windows failure.
- **Here only:** `CONTRIBUTING.md` step 1 says what a draft is and how it
  leaves `drafts/`, held by the rule
  `a-picked-up-draft-leaves-the-drafts-folder`; the memory index budget is
  24,700 in this repository's configuration; the suite sets
  `RIG_COMMAND_DIR` to `-`, so no test starts or retires a copy of `rig` the
  machine holds.
- Version 0.24.0, no migration: no harness file of a project moves, and a
  project that never sets `scripts.seconds` keeps its 7 seconds.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The tests of the script check and of undo and restore passed in both throwaway environments after their last change (L4) | the audit's L4 sections | a container run and a sandbox run of each, every test passing, dated after the last change to `core/intellirig/script_check.py`, `core/intellirig/update_journal.py` and their test modules | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-30-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 3 | The rig checks itself | `python core/intellirig status`; `python core/intellirig memory --health` | nothing failing that this unit made (L3) | |
| 4 | No sandbox or container is left running | `wsb list`; `docker ps --filter ancestor=rig-isolated:1` | no running sandbox; no container | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Regenerate after the last document edit | `python core/intellirig regen`; stage what it wrote under `rig/records/` and `rig/memory.md` | the stores and the catalog staged; `python core/intellirig librarian --check` passes | |
| 2 | Commit, with the owner's word | `git commit -s`, staging only this unit's files | the release run passes | |
| 3 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes on Ubuntu and on Windows, the shards that start `pwsh` among them (M1) | |
| 4 | The next nightly on the pushed commit | `gh run list --workflow tests.yml --event schedule`, then `gh run view` | every job passes, the macOS shards among them (M2) | |
| 5 | Install over an open editor, on Windows (M4) | with an editor open on a project, read `BOOTSTRAP.md` "Updating"; close the editor; `uv tool install --force` the new version | the document says to close it and why; the install succeeds | |
| 6 | In a project on 0.23.0, on Windows, with uncommitted work (M3) | at a terminal, with the project's virtual environment active: `rig update --to 0.24.0 --dry-run`, shown to the person; `rig update --to 0.24.0`, answering yes to setting the work aside; approve the draft where plans are required; `rig regen`; `rig update --stage`; commit; `rig update --restore` | one commit, no gate refused, and `git status` afterwards lists the same work as before the update | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-30. Never
push past it. A run of the full matrix started by hand is billed and starts
only on the owner's word. Step 6 runs on a project's copy or a project the
owner names, never on a project's record as a probe.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes on Ubuntu and on Windows | |
| P2 | probe | The next nightly | every job passes, macOS included | |
| P3 | probe | The surface after the commit | `python core/intellirig status` shows no difference from the declared surface | |
| P4 | manual | The owner's two looks | M3 and M4 as in their rows | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-30 commit | `git revert <sha>` | the release run of the revert passes |
| 2 | Only if an update left a journal that 0.23.0 does not read | the person deletes `rig-update.json` and the folder `rig-update-files` from the clone's git directory (`git rev-parse --git-path rig-update.json` gives the path), after bringing back any work set aside with `git stash list` and `git stash apply <id>` | `rig update` runs again |

**What rollback does not undo:** a project that set `scripts.seconds` keeps
the key; 0.23.0's configuration check does not know it and ignores it, and
its check goes back to 7 seconds. Work an update set aside stays in the
clone's stash list, under a message that names the update, until it is
brought back or dropped; 0.23.0 does not know of it, and the person brings
it back with git. A project whose `dev` list was written on one line and
whose requirement was removed by 0.24.0 keeps the edit, which 0.23.0's
separation gate refuses: commit it with 0.24.0, or put the item back before
going back.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P4 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
