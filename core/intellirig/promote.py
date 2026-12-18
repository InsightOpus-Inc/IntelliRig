# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""`rig promote --branch <name>`: turn a personal setup into a project one, for the team to review (H-20, decision 8).

On a new branch the person names, it takes the harness out of `.git/info/exclude` and moves what was the person's
own into the files the team shares: the guard and Stop hooks into `.claude/settings.json`, the instructions into
`CLAUDE.md`, the requirement where `rig init` would declare it (never a machine's wheel folder), IntelliRig's lines in
`.gitignore` and `.gitattributes`, and the CI workflow that makes it binding once merged. It sets `mode` to
`project` and turns the unit check on, and adds the harness-log entry the commit needs.

It commits nothing (decision 3): it shows what changed and stops. The rules, strikes and plans the person built up go
into that commit, as the evidence for the team's review.

The paths stay where personal mode put them, under `rig/`: the records already name them, and moving them would mean
rewriting records after the fact. They are written in `rig.config.json`, which every reader takes over the defaults.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import config as rig_config, personal, workflow

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "summary": "turn a personal setup into a project one on a new branch, for the team to review; commits nothing",
}


def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, (r.stdout + r.stderr).strip()


def _answers(root: Path) -> dict:
    """The answers the personal setup was made with, from its bootstrap record; what promote needs of them."""
    record = root / "rig" / "BOOTSTRAP-RECORD.md"
    found: dict = {}
    if record.is_file():
        m = re.search(r"## Answers\s+```json\s*(\{.*?\})\s*```", record.read_text(encoding="utf-8"), re.S)
        if m:
            try:
                found = json.loads(m.group(1))
            except ValueError:
                found = {}
    return {"agents": found.get("agents") or ["claude-code"], "packs": found.get("packs") or [],
            "mode": "project", "requirement": "auto", "find_links": None}


def refusal(root: Path, cfg: dict, branch: str) -> str | None:
    """Every reason promote cannot start, decided before its first write."""
    if not rig_config.personal(cfg):
        return "this setup is already in project mode: there is nothing to promote"
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", branch) or branch.startswith("-"):
        return f"'{branch}' is not a branch name promote accepts"
    code, _ = _git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}")
    if code == 0:
        return f"the branch '{branch}' already exists: name a new one"
    code, _ = _git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    if code != 0:
        return "this repository has no commit yet: promote proposes the harness on a branch of the team's history"
    return None


def promote(root: Path, branch: str, say=print) -> int:
    from . import init, units

    cfg = rig_config.merged(init.read_json(root / "rig.config.json"))
    why = refusal(root, cfg, branch)
    if why:
        say(f"rig promote: {why}")
        return 1
    a = _answers(root)
    how = init.ecosystem(root)
    edits = init.requirement_edits(root, how, None)     # never a machine's wheel folder (decision 8)

    code, out = _git(root, "switch", "-c", branch)
    if code:
        say(f"rig promote: could not make the branch '{branch}': {out}")
        return 1
    say(f"on the new branch {branch}")

    # The configuration: project mode, the unit check on, the paths kept where the records name them.
    raw = init.read_json(root / "rig.config.json")
    raw["mode"] = "project"
    raw.setdefault("commit_msg", {})["unit"] = True
    raw.setdefault("paths", {}).update({k: cfg["paths"][k] for k in rig_config.PERSONAL_PATHS})
    init.write(root, "rig.config.json", json.dumps(raw, indent=2) + "\n")
    cfg = rig_config.merged(raw)
    paths = cfg["paths"]

    # Git sees the harness again: out of the clone's exclude and attributes, into the team's files.
    personal.remove_block(personal.info_file(root, "exclude"))
    personal.remove_block(personal.info_file(root, "attributes"))
    ignore = root / ".gitignore"
    have = ignore.read_text(encoding="utf-8").splitlines() if ignore.is_file() else []
    if [x for x in init.IGNORES if x not in have]:
        ignore.write_text("\n".join(have + [x for x in init.IGNORES if x not in have]) + "\n", encoding="utf-8",
                          newline="\n")
    attrs = root / ".gitattributes"
    have = attrs.read_text(encoding="utf-8").splitlines() if attrs.is_file() else []
    line = f"{paths['gates_manifest']} text eol=lf"
    if line not in have:
        attrs.write_text("\n".join(have + [line]) + "\n", encoding="utf-8", newline="\n")
    say("took the harness out of .git/info/exclude; IntelliRig's lines are in .gitignore and .gitattributes")

    # The surface of project mode, with the workflow among the files that change only with a record.
    surface = workflow.declare(init.surface_for(a))
    init.write(root, paths["surface"], json.dumps(surface, indent=2) + "\n")
    workflow.write(root, how)
    say(f"wrote {workflow.PATH}: rig gates --ci on pull requests, reviews of them, merge groups and pushes, IntelliRig pinned")

    # The guard: out of the person's settings, into the shared ones, with the retention the person chose.
    if "claude-code" in a["agents"]:
        personal.unmerge_settings(root)
        init.merge_claude_settings(root, cfg["memory"].get("retention_days"))
        say("moved the session guard and the Stop hook into .claude/settings.json")

    # The instructions: out of CLAUDE.local.md, into the shared instruction files.
    personal.drop_section(root / personal.LOCAL_INSTRUCTIONS)
    setup = init.setup_block(how, None) if how != "readme" else ""
    for name in init.instruction_files(a):
        section = init.instruction_section(cfg, imports=name in init.IMPORTING)
        block = "" if name in init.IMPORTING else "\n" + init.index_block()
        path = root / name
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if init.MARK in text:
            new = init.swap_marked(text, init.MARK, section)
            path.write_text(new, encoding="utf-8", newline="\n")
        else:
            init.append_block(path, section + block + ("\n" + setup if setup else ""))
        say(f"wrote the harness section into {name}, after the team's text")
    for rel, text in edits:
        init.write_keeping_endings(root, rel, text)
        say(f"declared {init.requirement()} in {rel}")

    # The harness-log entry the commit needs: it names what the surface guards and the instruction files.
    unit = units.next_numbers(root, cfg)["next_harness"]
    named = [paths["surface"], workflow.PATH, ".claude/settings.json", *init.instruction_files(a),
             paths["gates_manifest"], ".gitignore", ".gitattributes", *[rel for rel, _ in edits]]
    entry = (f"- **{init.utc_today()}** {unit}: Harness proposed to the team: promoted from personal mode\n"
             f"  **Trigger:** [cause:planned] the personal setup was promoted with `rig promote`: the harness the "
             "member used in their own clone is proposed for the team's repository, with the rules, strikes and "
             "plans it built up; changed: " + ", ".join(f"`{n}`" for n in dict.fromkeys(named)) + "\n")
    init.write_log(root / paths["harness_log"], "# Harness log\n\n", entry)
    say(f"added the harness-log entry {unit}")

    for module in ("memory", "causal_graph", "registry"):
        code, out = init.run_tool(root, module, "--write")
        if code:
            say(f"FAILED {module} --write:\n{out}")
            return 1
    code, joined = init.run_tool(root, "join")
    say(joined)
    code, verify = init.run_tool(root, "verify")
    say(verify)
    if code:
        say("verify reports something missing: fix what it names before committing")
        return 1

    _, status = _git(root, "status", "--short", "--untracked-files=all")
    say("")
    say("What changed (nothing is committed):")
    say(status or "(nothing)")
    say("")
    say("A suggested CODEOWNERS block for the harness's files (not written: who maintains it is the team's to say):")
    say("")
    say(workflow.codeowners(cfg, surface))
    say("Next:")
    for i, step in enumerate([
        "Read what changed above. The rules, strikes and plans under rig/ are the evidence for the team's review",
        f"Stage it by name and commit it on this branch with the unit {unit} in the subject, then push and open "
        "a pull request",
        "After the merge, each member installs IntelliRig and runs  rig join",
        "For the check to bind, an administrator requires the intellirig check and a review on the default "
        "branch (BOOTSTRAP.md, the team section)",
    ], 1):
        say(f"  {i}. {step}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig promote", description=__doc__.splitlines()[0])
    ap.add_argument("--branch", required=True, help="the new branch the promotion is made on")
    args = ap.parse_args(argv)
    try:
        root = rig_config.find_root()
    except rig_config.ConfigError as e:
        print(f"rig promote: {e}")
        return 1
    return promote(root, args.branch)


if __name__ == "__main__":
    sys.exit(main())
