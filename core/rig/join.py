"""Set up this clone, or regenerate what a change made stale.

    python rig/tools/rig join      # once, after cloning a project that carries a harness
    python rig/tools/rig regen     # before a commit: rebuild every generated store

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
    "summary": "join: point a fresh clone at the hooks and write this machine's server registrations; regen: rebuild every store",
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
    return regen(root, cfg) if "--regen" in argv else join(root, cfg)


if __name__ == "__main__":
    sys.exit(main())
