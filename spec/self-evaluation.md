# Self-evaluation: scorecard, oracles, receipts

Status: implemented in `core/intellirig/scorecard.py`, `core/intellirig/oracles.py` and
`core/intellirig/receipts.py`.

The pages and the ledger described further down are, in the same folder,
`status.py` (the status page), `story.py` with its page `story_page.html`
(the story page), the mark both pages carry, from `mark.py`, and
`sessions.py` (the sessions ledger).

A harness that is never measured drifts into ceremony. These three tools
measure it from its own record. Each answers a different question.

| Tool | Question | Output |
|---|---|---|
| Scorecard | Did this unit of work follow the harness, and is the harness working? | One row per unit, appended to a series, with a rendered record |
| Oracles | Where do two sources that must agree disagree? | Findings, each with a triage class and a deadline |
| Receipts | What does the whole record show about how the work was governed? | Counts at a commit, with one definition each |

## Contract

A variant may change the duties, the oracles and the figures. It keeps these.

1. **Scores are derived from committed artifacts, read at the unit's own
   commit.** A row is computed with `git show <commit>:<path>`, never from
   the working tree. Fixing something later does not change an earlier row.
2. **A bit is true, false or null.** Null means the duty did not apply or
   could not be measured here. It counts neither for nor against. An
   unmeasured duty never reads as a perfect one.
3. **The series is append-only.** A row is appended when its fingerprint
   differs from the unit's latest row. Rows are never rewritten or removed,
   so an earlier score stays beside the later one. See the rule
   `a-miss-stays-on-the-record`.
4. **Rendered records match their rows.** A commit gate fails when a record
   differs from the latest row for its unit. A score cannot be improved by
   editing the page.
5. **Scoring is run by hand.** A scheduled scorer fails silently. The owner
   or the agent runs it at the end of a unit.
6. **What is observed on one machine is marked and kept out of the
   fingerprint.** The run log is local. Bits and counts taken from it are
   labelled as observed where the unit was scored, so a machine without the
   log cannot rewrite a row.
7. **A sweep that only prints never writes.** `rig oracles`, alone or with
   `--json` or `--only`, reads. Recording first-seen dates is a separate
   step: `--record` does it, and so do `--open`, `--due` and
   `--acknowledge`, which count days from those dates.
8. **An oracle that crashes is a finding.** It is never a silent zero.
9. **A finding's clock starts when it is first seen and cannot be reset** by
   running the sweep again. A finding that disappears and returns is new.
10. **Acknowledging a finding needs a reason and does not remove it.** It
    stays in every sweep and only stops counting toward the deadline.
11. **Receipts are counts.** Nothing returns text from a record. A figure that
    cannot be measured is reported as not measured and left out of the score
    by name; it is never zero.

## Scorecard

A unit is one change-log entry. Its commit is the one that first added the
entry's title line to the change log.

```
python -m intellirig.scorecard --unit latest            print
python -m intellirig.scorecard --unit latest --write    append the row, render its record
python -m intellirig.scorecard --all --write            every entry since the baseline
python -m intellirig.scorecard --trend                  one line per unit
python -m intellirig.scorecard --check                  the gate
python -m intellirig.scorecard --unit latest --json     the row, for a program
```

`--unit` takes `latest`, an entry id, a date, or text from the title. The
series is `adherence.jsonl` in the scorecards folder (config
`paths.scorecards`), and each unit's record is a Markdown file beside it.

### A. Adherence

| Duty | Bits | Read from |
|---|---|---|
| `grammar` | `cause`, `pattern`, `files`, `deferred_ids`, one per required token | The entry; the causal graph before the unit's first commit |
| `two_strike` | Per struck rule: `rule_exists`, `entry_date_in_occurrences`, `edges_built`, `promotion_state` | The rule file and the graph at the commit |
| `plan` | `plan_cited`, `approval_recorded`, `required_sections`, `acceptance_well_formed`, `acceptance_settled`, `deferrals_picked_up` | The cited plan at the commit; the code in every commit of the unit, against the causal graph before its first |
| `gates` | `gates_ran_at_commit`, `release_checks_passed` | The local run log: the gate runs within `scorecard.gate_window_minutes` (10) of the commit |
| `generated` | `graph_regenerated`, `catalog_regenerated` | The files in the commit |
| `librarian` | `docs_classified`, `records_have_as_of`, `broken_links_not_up` | The document catalogue at the commit and its parent |
| `record` | `audit_present`, `lookup_complete`, `rules_read_answered` (H-18), `docs_swept` (H-20) | The audit record the entry cites, at the commit: its do-not-repeat lookup covers every file the entry names, and every rule it surfaced is answered. The first three are null before `grammar.lookup_from`, or with `audit:waived`. `docs_swept` is judged by the same function the release check uses: true for a whole documentation sweep, false for a missing or wrong one, null before `release.docs_sweep_from` or with `audit:waived`; it is scored whether or not the project runs `release_artifacts`. With `release.docs_cover` set, a changed file no document describes that the sweep does not answer makes it false (H-28; `spec/gates.md`, "The cover check") |

A unit's commits end with its own, the one that adds its entry: a unit
builds in several commits. Since H-17 a commit belongs to the unit its
subject names, wherever it falls in the history. A commit that names no unit
belongs to the next entry when it falls after the commit of the entry before
it, as every commit did before the unit check was on. The first entry in a
history has no window, so only the commits that name its unit join it. The duties about what the unit changed (`plan_cited`'s code, the
pickup duty, `pattern`) read all of them; the duties about what the closing
commit did (`generated`, `librarian`) read that commit.

`pattern` is expected only when a rule already implicates a file the unit
touched. Otherwise it is null.

The overall ratio is a trend line. Read the per-duty vector.

### B. Health

Gate runs, failures by check, failure rate and median seconds in the window
since the previous unit; the oracle counts as of now; rules at the strike
threshold and how many of them are still prose.

### C. Learning loop

Whether the lesson was costly (learned in production) or cheap (learned
before release), by cause class; the rules the entry struck; deferrals
declared, resolved and open; open deferrals whose files a later costly entry
touched; recurrence after the first strike for enforced rules and for
prose-only rules.

Each rule the entry struck is a row of `rules_struck`:

| Field | Holds |
|---|---|
| `strikes`, `recurrences_after_first` | Every dated strike on the rule, and that count less the first |
| `compiled` | The date of the commit that added the rule's file, renames followed; null when no commit shows it |
| `recurrences_after_compile` | Strikes dated after `compiled` that got through |
| `refused_after_compile` | Strikes dated after `compiled` that the rule's check refused (H-28): the rule file lists them under `refused`, each one of its `occurrences`. Nothing recurred on those days, so they are counted apart |

The last two are null when `compiled` is.

Compare the two recurrence figures with care. A prose-only rule has no
detector, so its recurrences are counted only when a person records one. That
figure is a floor.

### D. Map

Nodes and edges of the causal graph at the commit, connected components,
isolated nodes, and answerability: the share of code files in the commit that
already had recorded history.

## Oracles

```
python -m intellirig.oracles                    sweep and print
python -m intellirig.oracles --json             the findings, for a program
python -m intellirig.oracles --only ORACLE...   sweep with these oracles alone
python -m intellirig.oracles --open             unacknowledged findings and days left
python -m intellirig.oracles --record           stamp first-seen dates
python -m intellirig.oracles --due              exit 1 when a finding is past the deadline
python -m intellirig.oracles --acknowledge KEY --reason "..."
python -m intellirig.oracles --acks             the acknowledged findings and their reasons
```

`--acknowledge` with no key takes every finding past the deadline. The
deadline is `oracles.stale_after_days` (7) after a finding was first seen.

| Oracle | Compares | Triage |
|---|---|---|
| `generated_store_freshness` | Each generated store with a fresh build of its sources | AUTO |
| `prose_vs_data` | The strike count a rule's prose states with its `occurrences` | PROPOSE |
| `documented_examples_parse` | The grammar examples a document shows with what the grammar accepts | PROPOSE |
| `called_deferral_unsettled` | The settlement schedule with the open deferrals | PROPOSE |
| `rule_due_for_promotion` | A rule's strikes with what its enforcement records | ASK |
| `duty_vs_artifact` | Each scored unit's duties with the artifacts it left | PROPOSE |
| `missed_pickup` | The deferrals open on a closed unit's files with the rows its plan gave them, for units closed on or after `grammar.lookup_from` (H-18); and an open deferral whose text names a file a unit changed without listing it. A file is named by its whole path: `README.md` is not named by `adapters/README.md`. Whether a deferral was open when a unit closed is read by the log's order, oldest first, not by the day alone: one declared by a later entry of the unit's own day was not open then (H-40) | ASK; PROPOSE for the second |
| `command:<name>` | Whatever a project's own command compares | As configured |

A project adds its own comparisons in configuration. This is where a
product's oracles go, such as a registry in code against its documentation:

```json
"oracles": {
  "commands": [
    {"name": "routes-vs-docs", "cmd": "python tools/compare_routes.py", "triage": "PROPOSE"}
  ]
}
```

`rig init` holds a release on stale findings by writing the deadline among
the level-2 runs. A project set up by hand adds it under the same label,
which is what `rig update` compares before it offers the run:

```json
"release": {"level2": [{"label": "oracles due", "cmd": "python -m intellirig.oracles --due"}]}
```

The ledger of first-seen dates is local, like the run log. Acknowledgements
are a committed record.

## Receipts

```
python -m intellirig.receipts
python -m intellirig.receipts --as-of 2026-10-08
python -m intellirig.receipts --json
```

| Figure | Definition |
|---|---|
| changes | Commits reachable at the as-of commit |
| releases | Change-log entries dated on or before the as-of date |
| continuity | ISO weeks holding recorded work, over the weeks spanned since the first |
| plans | Plan files at the as-of commit |
| rulings | Rulings in the rulings store, each plan's approval and each amendment's ruling, dated on or before the as-of date |
| rules | Rule files at the as-of commit, by origin |
| mistakes | Every dated strike on a rule, by the rule's origin: `induced 2` is two failures the record caught and wrote a rule from |
| corrections | How many of those are on rules whose origin is in `receipts.correction_origins` (by default `ruled`): a count, not a percentage |
| discipline | Duty adherence over the last `receipts.discipline_window` (10) scored units |
| verification | Acceptance rows of a blocking kind recorded `PASS`, over all such rows but those reading `N/A` |
| integrity | Commits since the run log began that have a gate run within `receipts.integrity_window_minutes` (5) of them, before or after |
| score | The mean of the four percentages that could be measured |

These are the definitions the Judgment Compiler paper's receipts use, with
the project-specific constants moved to configuration.

## Differences from the originating harness

- A unit is a change-log entry, identified by its date and title. The
  original keyed rows by a numbered phase.
- Duties that were dated by the phase that introduced them are governed here
  by configuration: `grammar.adopted`, `compiler.promotion_adopted`,
  `plan.enforce`, `grammar.required_tokens`.
- Rules live in the repository, so the learning-loop figures are computed at
  the commit. In the original the rule corpus was unversioned and those
  figures were "as of now".
- The run-log duty is excluded from the fingerprint. The original was scored
  on one machine and did not need this.

## The status page

`rig status` writes one self-contained HTML page to the
reports folder, prints a summary, one line per fact, and the page's path,
and opens the page. Given any flag it opens the page only with `--open`:
`--no-open` writes it and opens nothing, and `--out <file>` writes it
somewhere else. The page's sections, in order:

| Section | Shows |
|---|---|
| Constitution | The articles, what holds each, and whether the text is ratified |
| Where each component fires | Each component at the stage of the work it fires at (plan, edit, commit, release, learn) |
| Gates | The last result of every gate on this machine |
| Enforcement switches | Six: `grammar.adopted`, `compiler.promotion_adopted`, `plan.enforce`, `memory.enforce`, `librarian.enforce`, `separation.enforce`. The others (`scripts.enforce`, `classification.enforce`, `tests.select`, `commit_msg`) are not listed there (D-H-28-6) |
| Plans | Every open plan, as awaiting approval, in progress or not closed |
| Sessions that closed a unit | Each session on this machine whose commit closed a plan (rule 9) |
| Rules | The rules and their strikes, and those due for promotion |
| Deferral ledger | The open deferrals, and the roadmap ideas |
| Oracle findings | What two records disagree on |
| Memory health | Each health check and its state |
| Setup on this machine | What `rig verify` finds in this clone |
| Declared surface | Each difference from the declared surface |
| Servers, Agents | The MCP servers and the agents installed |
| Leased enforcers | Each enforcer, its authority and its delegation |
| Bench | Who can rule on what |
| Roles | In a project that declares roles (H-25): each role's holders, paths and skill, its recorded rulings and the merged pull requests still owed one |
| What each model cost in judgment | A row per model (rule 8) |
| Recent changes | The newest change-log entries |

1. **It reads and reports.** It runs no gate and repairs nothing.
2. **Every state is a word as well as a colour.**
3. **Not measured is not a pass.** A gate with no run on this machine says so,
   and a section that could not be read is shown as unreadable and counted as
   a failure.
4. **It is never committed.** It describes one clone at one moment.
5. **A flaky or quarantined check is not a plain pass** (H-20). A check that
   passed only on its retry is shown as flaky, and a test in
   `rig/records/quarantine.json` is shown under its quarantine, with the
   reason and who decided.
6. **It says when the local layer is not in force** (H-20), from `rig
   verify`: a `core.hooksPath` that git uses and `rig join` did not set, with
   where it is set; managed settings that lock out project hooks
   (`allowManagedHooksOnly`); a clone where `rig join` has not run.
7. **In personal mode it says what is weaker** (H-20): the harness's files
   have no history, so a record changed after the fact is not caught, and the
   records live only in this clone. `rig scorecard`, `receipts`, `story`,
   `memory --replay` and `settlement` read the harness's history from git,
   which holds none of it there, so they say they need the harness committed
   rather than report an empty result.

8. **It says what each model cost in judgment** (H-26), a row per model from
   the sessions ledger, with the same figures as the story page.
9. **It says which sessions here closed a unit** (H-29), from the markers in
   this machine's local session log: the agent, the plans the session closed
   and when, the hook calls the guard has judged since its last commit, and
   its largest context and its compactions where the marker holds them. A
   session that has gone on in the same context gets one sentence among the
   choices and next steps, never among what needs a look: going on is the
   person's choice, and the verdict does not change. A local log that cannot
   be read is said in the section and fails nothing. The summary gains one
   line when a session here closed a unit.

`--json` prints the same facts for a program.

## The sessions ledger

Which model did the work is a fact about a commit, like its author (H-26).
`rig/records/sessions.jsonl` (config `paths.sessions`) holds one line per
agent session per commit: what the session did between the previous commit it
was recorded in and this one.

**How a line is made.** Every hook call the session guard receives appends
one line to `rig/reports/sessions.local.jsonl`, which is ignored and never
leaves the clone: the time, a hash of the session's id, the agent, the event,
the tool, the guard's decision and the rules that fired, and, where the
agent's hook input carries them, the model, the reasoning effort and the
agent's version. A row for a new plan the guard asked about names that plan's
path (H-29); it stays in this log. At a commit, after its checks pass, `rig gates` turns those
lines into one ledger line per session and stages the ledger into the commit.
In personal mode the ledger is the member's own file and nothing is staged.

**What a line holds.**

| Field | From |
|---|---|
| `from`, `to`, `parent` | The window the line covers and the commit it was written on |
| `agent`, `agent_version` | The hook input; Codex's version is from its session file |
| `models`, `calls` | Calls per model, and tool calls judged by the guard |
| `model_source` | `transcript`, `session-start`, `hook` or `unknown`: where the model's name came from |
| `refusals`, `asks` | The guard's denials by rule, and the calls it put to the person |
| `gate_failures` | Failing gate runs in the window, from the run log |
| tokens per model, `context_peak` | Claude Code's transcript and Codex's session file, when they hold them |
| `compactions`, `effort`, `start_model` | Claude Code's PostCompact and SessionStart hooks and its hook input. A compaction is counted when it has completed (0.23.0); a line written before that counted one that was about to start |
| `boundary` | `{"asked": n, "written": m}` (H-29): how often the guard put a new plan to the person in a session that had closed a unit, and how many of those plans exist when the line is written. Absent when nobody was asked |

A line holds no prompt, no path, no tool input and no session id. It names no
person: the commit that carries it names its author, as every commit does.

**A session that closed a unit** (H-29). A commit closes a plan when a log it
stages cites the plan and the committed log does not, which is the commit the
plan gate takes as closing it. At such a commit `rig gates` prints one line
after the ledger's: the plans the commit closes, and that the next unit starts
best in a new session, because the plan, the change log and the memory index
hold what it needs. Nothing is refused. Each session that got a line at that
commit has the plans put on its marker in the local log, with the time
(`closed`, `closed_at`), beside the largest context and the compactions the
session has had so far (`peak`, `compactions`). A later commit carries them
forward. A window that holds a `SessionStart` whose source is `clear` or
`startup` starts the marker afresh: the context that closed the unit is gone.
The marker is what the session guard reads before it asks about the next plan
(`adapters/claude-code/README.md`, the entry `next_plan_in_a_closed_session`)
and what `rig status` lists. When the guard asks, its log row names the plan
asked about; the ledger line counts it under `boundary` and holds no name. A
commit that stages no log, or a log with no new citation, closes nothing. In
personal mode no log is committed, so a closing commit is not seen there and
nothing is printed or marked (D-H-29-5).

**What is read from where.** For Claude Code the model and the tokens of each
call come from the session's transcript, each call counted once, and a call
that failed or reported no tokens is left out. The transcript's format is not
documented, so a field it does not hold is left out of the line, never
written as zero; with no transcript the model is the one SessionStart
reported, and with neither it is `unknown`.

For Codex they come from the session's own file, which each hook input names:
one usage record for each model response, counted once, with a record a forked
session copied from its parent left out (H-41, 0.25.8). Codex counts cached
tokens inside its input; the line counts them apart, and the parts add up to
Codex's total. A session's first window opens with the turn of its first
logged call, because the response that asked for that call comes before it.
Codex says the file's format may change: with no record to read, the line
holds the model each hook input names, with the tool calls per model and no
tokens. A subagent that calls no tool is named by no hook call, so its tokens
are not counted. The file also holds the conversation and account ids, and
neither is taken.

Cursor names the model in every hook input, so its lines count calls per
model and hold no tokens or context. Neither Codex's lines nor Cursor's hold
compactions. The code holds no price list: a dollar figure appears only where
a tier 3 run reported one.

**Its class.** The ledger is the institution's record of how its work was
done. A project that has adopted the classification template gives it the
bin `institution`.

**What it is not.** It is a record, not a proof. The local log and the
transcript are files in the clone, which the session that wrote them could
also edit, so the ledger holds for an agent that makes mistakes and not for
one that falsifies its own record (`spec/threat-model.md`, level L0). A
session that ran with the guard switched off, or before the guard was set
up, left no log and has no line.

```
rig sessions            print the ledger, one line per session
rig sessions --check    is every line well formed
```

Only a commit writes a line: `rig gates`, run by the commit hook, once its
checks have passed. The command reads.

**The scorecard** reads it: a unit's row names the models of the ledger
lines its commits carry, with their call counts, and `mixed` when more than
one made calls. A row written before the ledger existed names none and reads
as `unknown`.

## Pending

- The duty-artifact bit tied to an audit record that the surprise log was
  written.
- Session telemetry in card B (typed turns, follow-ups, tool errors,
  interruptions) and the receipts' turns, hours and words. These read an
  agent's session transcripts and belong to an adapter. The sessions ledger
  (H-26) records the model, the calls and the tokens; it does not record
  these.
- Tokens for Cursor, compactions for Codex and Cursor, tool and session
  durations, and what the agents' telemetry and team analytics report
  (D-H-26-3 to D-H-26-7).
- Oracles specific to a setup: two interpreters building the same store,
  acceptance fixtures that have rotted, a user-facing change shipped without
  its support content.
- An MCP server for these tools. The scorecard, the open findings and the
  receipts are available from the command line only.
- Convention lints as their own component.

## The story page

`rig status` shows the rig today. `rig story` shows it across its whole
record, on one page written for someone new to the project:

| Section | What it answers |
|---|---|
| Is it learning? | Mistakes recorded, rules written from them, and rules turned into checks, as running totals over time |
| How a mistake became a rule | One row per rule the project wrote itself: each occurrence, the rule, the check it owes or became, and how long it has been quiet |
| What is owed | Deferrals by category: open, settled, the oldest open one, the open total on each day, and every open deferral with its age |
| Units of work | Each scored unit and the share of its duties it kept |
| What each model cost in judgment | Per model (H-26): duties kept, what the guard and the gates caught, rework, the decisions a person made, and tokens last |
| What happened to one file | The changes, rules and deferrals that touch a chosen file |
| Who decided | Rulings by person |

A slider moves every section to any date on the record. The sentences at the
top are generated from the same facts as the charts.

The page reads committed records and runs nothing. A unit that was never
scored is listed as not measured. A rule's life is read from the git history
of every file it has had: its own file, or its seed and the project's overlay,
and any file of its name that was ever in the project's own rule folder, so a
rule the project learned and later moved to the seeds keeps its past (H-24).
It was written here when its oldest version's origin is not `adopted`, on
that version's day, and it became a check on the first day any version was
held by something other than prose, the day it was written if it was written
as a check. Dates are UTC.

A rule that became a check says what has happened since (H-28). A strike
dated after the check's day is one of two things: the mistake got through,
or the check refused the attempt and nothing went wrong. The rule file tells
them apart: its `refused` list names the strikes the check refused, each one
of its `occurrences`. The row's last step reads:

| Since the check | The row reads |
|---|---|
| no strike | "N days without a repeat" |
| strikes the check refused, and no other | "Tried N times since: refused each time" |
| a strike that got through | "Happened again after the check", from that day on |

A strike on the day of the check counts as before it. In the rule's row a
refused strike is drawn as a step of the check, "Tried again: the check
refused it", never as one more time the mistake happened, and it is not
counted when the next real occurrence is numbered; the page's totals of
recorded mistakes still count it. Under the row, when the sessions ledger
holds any, the page gives a second count from that other source: how often
the session guard refused under this rule in the recorded sessions that
ended on or after the check's day. When no rule with a check has had a strike get through, the
sentences at the top say that none of those mistakes has got past its check
since the check went in. The summary `rig story` prints uses the same words,
one line per rule that became a check.

The attempts a check refused after its day are one step, however many there
are (H-29). Where every strike since the check was refused, the last step
carries their dates: the one date, or the first and the last, and past two
attempts a list of every date behind "Every date". Where a strike also got
through, the refused attempts are one step of the check at the first
attempt's date, "The check refused N attempts", with the same dates, and each
strike that got through keeps its own step. The summary gives the same dates
on the rule's line.

When the sessions ledger counts any (`boundary`), the sentences at the top
gain one: "A session that had already closed a unit went to write the next
plan N times, and the person was asked each time; M written in that session",
counted up to the day shown. `rig story` prints the same sentence.

Under the learning chart a band per model shows which model worked on each
day, from the sessions ledger, with the releases and the rule changes on the
same axis. "What each model cost in judgment" gives, for each model and in
this order, each figure with its count and the window it covers:

1. adherence: duties met out of duties due, over the units the model worked
   on (a unit several models worked on counts toward each);
2. drift caught: the guard's refusals per 1,000 calls, by rule, and gate
   failures per commit;
3. rework: change-log entries with `cause:incident` among those units;
4. human decisions per accepted change: plan and amendment approvals,
   rulings, waivers recorded in commit messages, and the guard's asks;
5. tokens, last: tokens per accepted change with the share read from cache,
   the largest context and the compactions per unit, where the agent
   reported them; dollars only where a tier 3 run reported them.

A model with fewer than three units shows its figures marked "too few to
compare". A unit scored before the ledger existed counts under `unknown`. A
cheaper model is a saving only if the first four did not get worse.

`rig story --example` renders the same page over an invented year of work,
labelled as invented, so a newcomer can see what a long record looks like
before their own project has one. `--no-open` writes the page without
opening it, `--out <file>` writes it somewhere else, and `--json` prints
the facts and writes nothing.

