# Specifications

One file per component. A spec states the contract: what the component
guarantees and what a variant must keep. Detail that would only repeat the
code lives in the module's docstring, which the spec links to, so the two
cannot drift apart.

Components are grouped by the functional bands of a working harness, as the
paper names them. This table is the one map of the components and their
status: the [README](../README.md) keeps its own table, by feature, and links here. A
module is a file of the `intellirig` package, under `core/`.

| Band | Component | Spec | Core module | Status |
|---|---|---|---|---|
| Guides | Rule format | [rule-format.md](rule-format.md) | `intellirig/rules.py` | Implemented |
| Guides | Templates: plan, acceptance table, test cases by kind, release runbook, audit record, log entry, rule | [plans.md](plans.md), [../seeds/templates/README.md](../seeds/templates/README.md) | `seeds/templates/`, `intellirig/acceptance_table.py` | Implemented |
| Guides | Librarian: every document classified, one authority per topic | [librarian.md](librarian.md) | `intellirig/librarian.py` | Implemented, with an MCP query server (`intellirig/docs_server.py`); the gate reports only until a project sets `librarian.enforce` |
| Graphs | Causal graph built from annotated records, with the record of where moved files went | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_graph.py`, `intellirig/moves.py` | Implemented, with an MCP query server (`intellirig/graph_server.py`) |
| Graphs | The do-not-repeat lookup: past entries, open deferrals and rules for every file a unit changed, written into its audit record (`rig lookup --write`) | [causal-grammar.md](causal-grammar.md) | `intellirig/lookup.py` | Implemented; required of change-log entries dated on or after `grammar.lookup_from`, which `rig init` sets to the install day |
| Graphs | Code graph (symbols, callers, impact) | [gates.md](gates.md) | an external tool a project declares in `code_graph`; `intellirig/code_graph_fresh.py` | The server is not part of IntelliRig. The check that its index holds the files git tracks is implemented: a level-2 run, only where `code_graph.files` is declared |
| Checks | Differential oracles: two sources that must agree, with a deadline on each finding | [self-evaluation.md](self-evaluation.md) | `intellirig/oracles.py` | Implemented: seven oracles and project-defined commands |
| Checks | Convention lints | pending | | Pending |
| Distribution | The package: no IntelliRig code in a project's tree; the project keeps what it produces; the requirement declared where the project keeps its dev tools; each clone joins | [distribution.md](distribution.md) | `intellirig/init.py`, `intellirig/join.py`, `intellirig/githooks.py`, `intellirig/guard.py`, `intellirig/update.py`, `intellirig/migrations/`, `intellirig/shipped.py`, `intellirig/requirement.py`, `intellirig/workflow.py` | Implemented; published to PyPI from 0.25.4, the wheel only, by a tag the owner pushes and approves |
| Distribution | The `rig` command: `rig <tool>` runs a tool of the installed package against the project you stand in; `rig help` lists the tools; `rig command` says which `rig` the shell finds | [distribution.md](distribution.md) | `intellirig/__main__.py`, `intellirig/command.py` | Implemented. `rig help` leaves out the short names `classify` and `test-runs` and the server modules |
| Distribution | Seeds: the rules, templates, constitution draft and guard entries a project starts from, imported whole into `rig/seeds/<source>/` and kept as published; the project's choices about them (`rig seeds review`, `accept`, `decline`) and its overlays stay its own | [distribution.md](distribution.md), [rule-format.md](rule-format.md) | `intellirig/seeds.py`; the data in `seeds/` | Implemented. At an update a new seed arrives proposed, unless the project set its seeds to be accepted at once, and a changed guard entry is held until a person reviews it |
| Distribution | The bootstrap skill, which runs the bootstrap protocol in Claude Code, Codex and Cursor (`rig init --install-skill` adds it to a machine) | [../BOOTSTRAP.md](../BOOTSTRAP.md) | `skills/intellirig-bootstrap/SKILL.md` | Implemented. The records hold live runs in Claude Code only: four test projects before IntelliRig was a package (the handoff of 2026-11-30) and one of the packaged skill (H-11's audit, 2026-12-03); none in Codex or Cursor |
| Distribution | Teams: what is shared, machinery kept apart from product; one command per clone (`rig join`) and one to rebuild every generated store, ending with the document catalog where the project keeps one (`rig regen`); personal mode, promotion to project mode, removal | [teams.md](teams.md) | `intellirig/separation.py`, `intellirig/join.py`, `intellirig/personal.py`, `intellirig/promote.py`, `intellirig/remove.py` | Implemented; personal mode for Claude Code only (D-H-20-1) |
| Distribution | Packs: optional additions inside the package, switched on by `packs` in the config. One ships, the supply-chain pack: scanners pinned by digest, a release scan, a dependency sweep with its commit gate, a native-file inventory, liveness and currency reports | [../packs/README.md](../packs/README.md), [../packs/supply-chain/README.md](../packs/supply-chain/README.md) | `intellirig/packs/supply_chain/` | Implemented against fakes; not yet run with a real container engine. The dependency sweep is run in this repository, by the built-in lookup |
| Enforcement | Commit and release gates: level 1 on every commit, level 2 on a release, which stops before its level-2 runs when a gate named in `release.stop_before_runs` fails; the pre-push hook and `rig gates --ci`, the binding check on the server; the test-run log, with flaky results and quarantine | [gates.md](gates.md) | `intellirig/gates.py`, `intellirig/ci.py`, `intellirig/workflow.py`, `intellirig/test_runs.py` | Implemented; the CI workflow is written for GitHub |
| Enforcement | Tests on every commit: an ordinary commit runs the test files that cover the code it changes, and a changed code file no test covers is refused (`rig testmap`) | [gates.md](gates.md) | `intellirig/testmap.py`, `intellirig/gates.py` | Implemented; off until a project sets `tests.select` |
| Enforcement | The commit-message gate: a sign-off naming the committer, a waiver's words, the unit of work in the subject | [gates.md](gates.md) | `intellirig/commit_msg.py`, `intellirig/units.py` | Implemented; three switches, each off by default. `rig init` turns `unit` on in project mode |
| Enforcement | The script check: a shell or PowerShell script is linted before an agent runs it and before it is committed | [gates.md](gates.md), [../adapters/claude-code/README.md](../adapters/claude-code/README.md) | `intellirig/script_check.py`, `intellirig/ps_script_check.ps1` | Implemented. The guard's part is on wherever its seed entries are. The commit gate is offered at install and by `rig update`, and where taken it reports only until the project sets `scripts.enforce` |
| Enforcement | The naming gate: a term the project never names is kept as a hash, and a commit that names one is refused, naming the line and never the term | [gates.md](gates.md) | `intellirig/privacy.py` | Implemented; passes until a project lists a hash in `privacy.term_hashes` |
| Enforcement | The instruction-file ratchet: an agent's instruction file grows only with a log entry naming it | [gates.md](gates.md) | `intellirig/ratchet.py` | Implemented |
| Enforcement | Release artifacts: a release carries, where each applies, its scan record, its audit's tools table, a probe row, a parallel-paths row and its documentation sweep; a changed file that `release.docs_cover` matches and no document describes is refused unless the sweep says why | [gates.md](gates.md) | `intellirig/release_artifacts.py` | Implemented; a level-2 run a project adds when it keeps audits. The cover check checks nothing while `release.docs_cover` is empty, its default |
| Enforcement | Judgment compiler promotion gate; a project's rule offered to other projects (`rig contribute`) | [judgment-compiler.md](judgment-compiler.md) | `intellirig/compiler.py`, `intellirig/contribute.py` | Implemented |
| Enforcement | Session guard on agent tool calls: deny, warn, or ask the person | [../adapters/README.md](../adapters/README.md) | `adapters/claude-code/rig_guard.py`, `adapters/codex/codex_guard.py`, `adapters/cursor/cursor_guard.py`, run through `intellirig/guard.py` | Implemented for Claude Code, Codex and Cursor; Codex, which has no ask, refuses where the others ask, but for an entry that says to warn there (the reminder at the next plan in a session that closed a unit, H-29). Claude Code's is run in live sessions, and in real `claude -p` sessions before each release (H-13); Codex's and Cursor's are not yet run live, and file reads do not yet reach the guard in either (D-H-10-10, D-H-13-2) |
| Enforcement | Plan approved before code; acceptance settled before commit; an approval sealed to the text approved (`rig approve`) | [plans.md](plans.md) | `intellirig/plan_gate.py`, `intellirig/approve.py`; transcript proof in `adapters/claude-code/` | Implemented; off until a project sets `plan.enforce` |
| Enforcement | Threat model: what the harness protects, from whom, and how far each defence goes (L0 to L3) | [threat-model.md](threat-model.md) | | Written; the harness stands at L0 and part of L1 |
| Enforcement | Sealed mode: the trust root moved out of the agent's reach, sealed one level at a time, on Linux, macOS and Windows | [sealed-mode.md](sealed-mode.md) | | Designed; not built |
| Enforcement | Harness surface: the harness declares what it may consist of | [surface-and-registry.md](surface-and-registry.md) | `intellirig/surface.py`; session check in `adapters/claude-code/` | Implemented |
| Record | Causal grammar and change-log lint | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_grammar.py`, `intellirig/changelog.py`, `intellirig/causal_lint.py` | Implemented |
| Record | Deferral ledger | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_graph.py --open` | Implemented, with the settlement schedule in `intellirig/settlement.py` |
| Measurement | Duty scorecard: one row per unit, read at its commit | [self-evaluation.md](self-evaluation.md) | `intellirig/scorecard.py` | Implemented; the surprise-log bit pending |
| Measurement | The sessions ledger: one committed line per agent session and commit, with the models that made its calls, the guard's refusals by rule and, where the agent reports them, tokens, context and compactions (`rig sessions`). A commit that closes a unit says the next starts best in a new session and marks the sessions that worked on it; the line counts the prompts at a new plan in such a session (H-29) | [self-evaluation.md](self-evaluation.md), [plans.md](plans.md) | `intellirig/sessions.py` | Implemented (H-26); tokens and context for Claude Code and Codex, compactions for Claude Code only. A closing commit is not seen in personal mode (D-H-29-5) |
| Measurement | The status page (`rig status`): every component, the stage it fires at and its state. The story page (`rig story`): the project over time, each rule's life, a strike its check refused told apart from one that got through and the refused attempts drawn as one step | [self-evaluation.md](self-evaluation.md) | `intellirig/status.py`, `intellirig/story.py`, `intellirig/story_page.html`, `intellirig/mark.py` | Implemented |
| Measurement | Memory: an append-only rule manifest, recall routes, rules ranked for a task, health and replay; the index every session loads; agent memory outside the repository harvested into it (`rig harvest`) | [memory.md](memory.md) | `intellirig/memory.py`, `intellirig/harvest.py` | Implemented. `rig init` sets `memory.enforce`; where it is not set the gate reports only. `rig harvest` reads Claude Code's memory folder only |
| Foundation | Rulings: what the owner decided, in their own words, with proof they typed them | [rulings.md](rulings.md) | `intellirig/rulings.py` | Implemented |
| Foundation | Roles: people in every role ask the codebase through Claude in Slack, and their rulings, given as GitHub reviews, hold the merge | [roles.md](roles.md) | `intellirig/roles.py`, `intellirig/skills.py` | Implemented (H-25); GitHub only (D-H-20-6) |
| Foundation | The constitution: articles, what holds each, ratification by signature | [constitution.md](constitution.md) | `intellirig/constitution.py` | Implemented; rules citing articles, and enforcement at tool-call time, pending |
| Foundation | Data classification: every store in one bin, an unclassified store escalated to the owner, a bin changed only by ruling | [classification.md](classification.md) | `intellirig/classification.py` | Implemented as a template a project may take; off until it does. Context Rights in the guard pending |
| Checks | Leased enforcers: black-box gates from an outside authority, under a recorded delegation | [enforcers.md](enforcers.md) | `intellirig/enforcers.py` | Implemented; signed engines and proven delegation pending |
| Measurement | The bench: depth per decision class, reversal rate per person | [bench.md](bench.md) | `intellirig/bench.py` | Implemented; shadow rulings and scoring pending |
| Measurement | Judgment receipts | [self-evaluation.md](self-evaluation.md) | `intellirig/receipts.py` | Implemented; transcript-derived figures pending |
| Substrate | Configuration: one reader of `rig.config.json` for every tool, with a default for every key; an unknown key is refused | "The configuration", below | `intellirig/config.py`; an example in `rig.config.example.json` | Implemented |
| Substrate | MCP lifecycle contract and health probe | [mcp-lifecycle.md](mcp-lifecycle.md) | `intellirig/mcp_lifecycle.py`, `intellirig/mcp_server.py`, `intellirig/mcp_stdio.py`, `intellirig/mcp_health.py` | Implemented |
| Substrate | Tool registry generated from declarations | [surface-and-registry.md](surface-and-registry.md) | `intellirig/registry.py` | Implemented |
| Substrate | Install verifier | [../BOOTSTRAP.md](../BOOTSTRAP.md) step 6 | `intellirig/verify.py` | Implemented |

"Pending" means the component exists in the originating practice and has not
yet been generalized into this repository. Bootstrap lists pending components
under "what is not installed".

A status says what the code does when a project has not chosen: "reports
only" is a gate that runs, prints what it would refuse and passes; "off" is a
gate that checks nothing until its switch is set.

## The configuration

A project's settings are in `rig.config.json`, which every tool reads
through `intellirig/config.py`. Every key is optional and takes the default
in `DEFAULTS` there. A key the reader does not know is refused, so a
misspelled key never reads as a setting that was applied; a key that starts
with `_` is a comment. A commit is judged by the config committed before it,
except for five keys that say where files are (`registry.scope`,
`registry.tools_dir`, `registry.guard_rules`, `mcp_servers` and `seeds`),
which a commit that moves the files moves with them. `paths` is not among
them: it is judged as committed. `rig.config.example.json` shows some of the
keys with values; the table lists every top-level key and the document that
explains what it governs.

| Key | What it sets | Explained in |
|---|---|---|
| `owner_role` | The role whose approvals and rulings the harness records; a word, not a person | [plans.md](plans.md), [rulings.md](rulings.md), [judgment-compiler.md](judgment-compiler.md) |
| `work_unit` | What a unit of planned product work is called (`phase`, `milestone`, `ticket`): it starts a commit's subject and names a plan | [gates.md](gates.md), [plans.md](plans.md) |
| `mode` | `project`, the harness committed and binding the team, or `personal`, one member's in their own clone | [teams.md](teams.md) |
| `paths` | Where each record and store is kept: the rules, the gates manifest, both logs, the plans, the rulings, the generated stores | [distribution.md](distribution.md), and the specification of each store |
| `memory` | Whether the memory gate refuses, the baseline, the index every session loads and its size budget, the recall refresh, how long session records are kept | [memory.md](memory.md) |
| `constitution` | Whether a commit fails with no ratified constitution, and how many people ratify | [constitution.md](constitution.md) |
| `classification` | Whether the data-classification gate is on, and the file that holds the stores and their bins | [classification.md](classification.md) |
| `enforcers` | How long a leased engine has to answer | [enforcers.md](enforcers.md) |
| `bench` | Rulings before a person counts toward a class's depth, whether `bench --check` fails, one person's several addresses | [bench.md](bench.md) |
| `contribute` | Where a rule is offered, and the names a contribution draft is scanned for | [judgment-compiler.md](judgment-compiler.md) |
| `separation` | Whether a commit may change both the harness's machinery and the product, and what counts as machinery | [teams.md](teams.md) |
| `settlement` | The evidence a deferral settles on, by category | [plans.md](plans.md) |
| `oracles` | When an unacknowledged finding is stale, the documents whose examples must parse, the project's own comparisons | [self-evaluation.md](self-evaluation.md) |
| `scorecard` | The scoring baseline, the window that ties a gate run to its commit, which causes count as costly | [self-evaluation.md](self-evaluation.md) |
| `receipts` | Which rule origins count as corrections, and the windows the receipts are read over | [self-evaluation.md](self-evaluation.md) |
| `librarian` | Whether the document gate refuses, the corpus (`include`, `exclude`), classes declared for documents that carry no frontmatter | [librarian.md](librarian.md) |
| `registry` | Which files in the tree are harness code, where a manifest's modules resolve, where the guard's own entries are | [surface-and-registry.md](surface-and-registry.md) |
| `code` | What is not code (`not_code`); everything else is | [plans.md](plans.md) |
| `plan` | Whether code needs an approved plan, the sections a plan carries, the seal, which acceptance rows block a commit, the pickup duty | [plans.md](plans.md) |
| `privacy` | The hashes of the terms the project never names | [gates.md](gates.md) |
| `tests` | The tests an ordinary commit runs: the switch, the command, the map from code to tests, the exemptions | [gates.md](gates.md) |
| `release` | What makes a commit a release, its level-2 runs and the gates that stop it before them, the harness-level runs, the documentation sweep (`docs_sweep_from`, `docs_describe`, `docs_cover`) | [gates.md](gates.md) |
| `grammar` | When annotations are required, the closed vocabularies of causes, constraints and deferral categories, when the lookup is required | [causal-grammar.md](causal-grammar.md) |
| `compiler` | The strike threshold, when promotion is enforced, whether a rule's enforcement must name something that exists | [judgment-compiler.md](judgment-compiler.md) |
| `commit_msg` | The commit-message gate's three switches: `sign_off`, `waiver_words`, `unit` | [gates.md](gates.md) |
| `scripts` | The script check: whether the commit gate refuses, tiers moved, the destructive commands, accepted scripts | [gates.md](gates.md) |
| `mcp_servers` | The MCP servers the harness depends on, with the tools each must offer | [mcp-lifecycle.md](mcp-lifecycle.md) |
| `roles` | The people's roles: holders, paths, what an answer leads with | [roles.md](roles.md) |
| `code_graph` | An optional code-graph server, declared so its index can be checked against the tree | [gates.md](gates.md) |
| `requires` | The IntelliRig version the project requires, and what every member's machine must have | [distribution.md](distribution.md), [teams.md](teams.md) |
| `packs` | The packs the project switched on | [distribution.md](distribution.md), [../packs/README.md](../packs/README.md) |
| `seeds` | The seeds the project reads, each locked to a version or read in place | [distribution.md](distribution.md), [rule-format.md](rule-format.md) |

A pack keeps its own settings beside the config, because the core refuses a
key it does not know: the supply-chain pack's are in `rig/supply-chain.json`
([../packs/supply-chain/README.md](../packs/supply-chain/README.md)).
