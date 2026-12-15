# Specifications

One file per component. A spec states the contract: what the component
guarantees and what a variant must keep. Detail that would only repeat the
code lives in the module's docstring, which the spec links to, so the two
cannot drift apart.

Components are grouped by the functional bands of a working harness, as the
paper names them.

| Band | Component | Spec | Core module | Status |
|---|---|---|---|---|
| Guides | Rule format | [rule-format.md](rule-format.md) | `intellirig/rules.py` | Implemented |
| Guides | Plan, audit-record and acceptance-table templates | [plans.md](plans.md) | `seeds/templates/`, `intellirig/acceptance_table.py` | Implemented |
| Guides | Librarian: every document classified, one authority per topic | [librarian.md](librarian.md) | `intellirig/librarian.py` | Implemented, with an MCP query server (`intellirig/docs_server.py`); off until a project turns it on |
| Graphs | Causal graph built from annotated records | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_graph.py` | Implemented, with an MCP query server (`intellirig/graph_server.py`) |
| Graphs | Code graph (symbols, callers, impact) | pending | external tool | Pending |
| Checks | Differential oracles: two sources that must agree, with a deadline on each finding | [self-evaluation.md](self-evaluation.md) | `intellirig/oracles.py` | Implemented: seven oracles and project-defined commands |
| Checks | Convention lints | pending | | Pending |
| Distribution | The package: no IntelliRig code in a project's tree; the project keeps what it produces; the requirement declared where the project keeps its dev tools; each clone joins | [distribution.md](distribution.md) | `intellirig/init.py`, `intellirig/join.py`, `intellirig/githooks.py`, `intellirig/guard.py`, `intellirig/update.py`, `intellirig/seeds.py`, `intellirig/migrations/` | Implemented; not yet published to an index |
| Distribution | Teams: what is shared, machinery kept apart from product; personal mode, promotion to project mode, removal | [teams.md](teams.md) | `intellirig/separation.py`, `intellirig/join.py`, `intellirig/personal.py`, `intellirig/promote.py`, `intellirig/remove.py` | Implemented; personal mode for Claude Code only (D-H-20-1) |
| Enforcement | Commit and release gates; the pre-push hook and `rig gates --ci`, the binding check on the server; the test-run log, with flaky results and quarantine | [gates.md](gates.md) | `intellirig/gates.py`, `intellirig/ci.py`, `intellirig/workflow.py`, `intellirig/test_runs.py` | Implemented; the CI workflow is written for GitHub |
| Enforcement | Judgment compiler promotion gate | [judgment-compiler.md](judgment-compiler.md) | `intellirig/compiler.py` | Implemented |
| Enforcement | Session guard on agent tool calls: deny, warn, or ask the person | [../adapters/README.md](../adapters/README.md) | `adapters/claude-code/rig_guard.py`, `adapters/codex/codex_guard.py`, `adapters/cursor/cursor_guard.py` | Implemented for Claude Code, Codex and Cursor; Codex, which has no ask, refuses where the others ask. Claude Code's is run in live sessions, and in real `claude -p` sessions before each release (H-13); Codex's and Cursor's are not yet run live, and Cursor's file reads do not yet reach it (D-H-13-2) |
| Enforcement | Plan approved before code; acceptance settled before commit | [plans.md](plans.md) | `intellirig/plan_gate.py`; transcript proof in `adapters/claude-code/` | Implemented |
| Enforcement | Threat model: what the harness protects, from whom, and how far each defence goes (L0 to L3) | [threat-model.md](threat-model.md) | | Written; the harness stands at L0 and part of L1 |
| Enforcement | Sealed mode: the trust root moved out of the agent's reach, sealed one level at a time, on Linux, macOS and Windows | [sealed-mode.md](sealed-mode.md) | | Designed; not built |
| Enforcement | Harness surface: the harness declares what it may consist of | [surface-and-registry.md](surface-and-registry.md) | `intellirig/surface.py`; session check in `adapters/claude-code/` | Implemented |
| Record | Causal grammar and change-log lint | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_grammar.py`, `intellirig/changelog.py`, `intellirig/causal_lint.py` | Implemented |
| Record | Deferral ledger | [causal-grammar.md](causal-grammar.md) | `intellirig/causal_graph.py --open` | Implemented, with the settlement schedule in `intellirig/settlement.py` |
| Measurement | Duty scorecard: one row per unit, read at its commit | [self-evaluation.md](self-evaluation.md) | `intellirig/scorecard.py` | Implemented; the surprise-log bit pending |
| Measurement | Memory: an append-only rule manifest, recall routes, rules ranked for a task, health and replay; agent memory outside the repository harvested into it | [memory.md](memory.md) | `intellirig/memory.py`, `intellirig/harvest.py` | Implemented; off until a project turns it on |
| Foundation | Rulings: what the owner decided, in their own words, with proof they typed them | [rulings.md](rulings.md) | `intellirig/rulings.py` | Implemented |
| Foundation | Roles: people in every role ask the codebase through Claude in Slack, and their rulings, given as GitHub reviews, hold the merge | [roles.md](roles.md) | `intellirig/roles.py`, `intellirig/skills.py` | Implemented (H-25); GitHub only (D-H-20-6) |
| Foundation | The constitution: articles, what holds each, ratification by signature | [constitution.md](constitution.md) | `intellirig/constitution.py` | Implemented; rules citing articles pending |
| Foundation | Data classification: every store in one bin, an unclassified store escalated to the owner, a bin changed only by ruling | [classification.md](classification.md) | `intellirig/classification.py` | Implemented as a template a project may take; off until it does. Context Rights in the guard pending |
| Checks | Leased enforcers: black-box gates from an outside authority, under a recorded delegation | [enforcers.md](enforcers.md) | `intellirig/enforcers.py` | Implemented; signed engines and proven delegation pending |
| Measurement | The bench: depth per decision class, reversal rate per person | [bench.md](bench.md) | `intellirig/bench.py` | Implemented; shadow rulings and scoring pending |
| Measurement | Judgment receipts | [self-evaluation.md](self-evaluation.md) | `intellirig/receipts.py` | Implemented; transcript-derived figures pending |
| Substrate | Configuration | `rig.config.example.json` | `intellirig/config.py` | Implemented |
| Substrate | MCP lifecycle contract and health probe | [mcp-lifecycle.md](mcp-lifecycle.md) | `intellirig/mcp_lifecycle.py`, `intellirig/mcp_server.py`, `intellirig/mcp_stdio.py`, `intellirig/mcp_health.py` | Implemented |
| Substrate | Tool registry generated from declarations | [surface-and-registry.md](surface-and-registry.md) | `intellirig/registry.py` | Implemented |
| Substrate | Install verifier | [../BOOTSTRAP.md](../BOOTSTRAP.md) step 6 | `intellirig/verify.py` | Implemented |

"Pending" means the component exists in the originating practice and has not
yet been generalized into this repository. Bootstrap lists pending components
under "what is not installed".
