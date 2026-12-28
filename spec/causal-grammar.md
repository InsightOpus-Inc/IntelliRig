# Causal grammar

How cause and effect are written into the change record as data. Reference:
`core/intellirig/causal_grammar.py`, whose docstring is the full grammar.

## Contract

1. **Annotations are inline.** They live in the records a project already
   writes: change-log entries, commit messages, rules. There is no separate
   ledger.
2. **One parser.** Every consumer (lint, graph builder, ledger) uses the same
   module.
3. **A change names its cause.** `[cause:<class> ...]`, where the class comes
   from a closed vocabulary. The same bracket may carry `files:`, a comma list
   of the repository paths the change concerns, and `plan:`, the path of the
   plan the change carried out. Citing a plan is what closes it.
4. **A recurrence names its rule.** `pattern:<rule>` counts a strike against
   the named rule. This feeds the judgment compiler.
5. **A deferral is an IOU with a stable ID** `[D-<slug>-<n>]`, never reused or
   renumbered, that names:
   - `blocked_by:` the constraint that must move before it can be settled,
     from a closed vocabulary in two scopes (external, internal);
   - `cat:` what kind of work it is, which decides who may settle it;
   - `files:` where it lives, when later work on those files may pick it up;
   - `role:` optional, the roles it waits on, a comma list (H-25,
     `spec/roles.md`); a role's skill lists the deferral.
6. **Work says what it settles.** `from:` and `resolves:` must name declared
   deferral IDs.
   **Work says what it overturns.** `overturns:` names a deferral, a plan's
   path or `rule:<name>` whose ruling is reversed, and must come with
   `because:judgment` or `because:world`. This feeds the bench
   (`spec/bench.md`). The plan after `overturns:` may be another than the
   one the entry cites with `plan:`: its path inside the annotation's
   brackets is the ruling being reversed, and is not naming a plan in the
   text. The same path anywhere else in the entry is still refused, since
   citing a plan is what closes it (H-39).
7. **A bracket is data only where the grammar says.** In a commit message, on
   a line of its own. Quoted mid-sentence it is prose.
8. **Adoption has a date.** Entries before `grammar.adopted` are legacy:
   reported, never failed. Two checks do not go by that date: a deferral ID
   declared a second time fails whatever the entry's date, and the lookup
   check (12a) goes by its own date, `grammar.lookup_from`.
9. **A required duty leaves an artifact.** A project can require extra tokens
   (for example `audit:`), each pointing at a repo path or the literal
   `waived`.

## What varies

The cause classes, the constraint kinds and which need a reference, the
deferral categories and which are eligible for pickup, the required tokens,
and the adoption dates. All are in config `grammar`.

## The change log

`core/intellirig/changelog.py` is its one reader. An entry starts on a line that opens
with `- **<ISO date>` or `* **<ISO date>`, or with a level 2 to 4 heading
followed by an ISO date, and runs to the next such line. Refer to a deferral
in prose without brackets; a bracketed ID is a declaration.

## The lint (`python -m intellirig.causal_lint`, a commit gate)

10. **Every entry is checked** against the grammar, and a problem names its
    entry's date and line.
11. **A deferral ID is declared once.**
12. **A strike reaches its rule.** An entry's `pattern:` tag must have its date
    in the named rule's `occurrences`, or the commit fails. This is what feeds
    the judgment compiler.
12a. **The lookup is written by a tool, and the lint reads it** (H-18).
    `rig lookup --write <audit>` writes the do-not-repeat lookup into the
    unit's audit record, between `<!-- lookup:auto:start -->` and
    `<!-- lookup:auto:end -->`, each alone on its line: every file changed
    since the last commit that changed a log (committed, staged, in the
    working tree, or untracked), each tagged `created`, `deleted`,
    `untracked` or `moved from <path>`, answered from the graph with its
    commits, and a `| rule | applied how |` row for each rule the answers
    surface. A second run keeps every answer already written.
    `rig lookup --check <audit>` prints what the block lacks for the files
    changed now, and exits 1 when it lacks anything. A change-log
    entry dated on or after `grammar.lookup_from` fails the lint when it
    cites no `audit:` record, when the record it cites does not exist, when
    the record has no block, when the block does not cover a file the
    entry's `files:` names (a moved file followed), or when a surfaced rule
    is unanswered. `audit:waived` is not checked; harness-log entries, which
    `rig init` and `rig update` write, are not checked.
12b. **A plan is cited, not only named.** An entry that names an existing plan
    file in its text and does not cite it with `plan:` fails: without the
    token the plan stays open. A `plan:` path that does not exist fails too.

`python -m intellirig.causal_lint --report` also lists the problems of legacy
entries, which never fail.

## The graph (`python -m intellirig.causal_graph`)

13. **The graph is generated** from the change log and the rules, and never
    edited. `--write` rebuilds the stored graph. `--check` is a commit gate
    that fails when the stored graph differs from a fresh build. A path
    mentioned in prose counts only when it is a file git does not ignore
    (H-14), so the graph is the same on every clone.
14. **The lookup answers for every path asked.** `--query-files` prints each
    queried path with the entries, open deferrals and rules that have touched
    it, or `none`. `--open` lists the deferrals declared and not resolved.
15. **A commit can settle a deferral.** Annotated commits are read from
    version control at query time; they are not part of the stored graph.
15a. **A rule's node carries its strikes**, the dates in the rule's
    `occurrences`. It carries `refused`, the strikes the rule's check refused
    ([rule-format.md](rule-format.md)), only when that list is not empty.

The commit workflow is: stage the change, run `rig regen`, stage what it
wrote, commit. `rig regen` rebuilds the graph with the rule manifest, the
memory index, the registry and the moves record, then the role skills where
roles are declared, and last the document catalogue where the project keeps
one or enforces the librarian.

## Moved files (`python -m intellirig.moves`)

The change log names files by path, and a rename leaves those paths behind.
`rig/records/moves.json` (config `paths.moves`) records where each file the
change log names went: a list of `{from, to, commit}`, generated and never
hand-edited. `rig regen` adds every rename git reports, committed or staged,
of a path the log names, and keeps what it recorded before. The lint, the
graph and the lookup follow a path through the record to where the file is
now, so a `files:` token still resolves after a rename. `rig moves` prints
the moves on record; `rig moves --write` adds the renames git reports.

## The settlement schedule (`python -m intellirig.settlement`)

16. **Every open deferral's constraint is evaluated** against evidence in the
    repository, and reported as CALLED (the constraint moved; settle it),
    WAITING, LISTED (no trigger in the repository) or UNCONSTRAINED.

| Constraint | Evidence | Called when |
|---|---|---|
| `soak=Nd` | the calendar | the declared date plus N days has passed |
| `model` | the model named in commit trailers | the newest commit names a different model |
| `flag=NAME` | dated snapshots `flags-YYYY-MM-DD[-component].json` in `paths.probes` | a later snapshot's value differs from the baseline |
| `traffic=PROBE` | dated snapshots `PROBE-YYYY-MM-DD.json` | a later snapshot is truthy |
| `consent=ID` | `paths.rulings` | a ruling whose id contains ID, or whose `closes` is ID, dated on or after the declaration; a ruling that another supersedes never calls it |
| `recurrence=RULE` | a later entry or commit tagged `pattern:RULE` | the second strike; a later change to the same files is reported as watch |
| `vendor[=NAME]` | a later `cause:vendor` entry whose title names the vendor | such an entry exists |
| any other kind | none | never: it is listed, with its age or a prompt to scan for it |

A constraint with no snapshots says so: nothing can call it until a probe is
taken. Taking the snapshots is the project's job; the schedule only reads them.

`--scope external` or `--scope internal` gives one side of the constraint
vocabulary; `--json` prints the rows for a program.

## Pending

None. The roadmap block for forward-looking items is in
[plans.md](plans.md); ranking rules for a described task is `rules_for_task`
(see [memory.md](memory.md)). The graph is offered as query tools by
`core/intellirig/graph_server.py` (see [mcp-lifecycle.md](mcp-lifecycle.md)).
