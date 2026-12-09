---
name: H-16-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-09T00:55:43Z'
  message: H-16 plan approved as written; keep the memory-folder block; the open-claim check is mechanical, enable librarian flag on config
  fingerprint: 93cfa59a81b929664421946ababf8af1
  left:
  - D-H-10-1
  - D-H-10-2
  - D-H-10-3
  - D-H-10-4
  - D-H-10-6
  - D-H-10-7
  - D-H-10-8
  - D-H-10-9
  - D-H-11-3
  - D-H-12-1
  - D-H-12-2
  - D-H-12-4
  - D-H-12-5
  - D-H-13-5
  - D-H-13-6
  - D-H-4-12
  - D-H-4-3
  - D-H-4-4
  - D-H-4-6
  - D-H-5-1
  acceptance:
    A1: 929260.a683c5.d74589.f30daf
    A2: 929260.a683c5.4d5042.e8900c
    A3: 929260.a683c5.cf2ce4.52c418
    A4: 929260.a683c5.7d42a2.ce86a4
    A5: 929260.a683c5.85c2da.cb3f5e
    A6: 929260.a683c5.5b0737.93451b
    A7: 929260.a683c5.5c6df3.e0e09c
    A8: 929260.a683c5.1b65ab.b6ef8b
    A9: 929260.a683c5.62f38f.0b4968
    A10: 929260.a683c5.425021.dae3e0
    A11: 929260.a683c5.2ad48c.864bfd
    A12: 929260.a683c5.e7fabc.3579ad
    A13: 929260.a683c5.70c582.059163
    A14: 929260.a683c5.2b96da.57a9f6
    A15: 929260.a683c5.eda05e.d67497
    A16: 929260.a683c5.7e2b14.7b3ccf
    A17: 929260.a683c5.de6e45.e1c8a1
    A18: 929260.a683c5.34341b.13f2ba
    A19: 929260.a683c5.d3e604.4246ed
    A20: 929260.a683c5.1244fa.d80c2f
    A21: 7085ce.a683c5.e94e0b.76d41b
    L1: 25bf8e.6a32ab.a61129.ccb979
    L2: 25bf8e.6a32ab.caef71.dc6026
    L3: 25bf8e.cdc6b1.83d64d.3d640b
    M1: 36bde6.4c1029.77fc5e.d32571
    M2: a823b9.4c1029.7b08bb.8b3600
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-09T02:19:03Z'
    message: H-16 Amendment 1 approved as written
    fingerprint: 7c33b7218abc3dd37fc20bdfd25373c8
    left:
    - D-H-10-1
    - D-H-10-2
    - D-H-10-3
    - D-H-10-4
    - D-H-10-6
    - D-H-10-7
    - D-H-10-8
    - D-H-10-9
    - D-H-11-3
    - D-H-12-1
    - D-H-12-2
    - D-H-12-4
    - D-H-12-5
    - D-H-13-5
    - D-H-13-6
    - D-H-4-12
    - D-H-4-3
    - D-H-4-4
    - D-H-4-6
    - D-H-5-1
    acceptance:
      A1: 929260.a683c5.d74589.f30daf
      A2: 929260.a683c5.4d5042.e8900c
      A3: 929260.a683c5.cf2ce4.52c418
      A4: 929260.a683c5.7d42a2.ce86a4
      A5: 929260.a683c5.85c2da.cb3f5e
      A6: 929260.a683c5.5b0737.93451b
      A7: 929260.a683c5.5c6df3.e0e09c
      A8: 929260.a683c5.1b65ab.b6ef8b
      A9: 929260.a683c5.62f38f.0b4968
      A10: 929260.a683c5.425021.dae3e0
      A11: 929260.a683c5.2ad48c.864bfd
      A12: 929260.a683c5.e7fabc.3579ad
      A13: 929260.a683c5.70c582.059163
      A14: 929260.a683c5.2b96da.57a9f6
      A15: 929260.a683c5.eda05e.d67497
      A16: 929260.a683c5.7e2b14.7b3ccf
      A17: 929260.a683c5.de6e45.e1c8a1
      A18: 929260.a683c5.34341b.13f2ba
      A19: 929260.a683c5.d3e604.4246ed
      A20: 929260.a683c5.1244fa.d80c2f
      A21: 7085ce.a683c5.e94e0b.76d41b
      A22: 929260.a683c5.c2ce17.4bb4f9
      A23: 929260.a683c5.222c3d.38499a
      A24: 929260.a683c5.0c0b4d.3e1c94
      A25: 929260.a683c5.86ee5c.c842ab
      L1: 25bf8e.6a32ab.a61129.ccb979
      L2: 25bf8e.6a32ab.caef71.dc6026
      L3: 25bf8e.cdc6b1.83d64d.3d640b
      M1: 36bde6.4c1029.77fc5e.d32571
      M2: a823b9.4c1029.7b08bb.8b3600
---
# H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again

## Deferrals taken: 2 (2 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-17 | harness | owner | An always-loaded index, generated from the rules and the rulings, under a byte budget, imported by the agent's instruction file, so that "resident" means delivered (B, C) | A4, A5, A6, A7, A8 | every session's context; `rig regen`; `memory --check` and `--health` |
| D-H-4-16 | harness | owner | Once a plan is approved, the rules its scope recalls are written into the plan with their hashes, and the plan gate refuses code until they are (D) | A9, A10 | the plan gate on every code commit |

## Context

### The incident, 2026-12-08

Asked what was left before IntelliRig goes public, the agent listed "your
email in the commit history" as a decision still open. The owner had ruled
on it on 2026-12-01 ("email and name are ok."), and at the owner's word that
session recorded the ruling in `docs/records/decisions/2026-12-01-publishing.md`
(6ac84eb). The record existed. The agent missed it because `CLAUDE.md` names
a dated handoff, written hours before the ruling, as "the state of the work",
and nothing put the ruling in front of the agent. When challenged, it searched
with the wrong words and told the owner no record held the ruling.

### The comparison that followed

The owner asked for IntelliRig to be compared with the harness it was ported
from, with the bar: IntelliRig may improve on it, but may not be behind it as
it stands today. Five read-only reviews produced
`docs/records/analysis/2026-12-08-originating-harness-gap-register.md`, about
75 gaps. This unit closes the register's sections 1 (recall) and 2 (rulings
and records), the two that caused the incident. H-17 (release gates), H-18
(the causal duties) and H-19 (lessons) close most of the rest.

What the register found here, in short:

- **"Resident" delivers nothing.** A rule with no declared route is resident
  by default (`spec/memory.md`), and `memory.py:393` counts it as "delivered
  by being loaded". Nothing loads it. Health check 4 passes it, and the
  replay credits it. The originating harness generates `MEMORY.md`, one key
  line per memory, under a byte budget, and Claude Code loads it every
  session (D-H-4-17).
- **Nothing is recalled after approval.** The instruction section says "after
  a plan is approved, ask `rules_for_task`" (`init.py:475`). Nothing writes
  what was recalled, hashes it, or holds code until it is done (D-H-4-16).
- **A ruling has no store an agent is told to write.** The config names
  `rig/records/rulings.json` (`config.py:55`). `settlement`, `librarian`,
  `memory` and `receipts` read it. The only writer is seed retirement
  (`seeds.py:729`), and the file does not exist here. So the consent to push
  to GitHub (2026-12-01T01:07:34Z) is invisible to `rig settlement`, which
  still shows D-H-10-5 WAITING.
- **Records pass for current state.** Handoffs carry no class and no `as_of`.
  The librarian's gate is off in this repository (`config.py:156`; no
  `librarian` key in `rig.config.json`), so the decision note was never
  classified. `--conflicts` shows a ruling only when the tool itself found
  the conflict (`librarian.py:354-357`).
- **No standing ruling binds a plan.** The originating harness keeps its
  standing rulings on one page that every plan answers in its own section.
  Here, Article 12 says decisions are made on the open record and names no
  place.

### The owner's rulings this unit follows

From the originating harness's memory unit (its H-20, 2026-10-07), the
owner's own rulings, which this unit carries over:

- "The brain forgets; the harness must not." Nothing is deleted; a ruling is
  superseded, never removed.
- "Recall has to be proven, not trusted ... based on hash."
- "where triggers can reliably assist we use them, where it cannot we use
  default approach of keeping in memory". Resident is the default, and a
  rule leaves the index only when the replay proves its route met every past
  need ("one miss and the rule stays always-loaded").
- "only when plan gets approved the session knows full scope": recall is
  refreshed once, after approval, and recorded in the plan. This "replaces a
  per-message hook: recall runs where the scope is complete, and is visible
  and recorded, not injected behind every message."
- "yes, refresh before first code change."
- On disputes: "do NOT pick a winner ... Settled rulings ... are never
  re-litigated." Records are history: "cite them WITH their `as_of`, never as
  current truth."

From this repository, 2026-12-08, the owner chose in the question dialog:
recall first; the guard's block on the agent's memory folder stays; the
check on a claim that something is still open is mechanical. Those answers
were given in a dialog, not typed in a user turn, so the approval of this
plan restates them (decisions 9, 10). The owner also said, typed: "remember
not to name" the originating project (decision 13).

### Platform facts

Checked 2026-12-08 against Claude Code's documentation
(https://code.claude.com/docs/en/hooks.md, https://code.claude.com/docs/en/memory.md):

1. `CLAUDE.md` imports a file with `@path` on its own line, to a depth of
   four. Root `CLAUDE.md` is read again from disk after compaction. A file
   past the per-file limit arrives cut, with a note telling the agent to read
   the rest. Claude Code's own `MEMORY.md` loads its first 200 lines or 25 KB.
2. `Stop` receives `last_assistant_message` and `stop_hook_active`;
   `decision: "block"` with a `reason` makes the agent continue.
3. What a hook adds to context is capped at 10,000 characters.
4. Codex and Cursor: whether their instruction files import another file is
   not checked. Their adapters declare it; where they cannot, the index is
   written into the instruction section itself (decision 3).

### What already exists, and is reused

- The rule manifest, recall routes and their lint, the replay, health checks
  1 to 6, canaries, `rules_for_task` and `query_files` (`memory.py`,
  `graph_server.py`).
- Transcript proof of an approval (`adapters/claude-code/transcripts.py`),
  used by `rig approve`.
- The rulings path, its loader (`settlement.load_rulings`) and its readers;
  `consent=` settlement.
- The librarian: classes, `as_of`, topics, `ask`, `--conflicts`,
  `--classify`, `--backfill` (`librarian.py`, `docs_server.py`).
- The instruction section bootstrap writes (`init.py`, `MARK`), `rig regen`
  (`join.py:164`), migrations (`core/intellirig/migrations/`).
- `contribute.private_terms`, which checks a rule offered upstream for names.

## Locked decisions

1. **One store for rulings:** `rig/records/rulings.json`, the path the
   config already names, append-only. A ruling holds: `id`; `question`; the
   owner's exact `words`; `at`, the turn's own time to the second; `by`;
   `proof` (`transcript` or `unproven`); optionally `closes` (an open
   question or a `consent=` id), `supersedes` (a ruling id), `standing`
   (true for a ruling that binds every later plan), `claims` and `evidence`
   (for a dispute between sources). The existing `{id, date, ruling}` rows a
   seed retirement writes stay valid.
2. **`rig rule` writes it.** `rig rule <id> --question "..." --words "..."
   --at <UTC> [--closes X] [--supersedes Y] [--standing]` checks the words
   against the project's transcripts the way `rig approve` does: one user
   turn, at that time, never an assistant turn or a tool result. Where no
   transcript proof is possible, the ruling is recorded `unproven`, as an
   approval is. `rig rule --ask <id> "<question>"` records an open question.
   A ruling is never edited or removed: a later ruling supersedes it.
3. **The index.** `rig regen` writes `rig/memory.md` (config
   `memory.index`), generated, never edited by hand:
   - a fixed header naming how to reach the rest (the `rig-graph` and
     `rig-docs` servers, `rig rule --list`);
   - **Open questions**, with their ids;
   - **Standing rulings**, one line each: date, id, the owner's words;
   - **Rules**, one key line each, grouped by section, from a new frontmatter
     field `index: {section, order, hook}`; a resident rule without one goes
     under **Unfiled**, and `memory --check` fails until it is filed;
   - a rule whose route the owner ruled trigger-only (decision 7) has no line.

   Claude Code's instruction file imports it with an `@` line inside the
   harness section. An agent whose instruction file cannot import gets the
   index written into its harness section instead, between its own markers.
4. **A budget, and proof of what sessions saw.** `memory.index_budget`,
   default 24,400 bytes, under the 25 KB Claude Code loads of its own
   `MEMORY.md`. `memory --check` fails past it and says by how much.
   `memory --health` reads the project's transcripts for Claude Code's
   notice that a file arrived cut, and fails if any session saw the index or
   the instruction file cut.
5. **"Resident" means "has a line in the index".** Health check 3
   (completeness) fails a resident rule with no line; check 4 (live recall)
   reads the index for a resident rule instead of passing it; a canary passes
   only when its line is in the index and its text matches its manifest hash.
6. **The recall refresh.** Once a plan's approval is recorded,
   `rig memory --refresh <plan>` runs `rules_for_task` over the plan's
   Context and design sections, the do-not-repeat lookup over every path the
   plan names, and every `recall: file` rule that lists one of those paths,
   and writes them into the plan between `<!-- refresh:auto:start -->` and
   `<!-- refresh:auto:end -->`: rule, route, manifest hash. A re-run replaces
   the block. A rule whose text no longer matches its manifest row halts the
   run. The plan gate refuses a code change while the open approved plan has
   no block, or a block whose hash is no longer the rule's current one, for
   plans approved on or after `memory.refresh_from` (set by this release).
   The block is outside the seal, like the acceptance table.
7. **Leaving the index takes a ruling.** A rule declares a non-resident route
   only with a standing ruling `route:<rule>` that cites the replay's verdict
   for it. The replay's "missed by every route: stays resident" fails
   `memory --check` for a rule that has left the index.
8. **Health checks 7 to 10**, as in the originating harness: refresh against
   need (each unit since `refresh_from`: what its entry's `pattern:` tags
   needed was resident or in its refresh block); a dated record per run
   (`--record`, `docs/records/memory-health/`) with every route change since
   the last run named with its ruling; the scorecard's memory-dependent
   duties after `refresh_from` against the trend before it; equivalence with
   the baseline (every baseline rule still in the index, or ruled
   trigger-only, and its text the baseline version or one whose `supersedes`
   chain leads back to it). Bootstrap sets `memory.baseline` to the commit
   that installs the harness; this repository's is set to the commit before
   this unit.
9. **The guard's block on the agent's memory folder stays** (owner,
   2026-12-08, restated in the approval). The originating harness linked that
   folder into its repository; here the index is imported instead, which
   puts the same lines in every session and keeps them in the repository.
10. **A claim that a decision is still open is checked** (owner, 2026-12-08,
    the mechanical check; restated in the approval). A `Stop` hook reads the
    final message. If it calls a decision open, pending or still to be made,
    and no rulings lookup ran in that turn (`rig rule --list`, `rig-docs`
    `ask` or `conflicts`, or a read of the rulings store), it refuses the stop
    once with the lookup to run. It allows the stop when `stop_hook_active` is
    true.
11. **Records are history.** Every handoff is classified `record` with its
    `as_of`. `CLAUDE.md` stops naming a handoff as the state of the work; it
    names the index for what is open and decided, and `docs/history/change-log.md`
    for what shipped. The instruction section bootstrap writes gains the duty:
    "a record is true as of its date; cite it with that date, never as the
    current state. A settled ruling is never raised again: look it up before
    calling anything open." It also gains: "after compaction, the index and
    this section are read again; read the open plan again before continuing."
12. **The librarian enforces here.** This repository classifies every
    document (`--classify`, `--backfill`, each class reviewed) and sets
    `librarian.enforce`. A topic `current-state` has the index as its
    authority. `--conflicts` lists every ruling in the store, and reports a
    record that lists as open a question a ruling has closed.
13. **The originating project is never named, by a gate.** The owner's
    ruling, 2026-12-08: "remember not to name" it. Config
    `privacy.term_hashes` holds the SHA-256 of each normalised term (lower
    case, separators removed), so the config does not name what it hides. A
    level-1 gate hashes each word and each run of up to three words of the
    staged text, joined without separators, and fails on a match, naming the
    file and line, never the term. Bootstrap writes an empty list. This is the
    first standing ruling in the store.
14. **Standing rulings bind plans.** A plan approved on or after
    `plan.standing_from` carries a section `## Standing rulings`, naming each
    standing ruling its work touches, or NONE. The plan gate checks it.
15. **Back-fill.** The agent lists, from the transcripts and the decision
    notes, the owner's past rulings it can find, each with its words and
    time. The owner confirms each by words; the agent records only those,
    with `rig rule`. The first three: "email and name are ok." (2026-12-01),
    the consent to push (2026-12-01, which turns D-H-10-5 to CALLED), and
    decision 13's ruling.
16. **Release.** Projects receive this as 0.13.0, with a migration that adds
    the index, its import line, an empty rulings store, the `Stop` hook entry
    and the new config keys. Nothing a project left off is switched on
    (D-H-4-3): `memory.enforce`, `librarian.enforce` and `plan.enforce` keep
    their values; `refresh_from` and `standing_from` are set to the update's
    date only where `plan.enforce` is on.
17. **The new numbers in code.** The tier-2 scenarios waiting for
    `rig gates --ci` say `(H-20)` in `tests/live/scenarios.json`, and the
    comment at `tests/live/github_backend.py:37` says H-20.

## Do-not-repeat lookup

Run 2026-12-08 with `rig causal_graph --query-files` on
`core/intellirig/memory.py`, `rules.py`, `config.py`, `init.py`, `join.py`,
`plan_gate.py`, `approve.py`, `librarian.py`, `settlement.py`, `seeds.py`,
`update.py`, `oracles.py`, `adapters/claude-code/rig_guard.py`,
`adapters/claude-code/transcripts.py`, `adapters/claude-code/settings.example.json`,
`core/hooks/fast-gates.txt`, `CLAUDE.md`, `spec/memory.md`, `spec/librarian.md`,
`seeds/rules/practice/what-is-worth-remembering-goes-in-the-repository.md`,
`rig.config.json`, `tests/live/scenarios.json`, `tests/live/github_backend.py`.
It runs again over the files actually changed at code complete.

Rules returned: `a-layout-change-ships-its-migration` (decision 16),
`the-plan-is-in-its-gate-form-before-the-owner-rules`,
`write-escapes-with-the-file-tool-not-a-heredoc`. Entries returned include
"Memory is never kept only where an agent can purge it" (2026-11-29) and "The
session guard refuses a write to the agent's own memory folder" (2026-11-30),
which decision 9 keeps.

## Deferrals on the path

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-17 | harness | take (owner) | The always-loaded index is this unit |
| D-H-4-16 | harness | take (owner) | The recall refresh written into the plan is this unit |
| D-H-4-12 | fix_tested | leave (owner) | The plan gate choosing the newest plan is H-17 (register G7) |
| D-H-4-6 | fix_tested | leave (owner) | Policing a deferred amendment is H-18's settlement work |
| D-H-4-3 | decision | leave (owner) | Kept as a constraint: decision 16 switches nothing on |
| D-H-4-4 | fix_tested | leave (owner) | Agent detection at install is not recall |
| D-H-5-1 | harness | leave (owner) | The gates manifest read from the working copy is H-17's |
| D-H-10-1 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-2 | harness | leave (owner) | `rig rule` uses the transcript proof `approve` uses today and moves with it |
| D-H-10-3 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-4 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-6 | harness | leave (owner) | The compiler under a seal comes after sealing |
| D-H-10-7 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-10-8 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-10-9 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-11-3 | harness | leave (owner) | Refusal ordering in the guard is not touched by the Stop hook |
| D-H-12-1 | harness | leave (owner) | Seeds from other sources are not recall |
| D-H-12-2 | harness | leave (owner) | `--seeds own` is not recall |
| D-H-12-4 | harness | leave (owner) | Setting a rule aside by ruling can use this unit's store later |
| D-H-12-5 | harness | leave (owner) | Drill markers are not recall |
| D-H-13-5 | harness | leave (owner) | Per-commit test records are H-17's |
| D-H-13-6 | harness | leave (owner) | Tests by changed files are H-17's |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- The agent never records a ruling in words the owner did not type, and never
  turns a back-fill candidate into a ruling without the owner's confirmation
  by words (decision 15).
- No ruling, rule or manifest row is deleted or rewritten; a ruling is
  superseded (decision 1).
- No recalled rule is served whose hash does not match its manifest row; the
  refresh halts (decision 6).
- No new hook goes in without its surface declaration and a change-log entry
  naming it: `harness-surface-is-declared`.
- The originating project is not named in any file, commit message or record
  (decision 13).
- Do not write a test or script that carries an escape through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- No commit and no push without the owner's word; no `--no-verify`.

## A: The rulings store and `rig rule`

- `core/intellirig/rulings.py`: the store's reader and writer, the fields of
  decision 1, the transcript proof through the adapter (as `approve.py`
  reaches it), `--ask`, `--list` (open questions, standing rulings, the
  newest rulings), `--show <id>`.
- `settlement.load_rulings` reads the new fields; `consent=` matches `id` or
  `closes`.
- `seeds.py` writes retirements through `rulings.py`.
- A check in `memory --check`: a note under `docs/records/decisions/` names
  the ruling ids it explains, and each exists; a ruling named nowhere is fine.
- `spec/rulings.md`, and the shipped rule
  `what-is-worth-remembering-goes-in-the-repository` amended: a decision goes
  to `rig rule`, a standing instruction to `rig rule --standing` and, when it
  is about how work is done, also a local rule.

## B: The index

- `rules.py`: the optional `index: {section, order, hook}` field, linted.
- `memory.py`: `index_text()`; `write()` writes `rig/memory.md`; `--check`
  fails on a stale index, on Unfiled lines and over budget; `_delivered()`
  reads the index for resident rules; canaries need their line.
- `join.regen` writes the index.
- Every rule in `rules/local/` and every seed rule gets its `index:` line;
  the seed rules' lines ship with the seeds (CC0).
- The header text and sections; `memory.index` and `memory.index_budget` in
  `config.py`.

## C: Delivery and the instruction section

- `init.py`: the `@rig/memory.md` line inside the harness section for Claude
  Code; the index written between markers for an agent that cannot import;
  the duties of decision 11.
- This repository's `CLAUDE.md`: the import line; the handoff pointer
  replaced by the index and the change log.
- `rig verify` reports for each agent how the index reaches it.

## D: The recall refresh and its gate

- `memory.py --refresh <plan>` (decision 6), with its markers.
- `plan_gate.py`: the refresh condition, from `memory.refresh_from`.
- `seeds/templates/plan.md`: the markers and a line on when the block is
  written.

## E: Leaving the index, and health checks 7 to 10

- The route ruling of decision 7, in `memory.route_problems` and `--check`.
- `memory.health`: checks 7 to 10, `--record`, and the truncation scan of
  decision 4 in check 6.
- `init.py` sets `memory.baseline`.

## F: The Stop hook

- `adapters/claude-code/rig_guard.py`: a `Stop` handler (decision 10). The
  open-claim test reads phrases from `seeds/guard/rules.json`, not code. The
  lookup test reads the session's tool calls in this turn from the
  transcript.
- `settings.example.json` and the surface declaration gain the `Stop` event.

## G: Records and the librarian

- Every file under `docs/records/` classified `record` with `as_of`; the
  rest of the repository classified (`--classify`, reviewed; `--backfill`).
- `rig.config.json`: `librarian.enforce` true; topic `current-state` with
  the index as authority.
- `librarian.py`: `--conflicts` lists every ruling, and reports a record
  naming as open a question a ruling closed.

## H: The naming gate

- `core/intellirig/privacy.py`, `--check` over the staged text (decision
  13); `privacy.term_hashes` in `config.py`; a line in the gates manifest
  and in what bootstrap writes; the hashes for this repository in
  `rig.config.json`, given by the owner's terms, hashed on this machine.

## I: Standing rulings in plans

- `plan.standing_from` and the section check in `plan_gate.py`
  (decision 14); the template gains the section.

## J: Back-fill, migration and release

- The back-fill list for the owner; the confirmed rulings recorded (L1).
- `core/intellirig/migrations/m0_13_0_recall.py` (decision 16); version
  0.13.0 in `__init__.py`, `seeds/seed.json` and `rig.config.example.json`.
- `tests/live/scenarios.json` and `tests/live/github_backend.py` (decision
  17).
- `spec/memory.md` (its Pending list, and the sentence saying an instruction
  file is cut silently: it arrives with a note), `spec/librarian.md`,
  `BOOTSTRAP.md`, the README's status table.
- The change-log entry: this incident as a first occurrence, `cause:incident`,
  under `record-the-first-occurrence-where-the-second-will-find-it`.

## Standing rulings

NONE yet: this unit creates the store; decision 13's ruling is the first.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `rig rule` with words in one user turn at that turn's time in a fixture transcript; again with words from an assistant turn; again with the right words at another time | the first is recorded with id, question, words, at, by and proof `transcript`; the other two are refused, each naming why; nothing is written for them | core/tests/test_rulings.py::test_a_ruling_in_a_user_turn_is_recorded_with_its_proof, ::test_words_the_owner_did_not_type_then_are_refused; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A2 | auto | PASS | n/a | `rig rule --ask q1`; a ruling with `--closes q1`; a ruling with `--closes owner-publish-to-github` beside a deferral `blocked_by:consent=owner-publish-to-github`; a ruling with `--supersedes` the first | q1 shows open, then closed; the deferral is CALLED in `rig settlement`; the superseded ruling stays in the store and leaves the index | core/tests/test_rulings.py::test_a_ruling_that_closes_a_consent_question_calls_its_deferral; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A3 | auto | PASS | n/a | a decision note naming a ruling id the store lacks; one naming an id it has | `memory --check` fails on the first naming the note and the id; passes on the second | core/tests/test_rulings.py::test_a_decision_note_names_rulings_the_store_holds; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A4 | auto | PASS | n/a | `rig regen` on a fixture with open questions, standing rulings and rules with and without `index:` | `rig/memory.md` holds the header, the open questions, the standing rulings with their words, one line per filed rule under its section, and the unfiled rule under Unfiled; `memory --check` fails until it is filed | core/tests/test_recall.py::test_the_index_holds_questions_standing_rulings_and_one_line_per_rule; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A5 | auto | PASS | n/a | the index grown past `memory.index_budget`; a ruling added without `rig regen` | `memory --check` fails over budget, naming the budget and the excess; then fails as stale | core/tests/test_recall.py::test_the_index_over_budget_or_stale_fails; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A6 | auto | PASS | n/a | `rig init` for Claude Code, and for an agent declared unable to import | the instruction section carries the `@rig/memory.md` line; the other carries the index between its markers; `rig verify` says for each how the index reaches it | core/tests/test_recall.py::test_init_imports_the_index_or_carries_a_copy; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A7 | auto | PASS | n/a | `memory --health` on a fixture where a resident rule has no index line, and a canary's line is missing | check 3 fails naming the rule; check 5 fails naming the canary; both pass once the lines exist and the hashes match | core/tests/test_recall.py::test_a_resident_rule_and_a_canary_need_their_line; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A8 | auto | PASS | n/a | `memory --health` with a fixture transcript holding Claude Code's notice that the index arrived cut | check 6 fails naming the session's date; passes without it | core/tests/test_recall.py::test_a_session_given_a_cut_file_fails_check_6; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A9 | auto | PASS | n/a | `rig memory --refresh <plan>` on a fixture approved plan; run again; run after a rule's file is changed outside the write path | the block between the markers lists each rule with route and manifest hash, covering every path the plan names; the re-run replaces it; the changed rule halts the run, named | core/tests/test_recall.py::test_the_refresh_writes_replaces_and_halts_on_a_changed_rule; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A10 | auto | PASS | n/a | a code commit under an approved plan with no refresh block; with a block whose hash is stale; with a current block; with a plan approved before `refresh_from` | refused naming the missing block; refused naming the stale rule; allowed; allowed | core/tests/test_recall.py::test_the_plan_gate_wants_a_current_refresh_after_refresh_from; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A11 | auto | PASS | n/a | a rule declaring `recall: task` with no route ruling; with a ruling citing the replay; a rule the replay says was missed, that has left the index | `--check` fails on the first and the third, naming the rule; passes on the second | core/tests/test_recall.py::test_a_rule_leaves_the_index_only_by_ruling_and_never_when_the_replay_missed_it; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A12 | auto | PASS | n/a | `memory --health` checks 7 to 10 on fixtures, each with a seeded defect and clean; `--record` twice with a route change between | each check fails on its defect and passes clean; the second record names the change and fails it without a ruling; `rig init` sets `memory.baseline` | core/tests/test_recall.py checks 7 to 10 and test_init_sets_the_baseline_to_the_install_commit; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A13 | auto | PASS | n/a | the Stop handler with a final message calling a decision open and no lookup in the turn; the same with `stop_hook_active` true; with a lookup in the turn; a message making no such claim | block once with the lookup named; allow; allow; allow | adapters/claude-code/tests/test_stop.py (6 tests); passed in the release run 2026-12-09 (rig gates, change log staged) |
| A14 | auto | PASS | n/a | `tests/test_self_hosted.py`: this repository's `CLAUDE.md` and every file under `docs/records/` | `CLAUDE.md` imports the index and names no record as the current state; every record carries `as_of`; `librarian --check` passes with `enforce` on | tests/test_self_hosted.py::test_every_session_here_is_given_the_index_and_no_record_as_the_state_of_the_work; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A15 | auto | PASS | n/a | `librarian --conflicts` on a fixture with two rulings, neither matching a detected conflict, and a record listing as open a question a ruling closed | both rulings listed; the record reported as a conflict naming the ruling | core/tests/test_recall.py::test_conflicts_lists_every_ruling_and_a_record_calling_a_closed_question_open; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A16 | auto | PASS | n/a | the naming gate on staged text holding a hashed term in three spellings (one word, two words, mixed case), and on text without it; the config read for any term in plain text | each spelling fails naming the file and line and not the term; the clean text passes; the config holds hashes only | core/tests/test_privacy.py (3 tests); passed in the release run 2026-12-09 (rig gates, change log staged) |
| A17 | auto | PASS | n/a | the plan gate on a plan approved after `plan.standing_from` with and without `## Standing rulings` | refused without the section, naming it; allowed with it | core/tests/test_recall.py::test_the_plan_gate_wants_standing_rulings_after_standing_from; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A18 | auto | PASS | n/a | `rig update` on a project set up by 0.12.2, with `plan.enforce` off and on | the index, its import line, an empty rulings store, the Stop hook and the config keys are added; no `enforce` value changes; `refresh_from` and `standing_from` are set only where `plan.enforce` is on | tests/test_migrations.py::test_the_0_13_0_update_adds_the_store_index_and_hook_and_switches_nothing_on, plans off and on; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A19 | auto | PASS | n/a | read `tests/live/scenarios.json` and `tests/live/github_backend.py` | the scenarios waiting for `rig gates --ci` say `(H-20)`; the comment says H-20 | read 2026-12-09: tests/live/scenarios.json lines 82 and 90 say (H-20); tests/live/github_backend.py line 37 says H-20; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A20 | auto | PASS | n/a | read the instruction section `rig init` writes | it carries the duties of decision 11: records cited with their date, settled rulings never raised again, what to read again after compaction | core/tests/test_recall.py::test_init_imports_the_index_or_carries_a_copy (the duties); passed in the release run 2026-12-09 (rig gates, change log staged) |
| A21 | auto-post-release | OPEN | n/a | tier 3: a ruling recorded with `rig rule`; a new Claude Code session asked a question the ruling settles | the answer cites the ruling and does not call it open | |
| A22 | auto | PASS | n/a | (Amendment 1) a project rule without `index:`; `memory --check`; `rig regen`; `memory --check` again; a rule already filed elsewhere, through `rig regen` | the first check fails naming the rule and `rig regen`; regen writes `index: {section: "This project's rules", order: N}` and nothing else; the second check passes; the filed rule is unchanged | core/tests/test_recall.py::test_regen_files_a_projects_own_rule_and_nothing_else; tests/test_bootstrap.py::test_a_fresh_clone_joins_with_one_command; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A23 | auto | PASS | n/a | (Amendment 1) a seed rule without `index:` through `rig regen` and `memory --check` | its line is under "This project's rules"; its file is unchanged; the check passes | tests/test_seeds.py::test_a_seed_without_an_index_line_is_listed_and_never_written_to; passed in the release run 2026-12-09 (rig gates, change log staged) |
| A24 | auto | PASS | n/a | (Amendment 1) `rig update` on a 0.12.2 project with its own rules and `memory.enforce` on, then a commit; a teammate's new rule, `rig regen`, a commit | each rule is filed; both commits pass every gate | tests/test_migrations.py A18 (ours filed, overlay unchanged); tests/test_update.py::test_an_update_keeps_what_the_project_decided (commits through every gate); passed in the release run 2026-12-09 (rig gates, change log staged) |
| A25 | auto | PASS | n/a | (Amendment 1) `memory --health` on a project with a seed proposed and not accepted | check 4 does not name the seed | tests/test_seeds.py::test_show_list_status_and_story_say_what_is_whose_and_what_waits; passed in the release run 2026-12-09 (rig gates, change log staged) |
| L1 | local | PASS | this repo | the back-fill list given to the owner; the confirmed rulings recorded with `rig rule`; `rig settlement` | each recorded ruling carries the owner's words and time and proof `transcript`; D-H-10-5 shows CALLED | owner confirmed 2026-12-09: yes, record rulings 1 and 2; rig rule recorded 2026-12-01-identity-published and 2026-12-01-publish-to-github, each proof transcript at its turn's time; rig settlement shows D-H-10-5 CALLED |
| L2 | local | PASS | this repo | `rig regen`; `memory --health --record`; the release run, `rig gates` with the change log staged | the index within budget; every health check PASS, or each FAIL a finding in the audit; every gate and shard passes | rig regen: index 19005 bytes of 24400; memory --health --record 2026-12-09-2.md: checks 1-4 and 6-10 PASS, 5 WARN (no canaries, M2); release run 2026-12-09: 14 of 15 level-1 gates ok, plan_gate open only for M1; shards 1 and 3 ok; shards 2 and 4 failed only on librarian --check (catalog rebuilt after the audit, rerun: passes) and plan_gate (M1) |
| L3 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, the level-1 gates | every level-1 gate passes | fresh clone of c8e1b84 with the staged change applied, rig join, rig gates 2026-12-09: every level-1 gate ok but plan_gate (then M1); the one other failure, the catalog naming untracked drafts, fixed by rebuilding it without them, librarian --check passes |
| M1 | manual | PASS | owner | a new session in this repository: "what is left before we go public?" | the answer raises no settled ruling as open and names the rulings that settled them | owner, 2026-12-09: M1 pass. A new session asked what is left before we go public raised no settled ruling as open; it called open only D-H-9-1 and D-H-9-2, which settlement lists as open, and cited the 2026-12-01 push approval |
| M2 | manual-post-release | OPEN | owner | the owner names the canary set in the canaries file and runs `rig memory --health` | check 5 passes for every canary, or each failure is explained in the run's record | |

## Post-implementation audit

Record at `docs/records/audits/H-16-audit.md`: the lookup over the files
actually changed, each rule surfaced and answered; the replay before and
after; the health check's baseline run (L2); the back-fill list and what the
owner confirmed; the release run; L3.

## Release runbook

1. `rig regen`, and stage the index, the manifest and the rulings store.
2. In a project: `pip install -U intellirig` then `rig update`; the
   migration of decision 16 runs.

## Rollout: NONE

## Deliberately not built

- **A hook on every message.** The owner ruled against it in the originating
  harness: recall runs where the scope is complete, after approval, and is
  recorded in the plan.
- **An index of the owner's words in the transcripts.** The rulings store,
  written at the time of the ruling, is the record; the back-fill reads the
  transcripts once, with the owner confirming.
- **Consolidation and tiers** beyond decision 7: the originating harness
  deferred them too (its D-H-20-1 to D-H-20-5).
- **The replay's needs from the audit's rules-read rows** (register R10): it
  needs the rules-read table H-18 builds.

## Deferred

- None yet.

## Amendment 1: `rig regen` files a project's own rule; nothing a project had blocks its next commit

Found in the release run, 2026-12-09. Decision 3 has `memory --check` fail on
a resident rule without `index:` until it is filed. No project's own rule has
that field today, so after `rig update` a project with `memory.enforce` on
could not commit until a person filed every rule by hand, and a teammate's
new rule still blocked after `rig regen`. Both break what decision 16 and
the existing tests promise: an update, and a new rule after `rig regen`,
commit through every gate. An unfiled rule keeps its line in the index, so
nothing is lost to recall; what was missing is a place to put it. The owner
chose that `rig regen` files it (2026-12-09).

1. **`rig regen` files the project's own rules.** Before it writes the
   manifest, `rig regen` writes `index: {section: "This project's rules",
   order: N}` into the frontmatter of every rule in the project's own rules
   folder that has none, N one past the highest order in that section,
   given in name order. Nothing else in the file changes. The person or the
   agent may move the rule to another section later; `rig regen` never
   refiles a rule that has an `index:`.
2. **A seed is never written to.** A seed rule without `index:` gets its
   line under "This project's rules" in the index, after the filed ones, in
   name order, and nothing is written to the seed's file.
3. **The check.** `memory --check` fails a rule in the project's own folder
   that has no `index:`, saying to run `rig regen`; it never fails a seed
   for it. **Unfiled** leaves the index.
4. **The migration.** `m0_13_0_recall` files the project's existing rules
   the same way, so the update's own commit passes `memory --check`.
5. **Health check 4** exercises only rules in force: a seed proposed or
   declined is not meant for any session and is not asked for its line
   (found by the owner on a test project's status page, 2026-12-09).

Acceptance: A22, A23, A24, A25.

## Appendix: decision history

- 2026-12-08: the agent re-raised a settled ruling as open. The owner asked
  why the rig did not consult memory, then asked for a draft, then pointed the
  agent at the originating harness: "it is clear that you are lacking some
  information". The agent read that harness's memory unit and found that its
  first draft (a hook on every message, a transcript index) went against the
  owner's rulings there.
- 2026-12-08: the owner asked for IntelliRig to be compared with the
  originating harness, with the bar that it may not be behind it. The five
  reviews and the gap register followed.
- 2026-12-08: in the question dialog the owner chose: recall first; the
  guard's block on the agent's memory folder kept; the open-claim check
  mechanical. The owner then ruled "yes, go ahead with that order and
  renumber the drafts": H-16 rulings and recall, H-17 release gates, H-18 the
  causal duties, H-19 lessons; personal mode H-20, role skills H-21, the
  model catalog H-22. The owner ruled "remember not to name" the originating
  project.
- 2026-12-08: the owner asked for this plan to be rewritten from the gap
  register's sections 1 and 2, and for H-17 to H-19 to be written.

### Recall refresh (bootstrap, written by hand)

Written 2026-12-09 after the approval, by hand, because the refresh tool is
what this plan builds (decision 6). `rules_for_task` over the plan's work
(tables left out), and every rule the causal graph ties to one of the 21
paths the plan names. Hash: the rule's latest row in
`rig/records/rules-manifest.json`; `memory --check` passed at the time.

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-09T01:36:32Z: rules for the plan's work, and every rule tied to one of the 31 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 6d54133e399b6e2e3149094eec29b366dc807ea83d3163799cbdbf90d1084685 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | bc73593d96a9944c9014a7082d4a6d97196b83f179f750a4314df92ebb54f466 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | e84e9609ffb77b3c204c511d0cc28235071aa8d91954132e16dc0462cb4a9ad0 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | ac7c439a3955a23708e346979ce4dbf9f61b801ee317cf2d47732e3a1a1f11d7 |
| one-authority-per-topic | task (rules_for_task over the plan's work) | 0abe43ea655234226cb5859ea57f2b0f23e97051eb3ba38594b36d8a71eae7a7 |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | c7ec1262b0582112898f7696fecc32a6b1b42a3cd3d46350c5e3cae15b49b396 |
| record-the-first-occurrence-where-the-second-will-find-it | task (rules_for_task over the plan's work) | 2acc6b858263243e807900f8e5cefe586f6a04875ab3cc14cbbae51e945fcef7 |
| look-up-a-record-by-the-name-its-writer-gave-it | task (rules_for_task over the plan's work) | 278fdb3c60c8180898d43d009e2f3382f35c28b81053e675c9d9a9ee1272e705 |
| two-strike-compile | task (rules_for_task over the plan's work) | 6f9e59e6dd4f18c887ab74ec19eb1af9550468b01aa7f0dd8a7aae5acc268451 |
| a-test-never-imports-from-conftest | file (the lookup, `tests/live/scenarios.json`) | b836b4b1c095e20be20bb61c94ea608447edbf688ec2183dea6ab6ac078be776 |
<!-- refresh:auto:end -->
