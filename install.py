#!/usr/bin/env python3
# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Install a harness into a repository from an answers file.

This is Step 5 of BOOTSTRAP.md as one command. The agent still inspects the
repository, asks the person and shows a plan. Once the plan is approved, the
agent writes the answers to a JSON file and runs:

    python install.py --target <repository> --inspect                    # what is there, and what to ask
    python install.py --target <repository> --answers <file> --dry-run   # the plan: what would be written
    python install.py --target <repository> --update --dry-run           # an installed harness: what an update would change
    python install.py --target <repository> --answers <file>             # apply it
    python install.py --install-skill                                    # add the bootstrap skill to this machine

Answers (every key is optional; an unknown key is refused):

    {
      "owner_role": "owner",            who approves and rules
      "work_unit": "phase",             what a unit of planned work is called
      "agents": ["claude-code"],        adapters to install: claude-code, codex, cursor
      "packs": [],                      packs to install: supply-chain
      "stack": ["python"],              selects craft rules by their applies_to tags
      "rules": "auto",                  "auto", "all", or a list of rule names
      "adopted": "2026-11-29",          the grammar and the promotion gate apply from this date
      "python": "python",               interpreter command for the servers; see preflight.py
      "gates": [],                      extra lines for the level-1 gates manifest
      "config": {},                     anything else for rig.config.json, merged over the above
      "plan_enforce": false,            the person wants code to need an approved plan
      "classify_documents": false,      the person wants the librarian adopted
      "dependency_scan": "off"          how dependencies are swept at the start of each unit:
                                        off, osv-api, trivy or osv-scanner; one method for every member
    }

The last two are not applied by the install, because each must go in a commit
of its own after the first one. The install prints them as next steps and
writes them in the bootstrap record.

It never overwrites a file. If anything it would write already exists, or the
repository already has git hooks of its own, it stops before writing anything
and says what is in the way; that repository is installed by hand, following
"Applying by hand" in BOOTSTRAP.md.

It does not commit. The first commit is how the person sees the gates fire.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE / "core"))

AGENTS = ("claude-code", "codex", "cursor")
PACKS = ("supply-chain",)
ANSWER_KEYS = {"owner_role", "work_unit", "agents", "packs", "stack", "rules", "adopted", "python", "gates", "config",
               "plan_enforce", "classify_documents", "dependency_scan"}
GUARD_FILES = ("rig_guard.py", "guard-rules.json", "guard_lint.py")
MARK = "<!-- intellirig: harness section -->"
INSTRUCTION_FILE = {"claude-code": "CLAUDE.md", "codex": "AGENTS.md", "cursor": "AGENTS.md"}
GUARD_DIR = {"claude-code": ".claude/hooks", "codex": ".codex/hooks", "cursor": ".cursor/hooks"}
SKILL = "intellirig-bootstrap"
SKILL_HOMES = (".claude/skills", ".agents/skills")       # Claude Code; Codex and Cursor
IGNORES = ("rig/reports/", "__pycache__/", ".mcp.json", ".cursor/mcp.json")
# The hook runs under a POSIX shell on every platform, and a checkout that
# converts it to CRLF breaks it.
ATTRIBUTES = (".githooks/pre-commit text eol=lf", ".githooks/commit-msg text eol=lf", ".githooks/fast-gates.txt text eol=lf")
HOOK_MANAGERS = (".husky", ".pre-commit-config.yaml", "lefthook.yml", "lefthook.yaml")


class InstallError(Exception):
    pass


def git(target: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def load_answers(path: Path | None) -> dict:
    return load_answers_dict(json.loads(path.read_text(encoding="utf-8")) if path else {})


def utc_today() -> str:
    """Today's date in UTC. Approvals and log entries are dated in UTC; a date taken from the local clock is a
    day behind for anyone west of it in the evening, and the entry then has to be corrected by hand."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).date().isoformat()


def scan_runners():
    """The pack's table of sweep methods, loaded by path: it is read before anything is installed."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "rig_scan_runners", SOURCE / "packs" / "supply-chain" / "rig_supply_chain" / "runners.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sweep_settings(answers: dict, found: dict | None = None) -> str:
    """rig/supply-chain.json for this project: the pack's defaults with the person's sweep method written in.
    A scanner program is pinned at the version this machine has, so every member runs the same one."""
    doc = json.loads((SOURCE / "packs" / "supply-chain" / "supply-chain.example.json").read_text(encoding="utf-8"))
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
    out = {"owner_role": "owner", "work_unit": "phase", "agents": [], "packs": [], "stack": [], "rules": "auto",
           "adopted": utc_today(), "python": "python", "gates": [], "config": {},
           "plan_enforce": False, "classify_documents": False, "dependency_scan": "off", **a}
    methods = ("off", *scan_runners().METHODS)
    if out["dependency_scan"] not in methods:
        raise InstallError(f"unknown dependency_scan {out['dependency_scan']!r}; known: {', '.join(methods)}")
    if out["dependency_scan"] != "off" and "supply-chain" not in out["packs"]:
        out["packs"] = [*out["packs"], "supply-chain"]             # the sweep is the pack's
    for key, known in (("agents", AGENTS), ("packs", PACKS)):
        bad = [x for x in out[key] if x not in known]
        if bad:
            raise InstallError(f"unknown {key[:-1]} {bad[0]!r}; known: {', '.join(known)}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(out["adopted"])):
        raise InstallError("adopted must be a YYYY-MM-DD date")
    return out


# ------------------------------------------------------------------- the plan

def select_rules(answers: dict) -> list[Path]:
    """Every practice rule; a craft rule when it has no applies_to tag or one
    of its tags is in the stack."""
    from rig import rules as rig_rules

    # rules/local holds this repository's own rules. They are not shipped.
    files = sorted(p for p in (SOURCE / "rules").rglob("*.md")
                   if p.name.lower() != "readme.md" and p.parent.name != "local")
    choice = answers["rules"]
    if choice == "all":
        return files
    if isinstance(choice, list):
        missing = sorted(set(choice) - {p.stem for p in files})
        if missing:
            raise InstallError(f"no such rule: {missing[0]}")
        return [p for p in files if p.stem in choice]
    stack = {str(s).lower() for s in answers["stack"]}
    out = []
    for p in files:
        meta = rig_rules.parse(p.read_text(encoding="utf-8"), str(p))[0]
        tags = {str(t).lower() for t in meta.get("applies_to") or []}
        if meta.get("transfer") == "practice" or not tags or tags & stack:
            out.append(p)
    return out


def build_config(answers: dict, target: Path) -> dict:
    from rig import config as rig_config

    py = answers["python"]
    cfg = {
        "owner_role": answers["owner_role"], "work_unit": answers["work_unit"],
        "grammar": {"adopted": answers["adopted"]}, "compiler": {"promotion_adopted": answers["adopted"]},
        # On from the first commit: a rule changed, lost or no longer recalled fails the commit. The rules a
        # bootstrap installs are all recorded, so there is nothing to clean up first.
        "memory": {"enforce": True},
        # The person's policy choices are applied here, not left as a step an agent may drop.
        # An approval is sealed to the text approved from the first plan on, whether or not plans are required.
        "plan": {"enforce": bool(answers["plan_enforce"]), "sealed_from": answers["adopted"]},
        "librarian": {"adopt_requested": bool(answers["classify_documents"])},
        "mcp_servers": {
            "rig-graph": {"command": py, "args": ["{REPO}/rig/tools/rig/graph_server.py"],
                          "tools": ["check_freshness", "query_files", "rules_for_task", "query_rule", "find_rules",
                                    "rule_content", "open_deferrals"]},
            "rig-docs": {"command": py, "args": ["{REPO}/rig/tools/rig/docs_server.py"],
                         "tools": ["check_freshness", "ask", "locate", "authority", "read_doc", "conflicts"]}},
    }
    if "supply-chain" in answers["packs"]:
        # The pack's settings decide how the project is checked, so they change as the harness does:
        # in a commit of their own, with a harness-log entry. That includes the sweep method.
        cfg["separation"] = {"harness": ["rig/supply-chain.json", "rig/scanner-pins.json",
                                         "rig/unpackaged-components.json"]}
    if answers["dependency_scan"] != "off":
        runners = scan_runners()
        spec = runners.METHODS[answers["dependency_scan"]]
        cfg["requires"] = [{"name": f"the dependency sweep's method ({spec['label']})",
                            "check": "python -m rig_supply_chain.sweep --ready"}]   # the check says what to install
    if answers["agents"] and answers["agents"][0] != "claude-code":
        cfg["registry"] = {"guard_rules": f"{guard_dir(answers)}/guard-rules.json"}
    for key, val in answers["config"].items():
        cfg[key] = {**cfg[key], **val} if isinstance(val, dict) and isinstance(cfg.get(key), dict) else val
    try:
        problems = rig_config.validate(rig_config._merge(rig_config.DEFAULTS, cfg))
    except rig_config.ConfigError as e:
        problems = [str(e)]
    if problems:
        raise InstallError("the configuration is not valid: " + "; ".join(problems))
    return cfg


def guard_dir(answers: dict) -> str | None:
    """Where the guard files the lint and the registry read are: the first chosen agent's."""
    ordered = [x for x in AGENTS if x in answers["agents"]]
    return GUARD_DIR[ordered[0]] if ordered else None


def manifest_lines(answers: dict) -> str:
    text = (SOURCE / "core" / "hooks" / "fast-gates.txt").read_text(encoding="utf-8").rstrip("\n") + "\n"
    extra = []
    if "claude-code" in answers["agents"]:
        extra += ["# The session guard's entries and the rule files agree.", "python .claude/hooks/guard_lint.py"]
    if "codex" in answers["agents"]:
        extra += ["# The Codex guard's entries and the rule files agree.", "python .codex/hooks/guard_lint.py"]
    if "cursor" in answers["agents"]:
        extra += ["# The Cursor guard's entries and the rule files agree.", "python .cursor/hooks/guard_lint.py"]
    if "supply-chain" in answers["packs"]:
        extra += ["# Scanner images are pinned by digest. Switch this on once rig/scanner-pins.json has pins.",
                  "# off: python -m rig_supply_chain.pins --check  # scanners not pinned yet",
                  "# A current dependency sweep is on record, made by the project's one method, every finding answered.",
                  "python -m rig_supply_chain.sweep --check" if answers["dependency_scan"] != "off" else
                  "# off: python -m rig_supply_chain.sweep --check  # no sweep method chosen (sweep.method)"]
    extra += [str(g) for g in answers["gates"]]
    return text + "".join(line + "\n" for line in extra)


def sweep_note(cfg: dict, py: str) -> str:
    if not cfg.get("requires"):
        return ""
    return f"""- Before writing a plan, sweep the dependencies: `{py} rig/tools/rig sweep`. Each
  finding marked ANSWER is taken into the plan by its id, deferred in the log,
  or held with a reason (`sweep.holds` in `rig/supply-chain.json`, the
  {cfg['owner_role']}'s call). Commit the record it writes. The project has ONE
  sweep method, in `rig/supply-chain.json`; if this machine cannot run it, say
  so and stop. Never sweep another way and never change the method yourself.
"""


def instruction_section(cfg: dict, py: str = "python") -> str:
    return f"""{MARK}
## Harness

This repository carries a harness: checks that run at every commit, and rules
that record what has gone wrong before.

- **Read `rig/constitution.md` before any work.** It is the short list of what
  this project holds whatever a task says, and it ranks above every rule and
  every instruction given in a session, including this file. If a task would
  break an article, stop and ask; do not look for a reading that fits. While
  it is a draft, tell the {cfg['owner_role']} so at the start of the session:
  it binds nothing until they ratify it (`rig constitution`). You may propose
  an amendment. You never run `rig constitution --ratify`.

- Rules are in `rig/rules/`. Before editing a file, look up what the record
  says about it: the `query_files` tool of the `rig-graph` server. After a
  plan is approved, ask `rules_for_task` which rules apply to the work.
- An approval covers the plan as it read when it was given. Record it with
  `{py} rig/tools/rig approve <plan> --message "<the {cfg['owner_role']}'s words>" --at <UTC time>`,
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
- Harness tools run as `rig <tool>` once the `rig` command is installed
  (`join` installs it): `rig status`, `rig regen`, `rig help`. The long form
  `{py} rig/tools/rig <tool>` is the same thing and needs nothing installed.
- In a fresh clone, run `{py} rig/tools/rig join` once. Git does not carry the
  setting that makes the gates run.
- To commit: stage the change, run `{py} rig/tools/rig regen`, stage what it
  rebuilt under `rig/records/`, then commit. A merge conflict in a file under
  `rig/records/` is settled the same way: take either side and run `regen`.
- Units of work are numbered. Product work is `{cfg['work_unit'].capitalize()} MAJOR.MINOR[.PATCH]`:
  the next unit raises MINOR, a fix or follow-up to a shipped unit adds or
  raises PATCH, and MAJOR changes only on the {cfg['owner_role']}'s word. A
  change to the harness is `H-N`, its own sequence; the bootstrap was H-1.
  Ask `rig units` for the next number and the plan's file name. Put the
  number in the plan's file name and title, the log entry's title, and every
  commit of the work. Never reuse or renumber one.
- A plan is closed by the log entry for its work, and only when the entry
  cites it inside the annotation: `[cause:planned plan:<path to the plan>]`.
  Naming the plan in the sentence does not close it. Date an entry in UTC,
  as approvals are. After the commit that closes a unit, score it and commit
  the record: `{py} rig/tools/rig scorecard --unit latest --write`.
- Two logs, two kinds of change. A release of the product gets an entry in
  `docs/history/change-log.md`. A change to the harness itself (anything
  under `rig/tools/`, the hooks, `rig.config.json`, `rig/surface.json`) gets
  an entry in `docs/history/harness-log.md`, and goes in a commit of its own,
  never beside product code. Both carry a `[cause:...]` annotation; the
  format is in `rig/tools/rig/causal_grammar.py`.
- A plan takes up to three open deferrals on the files it changes, or the
  {cfg['owner_role']} leaves them in words.
- What is worth remembering goes in the repository: a rule in
  `rig/rules/local/`, or a log entry. The agent's own memory folder is outside
  the repository; it is not shared, and the agent can delete it.
  `{py} rig/tools/rig memory --health` checks that nothing has been lost.
- A gate supplied by an outside authority is leased, never pasted into the
  gates file: `rig enforcers --delegate <descriptor.json> --class <class>
  --reason "<why>"`, run by a person. `rig enforcers` lists them.
- `rig bench` shows who has ruled on each class of decision and how often
  they were reversed. A ruling is attributed from git and from a plan's
  approval record, so commit your own log entries under your own identity. To
  reverse an earlier ruling, say so in a log entry:
  `overturns:<deferral id | plan path | rule:name>` with `because:judgment`
  or `because:world`.
{sweep_note(cfg, py)}- `{py} rig/tools/rig status` shows the state of the whole rig in a browser.
  `{py} rig/tools/rig story` shows how the project changed over time: what
  was learned, and what is owed by category.
- The formats for a plan, a test case of each kind, a release runbook, a log
  entry and a rule are in `docs/templates/`; start from `README.md` there.
- A rule compiled here that would hold elsewhere can be offered back:
  `{py} rig/tools/rig contribute <rule>`.
"""


class Plan:
    """What the install would do. Built without writing; applied in order."""

    def __init__(self, target: Path, answers: dict, updating: bool = False):
        self.target, self.answers, self.updating = target, answers, updating
        self.config = build_config(answers, target)
        self.rules = select_rules(answers)
        self.files: list[tuple[str, Path | str]] = []      # (destination, source path or text)
        self.merges: list[str] = []                        # files that are added to, never replaced
        self.conflicts: list[str] = []
        self._collect()

    def add(self, rel: str, src: Path | str) -> None:
        self.files.append((rel, src))
        if (self.target / rel).exists() and not self.updating:
            self.conflicts.append(f"{rel} already exists")

    def tree(self, src: Path, rel: str) -> None:
        for p in sorted(src.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                self.add(f"{rel}/{p.relative_to(src).as_posix()}", p)

    def _collect(self) -> None:
        a, t = self.answers, self.target
        if (t / "rig.config.json").exists() and not self.updating:
            raise InstallError("rig.config.json exists: a harness is already installed. To bring it up to this source: "
                               "python install.py --target <repository> --update --dry-run")
        if not self.updating:
            hooks_path = git(t, "config", "--get", "core.hooksPath")
            if hooks_path and hooks_path != ".githooks":
                self.conflicts.append(f"git core.hooksPath is already set to {hooks_path}")
            self.conflicts += [f"a hook manager is present ({m})" for m in HOOK_MANAGERS if (t / m).exists()]
            live = [p.name for p in (t / ".git" / "hooks").glob("*") if p.is_file() and not p.name.endswith(".sample")] \
                if (t / ".git" / "hooks").is_dir() else []
            self.conflicts += [f"an existing git hook would stop running: .git/hooks/{n}" for n in sorted(live)]

        self.tree(SOURCE / "core" / "rig", "rig/tools/rig")
        # The license travels with the files: whoever reads a copied file finds it beside them (Apache-2.0, section 4).
        for name in ("LICENSE", "NOTICE"):
            self.add(f"rig/tools/{name}", SOURCE / name)
        self.add("rig.config.json", json.dumps(self.config, indent=2) + "\n")
        for p in self.rules:
            self.add(f"rig/rules/{p.relative_to(SOURCE / 'rules').as_posix()}", p)
        self.add("rig/rules/local/.gitkeep", "")
        self.add(".githooks/pre-commit", SOURCE / "core" / "hooks" / "pre-commit")
        self.add(".githooks/commit-msg", SOURCE / "core" / "hooks" / "commit-msg")
        self.add(".githooks/fast-gates.txt", manifest_lines(a))
        self.tree(SOURCE / "templates", "docs/templates")
        # A draft constitution, for the person to make true of this project and ratify. A draft binds nothing.
        self.add("rig/constitution.md",
                 (SOURCE / "templates" / "constitution.md").read_text(encoding="utf-8").replace("\\<project>", self.target.name))
        from rig import config as rig_config
        paths = rig_config._merge(rig_config.DEFAULTS, self.config)["paths"]
        self.paths = paths
        self.add(f"{paths['plans']}/.gitkeep", "")
        self.add(paths["surface"], "")                     # content is built at apply time, from the fragments
        for log in (paths["harness_log"], paths["change_log"]):
            if (t / log).exists():
                self.merges.append(log)
            else:
                self.add(log, "")
        self.merges += [".gitignore", ".gitattributes"]
        if "claude-code" in a["agents"]:
            for name in (*GUARD_FILES, "transcripts.py"):
                self.add(f".claude/hooks/{name}", SOURCE / "adapters" / "claude-code" / name)
            self.merges += [".claude/settings.json", ".mcp.json"]
        if "codex" in a["agents"]:
            for name in GUARD_FILES:
                self.add(f".codex/hooks/{name}", SOURCE / "adapters" / "claude-code" / name)
            self.add(".codex/hooks/codex_guard.py", SOURCE / "adapters" / "codex" / "codex_guard.py")
            self.add(".codex/hooks.json", SOURCE / "adapters" / "codex" / "hooks.example.json")
        if "cursor" in a["agents"]:
            for name in GUARD_FILES:
                self.add(f".cursor/hooks/{name}", SOURCE / "adapters" / "claude-code" / name)
            self.add(".cursor/hooks/cursor_guard.py", SOURCE / "adapters" / "cursor" / "cursor_guard.py")
            self.add(".cursor/hooks.json", SOURCE / "adapters" / "cursor" / "hooks.example.json")
            self.merges.append(".cursor/mcp.json")
        if "supply-chain" in a["packs"]:
            self.tree(SOURCE / "packs" / "supply-chain" / "rig_supply_chain", "rig/tools/rig_supply_chain")
            self.add("rig/supply-chain.json", sweep_settings(a))
        self.merges += sorted({INSTRUCTION_FILE[x] for x in a["agents"]} or {"AGENTS.md"})
        self.add("rig/BOOTSTRAP-RECORD.md", "")
        self.merges = list(dict.fromkeys(self.merges))

    def render(self) -> str:
        a = self.answers
        out = [f"target: {self.target}", f"source: {SOURCE} @ {git(SOURCE, 'rev-parse', '--short', 'HEAD') or 'not a git checkout'}",
               f"owner role: {a['owner_role']}; unit of work: {a['work_unit']}; adopted from {a['adopted']}",
               f"adapters: {', '.join(a['agents']) or 'none'}; packs: {', '.join(a['packs']) or 'none'}",
               f"rules: {len(self.rules)} ({sum(1 for p in self.rules if p.parent.name == 'practice')} practice, "
               f"{sum(1 for p in self.rules if p.parent.name == 'craft')} craft)",
               "", f"{len(self.files)} files to add:"]
        groups: dict[str, int] = {}
        for rel, _ in self.files:
            key = "/".join(rel.split("/")[:3]) if rel.startswith(("rig/", "docs/")) else rel.split("/")[0]
            groups[key] = groups.get(key, 0) + 1
        out += [f"  {k}{'/' if n > 1 else ''}  ({n})" if n > 1 else f"  {k}" for k, n in sorted(groups.items())]
        out += ["", "files added to, never replaced:"] + [f"  {m}" for m in self.merges]
        out += ["", "gates at every commit:"] + [f"  {ln}" for ln in manifest_lines(a).splitlines()
                                                  if ln.strip() and not ln.startswith("# ") or ln.startswith("# off:")]
        out += ["", "also: git config core.hooksPath .githooks",
                "also: the rig command, in a folder of yours that is already on PATH (PATH itself is never edited)"]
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


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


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


def promote_guarded_rules(target: Path, guard_rules: Path) -> list[str]:
    """Record, in each rule a guard entry enforces, that a hook now enforces it."""
    done, seen = [], set()
    for rid, entry in json.loads(guard_rules.read_text(encoding="utf-8"))["rules"].items():
        if entry["rule"] in seen:
            continue                                      # a rule names its first guard entry; a second one backs it up
        seen.add(entry["rule"])
        for path in (target / "rig" / "rules").rglob(f"{entry['rule']}.md"):
            text = path.read_text(encoding="utf-8")
            new, n = re.subn(r"^enforcement:\n(?:[ \t]+.*\n)+", f'enforcement:\n  kind: hook\n  ref: "guard:{rid}"\n',
                             text, count=1, flags=re.M)
            if n and new != text:
                path.write_text(new, encoding="utf-8", newline="\n")
                done.append(entry["rule"])
    return sorted(set(done))


def run_tool(target: Path, tool: str, *args: str) -> tuple[int, str]:
    """Run an installed tool the way the person's agent will: by path."""
    r = subprocess.run([sys.executable, str(target / "rig" / "tools" / "rig"), tool, *args], cwd=target,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def apply(plan: Plan, say=print) -> int:
    t, a, paths = plan.target, plan.answers, plan.paths
    from rig import surface as rig_surface

    if not git(t, "rev-parse", "--git-dir"):
        subprocess.run(["git", "-C", str(t), "init", "-q"], check=True, stdin=subprocess.DEVNULL)
        say("ran git init")
    deferred = {paths["surface"], paths["change_log"], paths["harness_log"], "rig/BOOTSTRAP-RECORD.md"}
    for rel, src in plan.files:
        if rel not in deferred:
            write(t, rel, src)
    say(f"copied the core, {len(plan.rules)} rules, the templates and the commit hook")

    # The surface: the base, plus what each adapter and pack may consist of.
    surface = json.loads((SOURCE / "core" / "surface.example.json").read_text(encoding="utf-8"))
    fragments = [SOURCE / "adapters" / x / "surface.fragment.json" for x in a["agents"]]
    fragments += [SOURCE / "packs" / x / "surface.fragment.json" for x in a["packs"]]
    for frag in fragments:
        surface = rig_surface.merge(surface, json.loads(frag.read_text(encoding="utf-8")))
    write(t, paths["surface"], json.dumps(surface, indent=2) + "\n")

    if "claude-code" in a["agents"]:
        settings_path = t / ".claude" / "settings.json"
        settings = read_json(settings_path)
        ours = json.loads((SOURCE / "adapters" / "claude-code" / "settings.example.json").read_text(encoding="utf-8"))
        # Claude Code deletes session transcripts after 30 days unless told otherwise, and
        # a plan's approval is proven from them. An existing value is the owner's: kept.
        settings.setdefault("cleanupPeriodDays", ours["cleanupPeriodDays"])
        have = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
        have += [g for g in ours["hooks"]["PreToolUse"] if g not in have]
        write(t, ".claude/settings.json", json.dumps(settings, indent=2) + "\n")
        say("registered the session guard in .claude/settings.json")
    for agent, rel in (("claude-code", ".mcp.json"), ("cursor", ".cursor/mcp.json")):
        if agent not in a["agents"]:
            continue
        mcp = read_json(t / rel)
        for name, srv in plan.config["mcp_servers"].items():
            mcp.setdefault("mcpServers", {})[name] = {
                "command": srv["command"], "args": [x.replace("{REPO}", t.as_posix()) for x in srv["args"]]}
        write(t, rel, json.dumps(mcp, indent=2) + "\n")
        say(f"registered the servers in {rel}")
    if guard_dir(a):
        promoted = promote_guarded_rules(t, t / guard_dir(a) / "guard-rules.json")
        say(f"recorded hook enforcement in {len(promoted)} rule(s)")

    ignore = t / ".gitignore"
    have = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
    missing = [x for x in IGNORES if x not in have]
    if missing:
        ignore.write_text("\n".join(have + missing) + "\n", encoding="utf-8", newline="\n")

    attrs = t / ".gitattributes"
    have = attrs.read_text(encoding="utf-8").splitlines() if attrs.is_file() else []
    if [x for x in ATTRIBUTES if x not in have]:
        attrs.write_text("\n".join(have + [x for x in ATTRIBUTES if x not in have]) + "\n", encoding="utf-8", newline="\n")

    entry = (f"- **{a['adopted']}** H-1: Harness bootstrapped\n"
             f"  **Trigger:** [cause:planned] the harness was installed from intellirig; what its own files may "
             f"consist of is declared in `{paths['surface']}`\n")
    write_log(t / paths["harness_log"], "# Harness log\n\nOne entry per change to the harness itself: a gate, a hook, a "
              "setting, what its files may consist of. Newest first. Changes to the product go in the change log.\n\n", entry)
    if not (t / paths["change_log"]).is_file():
        write(t, paths["change_log"], "# Change log\n\nOne entry per release of the product, newest first. Each entry "
              "carries a `[cause:...]` annotation.\n")

    section = instruction_section(plan.config, a["python"])
    for name in sorted({INSTRUCTION_FILE[x] for x in a["agents"]} or {"AGENTS.md"}):
        if append_block(t / name, section):
            say(f"added the harness section to {name}")

    subprocess.run(["git", "-C", str(t), "config", "core.hooksPath", ".githooks"], check=True, stdin=subprocess.DEVNULL)
    for hook in ("pre-commit", "commit-msg"):
        subprocess.run(["git", "-C", str(t), "add", f".githooks/{hook}"], check=True, stdin=subprocess.DEVNULL)
        subprocess.run(["git", "-C", str(t), "update-index", "--chmod=+x", f".githooks/{hook}"], check=True,
                       stdin=subprocess.DEVNULL)
        try:
            (t / ".githooks" / hook).chmod(0o755)
        except OSError:
            pass

    for module in ("memory", "causal_graph", "registry"):
        code, out = run_tool(t, module, "--write")
        if code:
            say(f"FAILED {module} --write:\n{out}")
            return 1
    say("built the rule manifest, the causal graph and the registry")

    say(run_tool(t, "command")[1])
    code, verify = run_tool(t, "verify")
    record = [f"# Bootstrap record", "", f"- date: {utc_today()}",
              f"- source: intellirig @ {git(SOURCE, 'rev-parse', 'HEAD') or 'not a git checkout'}",
              f"- installed by: `python install.py` on {sys.platform}, Python {sys.version.split()[0]}", "",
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
    say("Installed. Next:")
    for i, step in enumerate(next_steps(a, t, paths), 1):
        say(f"  {i}. {step}")
    return 0


def next_steps(a: dict, t: Path, paths: dict) -> list[str]:
    py = a["python"]
    steps = ["Commit, so the gates run for the first time:  git add -A  then  git commit -m \"H-1: Bootstrap the harness\"",
             "The project now has a DRAFT constitution in rig/constitution.md. Present it to the person: it is the "
             "foundation the rules rest on, and its last section (what this project will never do) only they can write. "
             "They edit it, then ratify it themselves:  rig constitution --ratify --reason \"<why>\"",
             "Start a new agent session: hooks and servers are loaded when a session starts"]
    if "codex" in a["agents"]:
        steps.append("In Codex, review and trust the hook with /hooks, and register the servers at user level:  "
                     f"codex mcp add rig-graph -- {py} {t.as_posix()}/rig/tools/rig/graph_server.py")
    if a["plan_enforce"]:
        steps.append("Plans are required, as the person chose: it is already on (plan.enforce). The bootstrap commit "
                     "itself is exempt; from the next commit, a code change needs a plan they approved")
    else:
        steps.append("Left off by the person's choice: plans are not required. To turn it on later, set "
                     "\"plan\": {\"enforce\": true} in rig.config.json and commit that on its own")
    if not a["classify_documents"]:
        steps.append(f"Left off by the person's choice: documents are not classified. To turn it on later:  {py} "
                     "rig/tools/rig librarian --classify,  review the proposal, then set \"librarian\": {\"enforce\": true}")
    if a["dependency_scan"] != "off":
        steps.append(f"Dependencies are swept with {a['dependency_scan']}, as the person chose. After the first "
                     f"commit, run the first sweep and commit its record:  {py} rig/tools/rig sweep.  Every member uses this method; join "
                     "tells a member whose machine lacks it")
    elif "supply-chain" in a["packs"]:
        steps.append("Left off by the person's choice: dependencies are not swept. To turn it on later, set "
                     "sweep.method in rig/supply-chain.json, switch the sweep gate on in .githooks/fast-gates.txt, "
                     "and commit those on their own")
    steps.append("Optional, and only the person can do it: name the few rules that must never be lost, in "
                 "rig/records/recall-canaries.json as {\"canaries\": [\"<rule name>\", ...]}. Memory health then tests "
                 "each one on every run")
    steps.append("See the state of everything, and every choice that is off:  rig status")
    if a["classify_documents"]:
        steps.append(f"The person chose to classify documents. This one needs them: after the first commit run  {py} "
                     "rig/tools/rig librarian --classify,  have them review the class proposed for each document, apply "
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
    sys.path.insert(0, str(SOURCE))
    import preflight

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
        blockers.append("rig.config.json exists: a harness is already installed. Do not install over it. To bring it "
                        "up to this source, show the person:  python install.py --target <repository> --update --dry-run")
    if hooks_path and hooks_path != ".githooks":
        blockers.append(f"git core.hooksPath is already set to {hooks_path}")
    blockers += [f"a hook manager is present ({m})" for m in HOOK_MANAGERS if (target / m).exists()]
    blockers += [f"an existing git hook would stop running: .git/hooks/{n}" for n in live]
    if (target / ".githooks").exists():
        blockers.append("a .githooks folder already exists")

    py = preflight.python_command()[0]
    runners = scan_runners()
    on_machine = runners.found()
    lockfiles = sorted(r for r in rels if r.rsplit("/", 1)[-1] in
                       ("package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Pipfile.lock", "poetry.lock", "uv.lock",
                        "go.sum", "Cargo.lock", "Gemfile.lock", "composer.lock"))[:20]
    established = commits >= 20 and bool(langs)
    packs = ["supply-chain"] if dockerfiles else []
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
        "docs_folder": (target / "docs").is_dir(), "python_command": py,
    }
    suggested = {"owner_role": "owner", "work_unit": "phase", "agents": agents, "packs": packs,
                 "stack": sorted(stack), "python": py or "python", "plan_enforce": False, "classify_documents": False, "dependency_scan": "off"}
    questions = [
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
        {"key": "packs", "ask": "Do you build container images or want dependency checks at release? The supply-chain "
         "pack pins its scanners and stops a release on a fixable serious finding.", "choices": list(PACKS),
         "default": packs, "found": f"{len(dockerfiles)} Dockerfile(s)" if dockerfiles else "no Dockerfile"},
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
                "Ask the questions without a kind as written, in one batch, offering each default. Skip a question "
                "only when the person already answered it.",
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
    """Put the bootstrap skill where each agent looks for a person's own
    skills, with this source's location written in."""
    home = home or Path.home()
    text = (SOURCE / "skills" / SKILL / "SKILL.md").read_text(encoding="utf-8").replace("{SOURCE}", SOURCE.as_posix())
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
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--target", help="the repository to install into")
    ap.add_argument("--inspect", action="store_true", help="print what the repository holds and what to ask, as JSON")
    ap.add_argument("--install-skill", action="store_true", help="add the bootstrap skill to this machine's agents")
    ap.add_argument("--answers", help="a JSON file of answers; omit for the defaults")
    ap.add_argument("--dry-run", action="store_true", help="print the plan and write nothing")
    ap.add_argument("--update", action="store_true",
                    help="bring an installed harness up to this source, keeping everything the project decided")
    a = ap.parse_args(argv)
    try:
        import yaml                                       # noqa: F401
    except ImportError:
        print("install: PyYAML is missing. Run `python preflight.py` and install what it names.")
        return 1
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    if a.install_skill:
        return install_skill()
    if not a.target:
        print("install: --target is required")
        return 1
    target = Path(a.target).resolve()
    if a.inspect:
        if not target.is_dir():
            print(f"install: {target} is not a directory")
            return 1
        print(json.dumps(inspect(target), indent=1))
        return 0
    try:
        if not target.is_dir():
            raise InstallError(f"{target} is not a directory")
        if target == SOURCE or SOURCE in target.parents:
            raise InstallError("the target is the intellirig source itself; point --target at the person's "
                               "repository. This repository runs its own harness from core/: see CONTRIBUTING.md")
        if a.update:
            import update
            return update.main(target, a.dry_run)
        plan = Plan(target, load_answers(Path(a.answers) if a.answers else None))
    except (InstallError, OSError, json.JSONDecodeError) as e:
        print(f"install: {e}")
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
