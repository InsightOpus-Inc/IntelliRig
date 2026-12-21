# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Set a project up with IntelliRig, from an answers file. Writes data only.

IntelliRig is a development tool the project requires, like a linter: its
code is the installed `intellirig` package, never a file in the project's
tree. What this writes is the project's own: its configuration, its
constitution, its logs, its agents' settings (command lines only), and one line
declaring the requirement in the project's manifest. The seeds it chooses
(rules, templates, guard entries; CC0 1.0) are imported into
`rig/seeds/intellirig/` exactly as published (`rig seeds`).
Then it runs `rig join` for this clone. No script, hook or module is written
into the tree, and a test holds it to that.

The agent still inspects the repository, asks the person and shows a plan.
Once the plan is approved, the agent writes the answers to a JSON file and runs:

    rig init --inspect                    # what is there, and what to ask
    rig init --answers <file> --dry-run   # the plan: what would be written
    rig init --answers <file>             # apply it
    rig init --install-skill              # add the bootstrap skill to this machine
    rig update --dry-run                  # a project already set up: what an update would change

`--target <repository>` points it elsewhere; the default is the current folder.

Answers (every key is optional; an unknown key is refused):

    {
      "owner_role": "owner",            who approves and rules
      "work_unit": "phase",             what a unit of planned work is called
      "agents": ["claude-code"],        session guards to set up: claude-code, codex, cursor
      "packs": [],                      packs to switch on: supply-chain
      "stack": ["python"],              selects craft rules by their applies_to tags
      "seeds": "all",                   "all", "none", or {"include": [groups], "pick": false | true |
                                        [rule names]}; groups: rules/practice, rules/craft, templates, guard
      "adopted": "2026-11-29",          the grammar and the promotion gate apply from this date
      "python": "python",               kept for older answer files; unused
      "gates": [],                      extra lines for the level-1 gates manifest
      "config": {},                     anything else for rig.config.json, merged over the above
      "plan_enforce": false,            the person wants code to need an approved plan
      "classify_documents": false,      the person wants the librarian adopted
      "classify_data": false,           the person takes the data-classification template (H-19)
      "script_gate": false,             the person takes the script gate: staged scripts are linted (H-27)
      "dependency_scan": "off",         how dependencies are swept at the start of each unit:
                                        off, osv-api, trivy or osv-scanner; one method for every member
      "requirement": "auto",            where the project declares that it requires IntelliRig:
                                        auto, pyproject, requirements-dev, mise, readme or none
      "find_links": null                a folder of wheels to install IntelliRig from, until it is
                                        on an index the project uses (a path, as the project's members see it)
    }

The four policy answers (`plan_enforce`, `classify_documents`, `classify_data`,
`script_gate`) are applied by the install as the person answered. For one left
off, the install prints how to turn it on later as a next step.

It never overwrites a file. If anything it would write already exists, or the
repository already has git hooks of its own, it stops before writing anything
and says what is in the way; that repository is set up by hand, following
"Applying by hand" in BOOTSTRAP.md.

It does not commit. The first commit is how the person sees the gates fire.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__, shipped

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "reads": ["config"], "writes": ["config", "rules", "seeds", "surface", "change-log", "harness-log"],
    "summary": "sets a project up from an answers file: writes only data, declares the requirement, runs join",
}

SOURCE = shipped.root()
# What IntelliRig offers a project is seed data (CC0), under `seeds/` beside the code. A project imports what it
# chooses into rig/seeds/intellirig/ with `rig seeds import`; nothing of it is planted among the project's files (H-12).
SEEDS = SOURCE / "seeds"
AGENTS = ("claude-code", "codex", "cursor")
PACKS = ("supply-chain",)
ANSWER_KEYS = {"owner_role", "work_unit", "agents", "packs", "stack", "seeds", "adopted", "python", "gates", "config",
               "plan_enforce", "classify_documents", "classify_data", "dependency_scan", "requirement",
               "find_links", "mode", "retention_days", "script_gate"}
MODES = ("project", "personal")
# How long an agent keeps its session transcripts, offered at install (H-20, decision 14). An approval is proven
# from the transcript of the session it was given in; one older than this cannot be proven again.
RETENTION_DEFAULT = 3650
SEED_ANSWERS = ("all", "none")              # or {"include": [groups], "pick": false | true | [rule names to accept]}
REQUIREMENT_HOW = ("auto", "pyproject", "requirements-dev", "mise", "readme", "none")
MARK = "<!-- intellirig: harness section -->"
SETUP_MARK = "<!-- intellirig: development setup -->"
INSTRUCTION_FILE = {"claude-code": "CLAUDE.md", "codex": "AGENTS.md", "cursor": "AGENTS.md"}
# Instruction files that import another file with an `@path` line; the rest get the memory index copied in.
IMPORTING = {"CLAUDE.md", "CLAUDE.local.md"}
GUARD_RULES = "rig/guard-rules.json"            # the project's own guard entries, on top of its seeds'
OWN_GUARD = {"_about": "The session guard's entries of this project's own, applied on top of its seed entries "
                       "(rig/seeds/<source>/guard/rules.json). An entry with a seed entry's id replaces it; "
                       "{\"off\": true, \"reason\": \"...\"} switches it off. A change here is a harness change.",
             "rules": {}}
SKILL = "intellirig-bootstrap"
SKILL_HOMES = (".claude/skills", ".agents/skills")       # Claude Code; Codex and Cursor
# Per person or per machine, never committed: reports, caches, and the server registrations `rig join` writes.
IGNORES = ("rig/reports/", "__pycache__/", ".mcp.json", ".cursor/mcp.json")
ATTRIBUTES = (".githooks/fast-gates.txt text eol=lf",)
HOOK_MANAGERS = (".husky", ".pre-commit-config.yaml", "lefthook.yml", "lefthook.yaml")


class InstallError(Exception):
    pass


def git(target: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def requirement() -> str:
    return f"intellirig=={__version__}"


def installed_from() -> tuple[str, str | None]:
    """How the running package was installed: ("wheel", the wheel file), ("index", None) or ("source", None).
    pip records a local install in the distribution's direct_url.json (PEP 610)."""
    if shipped.from_clone():
        return "source", None
    from importlib import metadata
    from urllib.parse import unquote, urlparse
    try:
        raw = metadata.distribution("intellirig").read_text("direct_url.json")
    except metadata.PackageNotFoundError:
        return "source", None
    if not raw:
        return "index", None
    try:
        url = json.loads(raw).get("url", "")
    except ValueError:
        return "index", None
    u = urlparse(url)
    if u.scheme == "file" and u.path.endswith(".whl"):
        path = unquote(u.path)
        if re.match(r"^/[A-Za-z]:", path):                     # file:///C:/... is the drive path C:/...
            path = path[1:]
        if u.netloc:                                            # file://server/share/... is a share
            path = f"//{u.netloc}{path}"
        return "wheel", str(Path(path))
    return ("source", None) if u.scheme == "file" else ("index", None)


def source_label() -> str:
    """What the project was set up from: the package version, and the commit when run from a clone."""
    sha = git(shipped.CLONE, "rev-parse", "HEAD") if shipped.from_clone() else ""
    return f"intellirig {__version__}" + (f" @ {sha}" if sha else "")


def load_answers(path: Path | None) -> dict:
    return load_answers_dict(json.loads(path.read_text(encoding="utf-8")) if path else {})


def utc_today() -> str:
    """Today's date in UTC. Approvals and log entries are dated in UTC; a date taken from the local clock is a
    day behind for anyone west of it in the evening, and the entry then has to be corrected by hand."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).date().isoformat()


def scan_runners():
    """The pack's table of sweep methods."""
    from .packs.supply_chain import runners
    return runners


def sweep_settings(answers: dict, found: dict | None = None) -> str:
    """rig/supply-chain.json for this project: the pack's defaults with the person's sweep method written in.
    A scanner program is pinned at the version this machine has, so every member runs the same one."""
    doc = json.loads(shipped.path("packs/supply-chain/supply-chain.example.json").read_text(encoding="utf-8"))
    doc["images"] = {}
    method = answers["dependency_scan"]
    runners = scan_runners()
    have = (found or runners.found())["methods"].get(method) if method != "off" else None
    doc["sweep"]["method"] = method
    doc["sweep"]["version"] = have if have and "command" in runners.METHODS[method] and have != "unknown" else None
    return json.dumps(doc, indent=2) + "\n"


def load_answers_dict(a: dict) -> dict:
    if not isinstance(a, dict):
        raise InstallError("the answers file must hold a JSON object")
    unknown = sorted(set(a) - ANSWER_KEYS)
    if unknown:
        raise InstallError(f"unknown answer {unknown[0]!r}; known: {', '.join(sorted(ANSWER_KEYS))}")
    out = {"owner_role": "owner", "work_unit": "phase", "agents": [], "packs": [], "stack": [], "seeds": "all",
           "adopted": utc_today(), "python": "python", "gates": [], "config": {},
           "plan_enforce": False, "classify_documents": False, "classify_data": False, "script_gate": False,
           "dependency_scan": "off",
           "requirement": "auto", "find_links": None, "mode": "project", "retention_days": None, **a}
    if out["mode"] not in MODES:
        raise InstallError(f"unknown mode {out['mode']!r}; known: {', '.join(MODES)}")
    r = out["retention_days"]
    if r is not None and (not isinstance(r, int) or isinstance(r, bool) or r < 1):
        raise InstallError("retention_days is a whole number of days, 1 or more, or null for the default")
    if out["mode"] == "personal":
        other = [x for x in out["agents"] if x != "claude-code"]
        if other:
            # H-20, decision 6 (D-H-20-1): Codex and Cursor have no per-person settings file to put the guard in.
            raise InstallError(f"personal mode supports Claude Code only: {other[0]} has no per-person settings file "
                               "the guard can use without changing a file the team shares")
        if out["requirement"] not in ("auto", "none"):
            raise InstallError("personal mode declares no requirement: it changes no file the team shares")
        out["requirement"] = "none"
    methods = ("off", *scan_runners().METHODS)
    if out["dependency_scan"] not in methods:
        raise InstallError(f"unknown dependency_scan {out['dependency_scan']!r}; known: {', '.join(methods)}")
    if out["dependency_scan"] != "off" and "supply-chain" not in out["packs"]:
        out["packs"] = [*out["packs"], "supply-chain"]             # the sweep is the pack's
    for key, known in (("agents", AGENTS), ("packs", PACKS)):
        bad = [x for x in out[key] if x not in known]
        if bad:
            raise InstallError(f"unknown {key[:-1]} {bad[0]!r}; known: {', '.join(known)}")
    if out["requirement"] not in REQUIREMENT_HOW:
        raise InstallError(f"unknown requirement {out['requirement']!r}; known: {', '.join(REQUIREMENT_HOW)}")
    if out["find_links"] is not None and not (isinstance(out["find_links"], str) and out["find_links"].strip()):
        raise InstallError("find_links is a folder path, or null")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(out["adopted"])):
        raise InstallError("adopted must be a YYYY-MM-DD date")
    seed_choice(out)                                       # raises on an answer it cannot read
    return out


def seed_choice(answers: dict) -> tuple[list[str], bool | list[str]]:
    """(the seed groups to import, how rules are picked) from the `seeds` answer (H-12, O1):
    "all", every group in force; "none", nothing (a full setup all the same); or
    {"include": [groups], "pick": false | true | [rule names]}: the groups chosen, in force when pick is false;
    proposed, for `rig seeds review`, when it is true; and when it names rules, those accepted and the rest declined."""
    from . import seeds as rig_seeds
    s = answers["seeds"]
    if s == "all":
        return list(rig_seeds.GROUPS), False
    if s == "none":
        return [], False
    if not isinstance(s, dict) or set(s) - {"include", "pick"}:
        raise InstallError('seeds is "all", "none", or {"include": [groups], "pick": false | true | [rule names]}')
    include = s.get("include", list(rig_seeds.GROUPS))
    bad = [g for g in include if g not in rig_seeds.GROUPS] if isinstance(include, list) else [include]
    if bad:
        raise InstallError(f"no seed group {bad[0]!r}; the groups are {', '.join(rig_seeds.GROUPS)}")
    pick = s.get("pick", False)
    if not (isinstance(pick, bool) or isinstance(pick, list) and all(isinstance(x, str) for x in pick)):
        raise InstallError("seeds.pick is false, true, or a list of rule names")
    return list(include), pick


def seed_files(answers: dict) -> dict[str, bytes]:
    """{path under rig/seeds/intellirig/: bytes} of what the answers import."""
    from . import seeds as rig_seeds
    include, _ = seed_choice(answers)
    return rig_seeds.selected(SEEDS, include, [str(s) for s in answers["stack"]]) if include else {}


# ------------------------------------------------------- declaring the requirement

def ecosystem(target: Path) -> str:
    """Where this project would declare a development tool, judged from what it already has."""
    if (target / "pyproject.toml").is_file():
        return "pyproject"
    if any(target.glob("requirements*.txt")):
        return "requirements-dev"
    if (target / "mise.toml").is_file() or (target / ".mise.toml").is_file():
        return "mise"
    if any(target.glob("*.py")) or any(target.glob("src/**/*.py")):
        return "requirements-dev"
    return "readme"


# The PEP 735 group IntelliRig is declared in (H-19, Amendment 1, decision 6): not `dev`, so an install of the
# project's own development dependencies (CI, a container) does not need it while it is not on an index.
GROUP = "harness"


def _add_to_group(text: str, req: str, group: str = GROUP) -> str:
    if re.search(r"^\[dependency-groups\]\s*$", text, re.M):
        m = re.search(rf"^\[dependency-groups\]\s*$(?:(?!^\[).)*?^{group}\s*=\s*\[", text, re.M | re.S)
        if m:
            return text[:m.end()] + f'"{req}", ' + text[m.end():]
        h = re.search(r"^\[dependency-groups\]\s*$", text, re.M)
        return text[:h.end()] + f'\n{group} = ["{req}"]' + text[h.end():]
    return text.rstrip("\n") + f'\n\n[dependency-groups]\n{group} = ["{req}"]\n'


def _with_pyproject(text: str, req: str, find_links: str | None = None) -> str:
    """pyproject.toml with IntelliRig in the PEP 735 `harness` group. A wheel folder is one machine's path and is
    never written here: every other machine, CI and a container build would fail to install (decision 5)."""
    if re.search(r'"intellirig\b[^"]*"', text):
        text = re.sub(r'"intellirig\b[^"]*"', f'"{req}"', text)
    else:
        text = _add_to_group(text, req)
    return text if text.endswith("\n") else text + "\n"


def _with_requirements(text: str, req: str, find_links: str | None = None) -> str:
    """requirements-dev.txt with IntelliRig; never a wheel folder (decision 5)."""
    lines = text.splitlines()
    if any(re.match(r"\s*intellirig\b", ln) for ln in lines):
        lines = [req if re.match(r"\s*intellirig\b", ln) else ln for ln in lines]
    else:
        lines.append(req)
    return "\n".join(lines) + "\n"


def without_shared_wheel_folder(target: Path, folder: str | None) -> list[tuple[str, str]]:
    """(file, its new text) taking out what an earlier `rig init` wrote into shared files (decision 7): the
    `find-links` line naming the folder it recorded, and IntelliRig in the `dev` group, moved to `harness`. A line
    naming any other folder is the project's own and is left."""
    out = []
    py = target / "pyproject.toml"
    if py.is_file():
        text = py.read_text(encoding="utf-8")
        new = text
        if folder:
            before = new
            new = re.sub(rf'^find-links\s*=\s*\[\s*"{re.escape(folder)}"\s*\]\s*\n?', "", new, flags=re.M)
            new = re.sub(r"^\[tool\.uv\]\s*\n(?=\s*(?:\[|\Z))", "", new, flags=re.M)
            if new != before:                   # only blank lines its own removal left; the separation gate
                new = re.sub(r"\n{3,}", "\n\n", new)    # counts a blank line as part of the requirement
        dev = re.search(r"^dev\s*=\s*\[[^\]]*\]", new, re.M)
        req = re.search(r'"intellirig\b[^"]*"', dev.group(0)) if dev else None
        if dev and req:
            block = dev.group(0)
            # H-30, decision 13: on a line of its own, the requirement goes with its line and every other byte of
            # the list stays as the project wrote it. A comma left on the item before is valid TOML and is kept.
            own = re.search(rf'^[ \t]*{re.escape(req.group(0))}[ \t]*,?[ \t]*(?:#[^\n]*)?\r?\n', block, re.M)
            if own:
                inner = block[:own.start()] + block[own.end():]
            else:
                inner = re.sub(rf'\s*{re.escape(req.group(0))}\s*,?', "", block, count=1)
                inner = re.sub(r",\s*\]", "]", inner.replace("[ ", "["))
            new = new[:dev.start()] + inner + new[dev.end():]
            new = _add_to_group(new, req.group(0).strip('"'))
        if new != text:
            out.append(("pyproject.toml", new if new.endswith("\n") else new + "\n"))
    rd = target / "requirements-dev.txt"
    if rd.is_file() and folder:
        lines = rd.read_text(encoding="utf-8").splitlines()
        kept = [ln for ln in lines if ln.strip() not in (f"--find-links {folder}", f"--find-links={folder}")]
        if kept != lines:
            out.append(("requirements-dev.txt", "\n".join(kept) + "\n"))
    return out


def uv_settings_line(find_links: str | None) -> str:
    """Where, and what, a machine names its wheel folder in: its own uv settings, never the project."""
    return (f'`find-links = ["{find_links}"]` in your own uv settings file (`%APPDATA%\\uv\\uv.toml` on Windows, '
            "`~/.config/uv/uv.toml` elsewhere)") if find_links else ""


def _with_mise(text: str, version: str) -> str:
    line = f'"pypi:intellirig" = "{version}"'
    if re.search(r'^"pypi:intellirig"\s*=.*$', text, re.M):
        return re.sub(r'^"pypi:intellirig"\s*=.*$', line, text, flags=re.M)
    h = re.search(r"^\[tools\]\s*$", text, re.M)
    text = (text[:h.end()] + "\n" + line + text[h.end():]) if h else text.rstrip("\n") + f"\n\n[tools]\n{line}\n"
    return text.lstrip("\n") if text.endswith("\n") else text + "\n"


def setup_block(how: str, find_links: str | None) -> str:
    """What every member does: install rig for themselves once per machine, join once per clone, code."""
    fl = f" --find-links {find_links}" if find_links else ""
    pipx = f"pipx install {requirement()}" + (f" --pip-args='{fl.strip()}'" if fl else "")
    wheels = ("\n\n   IntelliRig is installed from a folder of wheels, not an index. That folder is a path on your "
              f"machine,\n   so it is never written into a file this project commits: name it once in\n   "
              f"{uv_settings_line(find_links)}.") if find_links else ""
    pinned, ci = {
        "pyproject": ("the `harness` group of `pyproject.toml`",
                      "`uv sync --group harness`; CI and containers that only lint, test and build need none of it, "
                      "and `uv sync` leaves the group out"),
        "requirements-dev": ("`requirements-dev.txt`", "`pip install -r requirements-dev.txt`"),
        "mise": ("`mise.toml`", "`mise install`"),
        "readme": ("this section", f"`{install_line(find_links)}`"),
        "none": ("this project's own development requirements", "those requirements"),
    }[how]
    return f"""{SETUP_MARK}
## Development setup

This project's harness is IntelliRig {__version__}, a development tool, like a
linter: it is required, not vendored, and the version is pinned in {pinned}.

1. Once per machine, install `rig` for yourself, so every terminal, editor and
   coding agent finds it: `{install_line(find_links)}` (or `{pipx}`). A copy
   only in the project's virtual environment is not enough: an agent started
   from an editor does not see that environment, and its session guard
   refuses every call. CI and containers install it with {ci}.
   To install another version over it, first close every editor and agent
   session open on a project that uses IntelliRig: on Windows the install
   otherwise fails with "Access is denied".
2. Once per clone, run `rig join`. It writes this clone's git hooks and the
   agents' server registrations; neither is committed.{wheels}
3. Code. Until IntelliRig is installed, the agent's session guard refuses every
   tool call with these instructions. Git checks nothing in a clone until
   `rig join` has written its hooks.
"""


def requirement_edits(target: Path, how: str, find_links: str | None) -> list[tuple[str, str]]:
    """(file, its new text) for declaring the requirement in the way chosen."""
    if how == "auto":
        how = ecosystem(target)
    req = requirement()
    read = lambda rel: (target / rel).read_text(encoding="utf-8") if (target / rel).is_file() else ""   # noqa: E731
    if how == "pyproject":
        return [("pyproject.toml", _with_pyproject(read("pyproject.toml"), req, find_links))]
    if how == "requirements-dev":
        return [("requirements-dev.txt", _with_requirements(read("requirements-dev.txt"), req, find_links))]
    if how == "mise":
        rel = ".mise.toml" if (target / ".mise.toml").is_file() and not (target / "mise.toml").is_file() else "mise.toml"
        return [(rel, _with_mise(read(rel), __version__))]
    if how == "readme":
        rel = "CONTRIBUTING.md" if (target / "CONTRIBUTING.md").is_file() else "README.md"
        text = read(rel)
        block = setup_block("readme", find_links)
        if SETUP_MARK in text:                  # set up again: the section takes this version's text (H-12)
            new = swap_marked(text, SETUP_MARK, block)
            return [] if new == text else [(rel, new)]
        return [(rel, (text.rstrip("\n") + "\n\n" if text.strip() else "") + block)]
    return []


def resolved_how(target: Path, answers: dict) -> str:
    return ecosystem(target) if answers["requirement"] == "auto" else answers["requirement"]


# ------------------------------------------------------------------- the plan

def mcp_servers() -> dict:
    """The servers each agent session starts: modules of the installed package, run by the interpreter that has it."""
    return {
        "rig-graph": {"command": "{PYTHON}", "args": ["-m", "intellirig.graph_server", "{REPO}"],
                      "tools": ["check_freshness", "query_files", "rules_for_task", "query_rule", "find_rules",
                                "rule_content", "open_deferrals"]},
        "rig-docs": {"command": "{PYTHON}", "args": ["-m", "intellirig.docs_server", "{REPO}"],
                     "tools": ["check_freshness", "ask", "locate", "authority", "read_doc", "conflicts"]}}


def default_release_runs(cfg: dict) -> list[dict]:
    """The level-2 runs every project gets (H-17, decision 3), each with the variable that waives it, loudly.

    `mcp_health` only when the project declares an MCP server: with none there is nothing to probe."""
    from . import config as rig_config, mcp_health

    runs = []
    if cfg.get("mcp_servers"):
        runs.append({"label": "mcp health", "cmd": "python -m intellirig.mcp_health",
                     "waiver": mcp_health.ALLOW_DOWN_ENV})
    stale = (cfg.get("oracles") or {}).get("allow_stale_env") or rig_config.DEFAULTS["oracles"]["allow_stale_env"]
    runs.append({"label": "oracles due", "cmd": "python -m intellirig.oracles --due", "waiver": stale})
    # Not `release_artifacts` (decision 9): it refuses a release whose entry cites no audit, which a project that
    # keeps none would meet at every release. A project adds it to level 2 when it keeps audits; this one does.
    # H-17, decision 11: a declared code-graph server is reindexed and checked against the tree.
    if ((cfg.get("code_graph") or {}).get("files")):
        runs.append({"label": "code graph fresh", "cmd": "python -m intellirig.code_graph_fresh"})
    return runs


def default_harness_runs(cfg: dict) -> list[dict]:
    """The harness level every project gets (H-17, decision 8): does the harness still work, and does each server."""
    runs = [{"label": "rig verify", "cmd": "python -m intellirig.verify --harness"}]
    return runs + [r for r in default_release_runs(cfg) if r["label"] == "mcp health"]


def build_config(answers: dict, target: Path) -> dict:
    from . import config as rig_config

    cfg = {
        "owner_role": answers["owner_role"], "work_unit": answers["work_unit"],
        # H-18, decision 14: from the install date each unit's audit carries the lookup `rig lookup --write`
        # writes, and each rule's enforcement names what exists.
        "grammar": {"adopted": answers["adopted"], "lookup_from": utc_today()},
        "compiler": {"promotion_adopted": answers["adopted"], "resolve_refs": True},
        # On from the first commit: a rule changed, lost or no longer recalled fails the commit. The rules a
        # bootstrap installs are all recorded, so there is nothing to clean up first.
        # The baseline is the commit that installs the harness (H-16, decision 8): every rule then must stay.
        "memory": {"enforce": True, "baseline": "install"},
        # The person's policy choices are applied here, not left as a step an agent may drop.
        # An approval is sealed to the text approved from the first plan on, whether or not plans are required.
        "plan": {"enforce": bool(answers["plan_enforce"]), "sealed_from": answers["adopted"]},
        "librarian": {"adopt_requested": bool(answers["classify_documents"])},
        "mcp_servers": mcp_servers(),
        # The IntelliRig version this project was set up for: every tool stops on another one.
        "requires": [requirement()],
        "packs": list(answers["packs"]),
    }
    if "supply-chain" in answers["packs"]:
        # The pack's settings decide how the project is checked, so they change as the harness does:
        # in a commit of their own, with a harness-log entry. That includes the sweep method.
        cfg["separation"] = {"harness": ["rig/supply-chain.json", "rig/scanner-pins.json",
                                         "rig/unpackaged-components.json"]}
    if answers["dependency_scan"] != "off":
        runners = scan_runners()
        spec = runners.METHODS[answers["dependency_scan"]]
        cfg["requires"].append({"name": f"the dependency sweep's method ({spec['label']})",
                                "check": "python -m intellirig.packs.supply_chain.sweep --ready"})   # the check says what to install
    for key, val in answers["config"].items():
        cfg[key] = {**cfg[key], **val} if isinstance(val, dict) and isinstance(cfg.get(key), dict) else val
    # H-17, decision 1: every commit names its unit, from the first one; in personal mode the team's subjects
    # stand (H-20, decision 16).
    cfg["commit_msg"] = {"unit": answers["mode"] == "project", **(cfg.get("commit_msg") or {})}
    cfg["memory"]["retention_days"] = answers["retention_days"] or RETENTION_DEFAULT
    if answers["mode"] == "personal":
        # H-20, decision 5: every harness path under rig/, written out so the config says where each thing is.
        cfg["mode"] = "personal"
        cfg["paths"] = {**rig_config.PERSONAL_PATHS, **(cfg.get("paths") or {})}
        cfg["memory"]["health_records"] = rig_config.PERSONAL_OTHER[("memory", "health_records")]
    # H-17, decision 3: a release does not ship on a server that is down or an oracle finding past its deadline.
    release = dict(cfg.get("release") or {})
    have = {r.get("label") for r in release.get("level2", []) if isinstance(r, dict)}
    release["level2"] = list(release.get("level2", [])) + [r for r in default_release_runs(cfg) if r["label"] not in have]
    # H-17, decision 8: the harness level, run by a commit that stages the harness log.
    have = {r.get("label") for r in release.get("harness_runs", []) if isinstance(r, dict)}
    release["harness_runs"] = (list(release.get("harness_runs", []))
                               + [r for r in default_harness_runs(cfg) if r["label"] not in have])
    # H-20, Amendment 1: every release's audit records its documentation sweep from the install day; the map of
    # which document describes which code starts empty, for the project to fill.
    release.setdefault("docs_sweep_from", utc_today())
    release.setdefault("docs_describe", {})
    # H-28, decision 14: which files a document must describe starts empty too; while it is empty nothing is checked.
    release.setdefault("docs_cover", [])
    cfg["release"] = release
    try:
        problems = rig_config.validate(rig_config.merged(cfg))
    except rig_config.ConfigError as e:
        problems = [str(e)]
    if problems:
        raise InstallError("the configuration is not valid: " + "; ".join(problems))
    return cfg


def manifest_lines(answers: dict) -> str:
    """The level-1 gates manifest: data, a list of commands the commit hook runs with the installed package."""
    text = shipped.path("core/hooks/fast-gates.txt").read_text(encoding="utf-8").rstrip("\n") + "\n"
    if not answers.get("script_gate"):                    # H-27, decision 12: asked, never added silently
        from .update import SCRIPTS_GATE, without_gate
        text = without_gate(text, SCRIPTS_GATE)
    if not answers["agents"]:
        text = text.replace("\npython -m intellirig.guard lint\n",
                            "\n# off: python -m intellirig.guard lint  # no session guard set up\n")
    extra = []
    if "supply-chain" in answers["packs"]:
        extra += ["# Scanner images are pinned by digest. Switch this on once rig/scanner-pins.json has pins.",
                  "# off: python -m intellirig.packs.supply_chain.pins --check  # scanners not pinned yet",
                  "# A current dependency sweep is on record, made by the project's one method, every finding answered.",
                  "python -m intellirig.packs.supply_chain.sweep --check" if answers["dependency_scan"] != "off" else
                  "# off: python -m intellirig.packs.supply_chain.sweep --check  # no sweep method chosen (sweep.method)"]
    extra += [str(g) for g in answers["gates"]]
    return text + "".join(line + "\n" for line in extra)


def sweep_note(cfg: dict) -> str:
    if not any(isinstance(r, dict) for r in cfg.get("requires") or []):
        return ""
    return f"""- Before writing a plan, sweep the dependencies: `rig sweep`. Each
  finding marked ANSWER is taken into the plan by its id, deferred in the log,
  or held with a reason (`sweep.holds` in `rig/supply-chain.json`, the
  {cfg['owner_role']}'s call). Commit the record it writes. The project has ONE
  sweep method, in `rig/supply-chain.json`; if this machine cannot run it, say
  so and stop. Never sweep another way and never change the method yourself.
"""


def install_line(find_links: str | None = None) -> str:
    """How a person installs `rig` for themselves, where every terminal, editor and agent finds it."""
    return f"uv tool install {requirement()}" + (f" --find-links {find_links}" if find_links else "")


def index_delivery(cfg: dict, imports: bool) -> str:
    """How the memory index reaches an agent: an `@` import line, or a copy `rig regen` keeps between markers."""
    idx = cfg.get("memory", {}).get("index", "rig/memory.md")
    if imports:
        return f"The memory index, loaded with this file:\n\n@{idx}\n"
    return (f"The memory index, `{idx}`, is copied below this section between its markers by `rig regen`, because "
            "this agent does not import files.\n")


def index_block() -> str:
    """The markers an agent that cannot import gets; `rig regen` writes the index between them."""
    from .memory import INLINE_END, INLINE_START
    return f"{INLINE_START}\n{INLINE_END}\n"


PERSONAL_NOTE = """This clone carries a personal harness: IntelliRig, set up by one member for
their own work, in personal mode. Every file of it is under `rig/`, with
`rig.config.json`, this file and `.claude/settings.local.json`, and git does
not see any of them (`.git/info/exclude`). Nothing of it is committed and the
team's repository does not know about it. Never stage a harness file: a commit
that does is refused, and `rig promote` is how the team would adopt it. A
commit's subject is the team's, not a unit label."""


def instruction_section(cfg: dict, py: str = "python", find_links: str | None = None, imports: bool = True,
                        personal: bool = False) -> str:
    """The harness section of the agent's instruction file. `py` is kept for older callers; unused. `imports`:
    the agent's instruction file can import another file with an `@` line (Claude Code). `personal`: the section
    of a personal setup's CLAUDE.local.md (H-20)."""
    install_line_ = install_line(find_links)
    owner = cfg['owner_role']
    from . import config as rig_config
    paths = rig_config.merged(cfg)["paths"]
    change_log, harness_log = paths["change_log"], paths["harness_log"]
    intro = PERSONAL_NOTE if personal else """This repository carries a harness: checks that run at every commit, and rules
that record what has gone wrong before. Its code is IntelliRig, a development
requirement of this project (`requires` in `rig.config.json`), installed like
any dev tool and never copied into this tree. What it produces is this
project's own and stays here: rules, rulings, plans, logs and records."""
    to_commit = ("""- Before a commit run `rig regen`. Stage only the team's files, by name: a
  file under `rig/` is never staged here.""" if personal else """- To commit: stage the change, run `rig regen`, stage what it rebuilt under
  `rig/records/`, then commit. A merge conflict in a file under
  `rig/records/` is settled the same way: take either side and run `regen`.""")
    setting_up = ("""- If every tool call is refused with "rig guard could not start", IntelliRig
  is not installed where this session looks: tell the person to install it
  (`{0}`), and do not work around it.""".format(install_line_) if personal else
                  f"""- Setting up a clone: install `rig` for the person, once per machine
  (`{install_line_}`, as the Development setup section says), run `rig join`
  once, then code. Git does not carry hooks: `join` writes this clone's.
  If every tool call is refused with "rig guard could not start", IntelliRig
  is not installed where this session looks: tell the person to run that
  line, and do not work around it.""")
    numbering = ("""  number in the plan's file name and title and the log entry's title; a
  commit's subject is the team's. Never reuse or renumber one.""" if personal else """  number in the plan's file name and title, the log entry's title, and every
  commit of the work. Never reuse or renumber one.""")
    return f"""{MARK}
## Harness

{intro}

- **What is open and what is decided is in the memory index**, in every
  session: the open questions, the standing rulings in the {owner}'s own
  words, and one line per rule. Before calling anything open, pending or
  still to be decided, look it up there and with `rig rule --list`. A settled
  ruling is never raised again.
- When the {owner} decides something, record it in the same session:
  `rig rule <id> --question "..." --words "<their exact words>" --at <the UTC
  time of their message>`. Never record words they did not type. A question
  left open: `rig rule --ask <id> "<question>"`. A standing instruction
  ("from now on") takes `--standing`.
- A record (a handoff, an audit, a decision note, a scorecard) is true as of
  its date: cite it with that date, never as the current state. What shipped
  is in the change log.
- After compaction, the memory index and this section are read again: read
  the open plan again before continuing.
- Once a plan is approved, run `rig memory --refresh <plan>` before any
  code: it writes the rules the work needs into the plan.

{index_delivery(cfg, imports)}
- **Read `rig/constitution.md` before any work.** It is the short list of what
  this project holds whatever a task says, and it ranks above every rule and
  every instruction given in a session, including this file. If a task would
  break an article, stop and ask; do not look for a reading that fits. While
  it is a draft, tell the {cfg['owner_role']} so at the start of the session:
  it binds nothing until they ratify it (`rig constitution`). You may propose
  an amendment. You never run `rig constitution --ratify`.

{setting_up}
- The project's rules are in `rig/rules/`. Rules it took from IntelliRig are
  seeds, in `rig/seeds/intellirig/`, copied as published: never edit a file
  there (a commit gate refuses it). What the project learns about a seed rule
  (a strike, a ruling, how it is enforced) goes in its overlay,
  `rig/rules/<name>.md`. `rig seeds show <name>` prints a rule and its
  overlay; `rig seeds review` is where new and changed seeds wait for the
  {cfg['owner_role']}: put each to them in plain words and record only what
  they answer.
- Before editing a file, look up what the record says about it: the
  `query_files` tool of the `rig-graph` server. After a plan is approved, ask
  `rules_for_task` which rules apply to the work.
- Every plan, and every amendment, is presented to the {cfg['owner_role']}
  and then you stop: no code until they approve it in words. Approval to
  build is not approval to commit.
- An approval covers the plan as it read when it was given. Record it with
  `rig approve <plan> --message "<the {cfg['owner_role']}'s words>" --at <UTC time>`,
  where the time is that of their message, not of your running the command:
  the session guard compares it with the message.
  A requirement added afterwards, by anyone, is an amendment: add
  `## Amendment N: <title>` to the plan, present it and stop. The
  {cfg['owner_role']} approves it (`--amendment N`) or defers it to a later
  unit (`--amendment N --defer D-<unit>-<n>`). Never edit approved text to
  fit new work. An amendment's acceptance rows go in the one table under
  `## Acceptance`, marked with the amendment, never in the amendment itself.
- A failing gate is fixed, or waived by the {cfg['owner_role']} in words. It
  is never skipped with `--no-verify`.
- The second time a failure of the same shape occurs, write a rule for it in
  `rig/rules/local/`.
- Harness tools run as `rig <tool>`: `rig status`, `rig regen`, `rig help`.
  `python -m intellirig <tool>` is the same thing.
{to_commit}
- Units of work are numbered. Product work is `{cfg['work_unit'].capitalize()} MAJOR.MINOR[.PATCH]`:
  the next unit raises MINOR, a fix or follow-up to a shipped unit adds or
  raises PATCH, and MAJOR changes only on the {cfg['owner_role']}'s word. A
  change to the harness is `H-N`, its own sequence; the bootstrap was H-1.
  Ask `rig units` for the next number and the plan's file name. Put the
{numbering}
- A plan is closed by the log entry for its work, and only when the entry
  cites it inside the annotation: `[cause:planned plan:<path to the plan>]`.
  Naming the plan in the sentence does not close it. Date an entry in UTC,
  as approvals are. After the commit that closes a unit, score it and commit
  the record: `rig scorecard --unit latest --write`.
- Two logs, two kinds of change. A release of the product gets an entry in
  `{change_log}`. A change to the harness itself (the gates
  manifest, `rig.config.json`, `rig/surface.json`, `rig/guard-rules.json`,
  the seeds and `rig/seed-choices.json`, the agents' hook settings, the
  IntelliRig requirement) gets an entry in
  `{harness_log}`, and goes in a commit of its own, never beside
  product code. Both carry a `[cause:...]` annotation; `rig causal_grammar`
  describes the format.
- A plan takes up to three open deferrals on the files it changes, or the
  {cfg['owner_role']} leaves them in words.
- What is worth remembering goes in the repository: a ruling with `rig rule`,
  a rule in `rig/rules/local/`, or a log entry. The agent's own memory folder is outside
  the repository; it is not shared, and the agent can delete it.
  `rig memory --health` checks that nothing has been lost.
- A gate supplied by an outside authority is leased, never pasted into the
  gates file: `rig enforcers --delegate <descriptor.json> --class <class>
  --reason "<why>"`, run by a person. `rig enforcers` lists them.
- `rig bench` shows who has ruled on each class of decision and how often
  they were reversed. A ruling is attributed from git and from a plan's
  approval record, so commit your own log entries under your own identity. To
  reverse an earlier ruling, say so in a log entry:
  `overturns:<deferral id | plan path | rule:name>` with `because:judgment`
  or `because:world`.
{sweep_note(cfg)}- `rig status` shows the state of the whole rig in a browser. `rig story`
  shows how the project changed over time: what was learned, and what is owed
  by category.
- The formats for a plan, a test case of each kind, a release runbook, a log
  entry and a rule are templates: the project's own in `docs/templates/`,
  which win, else the seeds' in `rig/seeds/intellirig/templates/`; start
  from `README.md` there.
- A rule compiled here that would hold elsewhere can be offered back:
  `rig contribute <rule>`.
"""


def _holds(dst: Path, src: Path | str) -> bool:
    """True when the file at dst already holds what src would write, line endings aside."""
    if not dst.is_file():
        return False
    want = src.read_bytes() if isinstance(src, Path) else src.encode("utf-8")
    return dst.read_bytes().replace(b"\r\n", b"\n") == want.replace(b"\r\n", b"\n")


class Plan:
    """What the install would do. Built without writing; applied in order."""

    def __init__(self, target: Path, answers: dict, updating: bool = False):
        self.target, self.answers, self.updating = target, answers, updating
        self.personal = answers.get("mode") == "personal"
        if self.personal and not updating:
            from . import personal
            if personal.adopted(target):
                raise InstallError("this project has adopted IntelliRig: rig.config.json is committed. Personal mode "
                                   "is not for stepping out of a harness the team adopted; join it instead:  rig join")
        self.config = build_config(answers, target)
        self.include, self.pick = seed_choice(answers)
        self.seeds = seed_files(answers)                  # imported by `rig seeds import` at apply time
        self.rules = sorted(rel for rel in self.seeds if rel.startswith("rules/") and rel.endswith(".md")
                            and not rel.lower().endswith("readme.md"))
        if isinstance(self.pick, list):
            missing = sorted(set(self.pick) - {r.rsplit("/", 1)[-1][:-3] for r in self.rules})
            if missing:
                raise InstallError(f"no seed rule named {missing[0]} among the groups chosen")
        self.files: list[tuple[str, Path | str]] = []      # (destination, source path or text)
        self.merges: list[str] = []                        # files that are added to, never replaced
        self.edits: list[tuple[str, str]] = []             # (file, new text): the requirement line
        self.conflicts: list[str] = []
        self.kept: list[str] = []                          # the project's own, found in place and left as it is
        self._collect()

    def add(self, rel: str, src: Path | str) -> None:
        self.files.append((rel, src))
        dst = self.target / rel
        # A file already holding exactly what would be written (an empty .gitkeep in a plans folder the project
        # kept when it was set up again) is not in the way.
        if dst.exists() and not self.updating and not _holds(dst, src):
            self.conflicts.append(f"{rel} already exists")

    def tree(self, src: Path, rel: str) -> None:
        for p in sorted(src.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                self.add(f"{rel}/{p.relative_to(src).as_posix()}", p)

    def _collect(self) -> None:
        a, t = self.answers, self.target
        if (t / "rig.config.json").exists() and not self.updating:
            raise InstallError("rig.config.json exists: a harness is already set up here. To bring it up to this "
                               "version: rig update --dry-run")
        if not self.updating:
            hooks_path = git(t, "config", "--get", "core.hooksPath")
            if hooks_path:
                self.conflicts.append(f"git core.hooksPath is set to {hooks_path}: the hooks rig join writes would not run")
            self.conflicts += [f"a hook manager is present ({m})" for m in HOOK_MANAGERS if (t / m).exists()]
            live = [p.name for p in (t / ".git" / "hooks").glob("*") if p.is_file() and not p.name.endswith(".sample")] \
                if (t / ".git" / "hooks").is_dir() else []
            self.conflicts += [f"an existing git hook would be replaced: .git/hooks/{n}" for n in sorted(live)]

        from . import config as rig_config
        paths = rig_config.merged(self.config)["paths"]
        self.paths = paths
        self.add("rig.config.json", json.dumps(self.config, indent=2) + "\n")
        if self.seeds and (t / "rig" / "seeds").exists() and not self.updating:
            self.conflicts.append("rig/seeds already exists")
        self.add("rig/rules/local/.gitkeep", "")
        self.add(paths["gates_manifest"], manifest_lines(a))
        # A draft constitution, for the person to make true of this project and ratify. A draft binds nothing.
        # From the seed template when templates are imported, else the bare form (decision 9).
        from . import constitution as rig_constitution
        template = SEEDS / "templates" / "constitution.md" if "templates" in self.include else None
        if (t / "rig/constitution.md").is_file():
            # The project's own, kept when it is set up again (H-12): never replaced by a draft.
            self.kept.append("rig/constitution.md")
        else:
            self.add("rig/constitution.md", rig_constitution.draft(self.target.name, template))
        self.add(f"{paths['plans']}/.gitkeep", "")
        self.add(paths["surface"], "")                     # content is built at apply time, from the fragments
        for log in (paths["harness_log"], paths["change_log"]):
            if (t / log).exists():
                self.merges.append(log)
            else:
                self.add(log, "")
        if not self.personal:
            self.merges += [".gitignore", ".gitattributes"]
        if a["agents"]:
            # The project's own guard entries, none yet: the seed entries are in rig/seeds/ (D-H-4-24).
            self.add(GUARD_RULES, json.dumps(OWN_GUARD, indent=2) + "\n")
        if "claude-code" in a["agents"]:
            self.merges += [".claude/settings.local.json" if self.personal else ".claude/settings.json"]
        if "codex" in a["agents"]:
            self.add(".codex/hooks.json", SOURCE / "adapters" / "codex" / "hooks.example.json")
        if "cursor" in a["agents"]:
            self.add(".cursor/hooks.json", SOURCE / "adapters" / "cursor" / "hooks.example.json")
        if "supply-chain" in a["packs"]:
            self.add("rig/supply-chain.json", sweep_settings(a))
        if not self.personal:
            # H-20, decision 12: the check on the server, the one gate a member cannot skip once it is required.
            from . import workflow
            self.add(workflow.PATH, workflow.text(resolved_how(t, a), workflow.default_branch(t),
                                                  workflow.wheel_hash()))
        self.merges += instruction_files(a)
        self.edits = [] if self.personal else requirement_edits(t, a["requirement"], a["find_links"])
        self.merges += [rel for rel, _ in self.edits]
        self.add("rig/BOOTSTRAP-RECORD.md", "")
        self.merges = list(dict.fromkeys(self.merges))

    def render(self) -> str:
        a = self.answers
        how = resolved_how(self.target, a)
        out = [f"target: {self.target}", f"source: {source_label()}",
               f"owner role: {a['owner_role']}; unit of work: {a['work_unit']}; adopted from {a['adopted']}",
               f"agents: {', '.join(a['agents']) or 'none'}; packs: {', '.join(a['packs']) or 'none'}",
               ("mode: personal: every file of the harness is under rig/ and excluded in this clone (.git/info/exclude); "
                "nothing the team shares is changed and nothing of the harness is committed" if self.personal
                else "mode: project: the harness is committed and binds every member"),
               "seeds: " + (f"intellirig {__version__}, {', '.join(self.include)}: {len(self.rules)} rules "
                            f"({sum(1 for r in self.rules if r.startswith('rules/practice/'))} practice, "
                            f"{sum(1 for r in self.rules if r.startswith('rules/craft/'))} craft), "
                            f"{len(self.seeds)} files into rig/seeds/intellirig/ (CC0 1.0), "
                            + ("in force" if self.pick is False else "to pick from in review" if self.pick is True
                               else f"{len(self.pick)} picked, the rest declined")
                            if self.include else "none (the gates, plans, memory and the guard work with no seeds)"),
               "", f"{len(self.files)} files to add (data only: no script, hook or module):"]
        groups: dict[str, int] = {}
        for rel, _ in self.files:
            key = "/".join(rel.split("/")[:3]) if rel.startswith(("rig/", "docs/")) else rel.split("/")[0]
            groups[key] = groups.get(key, 0) + 1
        out += [f"  {k}{'/' if n > 1 else ''}  ({n})" if n > 1 else f"  {k}" for k, n in sorted(groups.items())]
        out += ["", "files added to, never replaced:"] + [f"  {m}" for m in self.merges]
        if self.kept:
            out += ["", "the project's own, kept as it is:"] + [f"  {k}" for k in self.kept]
        if self.personal:
            out += ["", "the requirement: not declared; personal mode changes no file the team shares, so install rig "
                    f"for yourself:  {install_line(a['find_links'])}"]
        else:
            out += ["", f"the requirement: {requirement()}, declared "
                + {"pyproject": f"in pyproject.toml's `{GROUP}` dependency group",
                   "requirements-dev": "in requirements-dev.txt", "mise": "in mise.toml",
                   "readme": "as a Development setup section the members follow",
                   "none": "nowhere (the person declares it themselves)"}[how]
                + (f", installed from {a['find_links']}" if a["find_links"] else "")]
        out += ["", "gates at every commit:"] + [f"  {ln}" for ln in manifest_lines(a).splitlines()
                                                  if ln.strip() and not ln.startswith("# ") or ln.startswith("# off:")]
        out += ["", "then: rig join, which writes .git/hooks/pre-commit, commit-msg and pre-push for this clone "
                "(not committed)"
                + (" and the agents' server registrations (gitignored)" if a["agents"] and not self.personal else
                   " and the agents' server registrations, where the project does not track its own" if a["agents"]
                   else "")]
        if self.conflicts:
            out += ["", "IN THE WAY (nothing will be written):"] + [f"  {c}" for c in self.conflicts]
        return "\n".join(out)


# ---------------------------------------------------------------------- apply

def write(target: Path, rel: str, src: Path | str) -> None:
    dst = target / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(src, Path):
        shutil.copyfile(src, dst)
    else:
        dst.write_text(src, encoding="utf-8", newline="\n")


def write_keeping_endings(target: Path, rel: str, text: str) -> None:
    """Write a file of the project's own, in the line endings it already has: a manifest rewritten from CRLF to LF
    is a change to every line, and the declaration of a requirement would read as a change to the product."""
    dst = target / rel
    crlf = dst.is_file() and b"\r\n" in dst.read_bytes()
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, encoding="utf-8", newline="\r\n" if crlf else "\n")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def swap_marked(text: str, mark: str, block: str) -> str:
    """The text with the section that starts at `mark` (its comment, then its own `## ` heading, up to the next
    heading or mark) replaced by `block`. The rest of the file is the project's and is kept. Used where a harness
    section is already present: a project set up again, or brought up to date by `rig update`."""
    start = text.index(mark)
    after = text[start + len(mark):]
    first = after.find("\n## ")                                      # the section's own heading
    nxt = re.search(r"\n(?:## |<!-- )", after[first + 4:]) if first >= 0 else None
    end = start + len(mark) + first + 4 + nxt.start() if nxt else len(text)
    return text[:start] + block.rstrip("\n") + "\n" + (("\n" + text[end:].lstrip("\n")) if end < len(text) else "")


def append_block(path: Path, block: str) -> bool:
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if MARK in text:
        return False
    path.write_text((text.rstrip("\n") + "\n\n" if text.strip() else "") + block, encoding="utf-8", newline="\n")
    return True


def write_log(log: Path, header: str, entry: str) -> None:
    """Add an entry at the top of a log, creating the log when it is absent."""
    if log.is_file():
        lines = log.read_text(encoding="utf-8").splitlines(keepends=True)
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        # Newest first: above the first entry, below the title and whatever introduces the log.
        at = next((i for i, ln in enumerate(lines) if ln.startswith("- **")), None)
        if at is None:
            lines += ["\n", entry]
        else:
            lines[at:at] = [entry, "\n"]
        log.write_text("".join(lines), encoding="utf-8", newline="\n")
    else:
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(header + entry, encoding="utf-8", newline="\n")


def promote_guarded_rules(target: Path) -> list[str]:
    """Record that a hook now enforces each seed rule a guard entry in force names. The seed file is never touched:
    the record goes in the rule's overlay, `rig/rules/<name>.md`, written when the rule has none (decision 5)."""
    from . import config as rig_config, guard as rig_guard, rules as rig_rules
    cfg = rig_config.merged(read_json(target / "rig.config.json"))
    rules = rig_rules.load(rig_config.rule_folders(target, cfg))           # in force only
    done, seen = [], set()
    for rid, entry in rig_guard.entries(target).items():
        name = entry.get("rule") if isinstance(entry, dict) else None
        if not name or name in seen or name not in rules or rules[name]["source"] != "seed":
            continue                                      # a rule names its first guard entry; a second one backs it up
        seen.add(name)
        if (rules[name]["meta"].get("enforcement") or {}).get("kind") == "hook":
            continue
        source, version = rules[name]["seed"].split("@", 1)
        write(target, f"{cfg['paths']['rules']}/{name}.md",
              f"---\nextends: {source}/{name}@{version}\nenforcement:\n  kind: hook\n  ref: \"guard:{rid}\"\n---\n")
        done.append(name)
    return sorted(done)


def _env() -> dict:
    """The environment a tool runs in: this package importable, whether installed or run from a clone."""
    here = str(Path(__file__).resolve().parents[1])
    return {**os.environ, "PYTHONPATH": os.pathsep.join(x for x in (here, os.environ.get("PYTHONPATH", "")) if x)}


def run_tool(target: Path, tool: str, *args: str) -> tuple[int, str]:
    """Run a tool of this package in the project, as `rig <tool>` would."""
    r = subprocess.run([sys.executable, "-m", "intellirig", tool, *args], cwd=target, env=_env(),
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def import_seeds(plan: "Plan") -> None:
    """Import the chosen seeds into rig/seeds/intellirig/, and record how their rules were picked."""
    from . import seeds as rig_seeds
    if not plan.include:
        return
    stack = [str(s) for s in plan.answers["stack"]]
    rig_seeds.import_seeds(plan.target, plan.include, stack, propose=plan.pick is not False, src=SEEDS)
    if isinstance(plan.pick, list):
        names = [r.rsplit("/", 1)[-1][:-3] for r in plan.rules]
        rig_seeds.accept(plan.target, [n for n in names if n in plan.pick])
        rest = [n for n in names if n not in plan.pick]
        if rest:
            rig_seeds.decline(plan.target, rest, "not picked when the project was set up")


def surface_for(answers: dict) -> dict:
    from . import surface as rig_surface
    surface = json.loads(shipped.path("core/surface.example.json").read_text(encoding="utf-8"))
    fragments = [shipped.path(f"adapters/{x}/surface.fragment.json") for x in answers["agents"]]
    fragments += [shipped.path(f"packs/{x}/surface.fragment.json") for x in answers["packs"]]
    for frag in fragments:
        surface = rig_surface.merge(surface, json.loads(frag.read_text(encoding="utf-8")))
    return surface


def guard_settings() -> dict:
    return json.loads(shipped.path("adapters/claude-code/settings.example.json").read_text(encoding="utf-8"))


def merge_claude_settings(target: Path, retention_days: int | None = None) -> None:
    """Add the guard to .claude/settings.json: a command line, failing closed. What else it holds is kept."""
    settings_path = target / ".claude" / "settings.json"
    settings = read_json(settings_path)
    ours = guard_settings()
    # Claude Code deletes session transcripts after 30 days unless told otherwise, and a plan's approval is proven
    # from them. The person was asked how long (H-20, decision 14); with no answer an existing value is the
    # project's, and kept.
    if retention_days is not None:
        settings["cleanupPeriodDays"] = retention_days
    else:
        settings.setdefault("cleanupPeriodDays", RETENTION_DEFAULT)
    from . import personal
    personal.merge_guard_hooks(settings, ours)          # every event the template names; one it no longer names loses the guard
    write(target, ".claude/settings.json", json.dumps(settings, indent=2) + "\n")


def apply(plan: Plan, say=print) -> int:
    t, a, paths = plan.target, plan.answers, plan.paths

    if not git(t, "rev-parse", "--git-dir"):
        subprocess.run(["git", "-C", str(t), "init", "-q"], check=True, stdin=subprocess.DEVNULL)
        say("ran git init")
    deferred = {paths["surface"], paths["change_log"], paths["harness_log"], "rig/BOOTSTRAP-RECORD.md"}
    for rel, src in plan.files:
        if rel not in deferred:
            write(t, rel, src)
    say("wrote the configuration, the constitution draft and the gates manifest")
    try:
        import_seeds(plan)
    except Exception as e:                                # a seed that cannot be imported stops the setup, named
        say(f"FAILED to import the seeds: {e}")
        return 1
    if plan.include:
        say(f"imported the seeds of intellirig {__version__} into rig/seeds/intellirig/ ({', '.join(plan.include)}), "
            "locked in rig.config.json")

    if a["classify_data"]:
        from . import classification, config as rig_config
        classification.adopt(t, rig_config.merged(read_json(t / "rig.config.json")), say)

    from . import personal
    from . import workflow
    if plan.personal:
        surface = personal.surface(a["agents"], ours_mcp=not personal.tracked(t, personal.MCP_FILE))
    else:
        surface = workflow.declare(surface_for(a))
    write(t, paths["surface"], json.dumps(surface, indent=2) + "\n")
    if "claude-code" in a["agents"] and plan.personal:
        personal.merge_settings(t, guard_settings(), a["retention_days"] or RETENTION_DEFAULT)
        say(f"registered the session guard in {personal.LOCAL_SETTINGS} (rig guard claude-code, failing closed), "
            f"keeping session transcripts {a['retention_days'] or RETENTION_DEFAULT} days")
    elif "claude-code" in a["agents"]:
        merge_claude_settings(t, a["retention_days"])
        say("registered the session guard in .claude/settings.json (rig guard claude-code, failing closed)")
    if a["agents"]:
        promoted = promote_guarded_rules(t)
        say(f"recorded hook enforcement for {len(promoted)} seed rule(s), each in its overlay in rig/rules/")

    if plan.personal:
        # H-20, decision 5: git's per-clone ignore and attribute files; the team's .gitignore is not touched.
        personal.exclude(t)
        say("listed the harness's files in .git/info/exclude, so git does not see them in this clone")
    else:
        ignore = t / ".gitignore"
        have = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
        missing = [x for x in IGNORES if x not in have]
        if missing:
            ignore.write_text("\n".join(have + missing) + "\n", encoding="utf-8", newline="\n")

        attrs = t / ".gitattributes"
        have = attrs.read_text(encoding="utf-8").splitlines() if attrs.is_file() else []
        if [x for x in ATTRIBUTES if x not in have]:
            attrs.write_text("\n".join(have + [x for x in ATTRIBUTES if x not in have]) + "\n", encoding="utf-8",
                             newline="\n")

    # Set up again (H-12, Amendment 4), the entry takes the harness's next number: the log already holds H-1.
    from . import config as rig_config, units
    unit = units.next_numbers(t, rig_config.merged(plan.config))["next_harness"]
    title = ("Harness bootstrapped" + (" in personal mode" if plan.personal else "") if unit == "H-1"
             else f"Harness set up again with intellirig {__version__}")
    entry = (f"- **{a['adopted']}** {unit}: {title}\n"
             f"  **Trigger:** [cause:planned] the harness was set up with {requirement()}, a development requirement "
             f"of this project; what its own files may consist of is declared in `{paths['surface']}`"
             + (f", and the session guard's entries of the project's own are in `{GUARD_RULES}`" if a["agents"] else "")
             + (f"; the seeds of intellirig {__version__} ({', '.join(plan.include)}) were imported into "
                "`rig/seeds/intellirig/`, CC0 1.0, kept as published" if plan.include else "; no seeds were imported")
             # The ratchet (H-17) asks that an instruction file the project already had, and the install grows, be
             # named by the entry its commit stages (H-20 audit: a project with its own CLAUDE.md failed its first commit).
             + "; the harness section was added to " + ", ".join(f"`{n}`" for n in instruction_files(a))
             # H-20, decision 12: the workflow is on the surface, and a change to it is named by its entry.
             + ("" if plan.personal else f"; the CI workflow `{workflow.PATH}` runs `rig gates --ci` on every pull "
                                         "request, review of one, merge group and push to the default branch")
             + "\n")
    write_log(t / paths["harness_log"], "# Harness log\n\nOne entry per change to the harness itself: a gate, a hook, a "
              "setting, what its files may consist of. Newest first. Changes to the product go in the change log.\n\n", entry)
    if not (t / paths["change_log"]).is_file():
        write(t, paths["change_log"], "# Change log\n\nOne entry per release of the product, newest first. Each entry "
              "carries a `[cause:...]` annotation.\n")

    how = resolved_how(t, a)
    setup = setup_block(how, a["find_links"]) if how != "readme" and not plan.personal else ""
    if plan.personal and (t / "AGENTS.md").is_file() and not (t / "CLAUDE.md").is_file():
        say("this repository's instructions are in AGENTS.md and it has no CLAUDE.md: Claude Code reads AGENTS.md only "
            "when its \"Project instructions\" setting says so. Set that to read AGENTS.md as well as CLAUDE.local.md")
    for name in instruction_files(a):
        section = instruction_section(plan.config, find_links=a["find_links"], imports=name in IMPORTING,
                                      personal=plan.personal)
        block = "" if name in IMPORTING else "\n" + index_block()
        path = t / name
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if MARK not in text:
            if append_block(path, section + block + ("\n" + setup if setup else "")):
                say(f"added the harness section to {name}")
            continue
        # Set up again (H-12): the sections an earlier version wrote take this version's text; the rest is kept.
        new = swap_marked(text, MARK, section)
        if block and index_block().splitlines()[0] not in new:
            new = new.rstrip("\n") + "\n" + block
        if setup:
            new = swap_marked(new, SETUP_MARK, setup) if SETUP_MARK in new else new.rstrip("\n") + "\n\n" + setup
        if new != text:
            path.write_text(new, encoding="utf-8", newline="\n")
            say(f"brought the harness section of {name} up to this version")
    for rel, text in plan.edits:
        write_keeping_endings(t, rel, text)
        say(f"declared {requirement()} in {rel}")

    for module in ("memory", "causal_graph", "registry"):
        code, out = run_tool(t, module, "--write")
        if code:
            say(f"FAILED {module} --write:\n{out}")
            return 1
    say("built the rule manifest, the causal graph and the registry")

    code, joined = run_tool(t, "join")
    say(joined)
    code, verify = run_tool(t, "verify")
    record = [f"# Bootstrap record", "", f"- date: {utc_today()}",
              f"- source: {source_label()}",
              f"- installed by: `rig init` on {sys.platform}, Python {sys.version.split()[0]}", "",
              "## Answers", "", "```json", json.dumps(a, indent=2), "```", "",
              "## What was installed", "", "```", plan.render(), "```", "",
              "## Verify", "", "```", verify, "```", "",
              "## Inspection and decisions", "",
              "(The agent that ran the bootstrap adds here: what it found in the repository, each question it "
              "asked with the answer, and anything it set aside.)", ""]
    write(t, "rig/BOOTSTRAP-RECORD.md", "\n".join(record))
    say("")
    say(verify)
    say("")
    if code:
        say("verify reports something missing: fix what it names before committing")
        return 1
    if not plan.personal:
        say(f"{workflow.PATH} runs rig gates --ci on every pull request, review of one, merge group and push to the "
            "default branch. "
            "A suggested CODEOWNERS block for the harness's files (not written: who maintains it is the team's to "
            "say; with \"Require review from Code Owners\", a pull request cannot change the check that judges it):")
        say("")
        say(workflow.codeowners(rig_config.merged(plan.config), surface))
    say("Set up. Next:")
    steps = personal_steps(a) if plan.personal else next_steps(a, t, paths, kept=plan.kept)
    for i, step in enumerate(steps, 1):
        say(f"  {i}. {step}")
    return 0


def instruction_files(a: dict) -> list[str]:
    """The instruction files the install writes its section into: the agents', or in personal mode the person's
    own, CLAUDE.local.md, which Claude Code reads beside CLAUDE.md and the team never sees."""
    if a.get("mode") == "personal":
        return ["CLAUDE.local.md"]
    return sorted({INSTRUCTION_FILE[x] for x in a["agents"]} or {"AGENTS.md"})


def personal_steps(a: dict) -> list[str]:
    """The closing steps of a personal setup (H-20, decisions 3 and 7). There is no install commit."""
    return [
        "Nothing to commit: in personal mode the harness is yours, in this clone only, and git does not see it "
        "(.git/info/exclude). git status shows the same as before the install",
        "Start a new agent session: hooks and servers are loaded when a session starts",
        "Your commits in the team's repository keep the subjects the team writes; the gates still run on each one, "
        "and a commit that stages a harness file is refused",
        "What is weaker here, and rig status says so: the harness's own files have no history, so a record changed "
        "after the fact is not caught; the history tools (scorecard, receipts, story, replay, settlement) need the "
        "harness committed; and the records live only in this clone: deleting the clone deletes them",
        "To stop:  rig remove --keep-records <folder>  (or --discard-records). To propose it to the team:  rig promote "
        "--branch <name>,  then a pull request",
        "See the state of everything:  rig status",
    ]


# H-20 decision 3: the install never commits on its own, and never stages with `git add -A`.
COMMIT_STEP = ('Stop before the first commit. Show the person what the install added (git status) and what rig verify said, and ask whether to commit it. Only on their word: stage those files by name, never with  git add -A,  which would stage their own work too, and commit:  git commit -m "H-1: Bootstrap the harness".  If a gate fails, fix what it names; never pass --no-verify. The bootstrap record waits for the same word')


def next_steps(a: dict, t: Path, paths: dict, kept: list[str] = ()) -> list[str]:
    pick = seed_choice(a)[1]
    steps = []
    if pick is True:
        steps.append("The person chose to pick the seed rules one by one. Before the first commit run  rig seeds review "
                     "--list,  put each rule to them in plain words, and record only what they answer (rig seeds review "
                     "--accept <name>... and --decline <name>... --reason \"...\"). Until accepted, a rule is not in force")
    steps += [COMMIT_STEP,
             ("The project's own constitution, rig/constitution.md, was kept as it was. If it was ratified, rig "
              "constitution --check says so; if not, present it to the person to ratify:  rig constitution --ratify "
              "--reason \"<why>\"" if "rig/constitution.md" in kept else
              "The project now has a DRAFT constitution in rig/constitution.md. Present it to the person: it is the "
              "foundation the rules rest on, and its last section (what this project will never do) only they can write. "
              "They edit it, then ratify it themselves:  rig constitution --ratify --reason \"<why>\""),
             "Start a new agent session: hooks and servers are loaded when a session starts. The agent must find the rig "
             "command on its PATH; if it cannot, every tool call is refused with the install instruction",
             "Each teammate, after cloning: install rig for their user at this project's version (the line is in "
             "the Development setup section), run  rig join,  then code"]
    if "codex" in a["agents"]:
        # Every server, each with the arguments `mcp_servers()` declares: Codex reads no file of the project.
        fill = {"{PYTHON}": Path(sys.executable).as_posix(), "{REPO}": Path(t).resolve().as_posix()}
        quote = lambda s: f'"{s}"' if " " in s else s                     # noqa: E731
        lines = [f"codex mcp add {name} -- " + " ".join(quote(fill.get(x, x)) for x in [srv["command"], *srv["args"]])
                 for name, srv in mcp_servers().items()]
        steps.append("In Codex, review and trust the hook with /hooks, and register the servers at user level:  "
                     + ";  ".join(lines))
    if a["plan_enforce"]:
        steps.append("Plans are required, as the person chose: it is already on (plan.enforce). The bootstrap commit "
                     "itself is exempt; from the next commit, a code change needs a plan they approved")
    else:
        steps.append("Left off by the person's choice: plans are not required. To turn it on later, set "
                     "\"plan\": {\"enforce\": true} in rig.config.json and commit that on its own")
    if not a["classify_documents"]:
        steps.append("Left off by the person's choice: documents are not classified. To turn it on later:  "
                     "rig librarian --classify,  review the proposal, then set \"librarian\": {\"enforce\": true}")
    if a["classify_data"]:
        steps.append("The person took the data-classification template: list each store the project keeps in "
                     "rig/classification.json, in `unclassified` until they decide its bin (rig/data-ownership.md says "
                     "how), and have them read and ratify the constitution article it added")
    else:
        steps.append("Left off by the person's choice: stored data is not classified. To take it later:  "
                     "rig classify --adopt")
    if a["script_gate"]:
        steps.append("The person took the script gate: it reports what it finds in a staged script. For it to refuse "
                     "a commit, set \"scripts\": {\"enforce\": true} in rig.config.json and commit that on its own")
    else:
        steps.append("Left off by the person's choice: scripts are not linted at a commit. To take the gate later:  "
                     "rig update,  which asks again")
    if a["dependency_scan"] != "off":
        steps.append(f"Dependencies are swept with {a['dependency_scan']}, as the person chose. After the first "
                     "commit, run the first sweep and commit its record:  rig sweep.  Every member uses this method; join "
                     "tells a member whose machine lacks it")
    elif "supply-chain" in a["packs"]:
        steps.append("Left off by the person's choice: dependencies are not swept. To turn it on later, set "
                     "sweep.method in rig/supply-chain.json, switch the sweep gate on in .githooks/fast-gates.txt, "
                     "and commit those on their own")
    steps.append("Optional, and only the person can do it: name the few rules that must never be lost, in "
                 "rig/records/recall-canaries.json as {\"canaries\": [\"<rule name>\", ...]}. Memory health then tests "
                 "each one on every run")
    from . import harvest
    note = harvest.setup_note(t)
    if note:
        steps.append(note)
    steps.append("See the state of everything, and every choice that is off:  rig status")
    if a["classify_documents"]:
        steps.append("The person chose to classify documents. This one needs them: after the first commit run  "
                     "rig librarian --classify,  have them review the class proposed for each document, apply "
                     "it, then set \"librarian\": {\"enforce\": true} in rig.config.json and commit that on its own. "
                     "Until then rig status shows it as asked for and not yet on")
    return steps


# -------------------------------------------------------------------- inspect

SOURCE_SUFFIXES = {".py": "python", ".ts": "typescript", ".tsx": "typescript", ".js": "javascript", ".jsx": "javascript",
                   ".go": "go", ".rs": "rust", ".java": "java", ".cs": "csharp", ".rb": "ruby", ".php": "php"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next", "vendor"}


def _walk(target: Path, limit: int = 20000):
    """Files of the repository, skipping dependency and build folders. Bounded,
    so a very large tree is sampled and not walked for minutes."""
    seen = 0
    stack = [target]
    while stack and seen < limit:
        for p in sorted(stack.pop().iterdir(), key=lambda p: p.name):
            if p.is_dir():
                if p.name not in SKIP_DIRS and not p.is_symlink():
                    stack.append(p)
            else:
                seen += 1
                yield p


def inspect(target: Path) -> dict:
    """What is in the repository that bears on the install, and what to ask.
    Reads only. The same repository gives the same answer every time."""
    files = list(_walk(target)) if target.is_dir() else []
    rels = {p.relative_to(target).as_posix() for p in files}
    names = {p.name for p in files}
    langs: dict[str, int] = {}
    for p in files:
        lang = SOURCE_SUFFIXES.get(p.suffix.lower())
        if lang:
            langs[lang] = langs.get(lang, 0) + 1

    def reads(name: str) -> str:
        return "\n".join(p.read_text(encoding="utf-8", errors="replace").lower() for p in files if p.name == name)[:400000]
    package, reqs = reads("package.json"), "\n".join(reads(n) for n in names if n.startswith("requirements") and n.endswith(".txt"))
    reqs += reads("pyproject.toml")
    stack = set()
    if "python" in langs or "pyproject.toml" in names or reqs:
        stack.add("python")
    if "pandas" in reqs:
        stack.add("pandas")
    if '"react"' in package:
        stack.add("react")
    if package or any(p.suffix.lower() in (".html", ".css") for p in files):
        stack.add("web")
    if "asyncio" in reqs or '"async' in package or any(n in reqs for n in ("aiohttp", "fastapi", "trio", "anyio")):
        stack.add("async")
    if any("test" in p.name.lower() for p in files if p.suffix.lower() in SOURCE_SUFFIXES):
        stack.add("testing")
    if any(n in reqs for n in ("fastapi", "flask", "django")) or '"express"' in package or "openapi" in " ".join(names).lower():
        stack.add("api")

    is_git = bool(git(target, "rev-parse", "--git-dir"))
    commits = int(git(target, "rev-list", "--count", "HEAD") or 0) if is_git else 0
    agents = [a for a, mark in (("claude-code", (".claude", "CLAUDE.md")), ("codex", (".codex",)), ("cursor", (".cursor", ".cursorrules")))
              if any((target / m).exists() for m in mark)]
    dockerfiles = sorted(r for r in rels if r.rsplit("/", 1)[-1].lower().startswith("dockerfile"))[:10]
    manifests = sorted(r for r in rels if r.rsplit("/", 1)[-1] in ("package.json", "pyproject.toml", "go.mod", "Cargo.toml", "pom.xml")
                       or (r.rsplit("/", 1)[-1].startswith("requirements") and r.endswith(".txt")))[:20]
    hooks_path = git(target, "config", "--get", "core.hooksPath") if is_git else ""
    live = sorted(p.name for p in (target / ".git" / "hooks").glob("*") if p.is_file() and not p.name.endswith(".sample")) \
        if (target / ".git" / "hooks").is_dir() else []
    blockers = []
    if (target / "rig.config.json").exists():
        blockers.append("rig.config.json exists: a harness is already set up. Do not set it up again. To bring it "
                        "up to this version, show the person:  rig update --dry-run")
    if hooks_path:
        blockers.append(f"git core.hooksPath is set to {hooks_path}")
    blockers += [f"a hook manager is present ({m})" for m in HOOK_MANAGERS if (target / m).exists()]
    blockers += [f"an existing git hook would be replaced: .git/hooks/{n}" for n in live]

    runners = scan_runners()
    on_machine = runners.found()
    lockfiles = sorted(r for r in rels if r.rsplit("/", 1)[-1] in
                       ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Pipfile.lock", "poetry.lock", "uv.lock",
                        "go.sum", "Cargo.lock", "Gemfile.lock", "composer.lock"))[:20]
    established = commits >= 20 and bool(langs)
    packs = ["supply-chain"] if dockerfiles else []
    eco = ecosystem(target)
    facts = {
        "target": str(target), "git_repository": is_git, "commits": commits,
        "kind": "established" if established else "new",
        "source_files_by_language": dict(sorted(langs.items(), key=lambda kv: -kv[1])),
        "dependency_manifests": manifests, "lockfiles": lockfiles,
        "dockerfiles": dockerfiles, "scan_methods_on_this_machine": on_machine["methods"],
        "also_on_this_machine": on_machine["other"],
        "ci": sorted(r for r in rels if r.startswith((".github/workflows/", ".gitlab-ci", ".circleci/")))[:10],
        "agent_files": sorted(m for m in ("CLAUDE.md", "AGENTS.md", ".claude", ".codex", ".cursor", ".cursorrules",
                                          ".github/copilot-instructions.md") if (target / m).exists()),
        "change_log": next((n for n in ("docs/history/change-log.md", "CHANGELOG.md", "CHANGES.md") if (target / n).exists()), None),
        "docs_folder": (target / "docs").is_dir(), "intellirig": __version__,
        "requirement_goes_in": eco,
    }
    how_installed, wheel_file = installed_from()
    wheel_folder = str(Path(wheel_file).parent) if wheel_file else None
    remote = git(target, "remote") if is_git else ""
    authors = set(git(target, "log", "--format=%ae", "-n", "200").splitlines()) if commits else set()
    me = git(target, "config", "user.email") if is_git else ""
    others = sorted(a for a in authors if a and a != me)
    team = bool(remote) and bool(others)
    facts["remote"] = bool(remote)
    facts["commits_by_others"] = len(others)
    suggested = {"mode": "personal" if team else "project",
                 "owner_role": "owner", "work_unit": "phase", "agents": agents, "packs": packs, "seeds": "all",
                 "stack": sorted(stack), "plan_enforce": False, "classify_documents": False, "dependency_scan": "off",
                 "requirement": eco, "find_links": wheel_folder, "retention_days": RETENTION_DEFAULT}
    where = {"pyproject": "a line in pyproject.toml's harness dependency group (PEP 735; uv and pip 25.1+ read it)",
             "requirements-dev": "a line in requirements-dev.txt",
             "mise": "a line in mise.toml's [tools] (mise installs it through uv)",
             "readme": "a Development setup section in CONTRIBUTING.md or README.md, giving the uv or pipx command"}
    questions = [
        {"key": "mode", "kind": "choice", "default": suggested["mode"],
         "found": (f"a remote, and commits by {len(others)} other people: this looks like a team's repository"
                   if team else "no sign of other people committing here"),
         "ask": "Is this your repository to set up for everyone, or a team's repository you want to try IntelliRig in "
                "on your own first?",
         "options": [
             {"value": "project", "label": "Project mode: for everyone who works here",
              "means": "The harness is committed: its gates, rules and records are the project's, every member runs "
                       "rig join, and it binds every commit. Choose this when you own the repository, or the team "
                       "agreed to adopt it."},
             {"value": "personal", "label": "Personal mode: only me, only in this clone",
              "means": "Nothing the team shares is changed and nothing of the harness is committed: its files are under "
                       "rig/ and git does not see them here. The gates still run on your own commits. Claude Code "
                       "only. Back out with rig remove; propose it to the team later with rig promote."}]},
        {"key": "retention_days", "default": RETENTION_DEFAULT,
         "ask": "How many days should Claude Code keep this project's session transcripts? It keeps every session of "
                "this project, images and pasted text included, on each person's own machine and never in the "
                "repository. IntelliRig reads them to prove that an approval was typed by the person. A shorter time "
                "costs this: an approval older than it can no longer be proven. Claude Code's own default is 30 days.",
         "examples": [RETENTION_DEFAULT, 365, 90]},
        {"key": "owner_role", "ask": "Who approves changes and settles disputes in this project? The harness records "
         "that role's approvals and rulings.", "examples": ["owner", "maintainer", "tech-lead"], "default": "owner"},
        {"key": "work_unit", "ask": "What do you call one unit of planned work?",
         "examples": ["phase", "milestone", "ticket"], "default": "phase"},
        {"key": "agents", "ask": "Which coding agents do you use on this project? Each gets a session guard that "
         "checks its actions before they run.", "choices": list(AGENTS), "default": agents,
         "note": "The agent running this bootstrap is one of these. Include it.",
         "found": f"signs of: {', '.join(agents)}" if agents else "no agent files in the project yet"},
        {"key": "stack", "ask": "Is this the right description of what the project is built with? It selects which "
         "craft rules are installed.", "default": sorted(stack),
         "choices": ["python", "pandas", "react", "web", "async", "testing", "api", "tool-schemas"]},
        {"key": "seeds", "kind": "choice", "default": "all",
         "ask": "IntelliRig offers seeds: rules learned in other projects, the templates for plans and logs, a "
                "constitution draft and the session guard's entries. They are public domain (CC0 1.0), copied into "
                "rig/seeds/intellirig/ exactly as published, and what this project records about them stays its own. "
                "Which do you want?",
         "options": [
             {"value": "all", "label": "All of them, in force (the default)",
              "means": "Every group is imported and every rule is in force from the first commit. Any rule can be "
                       "declined later with a reason (rig seeds decline)."},
             {"value": {"include": ["<groups>"], "pick": False}, "label": "Choose",
              "means": "Then: which groups (practice rules; craft rules for the stack; templates; guard entries), and "
                       "whether to pick rule by rule. Picking imports the groups with every rule proposed, and goes "
                       "through them with you before the first commit, so the project starts with exactly the rules "
                       "you accepted. Not picking puts the chosen groups in force.",
              "then": [{"key": "seeds.include", "ask": "Which groups?", "choices": ["rules/practice", "rules/craft",
                                                                                  "templates", "guard"]},
                       {"key": "seeds.pick", "ask": "Pick the rules one by one?", "choices": [False, True]}]},
             {"value": "none", "label": "None",
              "means": "Nothing is imported. The gates, plans, memory and the guard all work with no seeds; the "
                       "project writes its own rules as it learns. Seeds can be imported later (rig seeds import)."}]},
        {"key": "packs", "ask": "Do you build container images or want dependency checks at release? The supply-chain "
         "pack pins its scanners and stops a release on a fixable serious finding.", "choices": list(PACKS),
         "default": packs, "found": f"{len(dockerfiles)} Dockerfile(s)" if dockerfiles else "no Dockerfile"},
        {"key": "requirement", "kind": "choice", "default": eco,
         "ask": f"IntelliRig is a development tool this project will require, like a linter. May the install declare "
                f"{requirement()} as {where[eco]}? Members then get it with the project's other dev requirements.",
         "options": [
             {"value": eco, "label": f"Yes: {where[eco]}", "means": "One line is added to that file, and nothing else "
              "of it is changed. Each member installs the dev requirements, runs rig join, and codes."},
             *([{"value": "readme", "label": "No manifest line: a Development setup section instead",
                 "means": "Members install IntelliRig themselves, with the uv or pipx command the section gives."}]
               if eco != "readme" else []),
             {"value": "none", "label": "Declare it myself", "means": "Nothing of the project's manifests is touched. "
              "The harness section of the agent's instruction file still says what to install."}]},
        {"key": "find_links", "ask_when": "requirement is not none", "default": wheel_folder,
         "ask": "Where do the project's members get the IntelliRig wheel? Give a folder they can all reach (a share, "
                "or a path every machine has), or none if they install it from a package index.",
         "examples": [wheel_folder or "//fileserver/wheels", None],
         "found": {"wheel": f"this IntelliRig was installed from the wheel {wheel_file}",
                   "index": "this IntelliRig was installed from a package index",
                   "source": "this IntelliRig runs from its source"}[how_installed]},
        # Policy choices. Each is put to the person on its own, with what each answer means. A reply of
        # "defaults" to the questions above does not answer these.
        {"key": "plan_enforce", "kind": "choice", "default": False,
         "ask": "Should a code change be refused unless there is a plan you approved first?",
         "options": [
             {"value": True, "label": "Plans required",
              "means": "Before any code is written the agent writes a plan and stops. Nothing is committed until you "
                       "approve it in your own words. Each plan also takes on the deferred work that touches the "
                       "files it changes. Slower for small changes; the strictest control over what an agent builds."},
             {"value": False, "label": "No plan required for now (the default)",
              "means": "The agent may change code without an approved plan. The other gates still run on every "
                       "commit. Turn it on later with plan.enforce in rig.config.json."}]},
        {"key": "classify_documents", "kind": "choice", "default": False,
         "ask": "Should every document be classified, with one authority per topic?",
         "options": [
             {"value": True, "label": "Classify documents",
              "means": "Each document is marked current, a dated record, generated, or a template, and one document "
                       "is the authority on each topic. A commit that adds an unclassified document is refused. On an "
                       "existing project you first review a proposed class for every document."},
             {"value": False, "label": "Leave documents alone for now (the default)",
              "means": "Documents are not checked. An agent may read a stale document as current. Turn it on later "
                       "with librarian.enforce in rig.config.json, after classifying."}]},
        {"key": "classify_data", "kind": "choice", "default": False,
         "ask": "Should the data this project stores be classified: whose each store is, and what may never leave "
                "with anyone?",
         "options": [
             {"value": True, "label": "Take the data-classification template",
              "means": "Writes rig/classification.json (each store in one bin: institution, shared by consent, "
                       "personal, never transferable) and a guide, and adds an article to the constitution draft for "
                       "the person to ratify. A commit with a store nobody classified is refused and names the owner."},
             {"value": False, "label": "Not now (the default)",
              "means": "Nothing about stored data is checked. Take it later with  rig classify --adopt."}]},
        {"key": "script_gate", "kind": "choice", "default": False,
         "ask": "Should each shell or PowerShell script a commit stages be linted for mistakes that can destroy "
                "data, such as a recursive delete whose path is empty when a variable is?",
         "options": [
             {"value": True, "label": "Take the script gate",
              "means": "Every commit lints the scripts it stages with ShellCheck and PowerShell's own parser, and "
                       "prints what it finds. It refuses a commit only once you set scripts.enforce in "
                       "rig.config.json. Each member needs ShellCheck: pip install \"intellirig[shellcheck]\"."},
             {"value": False, "label": "Not now (the default)",
              "means": "Scripts are not linted at a commit. The session guard still reads a script before an agent "
                       "runs it. Take the gate later with  rig update,  which asks again."}]},
    ]
    if manifests or lockfiles:
        def option(method: str) -> dict:
            spec, have = runners.METHODS[method], on_machine["methods"][method]
            here = ("" if "command" not in spec else f" (found here: version {have})" if have
                    else " (not installed on this machine; you would install it first)")
            return {"value": method, "label": spec["label"] + here,
                    "means": f"Needs: {spec['needs']}. Leaves the machine: {spec['sends']}. Reads: {spec['reads']}. "
                             "Once chosen it is the project's one method: every member who joins sweeps this way, "
                             "and installs the scanner if their machine lacks it."}
        questions.append(
            {"key": "dependency_scan", "kind": "choice", "default": "off",
             "ask": "Should the project's dependencies be checked for known vulnerabilities at the start of each "
                    "unit of work, and how? The methods differ in what they install and what leaves the machine.",
             "found": f"{len(lockfiles)} lockfile(s), {len(manifests)} dependency manifest(s)",
             "options": [*(option(m) for m in runners.METHODS),
                         {"value": "off", "label": "No dependency sweep for now (the default)",
                          "means": "Nothing is looked up and nothing leaves the machine. A known vulnerability in a "
                                   "dependency is found only if someone goes looking. Turn it on later with "
                                   "sweep.method in rig/supply-chain.json."}]})
    return {"facts": facts, "blockers": blockers, "questions": questions, "suggested_answers": suggested,
            "for_the_agent": [
                "Tell the person what was found, in two or three sentences, before asking anything.",
                "Ask the questions without a kind and without `ask_when` as written, in one batch, offering each "
                "default. Skip a question only when the person already answered it.",
                "A question with `ask_when` is asked right after the question its condition names is answered, and "
                "only when the condition holds; offer its default and say what `found` says. When it does not hold, "
                "its answer is null.",
                "Then put each question of kind `choice` to the person ON ITS OWN, after the batch. Show the question, "
                "then every option with its label and what it means, in the words given. Use a multiple-choice prompt "
                "if you have one. The person picks; a reply of \"defaults\" to the batch does not answer a choice, "
                "and you do not pick for them. Show the labels and meanings as given, adding nothing.",
                "This looked only for what it was written to look for. If you see something in the repository that "
                "bears on the install and is not listed under facts, say so to the person before the plan.",
                "Write the answers to a JSON file with the keys under suggested_answers, then run --dry-run and show "
                "its output. If blockers is not empty, the install must be done by hand: Applying by hand in BOOTSTRAP.md.",
            ]}


def install_skill(home: Path | None = None, say=print) -> int:
    """Put the bootstrap skill where each agent looks for a person's own skills."""
    home = home or Path.home()
    text = (SOURCE / "skills" / SKILL / "SKILL.md").read_text(encoding="utf-8")
    for rel in SKILL_HOMES:
        dst = home / rel / SKILL / "SKILL.md"
        if dst.is_file() and "intellirig" not in dst.read_text(encoding="utf-8", errors="replace"):
            say(f"left alone: {dst} exists and is not this skill")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(text, encoding="utf-8", newline="\n")
        say(f"wrote {dst}")
    say(f"In a project, start it with /{SKILL} (Claude Code, Cursor) or ${SKILL} (Codex).")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig init", description=__doc__.splitlines()[0])
    ap.add_argument("--target", default=".", help="the repository to set up (default: the current folder)")
    ap.add_argument("--inspect", action="store_true", help="print what the repository holds and what to ask, as JSON")
    ap.add_argument("--install-skill", action="store_true", help="add the bootstrap skill to this machine's agents")
    ap.add_argument("--answers", help="a JSON file of answers; omit for the defaults")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    ap.add_argument("--seeds", choices=SEED_ANSWERS, help="all (the default) or none; overrides the answers file")
    ap.add_argument("--update", action="store_true", help="the same as rig update")
    ap.add_argument("--mode", choices=MODES, help="project (the default) or personal; overrides the answers file")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        import yaml                                       # noqa: F401
    except ImportError:
        print("rig init: PyYAML is missing. Install intellirig with its dependencies (pip install intellirig).")
        return 1
    if a.install_skill:
        return install_skill()
    target = Path(a.target).resolve()
    if a.update:
        from . import update
        return update.main(["--target", str(target), *(["--dry-run"] if a.dry_run else [])])
    if a.inspect:
        if not target.is_dir():
            print(f"rig init: {target} is not a directory")
            return 1
        print(json.dumps(inspect(target), indent=1))
        return 0
    try:
        if not target.is_dir():
            raise InstallError(f"{target} is not a directory")
        if shipped.from_clone() and (target == shipped.CLONE or shipped.CLONE in target.parents):
            raise InstallError("the target is the intellirig source itself; point --target at the person's "
                               "repository. This repository runs its own harness from core/: see CONTRIBUTING.md")
        answers = load_answers(Path(a.answers) if a.answers else None)
        if a.seeds:
            answers["seeds"] = a.seeds
        if a.mode:
            answers = load_answers_dict({**{k: v for k, v in answers.items() if k != "requirement"}, "mode": a.mode,
                                         "requirement": answers["requirement"] if a.mode == "project" else "none"})
        plan = Plan(target, answers)
    except (InstallError, OSError, json.JSONDecodeError) as e:
        print(f"rig init: {e}")
        return 1
    print(plan.render())
    if plan.conflicts:
        print("\nNothing was written. This repository needs the steps in \"Applying by hand\" in BOOTSTRAP.md.")
        return 2
    if a.dry_run:
        print("\nDry run: nothing was written.")
        return 0
    print()
    return apply(plan)


if __name__ == "__main__":
    sys.exit(main())
