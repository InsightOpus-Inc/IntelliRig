# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The files that run the harness may hold only what the surface declares.

The harness judges every change from a handful of files: an agent's settings
and hooks, the git hooks, the MCP servers a session launches. A file written
into one of those places runs code in every session, which is exactly how
malicious packages have persisted on developer machines. Nothing notices
unless the harness checks its own surface.

The surface file (config `paths.surface`) declares what those places may hold.
This refuses:

  * an entry in a listed directory that is not on its list;
  * `core.hooksPath` other than the declared one, or a live hook in .git/hooks;
  * a settings key, hook event or hook command the surface does not list, in
    each declared settings file;
  * an MCP server in a declared registration file that config `mcp_servers`
    does not declare, or that launches something else;
  * an editor task that runs when the folder is opened, unless allowed.

And at commit: a staged change to a file listed under `record_required_for`
needs a change-log entry naming it in the same commit, so the harness's own
surface never moves without a record.

    python -m intellirig.surface                         # the gate
    python -m intellirig.surface --merge fragment.json   # add an adapter's or a pack's entries

What it is not: tamper-proof. Whoever can edit the repository can edit the
surface and this check together. It makes a silent change cost a visible one.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["tool-call", "commit-l1"],
    "reads": ["surface", "config"],
    "summary": "the harness's own settings, hooks, git hooks and MCP servers match the declared surface",
}

IGNORED = {"__pycache__", ".trace"}
# Where `rig skills` writes the role skills (H-25). Allowed only as `intellirig-<declared role>` folders.
ROLE_SKILLS = ".claude/skills"
ROLE_SKILL_PREFIX = "intellirig-"
# Every key that gives a hook something to run (H-41). Codex runs `commandWindows`, or `command_windows`, in place
# of `command` on Windows.
COMMAND_KEYS = ("command", "commandWindows", "command_windows")
# A command that starts a session guard: the installed one, or this repository's own from source.
_GUARD = re.compile(r"rig_guard\.py|rig guard ")


def role_skill_folders(cfg: dict) -> set[str]:
    return {f"{ROLE_SKILL_PREFIX}{r}" for r in (cfg.get("roles") or {})}


def _norm(p: str, root: Path) -> str:
    p = p.replace("{REPO}", str(root)).replace("<REPO>", str(root)).replace("{PARENT}", str(root.parent))
    return os.path.normcase(os.path.normpath(p.replace("\\", "/")))


_PYTHON = re.compile(r"^(?:python(?:\d+(?:\.\d+)?)?|py|pythonw?)(?:\.exe)?$", re.I)


def _same_command(have: str, declared: str, root: Path) -> bool:
    """A registration's command against the declared one. `{PYTHON}` is the interpreter `rig join` ran with,
    which differs per machine: any Python interpreter by name, and nothing else."""
    if declared == "{PYTHON}":
        return bool(_PYTHON.match(Path(have.replace("\\", "/")).name))
    return _norm(have, root) == _norm(declared, root)


def _json(path: Path) -> dict | None:
    """Parsed JSON; None when the file is absent; {"__unreadable__": ...} when broken."""
    if not path.is_file():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return {"__unreadable__": str(e)}
    return doc if isinstance(doc, dict) else {"__unreadable__": "not a JSON object"}


def _entries(d: Path) -> list[str]:
    return sorted(p.name for p in d.iterdir() if p.name not in IGNORED) if d.is_dir() else []


def _settings_problems(rel: str, doc: dict | None, rules: dict, servers: set[str] | None = None) -> list[str]:
    """`servers` is every server the project's MCP files declare: a key in the
    entry's `server_keys` may name those and nothing else."""
    if doc is None:
        return []
    if "__unreadable__" in doc:
        return [f"{rel}: unreadable ({doc['__unreadable__']})"]
    server_keys = rules.get("server_keys", [])
    out = [f"{rel}: key '{k}' is not on the surface (it can run code or change what runs)"
           for k in sorted(doc) if k not in rules.get("allowed_keys", []) and k not in server_keys]
    for k in sorted(k for k in doc if k in server_keys):
        names = doc[k]
        if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
            out.append(f"{rel}: key '{k}' must be a list of server names")
            continue
        out += [f"{rel}: key '{k}' names server '{n}', which the project's MCP files do not declare"
                for n in names if n not in (servers or set())]
    events, commands = rules.get("allowed_events", []), rules.get("allowed_commands", [])
    hooks = doc.get("hooks") if isinstance(doc.get("hooks"), dict) else {}
    for event, groups in hooks.items():
        if event not in events:
            out.append(f"{rel}: hook event '{event}' is not on the surface")
        for g in groups or []:
            # Two layouts: a group holding a list of hooks, or the hook itself.
            flat = isinstance(g, dict) and any(k in g for k in COMMAND_KEYS)
            for h in (g or {}).get("hooks") or ([g] if flat else []):
                h = h or {}
                # `command` is required; an override is judged when the hook holds one.
                for key in [k for k in COMMAND_KEYS if k == "command" or k in h]:
                    if h.get(key) not in commands:
                        out.append(f"{rel}: hook {key} not on the surface: {h.get(key)!r}")
                if h.get("async") and any(_GUARD.search(str(h.get(k, ""))) for k in COMMAND_KEYS):
                    out.append(f"{rel}: a hook that starts the session guard is `async`: it would run in the "
                               f"background, where it can refuse nothing (hook event '{event}')")
    return out


def git_hooks_path(root: Path) -> str:
    r = subprocess.run(["git", "-C", str(root), "config", "--get", "core.hooksPath"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip()


def surface_problems(root: Path, cfg: dict, surface: dict | None = None,
                     hooks_path: str | None = None) -> list[str]:
    """Every way the harness's files differ from the declared surface."""
    rel_surface = cfg["paths"]["surface"]
    if surface is None:
        surface = _json(root / rel_surface)
    if not surface or "__unreadable__" in surface:
        return [f"{rel_surface} is missing or unreadable: the surface is undeclared"]
    out: list[str] = []

    for rel_dir, allowed in sorted((surface.get("directories") or {}).items()):
        for n in _entries(root / rel_dir):
            if n in set(allowed):
                continue
            if f"{rel_dir}/{n}" == ROLE_SKILLS and (cfg.get("roles") or {}):
                # H-25 Amendment 1: the compiled role skills, and nothing else; `rig skills --check` holds their text.
                out += [f"{ROLE_SKILLS}/{s}: not on the surface (only intellirig-<role> for a declared role)"
                        for s in _entries(root / ROLE_SKILLS) if s not in role_skill_folders(cfg)]
                continue
            out.append(f"{rel_dir}/{n}: not on the surface")

    servers: set[str] = set()
    for rel, key in (surface.get("mcp_files") or {}).items():
        doc = _json(root / rel)
        if doc and "__unreadable__" not in doc and isinstance(doc.get(key), dict):
            servers |= set(doc[key])
    for rel, rules in sorted((surface.get("settings_files") or {}).items()):
        out += _settings_problems(rel, _json(root / rel), rules, servers)

    # A file the surface does not own (the team's shared settings, in personal mode) may still not switch the
    # harness off: Claude Code's `disableAllHooks` in the shared settings stops the person's own hooks too (H-20).
    for rel, keys in sorted((surface.get("forbidden_keys") or {}).items()):
        doc = _json(root / rel)
        if doc and "__unreadable__" not in doc:
            out += [f"{rel}: key '{k}' switches the harness's hooks off" for k in keys if k in doc]
    want = surface.get("git_hooks_path")
    got = hooks_path if hooks_path is not None else git_hooks_path(root)
    live = root / ".git" / "hooks"
    if surface.get("git_hooks") == "rig join":
        # Installed as a package: git's own hooks, each written by rig join, and no core.hooksPath to divert them.
        from . import githooks
        if got:
            out.append(f"git config core.hooksPath is {got!r}: the hooks rig join wrote in .git/hooks do not run")
        out += [f".git/hooks/{n}: a live git hook rig join did not write"
                for n in _entries(live) if not n.endswith(".sample") and (live / n).is_file()
                and not (n in githooks.HOOKS and githooks.is_ours(live / n))]
    else:
        if want and got != want:
            out.append(f"git config core.hooksPath is {got!r}, the surface says {want!r}")
        out += [f".git/hooks/{n}: a live git hook outside {want or 'the declared hooks directory'}"
                for n in _entries(live) if not n.endswith(".sample") and (live / n).is_file()]

    declared = cfg["mcp_servers"]
    for rel, key in sorted((surface.get("mcp_files") or {}).items()):
        doc = _json(root / rel)
        if doc is None:
            continue
        if "__unreadable__" in doc:
            out.append(f"{rel}: unreadable ({doc['__unreadable__']})")
            continue
        for name, srv in sorted((doc.get(key) or {}).items()):
            d = declared.get(name)
            if d is None:
                out.append(f"{rel}: server '{name}' is not declared in rig.config.json mcp_servers")
            elif (not _same_command(str(srv.get("command") or ""), d["command"], root)
                  or [_norm(a, root) for a in srv.get("args") or []] != [_norm(a, root) for a in d.get("args", [])]):
                out.append(f"{rel}: server '{name}' launches something other than rig.config.json declares")

    if not surface.get("folder_open_tasks", False):
        tasks = _json(root / ".vscode" / "tasks.json") or {}
        for t in tasks.get("tasks") or []:
            if ((t or {}).get("runOptions") or {}).get("runOn") == "folderOpen":
                out.append(f".vscode/tasks.json: task {t.get('label')!r} runs on folder open")
    return out


def staged_problems(staged: list[str], log_rel: str, log_added: str, guarded: list[str]) -> list[str]:
    """A staged change to a guarded file needs a change-log entry naming it."""
    return [f"{path} changed without a change-log entry naming it in this commit "
            "(the harness's own surface never moves without a record)"
            for path in guarded if path in staged and (log_rel not in staged or path not in log_added)]


def _staged(root: Path, log_rel: str) -> tuple[list[str], str]:
    run = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True,   # noqa: E731
                                    encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL).stdout
    names = [n for n in run("diff", "--cached", "--name-only").splitlines() if n.strip()]
    diff = run("diff", "--cached", "--", log_rel)
    added = "\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
    return names, added


def surface_paths(cfg: dict, surface: dict | None) -> list[str]:
    """Every path the surface covers: what a repair must be able to edit, and
    what a session hook watches for change."""
    s = surface if surface and "__unreadable__" not in surface else {}
    return sorted({cfg["paths"]["surface"], "rig.config.json", ".git/config", ".git/hooks", ".vscode/tasks.json",
                   *(s.get("directories") or {}), *(s.get("settings_files") or {}), *(s.get("mcp_files") or {}),
                   *(s.get("forbidden_keys") or {})})


def fingerprint(root: Path, cfg: dict) -> str:
    """A cheap change detector for a session hook: the modification time of every surface path."""
    parts = []
    for rel in surface_paths(cfg, _json(root / cfg["paths"]["surface"])):
        try:
            parts.append(f"{rel}:{(root / rel).stat().st_mtime_ns}")
        except OSError:
            parts.append(f"{rel}:-")
    return "|".join(parts)


def merge(surface: dict, fragment: dict) -> dict:
    """A surface with an adapter's or a pack's fragment added: lists are united,
    mappings are merged key by key. Nothing is ever removed.

    At every depth (H-39, decision 13, D-H-29-6): `settings_files` maps a file to a mapping of lists, and one level
    of merging replaced a project's whole entry for a file with the fragment's, so each update took out the hook
    command a project had allowed. A value that is neither a list nor a mapping is taken from the fragment."""
    def united(cur, val):
        if isinstance(val, dict):
            cur = dict(cur) if isinstance(cur, dict) else {}
            for k, v in val.items():
                cur[k] = united(cur.get(k), v)
            return cur
        if isinstance(val, list):
            return sorted(set(cur if isinstance(cur, list) else []) | set(val))
        return val

    out = dict(surface)
    for key, val in fragment.items():
        if not key.startswith("_"):
            out[key] = united(out.get(key), val)
    return out


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"harness surface: {e}")
        return 1
    if len(argv) == 2 and argv[0] == "--merge":
        path = root / cfg["paths"]["surface"]
        base, frag = _json(path), _json(Path(argv[1]))
        if not base or "__unreadable__" in base or not frag or "__unreadable__" in frag:
            print("harness surface: the surface file and the fragment must both be readable JSON objects")
            return 1
        path.write_text(json.dumps(merge(base, frag), indent=2) + "\n", encoding="utf-8")
        print(f"harness surface: merged {argv[1]} into {cfg['paths']['surface']}")
        return 0
    if argv:
        print("usage: python -m intellirig.surface [--merge FRAGMENT.json]")
        return 2
    problems = surface_problems(root, cfg)
    surface = _json(root / cfg["paths"]["surface"]) or {}
    # The record may be in either log: the product's, or the harness's own.
    logs = [cfg["paths"]["harness_log"], cfg["paths"]["change_log"]]
    names, _ = _staged(root, logs[0])
    log_rel = next((log for log in logs if log in names), logs[0])
    added = "\n".join(_staged(root, log)[1] for log in logs if log in names)
    problems += staged_problems(names, log_rel, added, surface.get("record_required_for", []))
    for p in problems:
        print(f"harness surface: {p}")
    if not problems:
        print(f"harness surface: settings, hooks, git hooks and MCP servers match {cfg['paths']['surface']}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
