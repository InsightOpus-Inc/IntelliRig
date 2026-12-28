# Rulings: what the owner decided, in their own words

Status: implemented in `core/intellirig/rulings.py` (H-16).

An agent that has to ask a question the owner already answered costs the
owner the answer twice, and an answer remembered only in a transcript
reaches no later session. The rulings store holds every decision the owner
makes, in the words they typed, with proof that they typed them.

## The store

`rig/records/rulings.json` (config `paths.rulings`), append-only:

    {"_about": "...", "rulings": [...], "questions": [...]}

A ruling holds:

| field | |
|---|---|
| `id` | lower case letters, digits and `. _ : -`; unique |
| `question` | what it answers |
| `words` | the owner's exact words; also kept as `ruling`, the field older readers use |
| `at` | the time of the turn the words were typed in, UTC to the second |
| `date` | the day of `at` |
| `by` | the git identity of whoever recorded it; on a role's ruling, the reviewer's GitHub login |
| `proof` | `transcript`, `unproven` where no transcript could be read, or `github-review` for a role's ruling imported by `rig roles --record` (`spec/roles.md`) |
| `proof_detail` | where the proof was found, or why there was none |
| `closes` | optional: an open question's id, or a deferral's `consent=` id |
| `supersedes` | optional: the id of the ruling this one replaces |
| `standing` | optional: true for a ruling that binds every later plan |
| `claims`, `evidence` | optional: for a dispute between sources. The store keeps them when a row holds them; no flag of `rig rule` writes them (D-H-28-10) |
| `role`, `pull_request`, `commit`, `paths`, `paths_sha256` | only on a role's ruling: the role, and what its holder approved (`spec/roles.md`) |

An open question holds `id`, `question`, `asked` and `by`. It is open until
a ruling in force `closes` it.

The rows a tool writes on the owner's behalf from a command they ran (a seed
rule retired by adoption, `forgotten:<slug>`) keep the older form
`{id, date, ruling, by}`, with no words to prove.

## Contract

1. **A ruling is in the owner's words.** `rig rule` checks the words against
   the project's session transcripts as `rig approve` does: one user turn,
   timestamped `at`, never an assistant turn, a tool result or an injected
   record. Words found elsewhere, or not at that time, are refused and
   nothing is written. A message sent while the agent was working is kept
   as a queued record and never as the person's turn, so it cannot be
   proven; the transcript reader names it in one sentence, for `rig rule`,
   for the session guard's check of a plan's approval and for
   `acceptance_table --settle`, and says to send the words again as an
   ordinary message (H-39; D-H-16-1 is the limit itself, still open). Where
   the project has no transcripts on this machine
   the ruling is recorded `unproven`. `rig rule --list` marks it so and
   `--show` prints its `proof`; the memory index, which lists the standing
   rulings, does not mark it (D-H-28-2).
2. **A ruling is never edited or removed.** A later ruling `supersedes` it.
   The superseded ruling stays in the store and leaves every listing of
   rulings in force.
3. **A ruling can close a deferral.** A deferral `blocked_by:consent=ID` is
   called by a ruling in force whose id contains `ID` or whose `closes` is
   `ID`, dated on or after the deferral.
4. **A decision note explains, the store decides.** A note under
   `docs/records/decisions/` names the rulings it explains in frontmatter
   `rulings: [id, ...]`. `rig memory --check` fails on a note naming an id
   the store lacks.
5. **Every session sees them.** Open questions and standing rulings are
   written into the memory index (`spec/memory.md`), which every session
   loads.
6. **A test is quarantined only by a person's words** (H-20). An entry in
   `rig/records/quarantine.json` (config `paths.quarantine`) names the test,
   the reason, who decided and the ruling, recorded with `rig rule`, that
   holds their words. The gates and the status page show a quarantined test
   under its quarantine, never as a plain pass, and an entry whose ruling is
   not in the store is shown as having none (`core/intellirig/test_runs.py`).

## Commands

    rig rule <id> --question "..." --words "..." --at 2026-12-08T19:03:24Z [--closes Q] [--supersedes R] [--standing]
    rig rule --ask <id> "<question>"
    rig rule --list                # open questions, standing rulings, the newest rulings
    rig rule --show <id>
