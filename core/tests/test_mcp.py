# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The MCP probe, against small fake servers that speak the real protocol over stdio."""
import importlib
import sys

import pytest

from intellirig import config, mcp_health, mcp_lifecycle, mcp_stdio

FAKE = r'''
import json, sys
mode = sys.argv[1]
if mode == "exit":
    sys.exit(0)
print("a stray log line on stdout", flush=True)
for line in sys.stdin:
    msg = json.loads(line)
    if "id" not in msg:
        continue
    m = msg["method"]
    if m == "initialize":
        res = {"protocolVersion": "2024-11-05", "capabilities": {}, "serverInfo": {"name": "fake", "version": "1"}}
    elif m == "tools/list":
        names = ["check_freshness"] if mode == "few" else ["ask", "check_freshness"]
        res = {"tools": [{"name": n, "inputSchema": {"type": "object"}} for n in names]}
    elif mode == "error":
        sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "error": {"message": "boom"}}) + "\n")
        sys.stdout.flush()
        continue
    elif mode == "text":
        res = {"content": [{"type": "text", "text": "generation 7\ncanary ok: the busiest node resolves"}]}
    else:
        res = {"content": [{"type": "text", "text": json.dumps(
            {"status": "fresh", "canary": {"ok": mode != "broken"}})}]}
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg["id"], "result": res}) + "\n")
    sys.stdout.flush()
'''
MODES = ("ok", "few", "broken", "exit", "error", "text")


@pytest.fixture
def servers(repo):
    (repo / "fake_server.py").write_text(FAKE, encoding="utf-8")
    spec = {m: {"command": sys.executable, "args": ["{REPO}/fake_server.py", m],
                "tools": ["ask", "check_freshness"]} for m in MODES}
    spec["missing"] = {"command": "{REPO}/nope/server", "args": []}
    spec["nocanary"] = {"command": sys.executable, "args": ["{REPO}/fake_server.py", "ok"],
                        "freshness_tool": None}
    repo.configure(mcp_servers=spec)
    return repo, config.load(repo)[1]["mcp_servers"]


@pytest.mark.parametrize("name,up,needle", [
    ("ok", True, "up: 2 tools; status fresh, canary ok"),
    ("text", True, "canary ok: the busiest node resolves"),
    ("missing", False, "will not start"),
    ("exit", False, "no handshake"),
    ("few", False, "tools missing: ask"),
    ("broken", False, "canary broken"),
    ("error", False, "a call failed (tools/call returned an error: boom)"),
    ("nocanary", True, "no freshness tool declared"),
    ("undeclared", False, "is not declared in rig.config.json"),
])
def test_each_failure_has_its_own_message(servers, name, up, needle):
    repo, declared = servers
    got_up, line = mcp_health.probe(name, repo, declared)
    assert got_up is up and needle in line, line


def test_exit_code_and_fix_line(servers, monkeypatch, capsys):
    repo, _ = servers
    monkeypatch.chdir(repo)
    assert mcp_health.main(["--only", "ok"]) == 0
    assert mcp_health.main(["--only", "ok", "--only", "broken"]) == 1
    out = capsys.readouterr().out
    assert "broken is DOWN" in out and "Do not continue without it" in out


def test_no_servers_declared_is_not_a_failure(repo, monkeypatch, capsys):
    monkeypatch.chdir(repo)
    assert mcp_health.main([]) == 0
    assert "no servers declared" in capsys.readouterr().out


def test_a_server_declaration_needs_a_command(repo):
    repo.configure(mcp_servers={"x": {"args": []}})
    with pytest.raises(config.ConfigError, match="mcp_servers.x: needs a command"):
        config.load(repo)


def test_placeholders(tmp_path):
    assert mcp_stdio.resolve("{REPO}/a", tmp_path) == f"{tmp_path}/a"
    assert mcp_stdio.resolve("{PARENT}/b", tmp_path) == f"{tmp_path.parent}/b"


def test_source_guard_sees_an_edit_to_imported_code(tmp_path, monkeypatch):
    mod = tmp_path / "rig_guard_probe.py"
    mod.write_text("VALUE = 1\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.import_module("rig_guard_probe")
    try:
        guard = mcp_lifecycle.SourceGuard([tmp_path])
        assert guard.changed() == [] and guard.reason() is None
        mod.write_text("VALUE = 2\n")
        assert guard.changed() == ["rig_guard_probe.py"]
        assert "restart the server" in guard.reason()
    finally:
        sys.modules.pop("rig_guard_probe", None)


def test_source_guard_ignores_code_outside_its_roots(tmp_path):
    assert mcp_lifecycle.SourceGuard([tmp_path]).files == {}
