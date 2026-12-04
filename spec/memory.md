# Memory: the rule manifest and proven recall

Status: implemented in `core/intellirig/memory.py`. The gate reports only until a
project sets `memory.enforce`.

The rules are the harness's memory. Two things can go wrong with a memory
that nothing else in the harness catches: a rule can be lost or changed
without a record, and a rule can exist and never reach the session that
needed it. This component covers both.

## Contract

1. **Every version of every rule has a manifest row.** A row is
   `{slug, version, sha256, written_at, supersedes}`. The hash is over the
   rule's text with line endings normalised, so a checkout on another
   platform hashes the same.
2. **The manifest is append-only.** An edit appends a version. A row of the
   committed manifest that is missing or altered fails the gate.
3. **A rule is never deleted silently.** A rule whose file is gone while the
   manifest knows it fails the gate, until a recorded ruling with the id
   `forgotten:<slug>` retires it. The retirement is then reported on every
   health check.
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
python -m intellirig.memory --write     append a manifest row for every changed rule
python -m intellirig.memory --health    six read-only checks; any FAIL exits 1
python -m intellirig.memory --replay    would each route have delivered each needed rule
```

### Health checks

| # | Check | Fails on |
|---|---|---|
| 1 | integrity | A rule whose text is not its latest manifest row |
| 2 | nothing lost | A forgotten rule, a rewritten row, a rule file deleted since `memory.baseline` with no ruling |
| 3 | completeness | A recall route that does not resolve |
| 4 | live recall | A route that, exercised now, does not deliver the rule, or delivers a copy with the wrong hash |
| 5 | canaries | A rule the owner named as must-always-recall that is missing, altered or not delivered |
| 6 | outside the repository | An agent set to delete its own session records sooner than `memory.retention_days`. Warns on agent memory kept outside the repository |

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
   kept: bootstrap sets the agent's retention to 100 years, and never lowers
   a value the owner already set.
3. **Check 6 reads the setting on every run.** A retention shorter than
   `memory.retention_days` (default ten years) fails.
4. **Agent memory outside the repository is reported**, with where it is.
   What matters in it is compiled into a rule; the harness never reads it as
   a source.
5. **When the agent's folder for the project cannot be found, the check says
   it was not measured.**

### Replay

For every change-log entry with a `pattern:` tag, each struck rule is a need.
The replay reports, per need: whether the `file` route would have fired (the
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

## Pending

- A generated always-loaded index of resident rules, with a size check. An
  agent's instruction file is truncated silently past a limit, so a rule can
  be indexed and never read.
- Health checks that read session transcripts or the scorecard trend: index
  truncation notices, whether each unit's refresh covered what it needed,
  memory-dependent duties before and after a change of route.
- A dated record of each health run, and the comparison with the previous one.
- Needs taken from an audit record's rules-read table, in addition to
  `pattern:` tags.

## Retiring a rule

A rule is retired by a recorded ruling, never by deleting its file and saying
nothing. Add `{"id": "forgotten:<rule name>", "date": "<UTC date>", "ruling":
"<why>"}` to the rulings file (config `paths.rulings`), then delete the file,
in one commit.

Log entries that struck the rule keep naming it. They were true when written,
and the causal lint accepts a `pattern:` that names a retired rule.

The usual reason is that a rule written locally was later shipped by the
harness's source under another name. Retiring is optional there. Keeping the
local rule costs nothing, and it holds what the shipped copy does not: this
project's own strikes, and the owner's ruling if it was ruled. To keep both,
add `{to: <shipped rule>, kind: specializes}` to the local rule's `relates`.

