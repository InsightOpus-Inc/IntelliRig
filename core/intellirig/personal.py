# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Personal mode (H-20): one member's harness in their own clone, nothing of it committed.

A member of a team can use IntelliRig in the team's repository without
changing a file the team shares. Every file of the harness is under `rig/`,
with `rig.config.json`; those, the agent's per-person settings
(`.claude/settings.local.json`) and instructions (`CLAUDE.local.md`) are
listed in a marked block of `.git/info/exclude`, git's per-clone ignore file,
which no commit carries. IntelliRig's attributes go in `.git/info/attributes`.

The block is marked so `rig remove` takes out exactly what `rig init` put in,
and keeps every line that is the person's own.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1"],
    "summary": "personal mode: the per-clone exclude and attributes blocks, the local settings, and the gate that "
               "refuses a commit staging a harness file",
}

START = "# intellirig personal setup: written by rig init, taken out by rig remove"
END = "# end of the intellirig personal setup"
LOCAL_SETTINGS = ".claude/settings.local.json"
LOCAL_INSTRUCTIONS = "CLAUDE.local.md"
# What a personal setup writes in the tree, all of it excluded in this clone.
EXCLUDED = ("/rig/", "/rig.config.json", f"/{LOCAL_SETTINGS}", f"/{LOCAL_INSTRUCTIONS}")
MCP_FILE = ".mcp.json"
ATTRIBUTES = ("rig/fast-gates.txt text eol=lf",)


def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout.strip()


def info_file(root: Path, name: str) -> Path:
    """`.git/info/<name>` of this clone (a worktree shares its repository's)."""
    code, common = _git(root, "rev-parse", "--git-common-dir")
    base = Path(common) if code == 0 and common else Path(".git")
    return (base if base.is_absolute() else root / base) / "info" / name


def tracked(root: Path, rel: str) -> bool:
    """Does git track this path, in the index or at HEAD?"""
    return _git(root, "ls-files", "--error-unmatch", "--", rel)[0] == 0


def adopted(root: Path) -> bool:
    """Has the project adopted IntelliRig: `rig.config.json` committed at HEAD, or present in the tree?

    A personal setup is refused there (H-20, decision 12): it cannot be used to step out of an adopted rig."""
    return _git(root, "cat-file", "-e", "HEAD:rig.config.json")[0] == 0 or tracked(root, "rig.config.json")


def present(root: Path) -> bool:
    """Is IntelliRig set up here (H-20, decision 13): `rig.config.json` committed at HEAD, or present in the working
    tree? The hooks make the same test in shell. Where it is committed, deleting it in the working tree does not
    switch the gates off."""
    return (root / "rig.config.json").is_file() or adopted(root)


# Said by the hooks and the guard where IntelliRig is not set up: they let the commit or call through.
NOT_SET_UP = ("IntelliRig is not set up here (no rig.config.json committed or present), so this was let through. "
              "To take out what is left of it in this clone (git hooks, server entries):  rig leave")


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines() if path.is_file() else []


def block(path: Path) -> list[str]:
    """The lines of the marked block in a git info file, markers excluded; empty when there is none."""
    lines = _lines(path)
    if START not in lines or END not in lines:
        return []
    return lines[lines.index(START) + 1:lines.index(END)]


def write_block(path: Path, body: list[str]) -> None:
    """Put `body` in the file's marked block, replacing the block that is there. Every other line is kept."""
    lines = _lines(path)
    if START in lines and END in lines and lines.index(START) < lines.index(END):
        lines[lines.index(START):lines.index(END) + 1] = [START, *body, END]
    else:
        lines += [START, *body, END]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def remove_block(path: Path) -> bool:
    """Take the marked block out of the file; the person's own lines stay. True when there was one."""
    lines = _lines(path)
    if START not in lines or END not in lines:
        return False
    del lines[lines.index(START):lines.index(END) + 1]
    if lines:
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    else:
        path.unlink()
    return True


def exclusions(root: Path) -> list[str]:
    """What the exclude block lists: the harness's files, and `.mcp.json` when the project does not track one."""
    return [*EXCLUDED, *([f"/{MCP_FILE}"] if not tracked(root, MCP_FILE) else [])]


def exclude(root: Path) -> None:
    write_block(info_file(root, "exclude"), exclusions(root))
    write_block(info_file(root, "attributes"), list(ATTRIBUTES))


def surface(agents: list[str], ours_mcp: bool) -> dict:
    """What a personal setup's files may consist of: what the person owns, and nothing the team shares
    (H-20, decision 7). The team's `.claude/settings.json`, `.vscode/tasks.json` and folders are theirs."""
    from . import shipped
    out = json.loads(shipped.path("core/surface.personal.json").read_text(encoding="utf-8"))
    if "claude-code" in agents:
        frag = json.loads(shipped.path("adapters/claude-code/surface.personal.json").read_text(encoding="utf-8"))
        out["settings_files"].update(frag["settings_files"])
    if ours_mcp:
        out["mcp_files"] = {MCP_FILE: "mcpServers"}
    return out


def merge_guard_hooks(settings: dict, ours: dict) -> None:
    """The guard's hooks in a settings document, as the template `ours` registers them. Under an event the template
    names, an older guard group is replaced. Under an event it no longer names (`PreCompact`, which 0.20.0 to 0.22.0
    registered), the guard's own hooks are taken out, a hook of the project's own is kept, and the event goes when
    nothing is left (H-29, Amendment 1). One function for the team's settings and for a personal setup's, so an
    update leaves the same registration in both."""
    import re

    def guards(h) -> bool:
        return isinstance(h, dict) and bool(re.search(r"rig_guard\.py|rig guard ", str(h.get("command", ""))))

    hooks = settings.setdefault("hooks", {})
    for event in [e for e in hooks if e not in ours["hooks"]]:
        kept = []
        for g in hooks[event] or []:
            inner = g.get("hooks") if isinstance(g, dict) else None
            if isinstance(inner, list):                    # a group holding a list of hooks
                left = [h for h in inner if not guards(h)]
                if left:
                    kept.append(g if len(left) == len(inner) else {**g, "hooks": left})
            elif not guards(g):                            # the other layout: the hook itself, or what is no hook
                kept.append(g)
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    for event, mine in ours["hooks"].items():
        hooks[event] = [g for g in hooks.get(event) or []
                        if not any(guards(h) for h in (g or {}).get("hooks", []))] + mine


def merge_settings(root: Path, ours: dict, retention_days: int) -> None:
    """The guard and Stop hooks, and how long sessions are kept, in `.claude/settings.local.json`. The person's
    other keys are kept; an older guard entry is replaced."""
    path = root / LOCAL_SETTINGS
    settings = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    settings["cleanupPeriodDays"] = retention_days
    merge_guard_hooks(settings, ours)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8", newline="\n")


def unmerge_settings(root: Path, path_rel: str = LOCAL_SETTINGS) -> bool:
    """Take the guard's hooks and the retention IntelliRig set out of a settings file; the person's other keys
    stay. The file goes when nothing else is in it. True when it changed."""
    import re
    path = root / path_rel
    if not path.is_file():
        return False
    try:
        settings = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return False
    ours = lambda h: bool(re.search(r"rig_guard\.py|rig guard |intellirig", str((h or {}).get("command", ""))))  # noqa: E731
    changed = False
    hooks = settings.get("hooks") if isinstance(settings.get("hooks"), dict) else {}
    for event in list(hooks):
        kept = []
        for g in hooks[event] or []:
            inner = [h for h in (g or {}).get("hooks", []) if not ours(h)]
            if len(inner) != len((g or {}).get("hooks", [])):
                changed = True
            if inner:
                kept.append({**g, "hooks": inner})
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
            changed = True
    if "hooks" in settings and not hooks:
        del settings["hooks"]
    if "cleanupPeriodDays" in settings:
        del settings["cleanupPeriodDays"]
        changed = True
    if not changed:
        return False
    if settings:
        path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8", newline="\n")
    else:
        path.unlink()
    return True


def drop_section(path: Path) -> bool:
    """Take the harness's section out of an instruction file; the person's own text stays. The file goes when
    nothing else is in it. True when it changed."""
    from .init import MARK, swap_marked
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    if MARK not in text:
        return False
    rest = swap_marked(text, MARK, "").strip("\n")
    if rest.strip():
        path.write_text(rest + "\n", encoding="utf-8", newline="\n")
    else:
        path.unlink()
    return True


# What personal mode cannot do that project mode does (H-20, decision 7), said plainly wherever it matters.
WEAKER = (
    "the harness's own files have no history here, so an approval record or a log changed after the fact is not "
    "caught",
    "the history tools (scorecard, receipts, story, memory --replay, settlement) need the harness committed",
    "the records live only in this clone: deleting the clone deletes them, and git cannot undo a change to them",
)


def history_note(tool: str) -> str:
    """What a history tool says in personal mode, in place of an empty result."""
    return (f"rig {tool}: this is a personal setup, and {tool} reads the harness's history from git, which holds none "
            "of it here: nothing of the harness is committed. It works once the team adopts the harness "
            "(rig promote --branch <name>, then a pull request)")


def staged_harness(root: Path) -> list[str]:
    """The excluded harness files this commit stages (`git add -f` gets past an exclude)."""
    code, out = _git(root, "diff", "--cached", "--name-only")
    names = [n.strip() for n in out.splitlines() if n.strip()] if code == 0 else []
    patterns = [e.strip("/") for e in EXCLUDED]
    return [n for n in names if any(n == pat or n.startswith(pat.rstrip("/") + "/") for pat in patterns)]


def main(argv: list[str] | None = None) -> int:
    """`--check`: in personal mode, a commit that stages a harness file is refused (H-20, decision 7)."""
    import sys
    from . import config as rig_config
    argv = sys.argv[1:] if argv is None else argv
    if argv != ["--check"]:
        print("usage: python -m intellirig.personal --check")
        return 2
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"personal: {e}")
        return 1
    if not rig_config.personal(cfg):
        # Project mode: a commit that removes the harness passes only as the removal `rig remove` makes (H-20).
        # H-35, decision 10: so is a commit that sets or moves where `rig gates --ci` starts judging.
        from .remove import removal_problems
        from .ci import start_problems, start_staged
        problems = removal_problems(root, cfg)
        for p in problems:
            print(f"removal: {p}")
        start = start_problems(root, cfg)
        for p in start:
            print(f"starting point: {p}")
        if not problems and not start:
            # H-39: a commit that sets the starting point as it may is not told that none is set.
            if start_staged(root) is not None:
                print("starting point: the commit sets ci.judged_after as it may")
            else:
                print("personal: project mode: no file of a personal harness to check, no removal staged, and no "
                      "starting point set")
        return 1 if problems or start else 0
    staged = staged_harness(root)
    for n in staged:
        print(f"personal: {n} is a file of your personal harness, and this commit stages it. In personal mode nothing "
              "of the harness goes into the team's repository: unstage it (git restore --staged). To propose the "
              "harness to the team: rig promote --branch <name>")
    if not staged:
        print("personal: no file of the personal harness is staged")
    return 1 if staged else 0


if __name__ == "__main__":
    raise SystemExit(main())
