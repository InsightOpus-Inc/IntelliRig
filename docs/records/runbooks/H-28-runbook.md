---
librarian:
  class: record
  as_of: "2026-12-18"
---
# Release runbook: H-28

| | |
|---|---|
| Unit | `H-28` |
| Plan | `docs/records/plans/H-28-plan.md` |
| Commit | the H-28 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-18, when the code was complete |
| Run by, on | |

## What ships

- The session guard reads a rig command however it is started. An entry
  writes `{rig:NAMES}` where the command begins, and the guard expands it in
  one place to the command, the module behind `python -m`, the dotted
  module and the source folder, each behind a path, an assignment, `env`,
  `uv run`, `uvx` or `pipx run`. Three seed entries use it:
  `person_only_rulings` and `gate_bypass`, which refuse, and
  `gate_output_truncated`, which warns. A search or a commit message that
  only holds the words is no longer refused.
- **This version widens two refusals, and a project is not covered until it
  accepts them.** With `rig update` a changed guard entry is held at the
  version the project had until a person runs `rig seeds review` and
  `rig seeds accept`. Until then `python -m intellirig leave` and the other
  forms the old patterns missed are still let through in that project.
- The cover check. A project lists in `release.docs_cover` the files a
  document must describe; a release that changes one of them with no entry
  of `release.docs_describe` covering it is refused, unless the audit's
  sweep names the file with a reason. `rig release_artifacts --cover` lists
  the files not covered. The key is empty by default, so nothing changes
  for a project until it lists files.
- A release run stops before its level-2 runs when the catalog gate fails
  (`release.stop_before_runs`), and `rig regen` rebuilds the document
  catalog last, where the project keeps one.
- The story page tells an attempt the check refused from a mistake that got
  through: a rule's `refused` field holds the dates of the strikes its check
  stopped.
- The 35 living documents brought up to what 0.22.0 ships, each of the
  sweep's 150 lines answered in the audit; this repository's document map
  completed, with tests that hold every tool, level-1 gate, adapter, pack
  tool and specification to a mention and every stated count to the code.
- Version 0.22.0, no migration. `rig update` adds `release.docs_cover`,
  empty.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The guard's tests passed in both throwaway environments after the last change to the guard or its tests (L4) | the audit's L4 section | a container run and a sandbox run, each with every test passing, dated after the last change to `adapters/`, `seeds/guard/rules.json` and `rig/guard-rules.json` | |
| 2 | The guard in the repository is the copy that was tested | `python adapters/claude-code/guard_lint.py` | 27 entries, exit 0, every expanded pattern compiling | |
| 3 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 4 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-28-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 5 | No sandbox or container is left running | `wsb list`; `docker ps --filter ancestor=rig-isolated:1` | no running sandbox; no container | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Regenerate after the last document edit | For this commit alone, move the two drafts out of `docs/records/plans/drafts/` first: the commit changes `rig.config.json`, so its release run is judged by the committed config, which does not leave the drafts out yet (Amendment 1, item 4). Then `python core/intellirig regen`; stage what it wrote under `rig/records/` and `rig/memory.md` | the stores and the catalog staged; `python core/intellirig librarian --check` passes, and passes again with `RIG_JUDGE_COMMITTED=1` set, which is how the commit judges it. The drafts go back after the commit, and stay in place from then on | |
| 2 | Commit, with the owner's word | `git commit -s`, with the owner's waiver of the oracle deadline in the message while a finding is overdue | the release run passes | |
| 3 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes on Ubuntu and on Windows (M1) | |
| 4 | The next nightly on the pushed commit | `gh run list --workflow tests.yml --event schedule`, then `gh run view` | every job passes, the macOS shards among them (M2) | |
| 5 | In a project on 0.21.0 | `rig update --dry-run`, shown to the person; `rig update`; then `rig seeds review` and `rig seeds accept` for the changed guard entries | the dry run lists the three entries under "guard entries changed (held at the earlier version until accepted)"; after the update `rig.config.json` holds `release.docs_cover`, empty; after the accept, `rig seeds review` has no guard entry left to show | |
| 6 | The owner looks at the story page (M5, in M3's place: Amendment 2) | `python core/intellirig story` | the heredoc rule's row ends "Tried 2 times since: refused each time", with the 2026-12-16 and 2026-12-18 steps in the check's colour; the catalog rule's row still ends "Happened again after the check" | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-28. Never
push past it. Nobody runs a person-only command (`ratify`, `delegate`,
`revoke`, `remove`, `leave`) to see whether the guard refuses it, in any
form, on any machine: the tests match strings and start nothing. A run of
the full matrix started by hand is billed and starts only on the owner's
word.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes on Ubuntu and on Windows | |
| P2 | probe | The next nightly | every job passes, macOS included | |
| P3 | probe | The cover check on this repository after the commit | `python core/intellirig release_artifacts --cover` prints that every file is described and exits 0 | |
| P4 | probe | The guard in a new session here | `python adapters/claude-code/guard_lint.py` names 27 entries and exits 0 | |
| P5 | probe | The catalog with a draft in place, after the commit | `python core/intellirig librarian --check` passes while `docs/records/plans/drafts/` holds a draft, and the first release run made after this commit passes the catalog gate with the draft there (M4) | |
| P6 | manual | The owner's look at the story page | M5 as in its row | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-28 commit | `git revert <sha>` | the release run of the revert passes |
| 2 | Only if the guard itself is at fault and refuses every call | the person sets `RIG_DISABLE_GUARD` for the session's hook, reverts, and unsets it | the session answers again |

**What rollback does not undo:** a project that took 0.22.0 keeps the
widened entries it accepted until it declines them with `rig seeds decline`.
A project that goes back to 0.21.0 takes `release.docs_cover` out of its
`rig.config.json`, and `release.stop_before_runs` if it set one: 0.21.0
refuses a configuration key it does not know. An overlay that gained a
`refused` field has it taken out before going back, for the same reason:
0.21.0 refuses an overlay field it does not know.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P6 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
