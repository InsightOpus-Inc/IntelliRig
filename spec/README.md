# Specifications

One file per component. A spec states the contract: what the component
guarantees and what a variant must keep. Detail that would only repeat the
code lives in the module's docstring, which the spec links to, so the two
cannot drift apart.

Components are grouped by the functional bands of a working harness, as the
paper names them.

| Band | Component | Spec | Core module | Status |
|---|---|---|---|---|
| Guides | Rule format | [rule-format.md](rule-format.md) | `rig/rules.py` | Implemented |
| Guides | Plan, audit-record and acceptance-table templates | [plans.md](plans.md) | `templates/`, `rig/acceptance_table.py` | Implemented |
| Guides | Librarian: every document classified, one authority per topic | [librarian.md](librarian.md) | `rig/librarian.py` | Implemented, with an MCP query server (`rig/docs_server.py`); off until a project turns it on |
| Graphs | Causal graph built from annotated records | [causal-grammar.md](causal-grammar.md) | `rig/causal_graph.py` | Implemented, with an MCP query server (`rig/graph_server.py`) |
| Graphs | Code graph (symbols, callers, impact) | pending | external tool | Pending |
| Checks | Differential oracles: two sources that must agree, with a deadline on each finding | [self-evaluation.md](self-evaluation.md) | `rig/oracles.py` | Implemented: six oracles and project-defined commands |
| Checks | Convention lints | pending | | Pending |
| Enforcement | Commit and release gates | [gates.md](gates.md) | `rig/gates.py` | Implemented |
| Enforcement | Judgment compiler promotion gate | [judgment-compiler.md](judgment-compiler.md) | `rig/compiler.py` | Implemented |
| Enforcement | Session guard on agent tool calls | [../adapters/README.md](../adapters/README.md) | `adapters/claude-code/rig_guard.py`, `adapters/codex/codex_guard.py` | Implemented for Claude Code and Codex; neither yet run in a live session |
| Enforcement | Plan approved before code; acceptance settled before commit | [plans.md](plans.md) | `rig/plan_gate.py`; transcript proof in `adapters/claude-code/` | Implemented |
| Enforcement | Threat model: what the harness protects, from whom, and how far each defence goes (L0 to L3) | [threat-model.md](threat-model.md) | | Written; the harness stands at L0 and part of L1 |
| Enforcement | Sealed mode: the trust root moved out of the agent's reach, sealed one level at a time, on Linux, macOS and Windows | [sealed-mode.md](sealed-mode.md) | | Designed; not built |
| Enforcement | Harness surface: the harness declares what it may consist of | [surface-and-registry.md](surface-and-registry.md) | `rig/surface.py`; session check in `adapters/claude-code/` | Implemented |
| Record | Causal grammar and change-log lint | [causal-grammar.md](causal-grammar.md) | `rig/causal_grammar.py`, `rig/changelog.py`, `rig/causal_lint.py` | Implemented |
| Record | Deferral ledger | [causal-grammar.md](causal-grammar.md) | `rig/causal_graph.py --open` | Implemented, with the settlement schedule in `rig/settlement.py` |
| Measurement | Duty scorecard: one row per unit, read at its commit | [self-evaluation.md](self-evaluation.md) | `rig/scorecard.py` | Implemented; audit-record and pickup duties pending |
| Measurement | Memory: an append-only rule manifest, recall routes, rules ranked for a task, health and replay | [memory.md](memory.md) | `rig/memory.py` | Implemented; off until a project turns it on |
| Foundation | The constitution: articles, what holds each, ratification by signature | [constitution.md](constitution.md) | `rig/constitution.py` | Implemented; rules citing articles pending |
| Checks | Leased enforcers: black-box gates from an outside authority, under a recorded delegation | [enforcers.md](enforcers.md) | `rig/enforcers.py` | Implemented; signed engines and proven delegation pending |
| Measurement | The bench: depth per decision class, reversal rate per person | [bench.md](bench.md) | `rig/bench.py` | Implemented; shadow rulings and scoring pending |
| Measurement | Judgment receipts | [self-evaluation.md](self-evaluation.md) | `rig/receipts.py` | Implemented; transcript-derived figures pending |
| Substrate | Configuration | `rig.config.example.json` | `rig/config.py` | Implemented |
| Substrate | MCP lifecycle contract and health probe | [mcp-lifecycle.md](mcp-lifecycle.md) | `rig/mcp_lifecycle.py`, `rig/mcp_server.py`, `rig/mcp_stdio.py`, `rig/mcp_health.py` | Implemented |
| Substrate | Tool registry generated from declarations | [surface-and-registry.md](surface-and-registry.md) | `rig/registry.py` | Implemented |
| Substrate | Install verifier | [../BOOTSTRAP.md](../BOOTSTRAP.md) step 6 | `rig/verify.py` | Implemented |

"Pending" means the component exists in the originating practice and has not
yet been generalized into this repository. Bootstrap lists pending components
under "what is not installed".
