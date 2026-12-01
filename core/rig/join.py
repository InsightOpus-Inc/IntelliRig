# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Set up this clone, or regenerate what a change made stale.

    rig join             # once, after cloning a project that carries a harness
    rig regen            # before a commit: rebuild every generated store
    rig leave            # undo join in this clone
    rig leave --command  # and remove the rig command from this machine too

`join` exists because two things a harness needs are not carried by a clone.
Git does not copy the setting that points it at the project's hooks, so in a
fresh clone the gates do not run until it is set. And the files that tell an
agent how to start the harness's servers hold absolute paths, so they are
written per machine and never committed.

It also installs the `rig` command for this person (see `command.py`), so the
tools run as `rig status` and `rig regen` from then on.

`regen` runs the store builders in the order they depend on each other. It is
also the answer to a merge conflict in a generated file: take either side,
run `regen`, and stage the result. A generated file is never merged by hand.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from . import causal_graph, command, config as rig_config, memory, registry, verify

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "writes": ["git-config", "mcp-registrations", "rules-manifest", "registry", "causal-graph"],
    "summary": "set up this clone: point git at the hooks, register the servers for this machine, install the rig command",
}

# Where each agent reads a project's server registrations, and what shows it is in use here.
REGISTRATIONS = (((".claude", "CLAUDE.md"), ".mcp.json"), ((".cursor",), ".cursor/mcp.json"))


def agents_here(root: Path) -> list[str]:
    """The registration files this project's agents read."""
    return [rel for markers, rel in REGISTRATIONS if any((root / m).exists() for m in markers)]


def join(root: Path, cfg: dict, say=print) -> int:
    manifest = cfg["paths"]["gates_manifest"]
    hooks = manifest.rsplit("/", 1)[0] if "/" in manifest else "."
    subprocess.run(["git", "-C", str(root), "config", "core.hooksPath", hooks], check=True, stdin=subprocess.DEVNULL)
    say(f"git now runs the hooks in {hooks}")
    for rel in agents_here(root) if cfg["mcp_servers"] else []:
        path = root / rel
        doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        for name, srv in cfg["mcp_servers"].items():
            doc.setdefault("mcpServers", {})[name] = {
                "command": srv["command"], "args": [a.replace("{REPO}", root.as_posix()) for a in srv.get("args", [])]}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
        say(f"wrote {rel} for this machine")
    command.install(say=say)
    rows = verify.checks(root, cfg)
    for verdict, name, detail in rows:
        if verdict != "ok":
            say(f"{verdict:<9} {name}" + (f"  ({detail})" if detail else ""))
    missing = sum(1 for v, _, _ in rows if v == "MISSING")
    say("joined: the gates run on your next commit. Start a new agent session to load the hooks and servers"
        if not missing else f"{missing} thing(s) missing: fix what is named above")
    return 1 if missing else 0


def leave(root: Path, cfg: dict, say=print, remove_command: bool = False) -> int:
    """Undo join in this clone. Nothing committed is touched: the harness stays in the project."""
    manifest = cfg["paths"]["gates_manifest"]
    hooks = manifest.rsplit("/", 1)[0] if "/" in manifest else "."
    current = subprocess.run(["git", "-C", str(root), "config", "--local", "--get", "core.hooksPath"], capture_output=True,
                             text=True, stdin=subprocess.DEVNULL).stdout.strip()
    if current == hooks:
        subprocess.run(["git", "-C", str(root), "config", "--local", "--unset", "core.hooksPath"], check=True,
                       stdin=subprocess.DEVNULL)
        say(f"git no longer runs the hooks in {hooks}: commits in this clone are not checked")
    elif current:
        say(f"git's hooks setting points at {current}, which join did not set: left alone")
    else:
        say("git was not running this project's hooks")
    for _, rel in REGISTRATIONS:
        path = root / rel
        if not path.is_file():
            continue
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except ValueError:
            say(f"{rel} could not be read: left alone")
            continue
        servers = doc.get("mcpServers") if isinstance(doc, dict) else None
        ours = [n for n in cfg["mcp_servers"] if isinstance(servers, dict) and n in servers]
        if not ours:
            continue
        for n in ours:
            del servers[n]
        if not servers and set(doc) == {"mcpServers"}:
            path.unlink()
            say(f"removed {rel}")
        else:
            path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
            say(f"removed {', '.join(ours)} from {rel}; what else it holds was kept")
    if remove_command:
        command.remove(say=say)
    else:
        say("the rig command was kept: it serves every project on this machine. Remove it with: rig leave --command")
    say("left. The harness's files are part of the project and were not touched. Start a new agent session to "
        "unload the servers. Come back with: " + ("python rig/tools/rig join" if remove_command else "rig join"))
    return 0


def regen(root: Path, cfg: dict, say=print) -> int:
    added = memory.write(root, cfg)
    say(f"rule manifest: {len(added)} new version(s)")
    reg, problems = registry.build(root, cfg)
    if problems:
        for p in problems:
            say(f"registry: {p}")
        return 1
    registry.write(root, cfg)
    graph = causal_graph.build(root, cfg)
    store = root / cfg["paths"]["causal_graph"]
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(causal_graph.to_text(graph), encoding="utf-8")
    say("registry and causal graph rebuilt. Stage what changed under " + str(Path(cfg["paths"]["causal_graph"]).parent.as_posix()))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"rig.join: {e}")
        return 1
    if "--leave" in argv:
        return leave(root, cfg, remove_command="--command" in argv)
    return regen(root, cfg) if "--regen" in argv else join(root, cfg)


if __name__ == "__main__":
    sys.exit(main())
