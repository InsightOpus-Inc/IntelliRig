# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The harness catalogues its own tools, from declarations beside the code.

Every file the harness owns says what it is:

  Python       a module-level literal    RIG = {"scope": ..., ...}
  other files  a header line             # RIG: {json}    or    // RIG: {json}

A declaration is PARSED, never executed: `ast.literal_eval` for Python, JSON
after the marker for the rest. Importing a module to read it would run its
code and fail on its dependencies.

The registry is a build product. It is generated from the declarations plus
the manifests that already exist, which are read as they are and never copied:
the gates manifest, config `release.level2`, config `mcp_servers`, and the
session guard's registry when one is installed. Declarations and manifests
must agree: a file in the gates manifest declares itself a commit gate, a
declared commit gate is in the manifest, and a file config launches as an MCP
server declares itself one.

    python -m intellirig.registry --write   # regenerate
    python -m intellirig.registry --check   # the gate
    python -m intellirig.registry --list    # one line per tool
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["config", "surface"], "writes": ["registry"],
    "summary": "the tool registry: every harness file declares itself; generated, stale-checked at commit",
}

SCOPES = ("harness", "product")
BLOCKS = ("gates", "session", "causality", "memory", "librarian", "self-eval", "artifacts",
          "supply-chain", "integrity", "compiler")
ROLES = ("gate", "hook", "oracle", "mcp-server", "library", "tool", "report", "viewer", "test")
FIRES = ("plan", "edit", "tool-call", "turn-end", "commit-msg", "commit-l1", "commit-l2", "push", "release", "learn", "on-demand")
HARNESS_KEYS = {"scope", "block", "role", "fires", "reads", "writes", "requires", "summary", "network"}
# Modules that open a connection. A harness tool that imports one must say, in its
# declaration's `network` key, what it reaches and that the project's record is not sent.
NETWORK_MODULES = ("socket", "ssl", "http.client", "http.server", "urllib.request", "ftplib", "smtplib", "poplib",
                   "imaplib", "telnetlib", "xmlrpc", "requests", "httpx", "aiohttp", "urllib3", "websocket", "websockets",
                   "paramiko", "boto3", "grpc")


def network_imports(path: Path) -> list[str]:
    """The connection-opening modules a Python file imports, by static reading."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return []
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names |= {a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names |= {node.module} | {f"{node.module}.{a.name}" for a in node.names}
    return sorted({m for m in NETWORK_MODULES for n in names if n == m or n.startswith(m + ".")})
PRODUCT_KEYS = {"scope", "summary"}
_STORE = re.compile(r"^[a-z][a-z0-9-]*$")
_HEADER = re.compile(r"^\s*(?:#|//)\s*RIG:\s*(\{.*\})\s*$")
HEADER_LINES = 10


class DeclarationError(ValueError):
    pass


# --------------------------------------------------------------------- reading

def _py_declaration(text: str):
    for node in ast.parse(text).body:
        target = None
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
        elif isinstance(node, ast.AnnAssign):
            target = node.target
        if isinstance(target, ast.Name) and target.id == "RIG":
            try:
                return ast.literal_eval(node.value)
            except ValueError as e:
                raise DeclarationError(f"RIG is not a literal ({e})") from None
    return None


def _header_declaration(text: str):
    for line in text.splitlines()[:HEADER_LINES]:
        m = _HEADER.match(line)
        if m:
            try:
                return json.loads(m.group(1))
            except json.JSONDecodeError as e:
                raise DeclarationError(f"RIG header is not JSON ({e.msg})") from None
    return None


def declaration_of(path: Path):
    """The file's declaration, or None. Never imports or runs the file."""
    text = path.read_text(encoding="utf-8", errors="replace").lstrip("﻿")
    return _py_declaration(text) if path.suffix == ".py" else _header_declaration(text)


PACKAGE = Path(__file__).resolve().parent              # the running intellirig package


def packaged(cfg: dict) -> bool:
    """True when the harness code is the installed package (`registry.tools_dir` null), not files in the tree."""
    return not cfg["registry"].get("tools_dir")


def package_files(cfg: dict) -> list[str]:
    """The installed package's modules, as `intellirig/<path>`: its own, and each pack the project switched on."""
    if not packaged(cfg):
        return []
    found = [p for p in PACKAGE.glob("*.py")]
    for pack in cfg.get("packs") or []:
        found += PACKAGE.glob(f"packs/{pack.replace('-', '_')}/*.py")
    return sorted(f"intellirig/{p.relative_to(PACKAGE).as_posix()}" for p in found if p.name != "__init__.py")


def locate(root: Path, rel: str) -> Path:
    """The file a registry key names: in the installed package for `intellirig/...` keys, else in the tree."""
    if rel.startswith("intellirig/") and not (root / rel).exists():
        return PACKAGE.parent / rel
    return root / rel


def in_scope(root: Path, cfg: dict) -> list[str]:
    out = set(package_files(cfg))
    if packaged(cfg):
        # A pack whose gate the manifest names, running or off, is part of this harness. Read from the manifest as
        # well as from `packs`, because the commit that switches a pack on is judged by the config before it.
        for gate in fast_gates(root, cfg):
            t = gate["tool"] or ""
            if t.startswith("intellirig/packs/") and (PACKAGE.parent / t).is_file():
                pack = (PACKAGE.parent / t).parent
                out.update(f"intellirig/{p.relative_to(PACKAGE).as_posix()}" for p in pack.glob("*.py")
                           if p.name != "__init__.py")
    for pattern in cfg["registry"]["scope"]:
        out.update(p.relative_to(root).as_posix() for p in root.glob(pattern)
                   if p.is_file() and p.name != "__init__.py")
    return sorted(out)


def validate(rel: str, d) -> list[str]:
    if d is None:
        return [f"{rel}: no RIG declaration (every file in scope says what it is)"]
    if not isinstance(d, dict):
        return [f"{rel}: RIG must be a mapping"]
    scope = d.get("scope")
    if scope not in SCOPES:
        return [f"{rel}: scope {scope!r} is not one of {SCOPES}"]
    out = [f"{rel}: unknown key {k!r} for scope {scope}"
           for k in sorted(set(d) - (HARNESS_KEYS if scope == "harness" else PRODUCT_KEYS))]
    if not isinstance(d.get("summary"), str) or not d["summary"].strip():
        out.append(f"{rel}: summary is required")
    if scope != "harness":
        return out
    if d.get("block") not in BLOCKS:
        out.append(f"{rel}: block {d.get('block')!r} is not one of {BLOCKS}")
    if d.get("role") not in ROLES:
        out.append(f"{rel}: role {d.get('role')!r} is not one of {ROLES}")
    fires = d.get("fires", [])
    if not isinstance(fires, list):
        out.append(f"{rel}: fires must be a list")
    else:
        out += [f"{rel}: fires value {x!r} is not one of {FIRES}" for x in fires if x not in FIRES]
    for key in ("reads", "writes"):
        v = d.get(key, [])
        if not isinstance(v, list) or not all(isinstance(x, str) and _STORE.match(x) for x in v):
            out.append(f"{rel}: {key} must be a list of store names (lower case, hyphenated)")
    for r in d.get("requires", []) if isinstance(d.get("requires", []), list) else [None]:
        if not (isinstance(r, dict) and set(r) == {"tool", "unavailable"}
                and all(isinstance(r[k], str) and r[k].strip() for k in r)):
            out.append(f"{rel}: requires entry {r!r} needs exactly a tool and its unavailable message")
    return out


# ------------------------------------------------------------------- manifests

def _command_file(cmd: str, tools_dir: str | None) -> str | None:
    """The harness file a manifest command runs: `-m pkg.mod` or a script path. With no tools_dir, a
    module of the installed package, named `intellirig/<path>`."""
    parts = cmd.split()
    if "-m" in parts and parts.index("-m") + 1 < len(parts):
        mod = parts[parts.index('-m') + 1].replace('.', '/')
        return f"{tools_dir}/{mod}.py" if tools_dir else f"{mod}.py"
    return next((p.replace("{REPO}/", "").replace("\\", "/").removeprefix("./") for p in parts
                 if p.endswith((".py", ".sh", ".js", ".mjs"))), None)


_OFF = re.compile(r"^#\s*off:\s*(?P<cmd>[^#]+?)\s*(?:#\s*(?P<why>.*))?$")


def fast_gates(root: Path, cfg: dict) -> list[dict]:
    """The manifest's gates. A line `# off: <command>  # <reason>` is a gate
    that is deliberately not running: it is recorded with its reason, so a gate
    is never dropped from the manifest without a trace."""
    path = root / cfg["paths"]["gates_manifest"]
    out = []
    for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
        off = _OFF.match(line.strip())
        if off:
            cmd = off.group("cmd").strip()
            out.append({"command": cmd, "tool": _command_file(cmd, cfg["registry"]["tools_dir"]),
                        "off": (off.group("why") or "").strip()})
            continue
        cmd = line.split("#", 1)[0].strip()
        if cmd:
            out.append({"command": cmd, "tool": _command_file(cmd, cfg["registry"]["tools_dir"])})
    return out


def build(root: Path, cfg: dict) -> tuple[dict, list[str]]:
    """(registry, problems). Deterministic: no timestamps, sorted keys."""
    problems: list[str] = []
    tools: dict[str, dict] = {}
    for rel in in_scope(root, cfg):
        try:
            d = declaration_of(locate(root, rel))
        except (DeclarationError, SyntaxError) as e:
            problems.append(f"{rel}: {e}")
            continue
        found = validate(rel, d)
        problems += found
        if rel.endswith(".py"):
            # Nothing the harness records leaves the project. A tool that reaches the network says so, and why.
            net = network_imports(locate(root, rel))
            declared = isinstance(d, dict) and str(d.get("network") or "").strip()
            if net and not declared:
                problems.append(f"{rel}: imports {', '.join(net)} and declares no `network`. A harness tool that opens a "
                                "connection says what it reaches and that the project's record is not sent")
            if declared and not net:
                problems.append(f"{rel}: declares `network` and imports nothing that opens a connection")
        if isinstance(d, dict):
            tools[rel] = d

    tools_dir = cfg["registry"]["tools_dir"]
    level1 = fast_gates(root, cfg)
    level2 = [{"label": r["label"], "tool": _command_file(r["cmd"] if isinstance(r["cmd"], str)
                                                         else " ".join(r["cmd"]), tools_dir)}
              for r in cfg["release"]["level2"]]
    servers = {}
    for name, srv in sorted(cfg["mcp_servers"].items()):
        args = [str(a) for a in srv.get("args", [])]
        files = [a.replace("{REPO}/", "").replace("\\", "/") for a in args
                 if a.endswith(".py") and "{PARENT}" not in a]
        if not files and "-m" in args:                    # started as a module of the package
            files = [_command_file(" ".join(args), tools_dir)]
        servers[name] = {"file": files[0] if files else None, "tools": srv.get("tools")}

    # The session guard's entries in force: the seed's with the project's own on top (H-12, D-H-4-24).
    from . import guard as rig_guard_cmd
    session_rules = {}
    try:
        raw = rig_guard_cmd.entries(root)
        session_rules = {k: {"rule": v.get("rule"), "decision": v.get("decision")} for k, v in sorted(raw.items())
                         if isinstance(v, dict)}
    except Exception as e:                               # the guard's RegistryError, or a file that is not JSON
        problems.append(f"the guard's entries ({cfg['registry']['guard_rules']} and the seed's): unreadable ({e})")

    # Declarations and manifests must agree.
    problems += [f"gates manifest: `# off: {g['command']}` gives no reason; write `# off: <command>  # <why>`"
                 for g in level1 if "off" in g and not g["off"]]
    gate_files = {g["tool"] for g in level1 if g["tool"]}
    for f in sorted(gate_files):
        d = tools.get(f)
        if d is None and (root / f).is_file() and f not in in_scope(root, cfg):
            continue                                      # a project's own gate outside the harness scope
        if not d or d.get("role") != "gate" or "commit-l1" not in d.get("fires", []):
            problems.append(f"{f} is in the gates manifest but does not declare role gate, fires commit-l1")
    # A gate the project is asked about and has not taken is recorded, not refused (H-25 decision 5, H-27
    # decision 12): `rig update` asks again, and the manifest gains its line only on a yes.
    offered = {_command_file(cmd, cfg["registry"]["tools_dir"]): cmd for cmd in rig_config.OFFERED_GATES.values()}
    not_taken = []
    for rel, d in sorted(tools.items()):
        if d.get("role") == "gate" and "commit-l1" in d.get("fires", []) and rel not in gate_files:
            if rel in offered:
                not_taken.append(offered[rel])
                continue
            problems.append(f"{rel} declares a commit gate but is not in the gates manifest")
    server_files = {s["file"] for s in servers.values() if s["file"]}
    for f in sorted(server_files):
        if f in tools and tools[f].get("role") != "mcp-server":
            problems.append(f"{f} is launched as an MCP server by rig.config.json but does not declare role mcp-server")
    # A server the project chose not to run is recorded, not refused.
    unlaunched = sorted(rel for rel, d in tools.items()
                        if d.get("role") == "mcp-server" and rel not in server_files)

    # H-17, decision 12: the oracles that run, and the scanners the supply-chain pack pins, are read from their
    # own lists: what a release depends on is in one place.
    from . import oracles as rig_oracles
    oracles = {"built_in": [fn.__name__ for fn in rig_oracles.ORACLES],
               "project": sorted(str(c.get("name")) for c in cfg["oracles"]["commands"] if isinstance(c, dict))}
    pins, pin_source = {}, None
    from .packs.supply_chain import pins as sc_pins, settings as sc_settings
    # Read by the pack's settings file, not by `packs` in the config: the commit that switches the pack on is
    # judged by the committed config, which does not have it yet, and the registry it stages must still check.
    if (root / sc_settings.SETTINGS).is_file():
        try:
            pin_source = sc_settings.load(root)[1]["pins"]
            if (root / pin_source).is_file():
                pins = {str(t.get("name")): {"image": t.get("image"), "version": t.get("version"),
                                             "digest": t.get("digest")}
                        for t in sc_pins.load(root / pin_source).get("tools") or [] if isinstance(t, dict)}
        except Exception as e:                          # a pin file that cannot be read is a finding, not a blank
            problems.append(f"the scanner pin file: unreadable ({e})")

    harness = {k: v for k, v in tools.items() if v.get("scope") == "harness"}

    def by(key: str) -> dict:
        return {x: sum(1 for v in harness.values() if v.get(key) == x)
                for x in sorted({str(v.get(key)) for v in harness.values()})}

    registry = {
        "_about": "GENERATED by python -m intellirig.registry --write. Never hand-edit. `tools` comes from each "
                  "file's RIG declaration; every other section is read from the manifest named in `sources`.",
        "sources": {"tools": "RIG declarations in " + ", ".join(
                        (["the installed intellirig package"] if packaged(cfg) else []) + cfg["registry"]["scope"]),
                    "level1": cfg["paths"]["gates_manifest"], "level2": "rig.config.json release.level2",
                    "mcp_servers": "rig.config.json mcp_servers", "session_rules": cfg["registry"]["guard_rules"],
                    "oracles": "intellirig.oracles ORACLES and rig.config.json oracles.commands",
                    **({"scanner_pins": pin_source} if pin_source else {})},
        "counts": {"harness_tools": len(harness), "product_tools": len(tools) - len(harness),
                   "by_block": by("block"), "by_role": by("role"), "level1_gates": sum(1 for g in level1 if "off" not in g),
                   "level1_gates_off": sum(1 for g in level1 if "off" in g),
                   "level2_runs": len(level2), "mcp_servers": len(servers), "session_rules": len(session_rules),
                   "oracles": len(oracles["built_in"]) + len(oracles["project"]), "scanner_pins": len(pins)},
        "tools": tools, "level1": level1, "level2": level2, "mcp_servers": servers,
        "oracles": oracles, "scanner_pins": pins,
        "mcp_servers_not_launched": unlaunched,
        "level1_not_taken": not_taken,
        "session_rules": session_rules,
    }
    return registry, problems


def render(registry: dict) -> str:
    return json.dumps(registry, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def check(root: Path, cfg: dict) -> list[str]:
    registry, problems = build(root, cfg)
    path = root / cfg["paths"]["registry"]
    if not path.exists():
        problems.append(f"{cfg['paths']['registry']} is missing; run python -m intellirig.registry --write")
    elif path.read_text(encoding="utf-8") != render(registry):
        problems.append(f"{cfg['paths']['registry']} is stale; run python -m intellirig.registry --write")
    return problems


def write(root: Path, cfg: dict) -> list[str]:
    registry, problems = build(root, cfg)
    if problems:
        return problems                                   # a registry of undeclared tools is not written
    path = root / cfg["paths"]["registry"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(registry), encoding="utf-8")
    return []


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"harness registry: {e}")
        return 1
    if a.list:
        registry, problems = build(root, cfg)
        for rel, d in sorted(registry["tools"].items()):
            print(f"{d['scope']:8} {str(d.get('block', '')):12} {str(d.get('role', '')):10} {rel}  {d['summary']}")
        for p in problems:
            print(f"PROBLEM {p}")
        return 1 if problems else 0
    if a.check:
        # The registry describes the tree being committed, its config included, and `rig regen` writes it from the
        # working copy's config. Judged by the committed config, a commit that changes `release.level2` would find
        # the registry it stages stale (H-17, audit finding 26). Which gates run stays the committed config's.
        try:
            cfg = rig_config.working(root)
        except (OSError, rig_config.ConfigError) as e:
            print(f"harness registry: the working copy's rig.config.json: {e}")
            return 1
    problems = write(root, cfg) if a.write else check(root, cfg)
    for p in problems:
        print(f"harness registry: {p}")
    if not problems:
        c = build(root, cfg)[0]["counts"]
        print(f"harness registry: {c['harness_tools']} harness tools, {c['level1_gates']} commit gates, "
              f"{c['mcp_servers']} MCP server(s), {c['session_rules']} session rule(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
