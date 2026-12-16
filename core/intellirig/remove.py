# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""`rig remove`: take IntelliRig out of a project, leaving a clean state (H-20, decision 13).

It is the only way a removal passes (owner, 2026-12-07: "rig command for removal should be only way to remove it from
project"), and it is the person's: the session guard refuses it from an agent, like ratifying.

**Personal mode.** Everything the install and `rig join` wrote goes: the git hooks, the server registrations, the
guard's entries in `.claude/settings.local.json` (the person's other keys kept), the harness section of
`CLAUDE.local.md` (the file, when nothing else is in it), the blocks in `.git/info/exclude` and `.git/info/attributes`,
`rig/` and `rig.config.json`. The records go with them, so it refuses unless given `--keep-records <folder>` (a copy
outside the clone, made first) or `--discard-records`. Afterwards `git status` is clean and every tracked file is as
it was before the install.

**Project mode.** On a new branch the person names, the machinery goes: the guard's entries in the agents' settings,
the harness section of the instruction files, the requirement wherever `rig init` put it, IntelliRig's lines in
`.gitignore` and `.gitattributes`, the CI workflow, the gates manifest, `rig.config.json` and `rig/`. What the project
produced stays, as its record (Article 18): the change log and harness log, the plans, the decisions, the scorecards,
the test-run log, the constitution and the project's own rules. `--all` removes those too, all but the harness log,
which carries the removal entry the removal commit needs. It writes that entry, commits nothing and shows what
changed. This clone's hooks stay until that commit is made, so it is judged here as well as in CI; `rig leave`
afterwards takes them out.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import config as rig_config, personal, workflow

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "summary": "take IntelliRig out: personal mode in this clone, project mode on a branch for the team; "
               "the person's command, never an agent's",
}

# The words of the harness-log entry a removal commit carries; the removal gate looks for them.
ENTRY_TITLE = "Harness removed with rig remove"
AGENT_SETTINGS = (".claude/settings.json", ".codex/hooks.json", ".cursor/hooks.json")
# The .gitignore line only IntelliRig writes. The others it writes (__pycache__/, .mcp.json, .cursor/mcp.json) are
# lines a team keeps for its own reasons, and are left.
OWN_IGNORES = ("rig/reports/",)


def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def _rmtree(path: Path) -> None:
    def retry(func, p, _exc):                  # a read-only file (git's objects on Windows) is made writable once
        import os
        import stat
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.is_dir():
        shutil.rmtree(path, onerror=retry)
    elif path.exists():
        path.unlink()


# ------------------------------------------------------------------ what each file loses

def strip_instructions(path: Path) -> bool:
    """Take every block IntelliRig wrote out of an instruction file: its section, the development setup, and the
    copied memory index. The rest is the project's. The file goes when nothing else is in it."""
    from .init import MARK, SETUP_MARK, swap_marked
    from .memory import INLINE_END, INLINE_START
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    new = text
    for mark in (MARK, SETUP_MARK):
        if mark in new:
            new = swap_marked(new, mark, "")
    if INLINE_START in new and INLINE_END in new:
        s, e = new.index(INLINE_START), new.index(INLINE_END) + len(INLINE_END)
        new = new[:s] + new[e:]
    if new == text:
        return False
    new = re.sub(r"\n{3,}", "\n\n", new).strip("\n")
    if new.strip():
        path.write_text(new + "\n", encoding="utf-8", newline="\n")
    else:
        path.unlink()
    return True


def without_requirement(root: Path) -> list[tuple[str, str | None]]:
    """(file, its new text, or None to delete it) taking IntelliRig's requirement out wherever `rig init` put it."""
    from .init import SETUP_MARK, swap_marked
    out: list[tuple[str, str | None]] = []
    py = root / "pyproject.toml"
    if py.is_file():
        text = py.read_text(encoding="utf-8")
        new = re.sub(r'\s*"intellirig\b[^"]*"\s*,?', "", text)
        new = re.sub(r",\s*\]", "]", new)
        new = re.sub(r"^\s*harness\s*=\s*\[\s*\]\s*\n?", "", new, flags=re.M)
        new = re.sub(r"^\[dependency-groups\]\s*\n(?=\s*(?:\[|\Z))", "", new, flags=re.M)
        new = re.sub(r"\n{3,}", "\n\n", new).rstrip("\n") + "\n"
        if new != text:
            out.append(("pyproject.toml", new))
    for rd in sorted(root.glob("requirements*.txt")):
        lines = rd.read_text(encoding="utf-8").splitlines()
        kept = [ln for ln in lines if not re.match(r"\s*intellirig\b", ln)]
        if kept != lines:
            out.append((rd.name, "\n".join(kept) + "\n" if kept else None))
    for rel in ("mise.toml", ".mise.toml"):
        p = root / rel
        if p.is_file():
            text = p.read_text(encoding="utf-8")
            new = re.sub(r'^"pypi:intellirig"\s*=.*\n?', "", text, flags=re.M)
            new = re.sub(r"^\[tools\]\s*\n(?=\s*(?:\[|\Z))", "", new, flags=re.M)
            if new != text:
                out.append((rel, new if new.strip() else None))
    for rel in ("CONTRIBUTING.md", "README.md"):
        p = root / rel
        if p.is_file() and SETUP_MARK in p.read_text(encoding="utf-8"):
            text = p.read_text(encoding="utf-8")
            new = re.sub(r"\n{3,}", "\n\n", swap_marked(text, SETUP_MARK, "")).rstrip("\n") + "\n"
            out.append((rel, new if new.strip() else None))
    return out


def _drop_lines(path: Path, drop) -> bool:
    if not path.is_file():
        return False
    lines = path.read_text(encoding="utf-8").splitlines()
    kept = [ln for ln in lines if not drop(ln)]
    if kept == lines:
        return False
    if kept:
        path.write_text("\n".join(kept) + "\n", encoding="utf-8", newline="\n")
    else:
        path.unlink()
    return True


# ------------------------------------------------------------------ personal mode

def remove_personal(root: Path, cfg: dict, keep: str | None, discard: bool, say=print) -> int:
    if not keep and not discard:
        say("rig remove: the records of your personal setup (rules, strikes, plans, logs) live only in this clone, "
            "and removing it deletes them. Say what to do with them:\n"
            "  rig remove --keep-records <folder>   copy rig/ and rig.config.json to a folder outside the clone first\n"
            "  rig remove --discard-records        delete them with the setup\n"
            "Nothing was removed.")
        return 1
    if keep:
        dest = Path(keep).expanduser().resolve()
        try:
            dest.relative_to(root.resolve())
            say(f"rig remove: {dest} is inside this clone, and would go with it: name a folder outside. "
                "Nothing was removed.")
            return 1
        except ValueError:
            pass
        if dest.exists() and any(dest.iterdir()):
            say(f"rig remove: {dest} is not empty: name a new or empty folder. Nothing was removed.")
            return 1
        dest.mkdir(parents=True, exist_ok=True)
        if (root / "rig").is_dir():
            shutil.copytree(root / "rig", dest / "rig")
        shutil.copy2(root / "rig.config.json", dest / "rig.config.json")
        say(f"copied rig/ and rig.config.json to {dest}")

    from .join import leave
    leave(root, cfg, say=say)
    if personal.unmerge_settings(root):
        say(f"took the session guard out of {personal.LOCAL_SETTINGS}")
    if strip_instructions(root / personal.LOCAL_INSTRUCTIONS):
        say(f"took the harness section out of {personal.LOCAL_INSTRUCTIONS}")
    for name in ("exclude", "attributes"):
        if personal.remove_block(personal.info_file(root, name)):
            say(f"took IntelliRig's block out of .git/info/{name}")
    _rmtree(root / "rig")
    (root / "rig.config.json").unlink(missing_ok=True)
    say("removed rig/ and rig.config.json")
    _, status = _git(root, "status", "--porcelain")
    say("")
    say("IntelliRig is removed from this clone. git status: " + ("clean" if not status else "\n" + status))
    say("To uninstall the command too, once no other project of yours uses it:  uv tool uninstall intellirig")
    return 0


# ------------------------------------------------------------------ project mode

def kept_paths(cfg: dict) -> list[str]:
    """What the project produced, kept as its record (Article 18)."""
    p = cfg["paths"]
    out = [p["change_log"], p["harness_log"], p["plans"], p["decisions"], p["scorecards"], p["constitution"],
           p["constitution_ratifications"], p["rules"]]
    if p.get("test_runs"):
        out.append(p["test_runs"])
    if p.get("sessions"):
        out.append(p["sessions"])                         # H-26: the record of which model did the work
    if p["plans"].startswith("rig/"):
        out.append(rig_config.PERSONAL_AUDITS)            # a promoted setup keeps its audits beside its plans
    return out


def _under(rel: str, keep: list[str]) -> bool:
    return any(rel == k or rel.startswith(k.rstrip("/") + "/") for k in keep)


def remove_project(root: Path, cfg: dict, branch: str, everything: bool, say=print) -> int:
    from . import units
    from .init import INSTRUCTION_FILE, write_log, utc_today
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", branch) or branch.startswith("-"):
        say(f"rig remove: '{branch}' is not a branch name remove accepts")
        return 1
    if _git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")[0] == 0:
        say(f"rig remove: the branch '{branch}' already exists: name a new one")
        return 1
    p = cfg["paths"]
    unit = units.next_numbers(root, cfg)["next_harness"]
    code, out = _git(root, "switch", "-c", branch)
    if code:
        say(f"rig remove: could not make the branch '{branch}': {out}")
        return 1
    say(f"on the new branch {branch}")
    changed: list[str] = []

    for rel in AGENT_SETTINGS:
        if personal.unmerge_settings(root, rel):
            changed.append(rel)
            say(f"took the session guard out of {rel}")
    for name in sorted({*INSTRUCTION_FILE.values()}):
        if strip_instructions(root / name):
            changed.append(name)
            say(f"took the harness section out of {name}")
    for rel, text in without_requirement(root):
        if text is None:
            (root / rel).unlink()
        else:
            (root / rel).write_text(text, encoding="utf-8", newline="\n")
        changed.append(rel)
        say(f"took the IntelliRig requirement out of {rel}")
    manifest = p["gates_manifest"]
    if _drop_lines(root / ".gitignore", lambda ln: ln.strip() in OWN_IGNORES):
        changed.append(".gitignore")
    if _drop_lines(root / ".gitattributes", lambda ln: ln.split()[:1] in ([manifest], [".githooks/fast-gates.txt"])):
        changed.append(".gitattributes")
    for rel in (workflow.PATH, manifest):
        if (root / rel).exists():
            (root / rel).unlink()
            changed.append(rel)
    hooks_dir = root / manifest.rsplit("/", 1)[0] if "/" in manifest else None
    if hooks_dir and hooks_dir.is_dir() and not any(hooks_dir.iterdir()) and hooks_dir.name != "rig":
        hooks_dir.rmdir()

    keep = [] if everything else kept_paths(cfg)
    keep.append(p["harness_log"])                          # the removal entry the commit needs is written there
    rig = root / "rig"
    if rig.is_dir():
        for f in sorted(rig.rglob("*")):
            rel = f.relative_to(root).as_posix()
            if f.is_file() and not _under(rel, keep):
                f.unlink()
        for d in sorted((d for d in rig.rglob("*") if d.is_dir()), key=lambda d: -len(d.parts)):
            if not any(d.iterdir()):
                d.rmdir()
        if not any(rig.iterdir()):
            rig.rmdir()
    if everything:
        for rel in kept_paths(cfg):
            if rel != p["harness_log"] and not rel.startswith("rig/"):
                _rmtree(root / rel)
    (root / "rig.config.json").unlink(missing_ok=True)
    changed += ["rig.config.json", "rig/"]

    what = ("everything IntelliRig wrote, and what the project produced with it but this log"
            if everything else "the machinery; what the project produced with it stays as its record")
    entry = (f"- **{utc_today()}** {unit}: {ENTRY_TITLE}\n"
             f"  **Trigger:** [cause:planned] the team removes IntelliRig with `rig remove` ({what}); changed: "
             + ", ".join(f"`{n}`" for n in dict.fromkeys(changed)) + "\n")
    write_log(root / p["harness_log"], "# Harness log\n\n", entry)
    say(f"added the harness-log entry {unit}")

    # This clone's hooks stay until the commit is made, so the removal commit is judged here as well as in CI;
    # afterwards they find no harness, let commits through, and say to run `rig leave`.
    _, status = _git(root, "status", "--short", "--untracked-files=all")
    say("")
    say("What changed (nothing is committed):")
    say(status or "(nothing)")
    say("")
    say("Next:")
    for i, step in enumerate([
        f"Read what changed above, stage those files by name (git status lists them; not git add -A, which would "
        f"stage your own work too) and commit them on this branch with the unit {unit} in the subject; push it and "
        "open a pull request",
        "While the intellirig check is required on the default branch, the pull request cannot merge until an "
        "administrator lifts that requirement: removing it is the team's act, on the record",
        "Then, in this clone, run  rig leave  to take out its git hooks and server entries",
        "After the merge, each member pulls; their hooks then let commits through and say to run  rig leave",
        "To uninstall the command, once no other project uses it:  uv tool uninstall intellirig",
    ], 1):
        say(f"  {i}. {step}")
    return 0


# ------------------------------------------------------------------ the removal gate

def staged_removal(root: Path) -> bool:
    """Does the staged commit delete the committed rig.config.json?"""
    code, out = _git(root, "diff", "--cached", "--name-status")
    return code == 0 and any(ln == "D\trig.config.json" for ln in out.splitlines())


def removal_problems(root: Path, cfg: dict) -> list[str]:
    """A commit that deletes `rig.config.json` passes only as the complete removal `rig remove` makes, with its
    harness-log entry (H-20, decision 13). What is left, or missing, is named."""
    if not staged_removal(root):
        return []
    staged = lambda rel: _git(root, "show", f":{rel}")                        # noqa: E731
    left = []
    for rel in AGENT_SETTINGS:
        c, text = staged(rel)
        if c == 0 and re.search(r"rig guard |rig_guard\.py", text):
            left.append(f"the session guard's entries in {rel}")
    from .init import INSTRUCTION_FILE, MARK
    for name in sorted({*INSTRUCTION_FILE.values()}):
        c, text = staged(name)
        if c == 0 and MARK in text:
            left.append(f"the harness section of {name}")
    for rel in (workflow.PATH, cfg["paths"]["gates_manifest"], cfg["paths"]["surface"]):
        if staged(rel)[0] == 0:
            left.append(rel)
    problems = [f"this commit removes rig.config.json but leaves {x}" for x in left]
    log = cfg["paths"]["harness_log"]
    _, diff = _git(root, "diff", "--cached", "--", log)
    if ENTRY_TITLE not in "\n".join(ln for ln in diff.splitlines() if ln.startswith("+")):
        problems.append(f"this commit removes rig.config.json without the removal entry in {log}")
    if problems:
        problems.append("a removal passes only as the one rig remove makes: run  rig remove --branch <name>")
    return problems


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig remove", description=__doc__.splitlines()[0])
    ap.add_argument("--keep-records", metavar="FOLDER", help="personal mode: copy the records outside the clone first")
    ap.add_argument("--discard-records", action="store_true", help="personal mode: delete the records with the setup")
    ap.add_argument("--branch", help="project mode: the new branch the removal is made on")
    ap.add_argument("--all", action="store_true", help="project mode: also remove what the project produced with it")
    args = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load(check_requires=False)
    except rig_config.ConfigError as e:
        print(f"rig remove: {e}. Where IntelliRig was already removed, `rig leave` takes out what is left in a clone")
        return 1
    if rig_config.personal(cfg):
        if args.branch or args.all:
            print("rig remove: this is a personal setup: --branch and --all are for a project's removal")
            return 2
        return remove_personal(root, cfg, args.keep_records, args.discard_records)
    if args.keep_records or args.discard_records:
        print("rig remove: --keep-records and --discard-records are for a personal setup; in project mode the "
              "records stay in the repository's history")
        return 2
    if not args.branch:
        print("rig remove: in project mode the removal is proposed to the team on a branch: rig remove --branch <name>")
        return 2
    return remove_project(root, cfg, args.branch, args.all)


if __name__ == "__main__":
    sys.exit(main())
