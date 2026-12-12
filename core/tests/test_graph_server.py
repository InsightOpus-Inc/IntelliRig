# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The graph server, over real stdio: the transport an agent uses. A test that
calls a handler in-process passes while the server is hung."""
import asyncio
import json
import shutil
import sys
from pathlib import Path

import pytest

from intellirig import config, mcp_health, mcp_server, mcp_stdio

CORE = Path(__file__).resolve().parents[1]
ROOT = CORE.parent
N_RULES = sum(1 for d in ("rules", "seeds/rules") for p in (ROOT / d).rglob("*.md")
              if p.name != "README.md" and "overlays" not in p.parts)

LOG = """# Change log

- **2026-03-10** Second change
  **Trigger:** [cause:incident pattern:guard-string-in-prose files:src/a.py] it happened again

- **2026-03-01** First change
  **Trigger:** [cause:planned] start
  **Deferred:** [D-1-1 blocked_by:soak=7d cat:fix_tested files:src/a.py] tidy up
"""


@pytest.fixture
def installed(repo):
    """A repository as bootstrap leaves it: the core by path, the shipped rules, a change log."""
    shutil.copytree(CORE / "intellirig", repo / "rig" / "tools" / "intellirig")
    shutil.rmtree(repo / "rig" / "rules")
    shutil.copytree(ROOT / "seeds" / "rules", repo / "rig" / "rules")             # the shipped rules are seeds
    shutil.copytree(ROOT / "rules" / "local", repo / "rig" / "rules" / "local",
                    ignore=shutil.ignore_patterns("overlays"))                     # overlays extend imported seeds
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x = 1\n")
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text(LOG)
    server = {"command": sys.executable, "args": ["{REPO}/rig/tools/intellirig/graph_server.py"],
              "tools": ["check_freshness", "query_files", "query_rule", "find_rules", "rule_content",
                        "open_deferrals", "due", "graph_stats", "rebuild", "discover", "rules_for_task"]}
    repo.configure(mcp_servers={"rig-graph": server})
    return repo, config.load(repo)[1]["mcp_servers"]


def session(installed):
    repo, servers = installed
    return mcp_stdio.Session("rig-graph", repo, servers, timeout=30)


def test_the_health_probe_passes_a_working_server(installed):
    repo, servers = installed
    up, line = mcp_health.probe("rig-graph", repo, servers)
    assert up, line
    assert "up: 11 tools" in line and "canary ok" in line


def test_freshness_reports_stale_then_a_query_refreshes_the_store(installed):
    repo, _ = installed
    store = repo / "rig" / "records" / "causal-graph.json"
    with session(installed) as s:
        first = json.loads(s.call("check_freshness"))
        assert first["status"] == "stale" and first["drift"] == ["the stored graph is missing"]
        assert first["canary"]["ok"] and first["canary"]["resolves"] and first["canary"]["files_index_back"]
        assert not store.exists()                         # checking never writes
        reply = s.call("query_files", {"paths": ["src/a.py", "src/new.py"]})
        assert reply.startswith(f"[rig-graph gen={first['generation']} store=fresh refreshed=true]")
        assert store.exists()
        assert json.loads(s.call("check_freshness"))["status"] == "fresh"
        assert "refreshed" not in s.call("graph_stats").split("\n", 1)[0]


def test_the_lookup_matches_the_command_line_and_covers_every_path(installed):
    with session(installed) as s:
        reply = s.call("query_files", {"paths": ["src/a.py", "src/new.py"]})
    assert "[ENTRY] 2026-03-10 incident: Second change" in reply
    assert "[OPEN ] D-1-1 blocked_by:soak=7d cat:fix_tested" in reply
    assert "[RULE ] guard-string-in-prose (0 strikes, prose)" in reply
    assert "src/new.py: none" in reply


def test_rule_tools(installed):
    with session(installed) as s:
        rule = s.call("query_rule", {"name": "guard-string-in-prose"})
        assert "transfer craft | origin adopted | enforcement prose" in rule
        assert "struck by 2026-03-10 Second change" in rule
        assert "sibling -> identifier-parser-accepts-the-full-grammar" in rule
        assert "specializes <- verdict-cell-holds-only-the-verdict" in rule
        found = s.call("find_rules", {"transfer": "craft", "applies_to": "python"})
        assert "except-handler-reads-only-bound-names" in found and "plan-approved-before-code" not in found
        assert s.call("find_rules", {"enforcement": "gate"}).strip().endswith(f"6 of {N_RULES} rules match")
        assert "never-truncate-a-gate" in s.call("find_rules", {"text": "exit code"})
        body = s.call("rule_content", {"name": "two-strike-compile"})
        assert "name: two-strike-compile" in body and "**The rule.**" in body
        assert "1 open" in s.call("open_deferrals")
        due = s.call("due")
        assert "1 open IOU(s): called 1" in due and "soak 7d elapsed on 2026-03-08" in due
        assert "no open IOUs" in s.call("due", {"scope": "external"})
        stats = json.loads(s.call("graph_stats").split("\n", 1)[1])
        assert stats["entries"] == {"total": 2, "with_cause": 2} and stats["rules"]["total"] == N_RULES


def test_failures_are_returned_and_the_server_keeps_serving(installed):
    with session(installed) as s:
        for tool, args, needle in [("query_rule", {"name": "nope"}, "no rule named nope"),
                                   ("rule_content", {"name": "../../rig.config"}, "no rule named"),
                                   ("query_files", {"paths": []}, "needs at least one path")]:
            with pytest.raises(mcp_stdio.CallFailed, match=needle):
                s.call(tool, args)
        with pytest.raises(mcp_stdio.CallFailed, match="unknown tool"):
            s.call("no_such_tool")
        assert "READ THIS FIRST" not in s.call("discover") and "query_files" in s.call("discover")


def test_a_server_running_outdated_code_refuses_and_does_not_write(installed):
    repo, _ = installed
    store = repo / "rig" / "records" / "causal-graph.json"
    with session(installed) as s:
        s.call("discover")                                # the server is up and has hashed its sources
        module = repo / "rig" / "tools" / "intellirig" / "causal_graph.py"
        module.write_text(module.read_text() + "\n# edited while the server runs\n")
        report = json.loads(s.call("check_freshness"))
        assert report["status"] == "broken" and "causal_graph.py" in report["drift"][0]
        for tool, args in (("query_files", {"paths": ["src/a.py"]}), ("rebuild", {})):
            with pytest.raises(mcp_stdio.CallFailed, match="refused: SERVER CODE OUTDATED"):
                s.call(tool, args)
        assert not store.exists()
        up, line = mcp_health.probe("rig-graph", repo, installed[1])
        assert up                                         # a freshly started process is current again


# ------------------------------------------------------------- the base server


def handle(msg):
    srv = mcp_server.StdioServer("t", "1", [{"name": "echo", "description": "", "inputSchema": mcp_server.schema()}],
                                 lambda name, args: (print("stray print"), args["say"])[1])
    return srv.handle(msg)


def test_protocol_basics(capsys):
    init = handle({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26"}})
    assert init["result"]["protocolVersion"] == "2025-03-26" and init["result"]["capabilities"] == {"tools": {}}
    newest = handle({"jsonrpc": "2.0", "id": 2, "method": "initialize", "params": {"protocolVersion": "2099-01-01"}})
    assert newest["result"]["protocolVersion"] == mcp_server.PROTOCOLS[-1]
    assert handle({"jsonrpc": "2.0", "method": "notifications/initialized"}) is None
    assert handle({"jsonrpc": "2.0", "id": 3, "method": "ping"})["result"] == {}
    assert handle({"jsonrpc": "2.0", "id": 4, "method": "resources/list"})["error"]["code"] == -32601
    ok = handle({"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "echo", "arguments": {"say": "hi"}}})
    assert ok["result"] == {"content": [{"type": "text", "text": "hi"}], "isError": False}
    out, err = capsys.readouterr()
    assert out == "" and "stray print" in err             # a print cannot reach the protocol channel
    bad = handle({"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "echo", "arguments": {}}})
    assert bad["result"]["isError"] and bad["result"]["content"][0]["text"].startswith("KeyError")


# ------------------------------------------------- the reference client, if present


def test_a_project_with_entries_and_no_rule_yet_has_a_working_canary(repo):
    """H-17: a project set up with no seeds commits its first entry before it writes a rule; the release run's
    `mcp health` reads this canary, so "no rule yet" must not read as broken. A rule file on disk that the
    store does not hold still does."""
    from intellirig.graph_server import GraphServer
    server = GraphServer(repo)
    graph = {"nodes": {"entry:2026-03-01": {"type": "entry"}}, "edges": [], "file_index": {}}
    assert server.canary(graph) == {"ok": True, "reason": "no rule exists yet: nothing to probe"}
    (repo / "rig" / "rules" / "a-rule.md").write_text("---\nname: a-rule\n---\nText.\n")
    assert server.canary(graph) == {"ok": False, "reason": "entries exist but the store holds no rules"}


def test_the_official_client_can_drive_the_server(installed):
    mcp = pytest.importorskip("mcp")
    repo, _ = installed
    params = mcp.StdioServerParameters(command=sys.executable,
                                       args=[str(repo / "rig" / "tools" / "intellirig" / "graph_server.py")])

    async def run():
        async with mcp.stdio_client(params) as streams:
            async with mcp.ClientSession(streams[0], streams[1]) as client:
                await client.initialize()
                tools = [t.name for t in (await client.list_tools()).tools]
                result = await client.call_tool("query_files", {"paths": ["src/a.py"]})
                return tools, result

    tools, result = asyncio.run(asyncio.wait_for(run(), 60))
    assert "query_files" in tools and len(tools) == 11
    failed = getattr(result, "is_error", getattr(result, "isError", None))    # the name differs by SDK version
    assert failed is False and "[OPEN ] D-1-1" in result.content[0].text
