---
name: H-18-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-09T19:58:13Z'
  message: H-18 plan approved as written
  fingerprint: 545470f87c20be18181860c8f4abcf47
  left:
  - D-H-10-1
  - D-H-10-2
  - D-H-10-3
  - D-H-10-6
  - D-H-10-7
  - D-H-10-8
  - D-H-10-9
  - D-H-12-1
  - D-H-12-2
  - D-H-12-4
  - D-H-12-5
  - D-H-13-5
  - D-H-13-6
  - D-H-4-19
  - D-H-4-3
  - D-H-4-4
  acceptance:
    A1: 929260.a683c5.3e2492.d20c7b
    A2: 929260.a683c5.2e6bcf.1ad25b
    A3: 929260.a683c5.4906fa.7d09e4
    A4: 929260.a683c5.2c0a03.27ec10
    A5: 929260.a683c5.800516.c5ec23
    A6: 929260.a683c5.da7a93.420ea4
    A7: 929260.a683c5.0b4657.3cd075
    A8: 929260.a683c5.ccdc36.5893f2
    A9: 929260.a683c5.de5df5.d309ad
    A10: 929260.a683c5.cf6bfa.529c9d
    A11: 929260.a683c5.be5c3a.c984ba
    A12: 929260.a683c5.32d115.7e7557
    A13: 929260.a683c5.a01941.d4d074
    A14: 929260.a683c5.e84087.c73232
    A15: 929260.a683c5.9e4167.c1ebff
    A16: 929260.a683c5.97d839.5d90f3
    A17: 929260.a683c5.056cbe.f19d55
    L1: 25bf8e.6a32ab.84ca4e.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-10T03:05:19Z'
    message: H-18 Amendment 1 approved as written
    fingerprint: cbf22c03e0d911c5a4ba926e5821e703
    left:
    - D-H-10-1
    - D-H-10-2
    - D-H-10-3
    - D-H-10-6
    - D-H-10-7
    - D-H-10-8
    - D-H-10-9
    - D-H-11-4
    - D-H-12-1
    - D-H-12-2
    - D-H-12-4
    - D-H-12-5
    - D-H-13-5
    - D-H-13-6
    - D-H-4-19
    - D-H-4-3
    - D-H-4-4
    proposed: []
    acceptance:
      A1: 929260.a683c5.3e2492.d20c7b
      A2: 929260.a683c5.2e6bcf.1ad25b
      A3: 929260.a683c5.4906fa.7d09e4
      A4: 929260.a683c5.2c0a03.27ec10
      A5: 929260.a683c5.800516.c5ec23
      A6: 929260.a683c5.da7a93.420ea4
      A7: 929260.a683c5.0b4657.3cd075
      A8: 929260.a683c5.ccdc36.5893f2
      A9: 929260.a683c5.de5df5.d309ad
      A10: 929260.a683c5.cf6bfa.529c9d
      A11: 929260.a683c5.be5c3a.c984ba
      A12: 929260.a683c5.32d115.7e7557
      A13: 929260.a683c5.a01941.d4d074
      A14: 929260.a683c5.e84087.c73232
      A15: 929260.a683c5.9e4167.c1ebff
      A16: 929260.a683c5.97d839.5d90f3
      A17: 929260.a683c5.056cbe.f19d55
      L1: 25bf8e.6a32ab.84ca4e.be8ec8
      L2: 25bf8e.cdc6b1.cf775f.762d25
      L3: 25bf8e.6a32ab.68af1a.88bf0d
---
# H-18: The do-not-repeat lookup is written by a tool, every rule it surfaces is answered, and a deferral settles only on evidence (0.15.0)

## Deferrals taken: 3 (3 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-6 | fix_tested | owner | A deferred amendment is policed: its deferral must exist and stay open, and none of its acceptance rows may read PASS (decision 12) | A10 | the plan gate at every release with an amendment |
| D-H-12-3 | harness | owner | `rig approve` refuses to seal a plan or an amendment whose deferral rows are not one id each in a `take`, `leave` or `propose (owner)` form, or whose text names an acceptance row its table lacks (decision 5) | A8 | every `rig approve` |
| D-H-17-2 | harness | owner | `rig` prints a message, not a traceback, when a project's config cannot be read, and says what to install when a newer IntelliRig wrote it (decision 13) | A16 | every `rig <tool>` |

## Context

The gap register of 2026-12-08
(`docs/records/analysis/2026-12-08-originating-harness-gap-register.md`,
section 3) found that the duties the originating harness turned into gates
after they lapsed are habits here. Its line references are out of date; the
code as of 2026-12-09:

- **C1. The lookup is pasted by hand.** `seeds/templates/audit-record.md:34-43`
  asks for the output of `causal_graph --query-files` to be pasted, and the
  plan template asks the same (`seeds/templates/plan.md:70-81`). Nothing reads
  either paste: `plan_gate.section_problems` (`plan_gate.py:195`) checks only
  that the heading exists. The originating harness found its lookup "unmet on
  24 releases" until a tool wrote it.
- **C2. A rule the lookup surfaces need not be answered.** The audit's
  `| rule | applied how |` table (`audit-record.md:47-49`) is read by nothing.
- **C3. A ruled, unbuilt check does not ride along.** Three prose rules here
  are past the strike threshold and name a planned deferral
  (`write-escapes-with-the-file-tool-not-a-heredoc` D-H-11-4,
  `the-plan-is-in-its-gate-form-before-the-owner-rules` D-H-12-3,
  `a-change-the-guard-judges-by-leaves-every-repair-open` D-H-11-3). A unit
  that strikes one again owes nothing towards its deferral, and
  `compiler.check` calls `ruling_problems` with no open deferrals
  (`compiler.py:162`), so a planned deferral that was closed or never existed
  still reads as planned.
- **C4. A rule's enforcement is not checked to exist.** `rules.check`
  (`rules.py:72-76`) needs a non-empty `ref`; nothing resolves it except the
  guard lint for `hook` refs (`adapters/claude-code/guard_lint.py:68-98`).
  Three seed rules have no "How to apply" section.
- **C5. A deferral settles without evidence.** `plan_gate.decide`
  (`plan_gate.py:440-452`) fails a taken deferral the entry does not resolve;
  an id in `resolves:` is enough, whatever the commit changed. Nothing
  branches on the category (`config.py:278-283`).
- **C6. Duties that leave only a document are not scored.** Card A
  (`scorecard.py:429-440`) has no bit for the audit record, the lookup or the
  rules read.
- **C8. The path table is partial.** The pickup duty counts eligible
  deferrals on the code files (`plan_gate.py:300-321`, `pickup_max` 3); an
  ineligible open deferral needs no row, there is no `propose` disposition,
  and nothing requires a row for a deferral an amendment's new files bring
  onto the path.
- **C9. Card C counts recurrence from the first strike**
  (`scorecard.py:486-488`, `:504-507`): no rule carries the date it was
  compiled.
- **C10. Commit annotations are parsed and not linted.**
  `causal_graph.commit_nodes` (`causal_graph.py:100-116`) reads a standalone
  `[cause:...]` in a commit message, and `with_commits` (`:209-225`) closes
  deferrals with it; `causal_lint` reads only the logs, and `commit_msg.py`
  checks sign-off, waiver words and the unit.
- **C11. No oracle looks for a missed pickup.** `oracles.ORACLES`
  (`oracles.py:179-180`) has none; `duty_vs_artifact` (`:149`) only repeats a
  false scorecard bit.
- **R10.** The replay's needs (`memory.replay`, `memory.py:1125-1181`) are the
  entry's `pattern:` slugs only.
- **D-H-17-2.** After H-17's release the owner's installed 0.12 and 0.13
  `rig status` stopped on `ConfigError: unknown config key
  'memory.refresh_from'` with a Python traceback: `__main__.main` starts each
  tool with `runpy.run_module` (`__main__.py:108`) and nothing catches the
  error. The owner, 2026-12-09: no stack trace, a proper message.

## Locked decisions

1. **The lookup is written by a tool.** `rig lookup --write <audit record>`
   (new `core/intellirig/lookup.py`) writes the do-not-repeat block into the
   audit record, under its `### Do-not-repeat lookup` heading, between
   `<!-- lookup:auto:start -->` and `<!-- lookup:auto:end -->` (owner,
   2026-12-09: the audit record, not the plan). The markers follow the recall
   refresh's (`memory.py:604-638`): each alone on its line, a marker quoted in
   prose not counted, the block replaced in place.
   - **The paths:** every file changed in the commits since the last commit
     that changed a log (`paths.change_log` or `paths.harness_log`), staged,
     changed in the working tree, or untracked and not ignored. Each is
     tagged `created`, `deleted`, `untracked` or `moved from <path>`.
   - **The answers:** `causal_graph.query_files` over the graph with commits
     (`with_commits`), a path with no history listed as `none`.
   - **The rules read:** a table `| rule | applied how |` with one row per
     rule the lookup surfaced. `rig lookup --write` keeps the "applied how"
     already written for a rule that is still surfaced, and leaves a new one
     blank.
   - `rig lookup --check <audit>` reports a missing block, a path the block
     does not cover, and a blank or placeholder answer.
   - **The lint.** `causal_lint` fails an entry dated on or after
     `grammar.lookup_from` whose `audit:` record has no block, whose block
     does not cover every path in its `files:` (a moved path followed, as
     `causal_grammar.exists` does), or whose rules-read table leaves a row
     unanswered. `audit:` is read by the same token reader
     `release_artifacts` uses, configured or not. An entry before
     `lookup_from`, or with `audit:waived`, is not checked.
   - The audit template's paste becomes the markers, and its
     `| rule | applied how |` table moves inside them.
2. **A rule's enforcement names something that exists.** Under
   `compiler.resolve_refs`, `compiler --check` resolves each rule's
   `enforcement.ref` by its kind:
   - `test`: `<path>::<name>`, a file that exists and defines `name` as a
     function or class (read with `ast`, not imported);
   - `hook`: `guard:<id>`, an entry in force (`guard.entries`), as the guard
     lint already checks;
   - `gate`: a line of the gates manifest that is not `# off:`, or the label
     of a level-2 or harness-level run;
   - `oracle`: a built-in oracle's name or `command:<name>` of a project
     oracle;
   - `prose`: a non-empty reason. A prose rule at or past
     `compiler.strike_threshold` must carry `enforcement.planned` naming a
     deferral that exists and is open, or the owner's `enforcement.decided`
     (owner, 2026-12-09: a reason, and a deferral at strike 2).
     `compiler.check` passes the open deferrals to `ruling_problems`.
   - Every rule's text carries a "How to apply" section. The three seed
     rules without one get it, and the seeds' version goes up.
3. **A deferral settles on evidence.** At a release, each deferral the entry
   resolves must have evidence for its category, from the files the unit
   changed (decision 1's paths):
   - `fix_tested`: a test file changed (`settlement.evidence.tests`, default
     `test_*.py`, `*_test.py`, `tests/**`, `**/tests/**`, `*.test.*`,
     `*.spec.*`);
   - `harness`: a file the deferral's `files:` names, or a harness file
     (`separation.harness`), changed;
   - `fix_visual`: a `manual` acceptance row of the unit's plan reads PASS;
   - `dependency`: a dependency manifest or lockfile changed
     (`separation.is_requirement_file`);
   - `close` and the categories that are never picked up: none needed.
   A deferral resolved without its evidence fails the release, named
   "closed without evidence", with what was looked for.
4. **A ruled, unbuilt check rides along.** When the staged entry's
   `pattern:` strikes a rule whose `enforcement.planned` deferral is open,
   that deferral must have a row in the plan's path table (taken, left or
   proposed by the owner), whatever files it names.
5. **Every open deferral on the path has a row.** The plan gate requires a
   row in `## Deferrals on the path` for every open deferral whose files the
   commit's code touches, eligible or not, and for the deferrals of
   decision 4.
   - Dispositions, one id per row: `take (owner)`, `leave (owner)`,
     `propose (owner)`. `propose` is the owner's ruling that the deferral gets
     a unit of its own; it counts towards the pickup owed as `leave` does, and
     the approval records it as `proposed:` beside `left:`.
   - A deferral an amendment's files bring onto the path needs its row in
     that amendment's ruling; the gate reads the path at the commit, so a
     table not rebuilt fails naming the deferral.
   - `rig approve` refuses to seal a plan or an amendment whose path rows are
     not in that form, or whose text names an acceptance id its table lacks
     (D-H-12-3).
6. **One taken set.** The entry's `resolves:` holds exactly the plan's
   `## Deferrals taken` ids, with deferrals the entry itself declares left
   out; a resolved id the plan never listed fails, named. This repository's
   runbooks carry no deferral list, so the plan and the entry are the two
   that must agree.
7. **The scorecard scores the documentary duties.** Card A gets a `record`
   duty: `audit_present` (the entry's `audit:` exists at its commit),
   `lookup_complete` and `rules_read_answered` (decision 1's checks at that
   commit), each true, false or null (null before `lookup_from` or with
   `audit:waived`).
8. **Card C counts recurrence after the rule was compiled.** A rule's
   compile date is the date of the commit that added its file
   (`git log --diff-filter=A`, moves followed). Card C adds
   `recurrences_after_compile` beside `recurrences_after_first`.
9. **Commit annotations are linted.** The `commit-msg` gate checks a
   standalone `[cause:...]` in the message with the grammar the logs use
   (`causal_grammar.check_entry`), and a `pattern:` strike there needs the
   commit's date in that rule's `occurrences`, in the rule file staged with
   it.
10. **The missed-pickup oracle.** `missed_pickup` looks at each closed unit:
    an eligible deferral that was open on its files when it closed and that
    its plan neither took nor left is an ASK finding; an open deferral whose
    text names a file the unit changed, without that file in its `files:`, is
    a PROPOSE finding for the owner to tag or dismiss.
11. **The replay's needs** include each rule answered in the rules-read table
    of the entry's audit record, beside its `pattern:` slugs (R10).
12. **A deferred amendment is policed** (D-H-4-6). At a release, for each
    amendment ruled `kind: deferred`, its `iou` must be declared (in the
    graph or the staged entry) and stay open after the commit, and no
    acceptance row marked `(Amendment N)` for it may read PASS.
13. **A config that cannot be read is a message** (D-H-17-2). `rig` catches
    `ConfigError` around the tool it starts (`__main__.py:108`, and the pack
    path at `:101`) and prints the error with what to do; exit code 1, no
    traceback. For an unknown key: the key, that a newer IntelliRig than the
    one running wrote the config, the version running, `rig update` or the
    project's requirement to install, and in IntelliRig's own clone
    `python core/intellirig <tool>`. An unknown key is still refused.
14. **Switches and release.** `grammar.lookup_from` and
    `compiler.resolve_refs` are new keys, off for an existing project:
    `rig init` sets `lookup_from` to the install date and `resolve_refs` on;
    `rig update` offers each, yes or no, and adds nothing on no or with no
    terminal (as H-17's offers). This repository sets both. 0.15.0; no files
    move, so no migration.

## Do-not-repeat lookup

Run 2026-12-09 with `rig causal_graph --query-files` on
`core/intellirig/causal_lint.py`, `causal_grammar.py`, `causal_graph.py`,
`rules.py`, `compiler.py`, `plan_gate.py`, `approve.py`, `scorecard.py`,
`oracles.py`, `memory.py`, `commit_msg.py`, `config.py`, `init.py`,
`update.py`, `__init__.py`, `seeds/templates/audit-record.md`,
`seeds/templates/plan.md`, `seeds/seed.json`, `rig.config.json`,
`rig.config.example.json`, `spec/causal-grammar.md`, `spec/plans.md`,
`spec/gates.md`. `oracles.py`, `audit-record.md` and `spec/causal-grammar.md`
returned none. It runs again over the files actually changed at code
complete, written by decision 1's tool once it exists.

Rules returned:
- `a-layout-change-ships-its-migration`: decision 14 finds no layout change;
  checked again at code complete.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan is put in
  gate form and checked before it is presented; D-H-12-3 builds its check.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: every test with an escape
  is written with the file tool.

Entries returned include:
- "Every plan pays down deferred work" (2026-11-28): decision 5 extends its
  table.
- "A plan named in prose is not closed" (2026-11-29): decision 1's lint reads
  tokens, not prose.
- H-14: the causal graph counts only what can be committed; decision 1's
  untracked files are listed in the block, never in the graph.
- H-16: the recall refresh's markers, which decision 1 copies.

Open deferrals returned: 19, of which 15 are eligible. Three are taken, the
rest are below.

## Deferrals on the path

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-6 | fix_tested | take (owner) | Decision 12 |
| D-H-12-3 | harness | take (owner) | Decision 5 |
| D-H-17-2 | harness | take (owner) | Decision 13 |
| D-H-4-3 | decision | leave (owner) | A ruling on update defaults, not a check |
| D-H-4-4 | fix_tested | leave (owner) | Agent detection at install is not this unit |
| D-H-4-19 | harness | leave (owner) | Findings as a server is not this unit |
| D-H-10-1 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-2 | harness | leave (owner) | The authority interface is not this unit |
| D-H-10-3 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-6 | harness | leave (owner) | The compiler under a seal comes after sealing |
| D-H-10-7 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-10-8 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-10-9 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-12-1 | harness | leave (owner) | Seeds from other sources are not this unit |
| D-H-12-2 | harness | leave (owner) | `--seeds own` is not this unit |
| D-H-12-4 | harness | leave (owner) | Setting a rule aside by ruling is not this unit |
| D-H-12-5 | harness | leave (owner) | Drill markers are not this unit |
| D-H-13-5 | harness | leave (owner) | Per-commit test records are in the H-20 draft |
| D-H-13-6 | harness | leave (owner) | Tests chosen by changed files are a unit of their own |
| D-H-11-4 | harness | leave (owner) | Rides along with `write-escapes-with-the-file-tool-not-a-heredoc`, which this unit's entry strikes (Amendment 1); a guard check on heredoc escapes is not this unit |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- Nothing a project left off is switched on by an update without the
  person's yes (decision 14, D-H-4-3).
- No test or script carries an escape through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- No tool is tried against this repository's real audit records, plans or
  logs to see what it writes: `never-test-a-tool-against-a-real-record`; it
  runs on a copy, until it writes this unit's own audit record at code
  complete.
- No secret value is printed while the config error is reworded:
  `no-secret-values-in-the-transcript`.
- The originating project is not named in any file, commit message or
  record.
- Nothing is called green before L3: `the-rig-checks-itself-before-green`.
- No commit and no push without the owner's word; no `--no-verify`.

## A: The lookup writer and its lint

- `lookup.py`: the paths, the block, `--write` and `--check`.
- `causal_lint.py`: the block and the rules read, for entries on or after
  `grammar.lookup_from`.
- `seeds/templates/audit-record.md`: the markers in place of the paste.
- `config.py`: `grammar.lookup_from`.

## B: Enforcement that exists

- `compiler.py`: the resolver under `compiler.resolve_refs`; the open
  deferrals passed to `ruling_problems`; the planned or decided prose rule
  at the threshold.
- `rules.py`: "How to apply" required.
- The three seed rules without it: `dependency-governed-where-declared-and-resolved`,
  `except-handler-reads-only-bound-names`, `audit-after-every-sub-unit`.

## C: Settlement on evidence, ruled checks riding along, deferred amendments

- `plan_gate.py`: evidence by category at a release; the deferrals of
  decision 4 on the path; a deferred amendment's deferral and rows.
- `config.py`: `settlement.evidence`.

## D: The path table, `propose`, one taken set

- `plan_gate.py`: a row for every open deferral on the path; `propose
  (owner)`; `resolves:` equal to the taken set.
- `approve.py`: `proposed:` recorded; the refusals of D-H-12-3.
- `seeds/templates/plan.md`: the three dispositions.

## E: The scorecard

- `scorecard.py`: card A's `record` duty; card C's
  `recurrences_after_compile`.

## F: Commit annotations, the missed-pickup oracle, the replay

- `commit_msg.py`: a standalone annotation linted; a strike in the rule's
  occurrences.
- `oracles.py`: `missed_pickup`.
- `memory.py`: the replay's needs from the rules read.

## G: The config message and release

- `__main__.py`: `ConfigError` caught for every tool and pack tool.
- `init.py`, `update.py`: the two switches, set and offered.
- Version 0.15.0 in `__init__.py`, `seeds/seed.json` and
  `rig.config.example.json`; `spec/causal-grammar.md`, `spec/plans.md`,
  `spec/gates.md`; the change-log entry, which also carries D-H-17-2's
  record (owner, 2026-12-09: it is committed with H-18).

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next in sequence after H-17.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `rig lookup --write` on a fixture unit with a changed, a created, a deleted, a moved and an untracked file, and a file with no history | the block lists all six, each tagged, the last as `none`, with one rules-read row per rule surfaced; a second run keeps a written answer | test_lookup::test_write_lists_every_changed_path_tagged_and_keeps_a_written_answer; four-shard run 2026-12-09, 771 passed 0 failed |
| A2 | auto | PASS | n/a | the causal lint on an entry on or after `lookup_from` whose block misses a path in its `files:`; one with a blank rules-read answer; one dated before `lookup_from`; one with `audit:waived` | fails naming the path; fails naming the rule; passes; passes | test_lookup: the lint fails an uncovered path, an unanswered rule, no audit record; passes before lookup_from and with audit:waived; four-shard run 2026-12-09, 771 passed 0 failed |
| A3 | auto | PASS | n/a | `compiler --check` with `resolve_refs` on, on rules whose ref names a missing test function, an unregistered guard entry, a gate in no manifest line or run, an unknown oracle; a rule without "How to apply"; the same with `resolve_refs` off | each fails naming the rule and the missing target; with the switch off the refs pass | test_resolve_refs::test_each_ref_that_names_nothing_fails_naming_the_rule_and_the_target, ::test_with_the_switch_off_the_refs_pass; four-shard run 2026-12-09, 771 passed 0 failed |
| A4 | auto | PASS | n/a | a prose rule at the threshold whose `planned` deferral is resolved; one with no `planned` and no `decided`; one with an open `planned` | fails naming the deferral; fails naming the rule; passes | test_resolve_refs::test_a_prose_rule_at_the_threshold_is_planned_on_an_open_deferral_or_decided; four-shard run 2026-12-09, 771 passed 0 failed |
| A5 | auto | PASS | n/a | a release resolving a `fix_tested` deferral with no test changed, then with one; a `harness` one with none of its files changed; a `fix_visual` one with no manual row PASS; a `dependency` one with no manifest changed | refused "closed without evidence" naming each; the `fix_tested` one with a test passes | test_plan_gate::test_a_deferral_resolved_without_its_evidence_is_refused, ::test_a_fix_tested_deferral_with_a_changed_test_passes; four-shard run 2026-12-09, 771 passed 0 failed |
| A6 | auto | PASS | n/a | an entry striking a rule whose planned deferral is open and is not on the path table; then with a `leave (owner)` row for it | refused naming the deferral; passes | test_plan_gate::test_a_ruled_check_rides_along_with_the_unit_that_strikes_its_rule; four-shard run 2026-12-09, 771 passed 0 failed |
| A7 | auto | PASS | n/a | a commit touching a file with an open ineligible deferral and no row; a plan whose owed pickup is met by a `propose (owner)` row the approval recorded | refused naming the deferral; passes, and the approval holds `proposed:` | test_plan_gate::test_an_open_deferral_on_the_path_with_no_row_is_refused_whatever_its_category, test_approve::test_a_proposal_the_approval_records_meets_the_pickup_owed; four-shard run 2026-12-09, 771 passed 0 failed |
| A8 | auto | PASS | n/a | `rig approve` on a plan with a path row holding two ids; a row reading `maybe`; text naming an acceptance id the table lacks | each refused, nothing written | test_approve::test_approve_refuses_what_the_gate_cannot_read_and_writes_nothing; four-shard run 2026-12-09, 771 passed 0 failed |
| A9 | auto | PASS | n/a | an entry resolving a deferral its plan never took | refused naming it | test_plan_gate::test_the_entry_that_closes_the_plan_resolves_only_what_the_plan_took; four-shard run 2026-12-09, 771 passed 0 failed |
| A10 | auto | PASS | n/a | a release with an amendment deferred under an id declared nowhere; under an id this entry resolves; with a `(Amendment N)` row PASS | each refused, naming the amendment | test_approve::test_a_deferred_amendment_stays_owed_at_a_release; four-shard run 2026-12-09, 771 passed 0 failed |
| A11 | auto | PASS | n/a | the scorecard on a unit with no audit record; with a block missing a path; with an unanswered rules-read row; dated before `lookup_from` | `record` bits false, each named; null | test_self_eval::test_card_a_scores_the_audit_record_and_its_lookup; four-shard run 2026-12-09, 771 passed 0 failed |
| A12 | auto | PASS | n/a | card C on a rule struck twice before its file was added and once after | `recurrences_after_first` 2, `recurrences_after_compile` 1 | test_self_eval::test_card_c_counts_recurrence_after_the_rule_was_compiled; four-shard run 2026-12-09, 771 passed 0 failed |
| A13 | auto | PASS | n/a | a commit message with a malformed standalone annotation; with a `pattern:` strike the staged rule's occurrences lack; with a well-formed one | refused; refused naming the rule; allowed | test_commit_msg::test_a_standalone_annotation_in_the_message_is_linted; four-shard run 2026-12-09, 771 passed 0 failed |
| A14 | auto | PASS | n/a | `missed_pickup` on fixture history: a closed unit that neither took nor left an eligible deferral on its files; a deferral naming a changed file only in its text | an ASK finding naming both; a PROPOSE finding | test_self_eval::test_missed_pickup_finds_what_a_closed_unit_passed_over; four-shard run 2026-12-09, 771 passed 0 failed |
| A15 | auto | PASS | n/a | the replay on an entry whose audit answers a rule its `pattern:` lacks | the rule is among the entry's needs | test_memory::test_a_rule_the_audit_answers_is_a_need_of_the_unit; four-shard run 2026-12-09, 771 passed 0 failed |
| A16 | auto | PASS | n/a | `rig status` in a project whose config holds a key the running version does not know; one whose config is not JSON | exit 1, the key and the version named, the clone's command said, no `Traceback`; exit 1 naming the file, no `Traceback` | test_config_message: the newer key named with what to install, the clone's command, a non-JSON config named, no Traceback; four-shard run 2026-12-09, 771 passed 0 failed |
| A17 | auto | PASS | n/a | `rig init`; `rig update` on a 0.14.0 project answering yes to one switch and no to the other; the same with no terminal | `lookup_from` the install date and `resolve_refs` on; only the yes added; nothing added, the offers printed | test_release_runs::test_init_sets_the_lookup_from_the_install_date_and_resolves_refs, ::test_update_adds_the_switch_answered_yes_and_not_the_other, ::test_update_with_no_terminal_adds_neither_switch_and_prints_both; four-shard run 2026-12-09, 771 passed 0 failed |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record, then the release run with the change log staged | every gate and shard passes | 2026-12-09, rig gates with the change log staged: 15 of 16 level-1 gates, shards 1-3, memory health, mcp health, oracles due, release artifacts ok; only the plan gate refusing while L1 to L3 were open (audit, Release run) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-09, a fresh clone with the staged change applied, rig join exit 0, rig gates: the same as L1 gate for gate (audit, Fresh clone) |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | owner, 2026-12-10T03:03:34Z: "L3 accepted with those items left outside H-18"; health checks 1-4 and 6-10 PASS, check 5 WARN (no canaries, M2); status: the plan gate refusal and the plan not closed, cleared by the commit; D-H-10-5 called, the AGENTS.md and code-graph advisories and the bench left outside (audit, L3) |

## Post-implementation audit

Record at `docs/records/audits/H-18-audit.md`, from
`seeds/templates/audit-record.md` as this unit changes it:
- the lookup over the files actually changed, written by `rig lookup
  --write`, each rule surfaced answered;
- the standard passes; the "Tools used" table;
- the release run (L1), the clone (L2), status and health after the last
  change (L3).

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. In a project: `pip install -U intellirig`, then `rig update`, and answer
   its offers.

This release changes `rig.config.json`, so it is checked after release:

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | In a scratch clone after `python core/intellirig join`: `python core/intellirig lookup --check docs/records/audits/H-18-audit.md` | no problem; the block covers every file of H-18's entry | |
| P2 | probe | In the same clone: edit a rule's `enforcement.ref` to a test that does not exist and run `python core/intellirig compiler --check` | fails naming the rule and the test | |

## Rollout: NONE

## Deliberately not built

- Mining bare file names from prose into the graph: the graph holds only
  what can be committed (H-14). Decision 10 reports such a name as a
  proposal instead.
- A deferral list in runbooks: no runbook here carries one, so decision 6
  compares the plan and the entry.

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-09T20:59:41Z: rules for the plan's work, and every rule tied to one of the 11 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | 45c7f6de650dfdb59841b8bbb21deb4eb7da61707f652c544ee7829567df3504 |
| two-strike-compile | task (rules_for_task over the plan's work) | 6f9e59e6dd4f18c887ab74ec19eb1af9550468b01aa7f0dd8a7aae5acc268451 |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | b479d1f0772ae3cb0a14abd9537362f4b0d5f4d7f3d4da541fe0f1c227fce3e5 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 6d54133e399b6e2e3149094eec29b366dc807ea83d3163799cbdbf90d1084685 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | e84e9609ffb77b3c204c511d0cc28235071aa8d91954132e16dc0462cb4a9ad0 |
| look-up-a-record-by-the-name-its-writer-gave-it | task (rules_for_task over the plan's work) | 278fdb3c60c8180898d43d009e2f3382f35c28b81053e675c9d9a9ee1272e705 |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | bc73593d96a9944c9014a7082d4a6d97196b83f179f750a4314df92ebb54f466 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| record-the-first-occurrence-where-the-second-will-find-it | task (rules_for_task over the plan's work) | 2acc6b858263243e807900f8e5cefe586f6a04875ab3cc14cbbae51e945fcef7 |
<!-- refresh:auto:end -->

## Deferred

- D-H-18-1: `rig lookup --write` leaves lines ending in a space (audit,
  finding 12; owner, 2026-12-10T03:02:22Z).

## Amendment 1: D-H-11-4 rides along, and the owner disposes of it

Found by this unit's own plan gate at commit time, 2026-12-10, once L1 to L3
were settled. The entry strikes `write-escapes-with-the-file-tool-not-a-heredoc`
three times (audit, findings 3 and 7), and that rule's planned check is
D-H-11-4, still open. Decision 4 makes a ruled check ride along with the
unit that strikes its rule, so D-H-11-4 needs a row under `## Deferrals on
the path`, and no row existed when the plan was approved: the strikes came
during the build.

1. **The row.** D-H-11-4 has a row reading `leave (owner)`: a guard check
   that sees a backslash escape in text a shell command writes through a
   heredoc is its own work, with the guard's tests, and is not this unit.
2. **Nothing else changes.** No decision, acceptance row or file list
   changes; the strikes stay recorded on the rule and in the entry.

## Appendix: decision history

- 2026-12-08: the comparison with the originating harness found these gaps
  (register section 3). The owner ruled the order that makes the causal
  duties H-18, and asked for the draft.
- 2026-12-09: after H-17's release the owner had D-H-17-2 recorded, to be
  committed with H-18, and answered the draft's questions: the lookup block
  in the audit record; a prose rule carries a reason, and a deferral for its
  check at its second strike; all eleven decisions in this unit. The plan
  takes D-H-4-6 and D-H-12-3, which the draft named, and D-H-17-2, which is
  on its path (`config.py`) and which the owner asked for.
