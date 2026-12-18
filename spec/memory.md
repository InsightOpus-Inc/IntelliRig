# Memory: the rule manifest and proven recall

Status: implemented in `core/intellirig/memory.py`. The gate reports only until a
project sets `memory.enforce`.

The rules are the harness's memory. Two things can go wrong with a memory
that nothing else in the harness catches: a rule can be lost or changed
without a record, and a rule can exist and never reach the session that
needed it. This component covers both.

## Contract

1. **Every version of every rule has a manifest row.** A row is
   `{slug, version, sha256, written_at, supersedes}`; a seed rule's row also
   holds `seed` and `overlay`, the seed it came from and the project's
   overlay of it. The hash is over the rule's text with line endings
   normalised, so a checkout on another platform hashes the same.
2. **The manifest is append-only.** An edit appends a version. A row of the
   committed manifest that is missing or altered fails the gate.
3. **A rule is never deleted silently.** A rule whose file is gone while the
   manifest knows it fails the gate, until a recorded ruling with the id
   `forgotten:<slug>` retires it. The retirement is then reported on every
   health check. Two absences are not a loss and fail nothing: a renamed
   rule's old name, which the rule lists under `formerly`
   (`rig seeds rename-local`), and a seed rule that left the import, which
   the seeds' lock accounts for.
4. **Every rule has a recall route.** Declared in frontmatter, or resident by
   default. A declared route that cannot deliver the rule fails the gate.
5. **Recall is proven by hash.** A delivered copy is accepted only when its
   hash is the one recorded when the rule was written.
6. **Past recall is judged against the past corpus.** The replay evaluates
   each route against the rules as they stood before the unit that needed
   them. A rule that did not exist yet is a birth and counts for no route.
7. **One miss keeps a rule resident.** A route is proven for a rule only when
   it reached every need on record.
8. **Nothing here moves a rule.** The health check and the replay are
   read-only. They are the evidence the owner rules from.

## Recall routes

```yaml
recall: always                     # resident: in what every session loads. The default.
recall: {file: [src/billing.py]}   # returned by the file lookup for these paths
recall: task                       # reached by ranking rules for the described work
recall: {mechanism: <ref>}         # the rule's own gate, hook, test or oracle delivers it
recall: {authority: <topic>}       # a fact whose authority the librarian holds
```

| Route | It resolves when |
|---|---|
| `file` | Every listed path exists. The causal graph indexes the rule under those paths, so `query_files` returns it. |
| `task` | Nothing to resolve. The health check ranks the rule's own triggers and expects it within `memory.replay_top`. |
| `mechanism` | The rule's enforcement is a promoted kind and the value is its own `enforcement.ref`. |
| `authority` | The value is a file or a registered librarian topic. |

Resident is the default and not a gap. Where a trigger can reliably deliver a
rule it is used; where it cannot, the rule stays in what every session reads.

## Rules for a task

```
python -m intellirig.memory --for-task "what changes, what it touches, what will be asserted" --files a.py b.py
```

Also the `rules_for_task` tool of the `rig-graph` MCP server. Rules are
scored over name, description and body, with trigger phrases weighted double
and a boost for rules the record ties to the given files.

The wording of the query dominates the result. A craft rule names an action
shape, so describe the action in verbs, not the feature. A high score is
lexical overlap. It is not a judgement that the rule applies.

## Commands

```
python -m intellirig.memory --check     the gate
python -m intellirig.memory --write     append a manifest row for every changed rule; write the index
python -m intellirig.memory --health    ten read-only checks; any FAIL exits 1 (--record keeps a dated record)
python -m intellirig.memory --replay    would each route have delivered each needed rule
python -m intellirig.memory --refresh <plan>   after approval: the rules the work needs, into the plan
```

`--for-task` takes `--files` and `--limit` (8 rules by default). `--json`
prints the result of `--for-task` or `--replay` for a machine. In personal
mode `--replay` runs nothing and says why: it reads the harness's history
from git, which holds none of it there.

### Health checks

| # | Check | Fails on |
|---|---|---|
| 1 | integrity | A rule whose text is not its latest manifest row |
| 2 | nothing lost | A forgotten rule, a rewritten row, a rule file deleted since `memory.baseline` with no ruling |
| 3 | completeness | A recall route that does not resolve; a resident rule with no line in the index |
| 4 | live recall | A route that, exercised now, does not deliver the rule, or delivers a copy with the wrong hash; only rules in force are exercised, since a seed proposed or declined is meant for no session |
| 5 | canaries | A rule the owner named as must-always-recall that is missing, altered or not delivered |
| 6 | outside the repository | An agent set to delete its own session records sooner than `memory.retention_days`, or with no setting at all; a session given the index or the instruction file cut, read in the decoded text of each record the agent itself put into the session, one line at a time, so a pattern never spans a line break (H-17). Warns on agent memory kept outside the repository |
| 7-10 | see "Health checks 7 to 10" | |

Canaries are named by the owner in `rig/records/recall-canaries.json`
(`{"canaries": ["slug", ...]}`). An agent never adds one.

### Nothing is kept only where an agent can purge it

An agent keeps records of its own on the machine: session transcripts, and
sometimes a memory folder. They are outside the repository, so they are not
shared with the team and not hash-checked, and the agent's own cleanup can
delete them. One agent deletes session transcripts after 30 days unless a
setting says otherwise.

1. **Everything the harness recalls is a file in the repository**: the rules,
   their manifest, the logs, the plans. A clone carries all of it.
2. **An approval is recorded in the plan**, in the repository. The session
   transcript is the proof that a person typed it, so the transcripts are
   kept. How long is the person's choice, made knowingly (H-20): `rig init`
   says what is kept, where, why, and what a shorter time costs, and asks
   how many days, offering 3650. The answer goes in `memory.retention_days`
   and in the agent's `cleanupPeriodDays` (the shared
   `.claude/settings.json` in project mode, `.claude/settings.local.json` in
   personal mode). Where no answer is given, a value already set is kept.
3. **Check 6 reads the setting on every run.** A retention shorter than
   `memory.retention_days` (default ten years) fails, and so does no
   setting at all, because the agent's own default is the 30 days.
4. **Agent memory outside the repository is reported**, with where it is.
   What matters in it is compiled into a rule; the harness never reads it as
   a source. `rig harvest` (H-19) moves it in with the person deciding each
   step: it lists the files, `--land` records where in the repository each
   one's lessons now are (or `--dropped`), and `--delete` removes only a file
   recorded as landed or dropped, asking at a terminal. Claude Code's folder
   is read today.
5. **When the agent's folder for the project cannot be found, the check says
   it was not measured.**

### Replay

For every change-log entry, each rule its `pattern:` tag struck is a need,
and so is each rule the unit's audit answers in its rules-read table (the
entry's `audit:` record, unless waived), struck or not. The replay reports,
per need: whether the `file` route would have fired (the
record tied the rule to a file the commit changed), whether the `task` route
would have (the rule ranked within `memory.replay_top` for the cited plan's
Context section), and whether a `mechanism` existed. `task` is not judged for
a unit that cited no plan.

## Differences from the originating harness

- The corpus there was unversioned for most of its life, so the replay had to
  snapshot it. Here the rules are in the repository and are read at a commit.
- The manifest has its own write command. There it was written as a side
  effect of regenerating the graph.
- Retiring a rule by ruling is new. The original forbade deletion outright,
  which does not fit a project that drops an adopted rule it does not want.

## The memory index (H-16)

"Resident" means "has a line in the index". `rig regen` (and `memory
--write`) writes `rig/memory.md` (config `memory.index`), generated, never
edited by hand:

- a header naming how to reach the rest: the `rig-graph` and `rig-docs`
  servers, `rig rule --list`;
- **Open questions**, from the rulings store (`spec/rulings.md`);
- **Standing rulings**, one line each, in the owner's words;
- **Rules**: one key line per resident rule, grouped by the section in its
  frontmatter `index: {section, order, hook}` (the hook defaults to the
  description). `rig regen` and `memory --write` (which `rig update` runs)
  file a rule of the project's own that has no `index:`, adding the one line
  `index: {section: "This project's rules", order: N}` to its frontmatter
  and changing nothing else; it can be moved later, and a filed rule is never
  refiled. A seed is never written to: one with no `index:` is listed under
  that section, after the filed ones, by name. `memory --check` fails only a
  project's own rule left unfiled, saying to run `rig regen`.

Claude Code's instruction file imports it with an `@rig/memory.md` line in the
harness section; in personal mode that file is `CLAUDE.local.md`, which the
team does not see (H-20). An agent that cannot import gets a copy between the markers
`<!-- intellirig: memory index start -->` and `... end -->`, which `rig regen`
keeps current. `rig verify` says for each instruction file how the index
reaches it.

The index is held under `memory.index_budget` bytes (24,400 by default, below
the 25 KB Claude Code loads of a memory file). Past it, `memory --check`
fails and says by how much. A file an agent loads arrives with a notice when
it was cut, and health check 6 reads the transcripts for that notice
(`memory.truncation_notices`) and fails a session that got the index or the
instruction file cut.

A rule leaves the index only by declaring a route and a standing ruling
`route:<rule>` that cites the replay's verdict; `memory --check` fails a rule
that left without one, and one the replay says every route missed.

## The recall refresh (H-16)

After a plan's approval and before code, `rig memory --refresh <plan>` writes
between `<!-- refresh:auto:start -->` and `<!-- refresh:auto:end -->`, each
alone on its line, the rules the work needs: those `rules_for_task` ranks for
the plan's own text, every rule the causal graph ties to a path the plan
names, and every `recall: file` rule listing one. Each row carries the rule's
route and the hash of its latest manifest row. A rule whose text is not that
row halts the run. The block is outside the seal; a re-run replaces it. For a
plan approved on or after `memory.refresh_from`, the plan gate refuses code
while the block is missing or a hash in it is no longer the rule's current one.

## Health checks 7 to 10 (H-16)

7. **Refresh against need.** Each unit since `refresh_from` whose entry has
   `pattern:` tags: every rule it needed was resident when it began, or in its
   plan's refresh block. Its needs are the rules those tags name; the rules
   its audit read, which the replay also takes, are not counted here.
8. **Route changes, with their rulings.** `--health --record` writes a dated
   record under `memory.health_records` with the routes as they stand; the
   next run names every route changed since and fails one with no ruling.
9. **Memory-dependent duties against the trend.** The scorecard's
   `two_strike` and `plan` duties for units since `refresh_from`, against
   those before it.
10. **Equivalence with the baseline.** Every rule of `memory.baseline` (a
   commit, or `install`: the commit that added `rig.config.json`, which
   bootstrap writes) is still in the index or ruled off it, or retired, and its
   text is the baseline's or a version the manifest chains back to it.

## Pending

- Health check 7 taking a unit's needs from its audit record's rules-read
  table, in addition to `pattern:` tags, as the replay does (D-H-28-11).

## Retiring a rule

A rule is retired by a recorded ruling, never by deleting its file and saying
nothing. Add `{"id": "forgotten:<rule name>", "date": "<UTC date>", "ruling":
"<why>"}` to the rulings file (config `paths.rulings`), then delete the file,
in one commit. A rule renamed with `rig seeds rename-local` needs no ruling
for its old name, which its `formerly` field keeps; nor does a seed rule
that left the import.

Log entries that struck the rule keep naming it. They were true when written,
and the causal lint accepts a `pattern:` that names a retired rule.

The usual reason is that a rule written locally was later shipped by the
harness's source under another name. Retiring is optional there. Keeping the
local rule costs nothing, and it holds what the shipped copy does not: this
project's own strikes, and the owner's ruling if it was ruled. To keep both,
add `{to: <shipped rule>, kind: specializes}` to the local rule's `relates`.

