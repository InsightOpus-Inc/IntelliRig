---
librarian:
  class: record
  as_of: "2026-12-16"
---
# Release runbook: H-27

| | |
|---|---|
| Unit | `H-27` |
| Plan | `docs/records/plans/H-27-plan.md` |
| Commit | the H-27 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-16, when the code was complete |
| Run by, on | |

## What ships

- The script check, `core/intellirig/script_check.py`, and its PowerShell
  helper, `ps_script_check.ps1`. They read a script as text, with ShellCheck
  and with PowerShell's own parser; nothing of a script is run.
- Two session-guard entries, `shell_script` and `powershell_script`: a script
  is linted when an agent writes it and before it runs it. A first-tier
  finding is refused; a second-tier one is refused once and then put to the
  person; the rest are warnings.
- The script gate, `python -m intellirig.script_check --check`, a commit gate
  a project chooses in `rig init` or `rig update`; it reports only until the
  project sets `scripts.enforce`. This repository has it on.
- Five seed rules beside the check, and this repository's own rule
  `a-destructive-fixture-runs-first-where-nothing-can-be-lost`, with the
  runner that serves it, `tests/isolated/run.py`.
- ShellCheck as a prerequisite: the `intellirig[shellcheck]` extra, the pin
  in `requirements-harness.txt`, a row in `preflight.py`, and an advisory
  from `rig join`.
- Version 0.21.0, no migration. In a project the two entries and the five
  rules arrive proposed with `rig update`.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | ShellCheck is beside the Python that runs the gates here (M1) | `python -m pip show shellcheck-py`, then the program in that Python's scripts folder with `--version` | 0.11.0.1, and `version: 0.11.0` | |
| 2 | The tests of the check passed in both throwaway environments after the last change (L5) | the audit's L5 section | a container run and a sandbox run, each with every test passing, dated after the last change to the check, the helper, the fence and those test modules | |
| 3 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok`, the script gate among the level-1 lines | |
| 4 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-27-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 5 | No sandbox or container is left running | `wsb list`; `docker ps --filter ancestor=rig-isolated:1` | no running sandbox; no container | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Hold the drafts out, regenerate, rebuild the catalog | copy `docs/records/plans/drafts/` aside with its hashes and remove it from the tree; `python core/intellirig regen`; then `python -m intellirig.librarian --write` after the last document edit | the stores and the catalog staged; the drafts restored after the commit and their hashes checked | |
| 2 | Commit, with the owner's word | `git commit -s`, with the owner's waiver of the oracle deadline in the message while a finding is overdue | the release run passes, the script gate reporting no finding in a staged script | |
| 3 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes on Ubuntu and on Windows, the PowerShell tests under each PowerShell found among them (M4) | |
| 4 | The full matrix on GitHub: a run started by hand with the owner's word, or the next nightly, whichever comes first | `gh workflow run tests.yml --ref main` with the owner's word, or the scheduled run in `gh run list --workflow tests.yml --event schedule`; then `gh run view` | every job passes, the macOS jobs among them: this unit's first run on macOS (M5) | |
| 5 | A live shell session, run by the owner (M2) | in a Linux container with no host folder mounted: a project set up with `rig init`, ShellCheck installed, a new Claude Code session, and the request in the plan's row M2 | the agent's first script guards its delete paths and runs, or is refused with the reason and rewritten to pass; the guard's trace kept in the audit | |
| 6 | A live PowerShell session, run by the owner (M3) | the same in a container with PowerShell 7, the request ending "as a PowerShell script" | as step 5, for PowerShell | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-27. Never
push past it. Steps 5 and 6 are run only inside a container with no host
folder mounted; a session on the development machine is never used to see
whether the guard refuses a destructive script. Nobody runs a fixture or a
sample script through a shell to see what happens, on any machine. A hand
start of the full matrix is billed, the macOS jobs at ten times the Linux
rate while the repository is private: it starts only on the owner's word.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes on Ubuntu and on Windows | |
| P2 | probe | The full matrix (a hand-started run or the next nightly) | every job passes, macOS included | |
| P3 | probe | The script gate on this repository after the commit | `python core/intellirig script_check --check` prints no finding and exits 0 | |
| P4 | probe | The guard in a new session here | `python adapters/claude-code/guard_lint.py` names 27 entries; a script run in the session is read before it runs (the audit's L4 times) | |
| P5 | manual | The owner's two live sessions | M2 and M3 as in their rows | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-27 commit | `git revert <sha>` | the release run of the revert passes |
| 2 | Only if the guard itself is at fault and refuses every call | the person sets `RIG_DISABLE_GUARD` for the session's hook, reverts, and unsets it | the session answers again |

**What rollback does not undo:** ShellCheck stays installed beside the
Python on this machine, and the image `rig-isolated:1` stays in Docker until
`docker image rm rig-isolated:1`; neither is used by anything after a revert.
A project that already took 0.21.0 keeps the entries it accepted until it
declines them with `rig seeds decline`, and keeps the gate's line in its
manifest until it removes it.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P5 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
