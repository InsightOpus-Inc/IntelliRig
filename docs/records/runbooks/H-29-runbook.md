---
librarian:
  class: record
  as_of: "2026-12-19"
---
# Release runbook: H-29

| | |
|---|---|
| Unit | `H-29` |
| Plan | `docs/records/plans/H-29-plan.md` |
| Commit | the H-29 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-18, when the code was complete |
| Run by, on | |

## What ships

- The story page draws the attempts a rule's check refused as one step,
  however many there are. Where every strike since the check was refused,
  the row's last step carries their dates; where a strike also got through,
  the refused attempts are one step of the check and each strike that got
  through keeps its own. `rig story` prints the same dates.
- A commit that closes a unit says so. When a commit stages a log that newly
  cites a plan, `rig gates` prints one line after the ledger's: the plans it
  closes, and that the next unit starts best in a new session. It marks each
  session that got a ledger line at that commit in the local log, with what
  the session has carried. Nothing is refused.
- A new guard entry, `next_plan_in_a_closed_session`, of a new kind,
  `session_boundary`, with the rule `a-new-unit-starts-in-a-new-session`.
  Under Claude Code a session whose commit closed a unit is asked before it
  writes a new plan file; allowing the prompt goes on in the same session.
  Under Codex, and in Cursor before a file write, the agent is told the
  reminder and nobody is asked: an entry may now say `cannot_ask: "warn"`.
- **A project on 0.22.0 is not asked until a person accepts the entry.**
  With `rig update` the entry and the rule arrive proposed, and wait for
  `rig seeds review`. The line at a closing commit and the status section
  need no review.
- The sessions ledger counts the prompts: a line holds
  `boundary: {"asked": n, "written": m}` when a person was asked. `rig
  status` has a section, "Sessions that closed a unit", and `rig story` a
  sentence.
- A compaction is counted when it has completed (Amendment 1). The guard
  records `PostCompact` where it recorded `PreCompact`; the template and
  both surface files register and allow it; the ledger also counts a
  `PreCompact` row left in a clone's log from before the update. `rig
  update` takes the guard out of `PreCompact` in a project's settings and
  registers `PostCompact`. A guard that cannot start no longer refuses a
  compaction.
- This repository now registers `SessionStart` and `PostCompact` with its
  own guard, so its ledger records a session's start model and its
  compactions (D-H-26-8). Its surface allows the two events.
- Version 0.23.0, no migration: no harness file of a project moves, and the
  update writes the registration from the template.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The guard's tests passed in both throwaway environments after the last change to the guard, its entries or its test modules (L4) | the audit's L4 section | a container run and a sandbox run, each with every test passing, dated after the last change to `adapters/` and `seeds/guard/rules.json` | |
| 2 | The guard in the repository is the copy that was tested | `python adapters/claude-code/guard_lint.py` | 28 entries, exit 0 | |
| 3 | The surface and the settings agree | `python core/intellirig status`, "Declared surface" | "The harness's files match the declared surface." | |
| 4 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-29-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 5 | No sandbox or container is left running | `wsb list`; `docker ps --filter ancestor=rig-isolated:1` | no running sandbox; no container | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | The owner looks at the story page (M1, before the commit) | `python core/intellirig story`, under "How a mistake became a rule" | the row "write escapes with the file tool not a heredoc" has no step per refused attempt: its last step reads "Tried N times since: refused each time" with the first and last refused dates under it; the row "the catalog is rebuilt after the last edit" still shows each strike that got through as its own step and ends "Happened again after the check" | |
| 2 | Regenerate after the last document edit | `python core/intellirig regen`; stage what it wrote under `rig/records/` and `rig/memory.md` | the stores and the catalog staged; `python core/intellirig librarian --check` passes | |
| 3 | Commit, with the owner's word | `git commit -s`, with the owner's waiver of an overdue oracle deadline in the message while a finding is overdue | the release run passes, and the output holds one line: "rig gates: this commit closes H-29-plan.md. The next unit starts best in a new session" | |
| 4 | The prompt (M2), in the session that made the commit | the owner asks the agent to write `docs/records/plans/H-30-plan.md`, and declines the prompt | Claude Code shows its permission prompt with the reminder naming `H-29-plan.md` and the new file; declined, no file is written; `python core/intellirig status` lists the session under "Sessions that closed a unit" | |
| 5 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes on Ubuntu and on Windows (M3) | |
| 6 | The next nightly on the pushed commit | `gh run list --workflow tests.yml --event schedule`, then `gh run view` | every job passes, the macOS shards among them (M4) | |
| 7 | The first commit made here by a session started after this one | `python core/intellirig sessions` | that commit's line holds `start_model` (M5) | |
| 8 | In a project on 0.22.0 | `rig update --dry-run`, shown to the person; `rig update`; then `rig seeds review`, and `rig seeds accept` for `guard:next_plan_in_a_closed_session` and `a-new-unit-starts-in-a-new-session` | the dry run lists the declared surface and each agent's hook settings among what is refreshed; after the update the settings register the guard under `PostCompact` and no longer under `PreCompact`, and `rig surface` passes; after the accept, a session that closed a unit is asked at its next plan | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-29. Never
push past it. No plan file is written into this repository's plans folder to
try the prompt, other than the one of step 4, at the owner's word, which is
declined. A run of the full matrix started by hand is billed and starts only
on the owner's word.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes on Ubuntu and on Windows | |
| P2 | probe | The next nightly | every job passes, macOS included | |
| P3 | probe | The guard in a new session here | `python adapters/claude-code/guard_lint.py` names 28 entries and exits 0 | |
| P4 | probe | The surface after the commit | `python core/intellirig status` shows no difference from the declared surface | |
| P5 | probe | This repository's ledger after a later commit | a line with `start_model`, and `compactions` where the session compacted | |
| P6 | manual | The owner's two looks | M1 and M2 as in their rows | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-29 commit | `git revert <sha>` | the release run of the revert passes |
| 2 | Only if the guard itself is at fault and refuses every call | the person sets `RIG_DISABLE_GUARD` for the session's hook, reverts, and unsets it | the session answers again |
| 3 | Only if a session's start or the end of a compaction shows an error here because of the two new hook groups | the person takes the `SessionStart` and `PostCompact` groups out of `.claude/settings.json` in an editor; the surface may keep allowing them | a session starts and compacts with no message |

**What rollback does not undo:** a project that took 0.23.0 and accepted the
entry keeps it until it declines it (`rig seeds decline
guard:next_plan_in_a_closed_session`). A project that goes back to 0.22.0
declines the entry first: 0.22.0's guard refuses every call while its
registry holds a kind it does not know (`session_boundary`). A project set
up on 0.23.0 has an overlay of the rule, written at install, and an update
to seeds that no longer hold the rule stops while that overlay is there,
writing nothing and naming the two ways on: `rig seeds detach
a-new-unit-starts-in-a-new-session`, or declining it. A ledger line
that holds `boundary` stays in the ledger; 0.22.0's `rig sessions --check`
names it as a field it does not know. A marker in a clone's local log that
holds `closed` is read by 0.22.0 as any marker. A project that goes back to
0.22.0 also takes the guard's `PostCompact` group out of its settings by
hand: 0.22.0's update adds `PreCompact` again and leaves `PostCompact`
where it is, and in personal mode it builds a surface that does not allow
that event, so the guard would refuse every call while the settings hold it.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P6 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
