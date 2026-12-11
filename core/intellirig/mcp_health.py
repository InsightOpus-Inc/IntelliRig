# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Does each declared MCP server work? Probe it; never repair it, never route around it.

MCP servers drop out of a session: a crashed process, a reloaded window, a lost
connection. Work that carries on without them produces confident results from
the wrong evidence. Two different questions have two different owners:

  * does the server WORK?             this probe: start it as config declares,
                                      handshake, compare its tools with the
                                      declared list, call its freshness tool
                                      and read the canary
  * is it connected to THIS session?  only the session can see that

One line per server, a distinct message for each failure, and exit 1 if any
server is down. Meant as a level-2 run:

    {"label": "mcp health", "cmd": "python -m intellirig.mcp_health"}

    python -m intellirig.mcp_health                  # every declared server
    python -m intellirig.mcp_health --only librarian
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import config as rig_config

# Setting this to 1 lets a run pass with a server down (H-17, decision 3). Deliberately loud: the run says it was
# used, and the owner's words for it belong in the commit message.
ALLOW_DOWN_ENV = "RIG_ALLOW_MCP_DOWN"
from . import mcp_stdio as ms

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l2", "on-demand"],
    "reads": ["config"],
    "summary": "probes every declared MCP server: starts, handshakes, lists tools, reads its canary; never repairs",
}

FIX = "Restart or reconnect it, then re-run. Do not continue without it."
DEFAULT_FRESHNESS_TOOL = "check_freshness"


def canary_ok(text: str) -> tuple[bool, str]:
    """Read the canary from a freshness reply: JSON with `status` and
    `canary.ok`, or a text line containing `canary ok`."""
    try:
        data = json.loads(text[text.index("{"):])
    except ValueError:
        data = None
    if isinstance(data, dict):
        canary = data.get("canary") or {}
        ok = bool(canary.get("ok")) and data.get("status") != "broken"
        return ok, f"status {data.get('status')}, canary {'ok' if canary.get('ok') else 'BROKEN'}"
    for line in text.splitlines():
        if "canary ok" in line:
            return True, line.strip()
    return False, "canary broken or missing in the freshness reply"


def probe(name: str, repo: Path, servers: dict) -> tuple[bool, str]:
    """(up, one line). The line names the failure exactly."""
    srv = servers.get(name) or {}
    freshness = srv.get("freshness_tool", DEFAULT_FRESHNESS_TOOL)
    text = None
    try:
        with ms.Session(name, repo, servers) as s:
            tools = s.tools()
            missing = sorted(set(srv.get("tools") or []) - set(tools))
            if missing:
                return False, f"tools missing: {', '.join(missing)}"
            if freshness:
                text = s.call(freshness)
    except ms.WillNotStart as e:
        return False, f"will not start ({e})"
    except ms.NoHandshake as e:
        return False, f"no handshake ({e})"
    except ms.CallFailed as e:
        return False, f"a call failed ({e})"
    if text is None:
        return True, f"up: {len(tools)} tools; no freshness tool declared, so an empty result proves nothing"
    ok, detail = canary_ok(text)
    if not ok:
        return False, f"canary broken: {detail}"
    return True, f"up: {len(tools)} tools; {detail}"


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--only", action="append", help="probe only this server (repeatable)")
    a = ap.parse_args(argv)
    if os.environ.get("RIG_CI") == "1":                   # H-20, decision 12: no agent runs the servers in CI
        print("mcp health: not applicable in CI, where no agent session starts the servers")
        return 0
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"mcp health: {e}")
        return 1
    servers = cfg["mcp_servers"]
    down = 0
    for name in a.only or sorted(servers):
        up, line = probe(name, root, servers)
        if up:
            print(f"mcp health: {name}: {line}")
        else:
            down += 1
            print(f"mcp health: {name} is DOWN: {line}. {FIX}")
    if not servers and not a.only:
        print("mcp health: no servers declared")
    if down and os.environ.get(ALLOW_DOWN_ENV) == "1":
        print(f"mcp health: WAIVED by {ALLOW_DOWN_ENV}=1: {down} server(s) down")
        return 0
    return 1 if down else 0


if __name__ == "__main__":
    sys.exit(main())
