# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Would this harness work on this machine: every check printed with its verdict.

The last step of bootstrap, and the first thing to run on a fresh clone. It
turns "did I miss a piece" into an exit code. It reads and reports; it never
repairs, because a verifier that fixes what it finds hides what was broken.

    python -m intellirig.verify
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from . import config as rig_config
from . import gates as rig_gates
from . import rules as rig_rules

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool",
    "summary": "would the harness work here: every check printed with its verdict",
}


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def tools_path(root: Path) -> str:
    """The module path a harness command runs with: the installed tools, then whatever was set."""
    here = Path(__file__).resolve().parents[1]
    return os.pathsep.join(x for x in (str(here), os.environ.get("PYTHONPATH", "")) if x)


# Where Claude Code reads the settings an administrator manages, per platform; RIG_MANAGED_SETTINGS names another.
MANAGED_SETTINGS = {"win32": r"C:\Program Files\ClaudeCode\managed-settings.json",
                    "darwin": "/Library/Application Support/ClaudeCode/managed-settings.json"}


def managed_hooks_only() -> str | None:
    """The managed settings file that locks out project hooks (`allowManagedHooksOnly`), or None (H-20, 15.6)."""
    path = Path(os.environ.get("RIG_MANAGED_SETTINGS")
                or MANAGED_SETTINGS.get(sys.platform, "/etc/claude-code/managed-settings.json"))
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return str(path) if isinstance(doc, dict) and doc.get("allowManagedHooksOnly") is True else None


def checks(root: Path, cfg: dict, harness: bool = False) -> list[tuple[str, str, str]]:
    """(verdict, check, detail) rows; verdict is ok | MISSING | advisory. With `harness` (the harness level of a
    commit, H-17), what this machine lacks of the project's own requirements is advisory: the commit is judged on
    the harness, and the machine was told at `rig join`; the gate that needs the tool refuses the work that needs it."""
    rows: list[tuple[str, str, str]] = []

    def row(ok: bool, name: str, detail: str = "", advisory: bool = False) -> None:
        rows.append(("ok" if ok else ("advisory" if advisory else "MISSING"), name, detail))

    row(bool(_git(root, "rev-parse", "--git-dir")), "git repository")
    manifest = root / cfg["paths"]["gates_manifest"]
    hooks_dir = manifest.parent
    hooks_path = _git(root, "config", "core.hooksPath")
    if os.environ.get("RIG_CI") == "1":
        # H-20, decision 12: judged on the server, commit by commit; a clone's hooks are not part of that.
        rows.append(("ok", "judged by rig gates --ci: this clone's git hooks are not part of the judgement", ""))
    elif cfg["registry"]["tools_dir"]:                      # the harness code is in this tree: its hooks are too
        row(bool(hooks_path) and (root / hooks_path).resolve() == hooks_dir.resolve(),
            "core.hooksPath points at the hooks directory",
            f"set it: git config core.hooksPath {hooks_dir.relative_to(root).as_posix()}")
        row((hooks_dir / "pre-commit").is_file(), "pre-commit hook present")
    else:                                                 # installed as a package: rig join writes git's own hooks
        from . import githooks
        where = _git(root, "config", "--show-origin", "--get", "core.hooksPath").split("\t", 1)[0]
        row(not hooks_path, "core.hooksPath is not set, so git runs the hooks rig join wrote",
            f"it is {hooks_path!r}, set in {where or 'git config'}: git runs those hooks, not rig join's. "
            "Unset it there (rig join clears one in this clone's config)")
        d = githooks.hooks_dir(root)
        row(all(githooks.is_ours(d / n) for n in githooks.HOOKS), "the git hooks rig join writes are present",
            "run: rig join")
    managed = managed_hooks_only()
    if managed:
        row(False, "the agent's managed settings let the project's hooks run",
            f"{managed} sets allowManagedHooksOnly: Claude Code runs no project hook, so the session guard is off "
            "here; the commit hooks and the check on the server still judge the work", advisory=True)
    row(manifest.is_file(), "gates manifest present", str(manifest.relative_to(root)))

    for label, cmd in rig_gates.read_manifest(manifest):
        target = next((p for p in cmd[1:] if p.endswith((".py", ".sh", ".js", ".mjs"))), None)
        if target:
            row((root / target).is_file(), f"gate script exists: {label}")

    rules_dir = root / cfg["paths"]["rules"]
    try:
        files = rig_rules.load_all(rig_config.rule_folders(root, cfg)) if rules_dir.is_dir() else None
    except rig_rules.RuleError as e:
        files = None
        row(False, "rules parse", str(e))
    else:
        row(files is not None, "rules directory present", str(rules_dir.relative_to(root)))
    if files is not None:
        bad = [p for slug, m in files.items() for p in rig_rules.check(slug, m)]
        row(not bad, f"{len(files)} rules well formed", "; ".join(bad[:3]))

    from .memory import INLINE_START
    idx = cfg["memory"]["index"]
    row((root / idx).is_file(), "memory index present", f"{idx}: run rig regen")
    from . import personal
    mine = rig_config.personal(cfg)
    for name in (personal.LOCAL_INSTRUCTIONS,) if mine else ("CLAUDE.md", "AGENTS.md"):
        path = root / name
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        how = ("imports it" if f"@{idx}" in text.split() else
               "carries a copy rig regen keeps" if INLINE_START in text else None)
        row(how is not None, f"the memory index reaches the agent reading {name}" + (f": {name} {how}" if how else ""),
            f"{name} neither imports {idx} (an `@{idx}` line) nor carries its markers: run rig update", advisory=True)

    if mine:
        # H-20, decision 7: in personal mode the harness's files are excluded in this clone, and none is tracked.
        shown = [rel for rel in ("rig.config.json", cfg["paths"]["gates_manifest"], cfg["paths"]["surface"],
                                 personal.LOCAL_SETTINGS, personal.LOCAL_INSTRUCTIONS)
                 if (root / rel).exists() and not _ignored(root, rel)]
        held = [rel for rel in ("rig.config.json", "rig", personal.LOCAL_SETTINGS, personal.LOCAL_INSTRUCTIONS)
                if personal.tracked(root, rel)]
        row(not shown and not held, "the harness's files are excluded in this clone and none is tracked",
            "; ".join([f"{r} is not excluded (rig init writes the block in .git/info/exclude)" for r in shown[:3]]
                      + [f"{r} is tracked by git" for r in held[:3]]))
    else:
        lost = ignored_shared_files(root, cfg)
        row(not lost, "the harness's shared files are not gitignored",
            "; ".join(f"{path} is ignored by {rule}" for path, rule in lost[:3])
            + ": a clone would not get it, and a teammate's gates or guard would be missing or fail")

    for need in rig_config.machine_checks(cfg):
        cmd = rig_gates.as_argv(need["check"])
        try:
            r = rig_gates._run(cmd, root, detached=True, extra={"PYTHONPATH": tools_path(root)})
            met, said = r.returncode == 0, (r.stdout or r.stderr or "").strip().splitlines()
        except OSError as e:
            # H-39, decision 1: a program that cannot be started is a requirement this machine does not meet, the
            # same row as a check that ran and failed, and never a traceback where the install hint should be.
            met, said = False, [f"`{cmd[0] if cmd else need['check']}` could not be started ({e.strerror or e})"]
        row(met, f"this machine has what the project requires: {need['name']}",
            " ".join(x for x in (said[-1] if said else "", need.get("install", "")) if x), advisory=harness)

    log = root / cfg["paths"]["run_log"]
    ignored = subprocess.run(["git", "check-ignore", "-q", str(log)], cwd=root, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL).returncode == 0
    row(ignored, "run log is gitignored",
        f"add {log.relative_to(root).as_posix()} to .gitignore", advisory=True)
    row(bool(cfg["grammar"]["adopted"]), "causal grammar adopted",
        "grammar.adopted is null: annotations are parsed but never required", advisory=True)
    row(bool(cfg["compiler"]["promotion_adopted"]), "promotion gate adopted",
        "compiler.promotion_adopted is null: due rules are reported, never failed", advisory=True)
    row(bool(_git(root, "remote")), "git remote configured",
        "no remote: this machine holds the only copy of the record", advisory=True)
    # H-17, decision 11: a code-graph server is optional; say so when there is none, so its absence is a fact.
    row(bool(cfg["code_graph"]["files"]), "code-graph server declared",
        "no code-graph server is declared (config code_graph): nothing checks a code index against the tree",
        advisory=True)
    # H-30, decision 12: an update not yet settled, and the work it set aside, are named where a person looks.
    from . import update_journal
    try:
        doc = update_journal.load(root)
    except update_journal.JournalError:
        doc = None
    # A committed update with no work set aside is done; the next `rig update` removes its journal.
    done = doc is not None and not doc.get("stash") and doc.get("head") != update_journal.head(root)
    if doc is not None and not done:
        row(False, "an update is settled",
            (f"work was set aside by the update to {doc.get('to')} (stash {str(doc['stash'])[:12]}); "
             if doc.get("stash") else f"the update to {doc.get('to')} is not settled; ")
            + f"next: {update_journal.pending_step(doc, root)}", advisory=True)
    rows += workflow_rows(root)
    return rows


# How the CI workflow `rig init` writes names the branch it runs on for a push (`workflow.py`, `branches: [...]`).
_PUSH_BRANCHES = re.compile(r"^\s*push:\s*\n\s*branches:\s*\[([^\]]*)\]", re.M)
# The install line a setup section names: `uv tool install intellirig==<v> --find-links <folder>` (`init.install_line`).
_WHEEL_FOLDER = re.compile(r"uv tool install intellirig\S*\s+--find-links[ =](\S+?)[`'\"\s)]")


def workflow_rows(root: Path) -> list[tuple[str, str, str]]:
    """H-35, decision 12: two advisories about the committed workflow, never MISSING. The branch GitHub calls the
    default (`origin/HEAD`) is the one pushes are judged as landing on; a workflow that runs on another misses them.
    A setup that installs IntelliRig from a wheel folder on one machine while the workflow installs it from the
    index has two install sources, and a runner has only the second."""
    from . import workflow
    path = root / workflow.PATH
    if not path.is_file():
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    rows = []
    m = _PUSH_BRANCHES.search(text)
    on = [b.strip().strip("'\"") for b in m.group(1).split(",")] if m else []
    r = _git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    default = r.split("/", 1)[1] if r and "/" in r else ""
    if default and on and default not in on:
        rows.append(("advisory", "the workflow runs on the default branch",
                     f"origin/HEAD names {default}, and {workflow.PATH} runs on a push to {', '.join(on)}: set "
                     f"GitHub's default branch to the shared branch (Settings, General, Default branch)"))
    from .init import INSTRUCTION_FILE
    folders = {}
    for rel in sorted({*INSTRUCTION_FILE.values(), "README.md", "CONTRIBUTING.md"}):
        f = root / rel
        if f.is_file():
            for folder in _WHEEL_FOLDER.findall(f.read_text(encoding="utf-8", errors="replace") + "\n"):
                folders.setdefault(folder, rel)
    if folders and "find-links" not in text:
        folder, rel = next(iter(folders.items()))
        rows.append(("advisory", "the workflow installs IntelliRig from where the setup does",
                     f"{rel} installs IntelliRig from the wheel folder {folder}, and {workflow.PATH} from the "
                     "package index, which a runner reaches and that folder it does not"))
    return rows


def _ignored(root: Path, rel: str) -> bool:
    return subprocess.run(["git", "check-ignore", "-q", "--no-index", "--", rel], cwd=root, stderr=subprocess.DEVNULL,
                          stdout=subprocess.DEVNULL, stdin=subprocess.DEVNULL).returncode == 0


def ignored_shared_files(root: Path, cfg: dict) -> list[tuple[str, str]]:
    """[(path, the ignore rule responsible)] for harness files a clone must receive and git would not carry.

    The gates, the tools, the configuration and each agent's guard are shared by being committed. A file
    of theirs that an ignore rule catches works on this machine and is silently absent everywhere else."""
    import glob as _glob
    paths = {cfg["paths"]["gates_manifest"], cfg["paths"]["surface"], "rig.config.json", cfg["registry"]["guard_rules"]}
    if cfg["registry"]["tools_dir"]:                      # the hooks are in the tree only when the code is
        paths.add(cfg["paths"]["gates_manifest"].rsplit("/", 1)[0] + "/pre-commit" if "/" in cfg["paths"]["gates_manifest"] else "pre-commit")
    for pattern in cfg["registry"]["scope"]:
        paths |= {Path(p).relative_to(root).as_posix() for p in _glob.glob(str(root / pattern))}
    try:
        declared = json.loads((root / cfg["paths"]["surface"]).read_text(encoding="utf-8"))
        paths |= {p for p in declared.get("settings_files", {}) if ".local." not in p}
    except (OSError, ValueError):
        pass
    present = sorted(p for p in paths if (root / p).is_file())
    if not present:
        return []
    r = subprocess.run(["git", "check-ignore", "-v", "--no-index", "--", *present], cwd=root, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    out = []
    for line in r.stdout.splitlines():
        rule, _, path = line.partition("\t")
        source, lineno, pattern = (rule.split(":", 2) + ["", ""])[:3]
        if not pattern.startswith("!"):
            out.append((path.strip().strip('"'), f"`{pattern}` ({source or 'an ignore file'} line {lineno})"))
    return out


def main() -> int:
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"MISSING   config: {e}")
        return 1
    rows = checks(root, cfg, harness="--harness" in sys.argv[1:])
    for verdict, name, detail in rows:
        print(f"{verdict:<9} {name}" + (f"  ({detail})" if detail and verdict != "ok" else ""))
    missing = sum(1 for v, _, _ in rows if v == "MISSING")
    print(f"{missing} missing, {sum(1 for v, _, _ in rows if v == 'advisory')} advisory")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
