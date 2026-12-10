---
name: H-19-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-10T19:03:26Z'
  message: H-19 plan approved as written
  fingerprint: 8d1c78b1167f8ae994e382a6c949d5fd
  left:
  - D-H-10-1
  - D-H-10-3
  - D-H-10-4
  - D-H-10-7
  - D-H-10-8
  - D-H-12-1
  - D-H-12-2
  - D-H-4-3
  - D-H-4-4
  proposed: []
  acceptance:
    A1: 929260.a683c5.bee42b.c26298
    A2: 929260.a683c5.6ad3ca.b7b137
    A3: 929260.a683c5.497dfd.44acef
    A4: 929260.a683c5.7f8878.2c28ec
    A5: 929260.a683c5.e1970e.a30d69
    A6: 929260.a683c5.6cefb2.2ac46f
    A7: 929260.a683c5.5a8f17.7cd8a4
    A8: 929260.a683c5.cf62ca.ea08b1
    A9: 929260.a683c5.80b79d.1a10f8
    A10: 929260.a683c5.da9c3d.fd36b8
    L1: 25bf8e.6a32ab.84ca4e.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-10T19:26:00Z'
    message: H-19 Amendment 1 approved as written. add deferral for other agents rig harvest so it is tracked.
    fingerprint: c9bd3f02b4cb8365254c86533ea55336
    left:
    - D-H-10-1
    - D-H-10-3
    - D-H-10-4
    - D-H-10-6
    - D-H-10-7
    - D-H-10-8
    - D-H-12-1
    - D-H-12-2
    - D-H-4-3
    - D-H-4-4
    proposed: []
    acceptance:
      A1: 929260.a683c5.bee42b.c26298
      A2: 929260.a683c5.6ad3ca.b7b137
      A3: 929260.a683c5.497dfd.44acef
      A4: 929260.a683c5.7f8878.2c28ec
      A5: 929260.a683c5.e1970e.a30d69
      A6: 929260.a683c5.6cefb2.2ac46f
      A7: 929260.a683c5.5a8f17.7cd8a4
      A8: 929260.a683c5.cf62ca.ea08b1
      A9: 929260.a683c5.80b79d.1a10f8
      A10: 929260.a683c5.da9c3d.fd36b8
      A11: 929260.a683c5.d07611.1be128
      A12: 929260.a683c5.709998.51b811
      A13: 929260.a683c5.c31f28.9ae356
      A14: 929260.a683c5.efedf9.187aeb
      A15: 929260.a683c5.ebf171.e20e3e
      A16: 929260.a683c5.48d2a4.df2da1
      L1: 25bf8e.6a32ab.84ca4e.be8ec8
      L2: 25bf8e.cdc6b1.cf775f.762d25
      L3: 25bf8e.6a32ab.68af1a.88bf0d
  '2':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-10T23:27:50Z'
    message: H-19 Amendment 2 approved as written
    fingerprint: 20049737c31bb5cb0db762856fb9a49d
    left:
    - D-H-10-1
    - D-H-10-3
    - D-H-10-4
    - D-H-10-6
    - D-H-10-7
    - D-H-10-8
    - D-H-10-9
    - D-H-11-3
    - D-H-12-1
    - D-H-12-2
    - D-H-17-1
    - D-H-4-3
    - D-H-4-4
    proposed: []
    acceptance:
      A1: 929260.a683c5.bee42b.c26298
      A2: 929260.a683c5.6ad3ca.b7b137
      A3: 929260.a683c5.497dfd.44acef
      A4: 929260.a683c5.7f8878.2c28ec
      A5: 929260.a683c5.e1970e.a30d69
      A6: 929260.a683c5.6cefb2.2ac46f
      A7: 929260.a683c5.5a8f17.7cd8a4
      A8: 929260.a683c5.cf62ca.ea08b1
      A9: 929260.a683c5.80b79d.1a10f8
      A10: 929260.a683c5.da9c3d.fd36b8
      A11: 929260.a683c5.d07611.1be128
      A12: 929260.a683c5.709998.51b811
      A13: 929260.a683c5.c31f28.9ae356
      A14: 929260.a683c5.efedf9.187aeb
      A15: 929260.a683c5.ebf171.e20e3e
      A16: 929260.a683c5.48d2a4.df2da1
      L1: 25bf8e.6a32ab.84ca4e.be8ec8
      L2: 25bf8e.cdc6b1.cf775f.762d25
      L3: 25bf8e.6a32ab.68af1a.88bf0d
---
# H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, and a project may take a data-classification template whose gate escalates what is unclassified (0.16.0)

## Deferrals taken: 1 (1 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-11-4 | harness | owner | The guard warns when a shell command writes a source file through a heredoc whose text holds a backslash escape, the case of `write-escapes-with-the-file-tool-not-a-heredoc`, which this unit ships as a seed (decision 9) | A3 | every shell command an agent runs |

## Context

Three things meet in this unit, all placed here by the owner.

**Lessons.** The gap register of 2026-12-08, section 5, compared the
originating harness's memory files with the seed rules. A read-only review on
2026-12-10 opened every candidate's source in full and compared it with the
seeds and local rules here: 23 lessons are new or only partly covered, and 6
existing seeds lack a part the source holds. The register's "about 30 more"
generic lessons are not listed anywhere; the 23 are the ones that can be
sourced. The owner ruled (2026-12-10) that the style lesson and the
multi-vendor lessons ship as craft seeds.

**This repository's generic rules.** Eight of the ten local rules hold for
any project once their references to this repository are removed.
`a-layout-change-ships-its-migration` is about IntelliRig's own migrations
and stays local; `the-rig-checks-itself-before-green` is about this
repository running its own harness and stays local.

**Data classification.** The paper's determinism claim is `T_allowed =
T_possible ∩ T_classification ∩ T_judgement` (Section 12); the gap register
of 2026-12-10 found the classification term absent (rows K1 to K6). The
originating harness classified every store of its product into bins, with a
decision tree that escalates an unknown to the owner and invariants tested
in CI; the paper generalises the bins into six classes. The owner ruled
(2026-12-10): a template a project may take or leave, never imposed; with an
opt-in gate; three bins by default, mapped to the paper's six classes; all of
it in this one unit.

## Locked decisions

1. **The lessons ship as written in section A,** each restated generically:
   no product, customer, vendor product or project name, and no name of the
   originating project (the naming gate checks the last). The owner's
   approval of this plan is the ruling on the list; a lesson the owner
   strikes before approving is removed from section A first.
2. **A source's strikes are evidence, not occurrences.** A new seed's
   `occurrences` are empty; its `evidence:` says what kept happening, in
   what kind of system, and how many times the source recorded it.
3. **Every new seed is resident and carries a short index line.** Its
   `index:` holds a section, an order and a `hook` of at most 120
   characters, written as the warning (paper, Section 18). A route other
   than resident needs the owner's standing ruling per rule in every
   project, so none is declared. Measured 2026-12-10: the index is 19,322
   of 24,400 bytes, its rule lines average 218 bytes; 25 hooks of about 130
   bytes keep it near 93% of the budget, where 25 full descriptions would
   pass it.
4. **Every new seed declares its enforcement and how to apply it.** A lesson
   a project can check with its own test says so in How to apply; the seed
   is `prose` with that reason. None reaches the strike threshold, so none
   owes a planned check (`compiler.resolve_refs`).
5. **Partial transfers amend the existing seed** (section A, P1 to P6), each
   change listed; nothing else in those files changes.
6. **A local rule ships by moving.** Its file moves to `seeds/rules/<scope>/`
   under the same name, in the adopted form (`origin: adopted`, its
   `evidence:`, references to this repository removed, a new enforcement
   ref where its old one names a test here). This repository's strikes on it
   move to an overlay in `rules/local/overlays/<name>.md` (`extends:
   intellirig/<name>@dev`, `occurrences`), so the strike count and the
   compiler's verdict here do not change. Two merges: L6 into
   `the-plan-is-in-its-gate-form-before-the-owner-rules`, P3 into
   `write-escapes-with-the-file-tool-not-a-heredoc`; the approval-time bullet
   of `a-change-the-guard-judges-by-leaves-every-repair-open` moves to
   `plan-approved-before-code` (P5).
7. **The classification template.** `seeds/templates/classification.json`
   holds four bins and the place for unclassified stores, each bin mapped to
   the paper's classes:

   | bin | paper classes | on an actor's exit | consent |
   |---|---|---|---|
   | `institution` | Institutional, Attributed-Institutional | reassigned; attribution frozen where it matters | not applicable |
   | `shared-by-consent` | Shared-by-Consent | the person's live copy leaves; the institution keeps a frozen snapshot only with consent given in the system, to a version of an agreement | yes, in-system only |
   | `personal` | Personal | removed | not needed |
   | `never-transferable` | Inalienable | removed; never copied, with or without consent | none |
   | `unclassified` | Unclassified | not permitted to stay | resolves to Escalate |

   `seeds/templates/data-ownership.md` is the human reference a project
   fills in: the bins, a decision tree for a new store that ends in "ask the
   owner", never in `institution`, what happens on exit and on join, and
   common misclassifications. `seeds/templates/classification-article.md`
   is an optional constitution article: what is stored is classified, an
   unknown store is the owner's call, and the never-transferable bin holds
   with or without consent.
8. **The gate,** `python -m intellirig.classification --check`, a line in
   the gates manifest, does nothing while `classification.enforce` is
   false (the default). On, it reads `classification.file`
   (`rig/classification.json`) and fails:
   - a store whose bin is not a declared bin;
   - a store in `unclassified`, naming the owner role: classifying it is
     their call (Escalate, paper Section 9);
   - a tracked file that matches the file's `inventory` globs and belongs
     to no store (exhaustive), naming the file;
   - a tracked file that belongs to two stores (disjoint), naming both;
   - a store committed in one bin and staged in another, unless its entry
     names `ruled: <id>` and that ruling is in the rulings store: moving
     data between bins is a constitutional change, not a fix to a test
     (paper Section 9).
9. **The heredoc guard entry** (D-H-11-4). A `warn` entry in
   `seeds/guard/rules.json`, mirrored in `adapters/claude-code/guard-rules.json`:
   a shell command that writes a file under the repository through a
   heredoc whose body holds a backslash escape (`\n`, `\t`, `\\`, `\"`) is
   warned, citing the rule. A heredoc with no escape is not warned. `warn`,
   not `deny`: the owner promotes an entry to deny after observing it.
10. **`rig classify`.** `--adopt` writes `rig/classification.json` and
    `rig/data-ownership.md` from the templates, sets
    `classification.enforce`, and adds the article to a draft constitution.
    On a ratified constitution it writes the two files and leaves the
    constitution untouched, printing the article for the person to add and
    ratify: an agent never ratifies. It refuses when the file exists.
11. **Offered, never imposed.** `rig init` asks whether to take the template
    (default no); `rig update` offers it to a project that has not taken it,
    yes or no, and with no terminal prints the offer and adds nothing.
12. **A seed rule for it,** `a-new-store-is-classified-before-it-ships`
    (practice), enforced by the gate of decision 8.
13. **0.16.0, no migration.** Nothing moves in a project: the new keys
    default to off, the new seeds arrive as an update brings every seed, and
    the template is written only on adoption. In this repository the local
    rules move (decision 6), which is this repository's own layout.
14. **Context Rights wait.** The guard refusing to load a classified store
    into an agent's context (paper Section 18) needs every store mapped to
    paths and is declared as a deferral (section E).

## Do-not-repeat lookup

Run 2026-12-10 with `rig causal_graph --query-files` on
`core/intellirig/config.py`, `init.py`, `update.py`, `__init__.py`,
`constitution.py`, `rules.py`, `seeds.py`, `registry.py`,
`core/hooks/fast-gates.txt`, `seeds/guard/rules.json`,
`adapters/claude-code/guard-rules.json`,
`adapters/claude-code/tests/test_guard.py`, `seeds/templates/constitution.md`,
`seeds/seed.json`, `rig.config.json`, `spec/constitution.md`,
`spec/rule-format.md`, `spec/gates.md`. It runs again over the files
actually changed, written by `rig lookup --write` into the audit record at
code complete.

Rules returned:
- `a-layout-change-ships-its-migration`: decision 13; nothing moves in a
  project. Checked again at code complete.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan was
  checked with `plan_gate --status` and `acceptance_table --check` before it
  was presented.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: every rule and test
  holding an escape is written with the file tool; decision 9 builds the
  warning.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-11-4 | harness | take (owner) | Decision 9 |
| D-H-10-1 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-3 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-4 | harness | leave (owner) | Refusing writes to the seal root is sealing |
| D-H-10-7 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-10-8 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-12-1 | harness | leave (owner) | Seeds from other sources are not this unit |
| D-H-12-2 | harness | leave (owner) | `--seeds own` is not this unit |
| D-H-4-3 | decision | leave (owner) | A ruling on update defaults; decision 11 offers and never imposes |
| D-H-4-4 | fix_tested | leave (owner) | Agent detection at install is not this unit |
| D-H-10-6 | harness | leave (owner) | (Amendment 1) The compiler under a seal is not this unit; the amendment changes only a warning in `memory.py` |
| D-H-17-1 | harness | leave (owner) | (Amendment 2) Waits on Cursor's and Codex's hook payloads; the heredoc check does not touch the publish check |
| D-H-11-3 | harness | leave (owner) | (Amendment 2) Repairs that two checks block is the guard's own work, not a warning added beside it |
| D-H-10-9 | sensitive | leave (owner) | (Amendment 2) Secrets are not this unit |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- The originating project, its product, its stores, its customers and its
  vendors are not named in any file, commit message or record; a lesson is
  restated, never copied: `no-personal-data-in-committed-artifacts`.
- Nothing a project left off is switched on by an update without the
  person's yes (decision 11, D-H-4-3).
- An agent never ratifies the constitution, here or in a test project:
  `a-person-makes-the-ruling`.
- No rule or test holding an escape is written through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- `rig classify --adopt` is never run on this repository's real records to
  see what it does: `never-test-a-tool-against-a-real-record`.
- Nothing is called green before L3: `the-rig-checks-itself-before-green`.
- No commit and no push without the owner's word; no `--no-verify`.

## A: The lessons

New seeds. Each line: name, scope, the generic sentence its `description:`
holds, the source's recorded strikes, and the check a project can add.

| # | name | scope | rule | strikes | a project's check |
|---|---|---|---|---|---|
| L1 | `test-on-the-inputs-production-passes` | practice | A replay, backtest, dry run or test is fed the values, config, bytes and state production has at that step of the flow, never values corrected later or built by hand; a caveat explaining the gap deletes the check | 12 | a plan row naming the probe of the real input |
| L2 | `a-new-surface-carries-the-label` | craft | A new read surface that serialises an internal id adds the human label beside it, built by the builder that already makes it, scoped as the entity is shared | 6 | a lint listing serialised `*_id` keys with no label |
| L3 | `committed-config-is-not-the-running-config` | practice | A committed manifest or env file is prose: read the value off the workload that consumes it before concluding, because repository sources agree with each other and drift together; a default that needs a separate deploy step is the one harmless when forgotten | 4 | none: a person's probe |
| L4 | `an-asserted-line-moves-with-its-test` | practice | A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes" | 3 | a gate requiring the asserting tests staged |
| L5 | `decide-before-the-first-write` | craft | A flow that can reject an item runs every check that can reject it before its first durable write; a record a rejected item left is fixed by moving the decision, never by adding an undo | 2 | a syntax-tree test that rejections precede the first write |
| L7 | `report-only-what-was-observed` | craft | User-facing figures state only what was observed, with its count, period and source, never hedging about what the data might miss; diagnostics go on internal pages | 1 | none |
| L8 | `the-owners-dev-loop-is-handed-to-them` | practice | When the owner runs a step of their own development loop (rebuilding or recreating a local service), the agent says what to run and waits for their confirmation | 1 | a guard entry over the commands the project lists |
| L9 | `a-style-rule-lints-every-copy-surface` | practice | A copy-style rule the owner sets is enforced by a lint whose surfaces cover every place user-facing copy is written, model-generated text included; each restatement by the owner is a strike. The style itself is the project's | 5 | a check that the lint's globs cover the folders holding copy |
| L10 | `confirmation-is-enforced-by-the-server` | craft | A confirm-before-spending step is enforced by the server (an estimate recorded under a hash of the arguments, consumed on execute), never by instructions to a model client, because some clients skip the estimate | 0 | a test that execute without a matching estimate is refused |
| L11 | `scope-claim-read-in-both-forms` | craft | Code reading scopes from a token takes the union of the space-separated `scope` string and the `scp` array, because identity providers emit either | 0 | a unit test with each form |
| L12 | `signature-uri-uses-the-forwarded-host` | craft | Behind a proxy, a signature bound to a URI is verified against the forwarded host and scheme, never the incoming Host header, and the URLs registered for signing come from a configured public base | 0 | a unit test behind a proxy header |
| L13 | `stage-by-the-tracked-case` | craft | On a case-insensitive file system, stage a file by the case git tracks and check the commit's file list, because a pathspec in another case stages nothing and the commit still succeeds | 0 | a hook comparing staged with intended paths |
| L14 | `naive-datetimes-coerced-before-comparing` | craft | A datetime from a store that returns naive values is set to UTC before it is compared with an aware one; the crash waits until a row with the field set exists | 0 | a test with the field set |
| L15 | `check-for-an-llms-txt-first` | practice | Before crawling a vendor's documentation, fetch `/llms-full.txt` or `/llms.txt` at its root; where they are silent, a probe of the live service is still the fallback | 0 | none |
| L16 | `a-changed-return-shape-audits-every-consumer` | craft | When a function's response shape changes, find every consumer of the old key, renderers and prompt examples included, because a dictionary swallows a missing key | 2 | a type check or code index |
| L17 | `a-reservation-settles-on-every-exit` | craft | A workflow holding a reservation (credits, quota, a lock) settles or releases it on every terminal path, each driven by a test that nothing is left held; quote the worst case, settle the actual | 1 | a test per terminal path |
| L18 | `never-rebind-a-grant` | craft | A grant is never silently rebound to another resource than the one consented to; deny and ask the user to authorise again, because a fallback spends consent given for something else | 1 | a test of the deny path |
| L19 | `never-edit-a-repository-another-agent-holds` | practice | A change needed in a repository another agent owns is written as a complete handoff document here, never as a direct edit | 0 | a guard entry over that repository's paths |
| L20 | `one-config-key-one-meaning` | craft | When flows sharing a pipeline write one config key with different meanings, a destructive action is gated on the flow, never on whether the key is present; a new entry flow checks every key the pipeline reads | 1 | none |
| L21 | `persisted-generated-output-is-frozen` | craft | Output stored when it was generated keeps the old behaviour after a fix, so a fix is verified with freshly generated output, never by replaying a stored item | 1 | none |
| L22 | `one-to-many-needs-two-limits` | craft | A selection across a one-to-many relationship asks for two limits (parents, and children per parent), "all" resolves to a finite ceiling, and the estimate and the work call the same planner | 0 | a test that the work produced no more than planned |
| L23 | `tenant-key-at-every-write-and-job` | craft | A tenant key is set at every constructor of a tenant-scoped record and passed at every job enqueue, enforced once in the shared dispatcher, never defaulted; a fix covers every path to the task | 3 | a syntax-tree test over constructors and enqueue calls |

Amended seeds (partial transfers):

| # | seed | what it gains | strikes |
|---|---|---|---|
| L6 | local `the-plan-is-in-its-gate-form-before-the-owner-rules` (shipping, decision 6) | the path table is rebuilt from the files changed at code complete and after every amendment that touches new files | 2 |
| P1 | `check-freshness-before-trusting-a-derived-store` | a long-lived server checks that its own loaded code is current before it rebuilds or writes, and reports itself broken, writing nothing, when it is not | 2 |
| P2 | `scan-what-ships-at-the-start` | a scanner that judges a release runs by pinned digest; a pin moves only to a vendor release that verifies; a broken pin means not scanned, never a fall back to a tag | 1 |
| P3 | local `write-escapes-with-the-file-tool-not-a-heredoc` (shipping) | any content holding quotes, newlines or shell-sensitive characters (commit messages, inline code, JSON) goes through a scratch file; switches are spelled in full | 2 |
| P4 | `audit-after-every-sub-unit` | a release that adds, renames or serialises fields checks that the keys producers write are the keys consumers read | 0 |
| P5 | `plan-approved-before-code` | an approval is recorded at the time of the owner's message in the transcript, never the clock at recording | 2 |
| P6 | `local-state-is-not-evidence` | a local service reached by a host port may be another, stale instance on the same port; a probe returning implausibly little suspects the wrong instance first | 0 |

## B: This repository's generic rules ship

By decision 6: `a-test-never-imports-from-conftest` (ecosystem, applies to
Python), `check-the-environment-the-person-runs`,
`read-back-what-a-tool-wrote`, `normalise-before-converting-a-fixture`,
`look-up-a-record-by-the-name-its-writer-gave-it`,
`a-change-the-guard-judges-by-leaves-every-repair-open`,
`write-escapes-with-the-file-tool-not-a-heredoc` (with P3),
`the-plan-is-in-its-gate-form-before-the-owner-rules` (with L6). Each loses
its references to IntelliRig's own units, paths and commands, and names a
`rig` command where it named `python core/intellirig`.

## C: The heredoc warning

Decision 9, with its test in `adapters/claude-code/tests/test_guard.py`, and
the Cursor and Codex guard lint counting it.

## D: Data classification

Decisions 7, 8, 10, 11 and 12: `core/intellirig/classification.py` with its
`RIG` metadata, the manifest line, the config keys (`classification.enforce`,
`classification.file`), the three templates, `rig init` and `rig update`,
the seed rule, and `spec/classification.md`.

## E: The remainder declared

At this unit's release, as deferrals on its entry:
- Context Rights in the guard (decision 14; gap register 2026-12-10, K6).
- From the gap register of 2026-12-08, its medium and low rows, as ruled
  (owner, 2026-12-08): D7 a generated records index; D8 class matches
  location; D9 oracle questions routed to the rulings store; D11 generated
  registries, safe document moves and a generated current-state section;
  D12 a probe policy; C14 a scorecard MCP server and session telemetry;
  C15's smaller items; R11 a memory oracle with a deadline and
  `memory_health` as an MCP tool.
- Each check a lesson in section A names that IntelliRig itself could
  build: L4's gate and L6's rebuild of the path table.

## F: Release

0.16.0: `__init__.py`, `seeds/seed.json`, `rig.config.example.json`; the
change-log entry; `rig regen`.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next in sequence after H-18.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `rules.check`, `compiler --check` with `resolve_refs` on, and the naming gate over every new and amended seed | every rule well formed, with an `index:` hook of at most 120 characters, an enforcement, a How to apply, and no name the gate holds | L1 2026-12-10: compiler --check (resolve_refs on) and privacy --check ok; tests/test_self_hosted.py::test_a_rule_this_repository_ships_is_in_the_adopted_form and core/tests/test_compiler.py::test_every_shipped_rule_is_well_formed_and_adoptable pass |
| A2 | auto | PASS | n/a | `memory --check` after `rig regen` in this repository | the index within `memory.index_budget`; no rule lost; each shipped local rule's strikes read through its overlay with the same count | L1 2026-12-10: memory --check ok after rig regen (index within budget); core/tests/test_seed_rules.py::test_this_repository_reads_its_seeds_in_place_and_keeps_its_overlays_apart passes |
| A3 | auto | PASS | n/a | the guard on a shell command writing a repository file through a heredoc holding `\n`; the same heredoc with no escape; one writing outside the repository | warned, citing the rule; not warned; not warned | adapters/claude-code/tests/test_guard.py::test_a_heredoc_carrying_an_escape_warns_unless_it_writes_outside_the_repository passes; the entry warned on four real heredocs in this unit (audit finding 5) |
| A4 | auto | PASS | n/a | the classification gate with `enforce` off and no file | passes | tests/test_classification.py::test_a4_off_and_with_no_file_the_gate_passes and test_a4_a_classified_project_passes |
| A5 | auto | PASS | n/a | the gate on: a store in `unclassified`; a tracked file matching `inventory` in no store; a file in two stores; a store in an undeclared bin | each fails, naming the owner role, the file, both stores, the bin | tests/test_classification.py test_a5_* (unclassified store, unclaimed file, two stores, undeclared bin) pass |
| A6 | auto | PASS | n/a | the gate on: a committed store's bin changed with no `ruled:`; with `ruled:` naming a ruling the store holds; naming one it does not | fails, saying the change is constitutional; passes; fails naming the id | tests/test_classification.py::test_a6_a_bin_change_needs_a_ruling_the_store_holds and test_a6_classifying_an_unclassified_store_needs_no_ruling pass |
| A7 | auto | PASS | n/a | `rig classify --adopt` on a draft constitution; on a ratified one; with the file already there | writes both files, sets `enforce` and adds the article; writes both files, leaves the constitution and prints the article; refuses | tests/test_classification.py test_a7_* (draft, ratified, already there) pass |
| A8 | auto | PASS | n/a | the template read by a test | every bin maps to the paper's classes, and each of the six classes appears exactly once | tests/test_classification.py::test_a8_every_bin_maps_to_the_paper_s_classes_each_exactly_once passes |
| A9 | auto | PASS | n/a | `rig init` answering no and yes; `rig update` on a 0.15.0 project answering yes; the same with no terminal | no file and `enforce` off; the files and `enforce` on; adopted; nothing added and the offer printed | tests/test_classification.py test_a9_* (init no and yes, update yes, no terminal, not offered again) pass |
| A10 | auto | PASS | n/a | `rig update --dry-run` on a fixture 0.15.0 project | the new seeds listed, with the shipped local rules among them | tests/test_classification.py::test_a10_the_dry_run_lists_the_new_seeds_with_the_shipped_local_rules passes |
| A11 | auto | PASS | n/a | (Amendment 1) `rig harvest` on a fixture home with two memory files for the project and one for another | the two listed with their text and hash, not landed; the other project's not listed | tests/test_harvest.py::test_a11_lists_this_project_s_memory_with_text_and_hash_not_landed passes |
| A12 | auto | PASS | n/a | (Amendment 1) `rig harvest --land` a file into a rule that exists; into a path that does not; `--dropped` | a row with the file's hash and the path; refused naming the path, nothing recorded; a row marked dropped | tests/test_harvest.py::test_a12_landing_records_the_hash_and_path_and_refuses_a_missing_path passes |
| A13 | auto | PASS | n/a | (Amendment 1) `rig harvest --delete` answering yes: a landed file, a dropped file, a file never landed, a landed file changed since; then with no terminal | the landed and dropped files deleted; the other two kept, each with its reason; with no terminal nothing deleted and each listed | tests/test_harvest.py::test_a13_delete_removes_only_what_landed_unchanged_and_only_on_yes and test_a13_a_no_keeps_the_file pass |
| A14 | auto | PASS | n/a | (Amendment 1) `rig init` and `rig update` on a project whose agent keeps memory outside; `memory --health` | each lists the files and the steps; the health warning names `rig harvest` | tests/test_harvest.py::test_a14_setup_and_health_name_rig_harvest and test_a14_init_and_update_print_the_note pass |
| A15 | auto | PASS | n/a | (Amendment 1) `rig init` with a wheel folder, requirement in pyproject.toml; and in requirements-dev.txt | no committed file names the folder; the requirement is in the `harness` group; the setup section gives the uv.toml line and `uv sync --group harness` | tests/test_wheel_folder.py::test_a15_no_manifest_names_the_folder_and_the_requirement_is_in_harness passes |
| A16 | auto | PASS | n/a | (Amendment 1) `rig update` on a project whose pyproject.toml holds the `find-links` line init wrote and the requirement in `dev`: yes; no terminal; a `find-links` line naming another folder | the line removed and the requirement in `harness`; nothing changed and the offer printed; that line kept | tests/test_wheel_folder.py test_a16_* (the install's line, another folder kept, requirements-dev, update yes and no terminal) pass |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record, then the release run with the change log staged | every gate and shard passes | 2026-12-10, rig gates on the staged change (94 files, drafts held out): every gate and all four test shards ok except the plan gate (A1-A16 then unmarked) and causal_graph --check (rebuilt before staging; rebuilt after, current; confirmed by L2); audit, L1 |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-10, fresh clone of HEAD with the staged change applied (95 files): rig join exit 0 (two known advisories); rig gates the same, gate for gate, the plan gate's refusal on rows then open the only one; audit, L2 |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | owner, 2026-12-10T23:24:10Z: "L3 accepted with those items left outside H-19"; health passes but the canary WARN (M2); every gate passes but the plan gate, cleared by the commit; D-H-10-5 called, the AGENTS.md and code-graph advisories and the bench left outside (audit, L3) |

## Post-implementation audit

Record at `docs/records/audits/H-19-audit.md`, from
`seeds/templates/audit-record.md`: the lookup written by `rig lookup
--write`, every rule it surfaces answered; the standard passes; the "Tools
used" table; a check of every new and amended seed against its source for
names the naming gate does not hold (product, store and vendor product
names); L1, L2 and L3.

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. In a project: `pip install -U intellirig`, then `rig update`, and answer
   its offers.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | In a scratch project on 0.16.0: `rig classify --adopt`, add a store in `unclassified`, commit | the commit refused, naming the owner role | |
| P2 | probe | In a new Claude Code session in a scratch clone: ask for a file written through a heredoc holding `\n` | the guard's warning citing the rule | |

## Rollout: NONE

## Deliberately not built

- This repository does not adopt the classification template here. Adopting
  it classifies the rulings store and the bench, which keep how a person
  decides (gap register 2026-12-10, K9): the owner's call, in a unit of its
  own.
- Lessons about the originating product itself, and anything tied to one
  vendor once restated.
- A route other than resident for any new seed (decision 3).

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

## Deferred

- None yet.

## Amendment 1: an agent's memory outside the repository is harvested into it with the person's consent, and a machine's own wheel folder is never written into a shared file

Found by the owner setting up another project with 0.15.0, 2026-12-10, and
placed in H-19 by the owner the same day.

**The memory.** `memory --health` already warns when an agent keeps memory
files for a project outside the repository (Claude Code's per-project
`memory/` folder), and says to compile them into rules. Nothing helps do
that, and nothing removes them once done, so the setup the owner ran found
rules there and had no way to move them.

1. **`rig harvest`** lists each memory file the agent keeps for this project
   outside the repository (Claude Code's folder; others are a deferral), with
   its text and a hash, and whether it has landed. Nothing is read from it
   automatically into the record.
2. **Landing.** For each lesson in a file, the agent drafts a project rule in
   the project's own rules folder (`origin: induced`, its `evidence` saying it
   came from the agent's memory and when), or a log entry, and presents each
   to the person, who keeps, edits or drops it. An instruction the person once
   gave becomes a ruling only from their words typed now, as an ordinary
   message (`rig rule`), so the transcript proves it (D-H-16-1).
   `rig harvest --land <memory file> --into <path>...` records, in
   `rig/records/memory-harvest.json` (append-only), the file's hash and each
   path that now holds what it said; `--dropped` records that the person
   dropped the rest. It refuses a path that does not exist in the repository.
3. **Deleting.** `rig harvest --delete` removes only a memory file whose
   current hash is recorded as landed or dropped, each with a yes or no asked
   at a terminal. With no terminal it deletes nothing and lists what it would
   delete, so the person runs it: the agent cannot answer the question. A
   file changed since it was landed is kept, and said so.
4. **Setup asks for it.** `rig init` and `rig update`, finding such files,
   print them and the three steps; the bootstrap skill presents them to the
   person. `memory --health`'s warning names `rig harvest`.

**The wheel folder.** `rig init` with a wheel folder (`find_links`) writes it
into `pyproject.toml` (`[tool.uv] find-links`) or `requirements-dev.txt`
(`--find-links`): shared, committed files. The folder is one machine's path,
so on another machine, in CI and in a container build every install of the
project's dependencies fails. IntelliRig is also not yet on an index, so
there an install of the development group fails even without the line.

5. **No machine's path in a shared file.** `rig init` never writes a wheel
   folder into a file the project commits. The Development setup section it
   writes says that each machine names the folder once in its own installer
   settings (for uv, the user-level `uv.toml`), with the exact line to add.
6. **The requirement in a group of its own.** In `pyproject.toml` the
   requirement goes in a dependency group named `harness`, not `dev`, so an
   install of the project's own development dependencies (CI, a container)
   does not need IntelliRig; a member installs it with `uv sync --group
   harness`, which the setup section says.
7. **Existing projects.** `rig update` offers, yes or no, to remove a
   `find-links` line `rig init` wrote into a shared file and to move the
   requirement to the `harness` group; with no terminal it adds nothing and
   prints the offer. It never touches a line the project wrote itself
   (one naming a folder the install did not record).

Acceptance: A11, A12, A13, A14, A15, A16.

## Amendment 2: the guard file's deferrals get rows, and the path table is checked against what changed

Found by this unit's plan gate at commit time, 2026-12-10, once L1 to L3
were settled. Decision 9's heredoc warning needed a guard kind of its own
(audit, finding 4), written in `adapters/claude-code/rig_guard.py`, a file the
plan did not list. The plan's lookup ran on the files the plan named, so the
three open deferrals on the guard have no row under `## Deferrals on the
path`. The gate stops at its first failure, so the release run (L1), which
failed on the acceptance rows still open, did not show it. This is the
second time: H-18's Amendment 1 was the same shape.

1. **The rows.** D-H-17-1, D-H-11-3 and D-H-10-9 have rows reading
   `leave (owner)`, each with its reason. None is this unit's work.
2. **The rule.** `rules/local/the-path-table-is-checked-against-what-changed.md`,
   for this repository: at code complete, before the release run, the
   lookup runs on the staged change and every open deferral on a changed
   file has a row in the plan; a file the plan did not list is a finding, and
   a missing row is an amendment put to the owner then, not after L3.
3. **The rule's check is planned.** The rule has two strikes, so its check
   is planned on deferral D-H-19-13: the plan gate reports every failing
   check of a plan in one run, so a missing path row shows while the
   acceptance rows are still open.
4. **Nothing else changes.** No decision, acceptance row or file the product
   ships changes.

## Appendix: decision history

- 2026-12-08: the comparison with the originating harness found the lesson
  gaps (register section 5). The owner ruled the order that makes lessons
  H-19 and the medium and low remainder deferrals, and asked for a draft.
- 2026-12-10: the owner placed a data-classification template in H-19, as a
  template a project chooses, after the comparison with the paper found the
  classification term absent. The owner then ruled: an opt-in gate; three
  bins by default, mapped to the paper's six classes; one unit; the style
  and multi-vendor lessons as craft seeds.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-10T23:28:20Z: rules for the plan's work, and every rule tied to one of the 21 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| a-new-store-is-classified-before-it-ships | task (rules_for_task over the plan's work) | fdd9caf8acaed9a84ff2d7c6807dab26609cc4afad7b99ee06dcf8aeba350fb2 |
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | 7ce557460093c03779353de00c81b0e006808d632eddfbdf9b3a00a2dcc17d05 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | b345fb96b9b36371b643460de6a0d654337bf1f127ba9778350f585ab431bec0 |
| the-path-table-is-checked-against-what-changed | task (rules_for_task over the plan's work) | ffdda9a841737b9ea95ab72904136c3ac61cb4210235eb8355e4a45e8d5ad537 |
| a-person-makes-the-ruling | task (rules_for_task over the plan's work) | 9786b12e8bcc0d74bc08d0e788318d5cb7bc99d3e79c73eb8aed83de8e3370dd |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 4cdaf16c171a9cd4fb63c12a30bf10e92418f10d179618bddeac391dfcf294bb |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | bc73593d96a9944c9014a7082d4a6d97196b83f179f750a4314df92ebb54f466 |
| two-strike-compile | task (rules_for_task over the plan's work) | 6f9e59e6dd4f18c887ab74ec19eb1af9550468b01aa7f0dd8a7aae5acc268451 |
<!-- refresh:auto:end -->
