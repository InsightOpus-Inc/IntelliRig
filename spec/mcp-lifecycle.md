# MCP lifecycle

How a local MCP server that serves a derived store must behave, and how the
harness checks that its servers work. Reference: `core/intellirig/mcp_lifecycle.py`,
`core/intellirig/mcp_stdio.py`, `core/intellirig/mcp_health.py`.

## Contract for a server

A server that answers from a materialized store (a graph, an index, a
catalogue) has four layers, used in this order.

0. **Its own code is current.** The server records a hash of every harness
   source it imported at start. If any has changed, its freshness check reports
   `broken` with a restart instruction and performs no update. A stale process
   that "refreshes" a store rewrites it to its old view.
1. **Check freshness.** A tool, by default `check_freshness`, compares the
   store with its sources and returns `fresh`, `stale` or `broken`, plus a
   **canary**: a known-true fact read back from the store. The canary is what
   makes an empty result a real zero and not a broken index.
2. **Update.** A rebuild tool wraps the existing build path. A cheap rebuild
   may run automatically on `stale`; an expensive one is explicit.
3. **Query.** Every response carries the store's generation.

The freshness reply is either JSON with `status` and `canary.ok`, or text with
a line containing `canary ok`.

## Contract for the harness

1. **Servers are declared.** Each server the harness depends on is listed in
   `rig.config.json` under `mcp_servers`, with its command, arguments and the
   tools it must offer.
2. **The probe starts the server as declared** and speaks the protocol over
   stdio, so it tests the transport an agent uses. A test that calls a
   handler in-process passes while the server is hung.
3. **Each failure has its own message:** will not start, no handshake, tools
   missing, a call failed, canary broken.
4. **The probe never repairs and never routes around.** A server that is down
   stops the release; the work does not continue on a simpler method.
5. **A server with no freshness tool is reported as such.** It passes the
   probe, with a line saying an empty result from it proves nothing.

## What varies

Which servers a project runs, where they are installed, and whether the probe
is a level-2 run. `rig init` makes it one by default when the project
declares a server (`python -m intellirig.mcp_health`, waived loudly by
`RIG_ALLOW_MCP_DOWN`), and adds it to the harness level beside `rig verify
--harness` (H-17). Under `rig gates --ci` it passes as not applicable, since no
agent session starts the servers there (H-20).

## The servers

Servers are built on `core/intellirig/mcp_server.py`, a stdio server with no
dependency beyond the standard library. It implements `initialize`, `ping`,
`tools/list` and `tools/call`, which is all a tool server needs. A server is
started by path, so any agent can register it without setting an environment:

```
python -m intellirig.graph_server <repo>
```

| Server | Module | Tools |
|---|---|---|
| `rig-graph` | `intellirig/graph_server.py` | `discover`, `check_freshness`, `rebuild`, `query_files`, `rules_for_task`, `query_rule`, `find_rules`, `rule_content`, `open_deferrals`, `due`, `graph_stats` |
| `rig-docs` | `intellirig/docs_server.py` | `discover`, `check_freshness`, `rebuild`, `ask`, `locate`, `authority`, `read_doc`, `conflicts` |

Every query reply starts with a header carrying the store's generation. A
server whose code has changed on disk refuses every query and every write
until it is restarted.

How a server is registered with a coding agent is the agent's own format and
belongs in `adapters/`.

## Pending

A server for the scorecard, the oracle findings and the receipts.
