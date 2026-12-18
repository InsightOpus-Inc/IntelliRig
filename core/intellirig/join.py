# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Set up this clone, or regenerate what a change made stale.

    rig join             # once, after cloning a project that carries a harness
    rig regen            # before a commit: rebuild every generated store
    rig leave            # undo join in this clone
    rig leave --command  # and remove the old personal rig launcher, if one is left

`join` exists because what a harness needs per clone is not carried by a
clone. Git does not copy hooks, so in a fresh clone the gates do not run
until they are written. And the files that tell an agent how to start the
harness's servers hold machine paths, so they are written per machine and
never committed.

In a project that installs IntelliRig as a package (the usual case), `join`
writes git's own hooks, `.git/hooks/pre-commit`, `commit-msg` and `pre-push`,
pointing at the interpreter that has the package (see `githooks.py`). No hook script is
committed. If `core.hooksPath` still points at the old committed `.githooks`
folder, `join` clears it. In the IntelliRig repository itself, whose tools
are the source in `core/`, `join` points `core.hooksPath` at the hooks
written there, and a tool runs as `python core/intellirig <tool>`.

Everywhere, `join` removes the personal `rig` launcher that joining a clone of
IntelliRig installed before H-11, which shadows the package's `rig`; in a
project that uses the package it says which `rig` the shell finds, since the
agents' hooks run `rig guard <agent>` (see `command.py`).

`regen` runs the store builders in the order they depend on each other. It is
also the answer to a merge conflict in a generated file: take either side,
run `regen`, and stage the result. A generated file is never merged by hand.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from . import causal_graph, command, config as rig_config, githooks, memory, moves, registry, verify

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "writes": ["git-config", "git-hooks", "mcp-registrations", "rules-manifest", "registry", "causal-graph"],
    "summary": "set up this clone: write git's hooks, register the servers for this machine",
}

# Where each agent reads a project's server registrations, and what shows it is in use here.
REGISTRATIONS = (((".claude", "CLAUDE.md"), ".mcp.json"), ((".cursor",), ".cursor/mcp.json"))
HOOKS_PATH = "core.hooksPath"


def agents_here(root: Path) -> list[str]:
    """The registration files this project's agents read."""
    return [rel for markers, rel in REGISTRATIONS if any((root / m).exists() for m in markers)]


def in_tree(cfg: dict) -> bool:
    """True when the harness code is in this tree (the IntelliRig repository), not an installed package."""
    return bool(cfg["registry"]["tools_dir"])


def _git_config(root: Path, *args: str, check: bool = False) -> str:
    r = subprocess.run(["git", "-C", str(root), "config", "--local", *args], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    if check and r.returncode:
        raise subprocess.CalledProcessError(r.returncode, r.args, r.stdout, r.stderr)
    return r.stdout.strip()


def server_entry(root: Path, srv: dict) -> dict:
    """A server registration for this machine: {REPO} is this clone, {PYTHON} the interpreter that has the package."""
    def sub(x: str) -> str:
        return x.replace("{REPO}", root.as_posix()).replace("{PYTHON}", Path(sys.executable).as_posix())
    return {"command": sub(srv["command"]), "args": [sub(a) for a in srv.get("args", [])]}


def join(root: Path, cfg: dict, say=print) -> int:
    manifest = cfg["paths"]["gates_manifest"]
    tree_hooks = manifest.rsplit("/", 1)[0] if "/" in manifest else "."
    if in_tree(cfg):
        _git_config(root, HOOKS_PATH, tree_hooks, check=True)
        say(f"git now runs the hooks in {tree_hooks}")
    else:
        current = _git_config(root, "--get", HOOKS_PATH)
        if current and current in (tree_hooks, ".githooks"):
            _git_config(root, "--unset", HOOKS_PATH, check=True)
            say(f"git no longer reads hooks from {current}: the hooks are git's own, written below")
        elif current:
            say(f"git's {HOOKS_PATH} points at {current}, which rig did not set, so the hooks rig join writes would "
                "never run. Nothing was changed. If that setting is not needed, the owner clears it in a terminal")
            return 1
        theirs = githooks.foreign(root)
        if theirs:
            say("hooks rig join did not write are in the way: " + ", ".join(f".git/hooks/{n}" for n in theirs)
                + ". Nothing was changed. Move them aside (or run them from the gates manifest), then run rig join again")
            return 1
        githooks.write(root)
        names = list(githooks.HOOKS)
        say(f"wrote .git/hooks/{', '.join(names[:-1])} and {names[-1]} for this clone, "
            f"running {Path(sys.executable).as_posix()}")
    from . import personal
    for rel in agents_here(root) if cfg["mcp_servers"] else []:
        path = root / rel
        if rig_config.personal(cfg) and personal.tracked(root, rel):
            # H-20, decision 5: the project's own registration file is the team's; the person registers the
            # servers for themselves, at Claude Code's local scope, which no file of the project holds.
            say(f"{rel} is the project's own: not changed. Register the servers for yourself in this clone:")
            for name, srv in cfg["mcp_servers"].items():
                e = server_entry(root, srv)
                say(f"  claude mcp add --scope local {name} -- {' '.join([e['command'], *e['args']])}")
            continue
        doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
        for name, srv in cfg["mcp_servers"].items():
            doc.setdefault("mcpServers", {})[name] = server_entry(root, srv)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
        say(f"wrote {rel} for this machine")
    command.retire(say=say)
    if not in_tree(cfg):
        command.found(say=say)
    rows = verify.checks(root, cfg)
    for verdict, name, detail in rows:
        if verdict != "ok":
            say(f"{verdict:<9} {name}" + (f"  ({detail})" if detail else ""))
    # H-27, decision 19: a tool the script check needs here and this machine lacks; joining does not fail for it.
    from . import script_check
    for line in script_check.machine_advisories(root, cfg):
        say(f"{'advisory':<9} {line}")
    missing = sum(1 for v, _, _ in rows if v == "MISSING")
    say("joined: the gates run on your next commit. Start a new agent session to load the hooks and servers"
        if not missing else f"{missing} thing(s) missing: fix what is named above")
    return 1 if missing else 0


def leave(root: Path, cfg: dict | None, say=print, remove_command: bool = False) -> int:
    """Undo join in this clone. Nothing committed is touched: the harness stays in the project.

    With no config (H-20, decision 13: the team removed IntelliRig and this clone pulled the removal), it removes
    the hooks join wrote and the servers registered under the names IntelliRig uses."""
    if cfg is None:
        cfg = {"paths": {"gates_manifest": ".githooks/fast-gates.txt"},
               "mcp_servers": {name: {} for name in default_servers()}}
    manifest = cfg["paths"]["gates_manifest"]
    hooks = manifest.rsplit("/", 1)[0] if "/" in manifest else "."
    current = _git_config(root, "--get", HOOKS_PATH)
    gone = githooks.remove(root)
    if gone:
        say(f"removed .git/hooks/{' and '.join(gone)}: commits in this clone are not checked")
    if current and current == hooks:
        _git_config(root, "--unset", HOOKS_PATH, check=True)
        say(f"git no longer runs the hooks in {hooks}: commits in this clone are not checked")
    elif current:
        say(f"git's hooks setting points at {current}, which join did not set: left alone")
    elif not gone:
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
        command.retire(say=say)
    say("left. The harness's files are part of the project and were not touched. Start a new agent session to "
        "unload the servers. Come back with: rig join")
    return 0


def default_servers() -> list[str]:
    """The names of the servers `rig init` registers."""
    from . import init
    return list(init.mcp_servers())


def regen(root: Path, cfg: dict, say=print) -> int:
    filed = memory.file_own(root, cfg)                  # H-16 Amendment 1: before the manifest records them
    if filed:
        say(f"filed under \"{memory.OWN_SECTION}\" in the memory index: {', '.join(filed)}")
    added = memory.write(root, cfg)
    say(f"rule manifest: {len(added)} new version(s)")
    reg, problems = registry.build(root, cfg)
    if problems:
        for p in problems:
            say(f"registry: {p}")
        return 1
    registry.write(root, cfg)
    n = moves.write(root, cfg)
    if n:
        say(f"moves: {n} on record")
    graph = causal_graph.build(root, cfg)
    store = root / cfg["paths"]["causal_graph"]
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(causal_graph.to_text(graph), encoding="utf-8")
    say("registry and causal graph rebuilt. Stage what changed under " + str(Path(cfg["paths"]["causal_graph"]).parent.as_posix()))
    if cfg.get("roles"):                                # H-25, decision 4: last, from the graph just written
        from . import skills
        changed = skills.write(root, cfg)
        say("role skills: " + (f"changed {', '.join(changed)}; stage them" if changed else "all current"))
    # H-28, decision 37: last of all, because the catalogue hashes documents this function has just written.
    # Only where the project keeps a catalogue or enforces the librarian: none is created for a project that does neither.
    from . import librarian
    before = librarian.stored(root, cfg)
    if before is not None or cfg["librarian"]["enforce"]:
        librarian.write(root, cfg)
        say("document catalogue: " + (f"rebuilt; stage {cfg['paths']['doc_catalog']}"
                                      if librarian.stored(root, cfg) != before else "current"))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if "--leave" in argv:
        try:
            root, cfg = rig_config.load(check_requires=False)
        except rig_config.ConfigError:
            # No harness here any more (or one this version cannot read): leave what this clone holds of it.
            root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                                       stdin=subprocess.DEVNULL).stdout.strip() or ".").resolve()
            cfg = None
            if (root / rig_config.CONFIG_NAME).is_file():
                try:
                    cfg = rig_config.working(root)
                except (OSError, rig_config.ConfigError):
                    cfg = None
        return leave(root, cfg, remove_command="--command" in argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.join: {e}")
        return 1
    if "--leave" in argv:
        return leave(root, cfg, remove_command="--command" in argv)
    if not (root / rig_config.CONFIG_NAME).is_file():
        # H-20, decision 13: `rig remove` took the harness out of this working tree; the committed config still
        # names it until the removal is committed, and there is nothing left here to regenerate or join.
        print(f"rig: {rig_config.CONFIG_NAME} is removed in this working tree (rig remove): there is nothing to "
              f"{'regenerate' if '--regen' in argv else 'join'}. Commit the removal, then run `rig leave`")
        return 0
    return regen(root, cfg) if "--regen" in argv else join(root, cfg)


if __name__ == "__main__":
    sys.exit(main())
