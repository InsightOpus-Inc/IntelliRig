# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The do-not-repeat lookup, written by a tool into the unit's audit record (H-18, decision 1).

A lookup pasted by hand covers the files the writer remembered. This one covers every file the unit changed:
every path changed in the commits since the last commit that changed a log, staged, changed in the working
tree, or untracked and not ignored. Each path is answered from the causal graph with its commits, and each rule
the answers surface gets a row in a rules-read table that a person answers.

    python -m intellirig.lookup --write <audit record>   # write or refresh the block
    python -m intellirig.lookup --check <audit record>   # what the block lacks

The block sits under the audit's `### Do-not-repeat lookup` heading, between two markers each alone on its line.
A marker quoted in prose is not one. A second `--write` replaces the block in place and keeps every answer
already written for a rule it still surfaces.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import causal_graph, config as rig_config, moves as rig_moves, rules as rig_rules

RIG = {
    "scope": "harness", "block": "causality", "role": "tool", "fires": ["on-demand"],
    "reads": ["change-log", "causal-graph", "rules"],
    "summary": "writes the do-not-repeat lookup over every file the unit changed into its audit record",
}

START = "<!-- lookup:auto:start -->"
END = "<!-- lookup:auto:end -->"
HEADING = "### Do-not-repeat lookup"
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
_BLOCK = re.compile(rf"^[ \t]*{re.escape(START)}[ \t]*$.*?^[ \t]*{re.escape(END)}[ \t]*$", re.M | re.S)
_RULE_LINE = re.compile(r"^\s+\[RULE \] ([A-Za-z0-9][\w.-]*)", re.M)
_ANSWER_ROW = re.compile(r"^\s*\|\s*`?([A-Za-z0-9][\w.-]*)`?\s*\|(.*)\|\s*$")
_PATH_LINE = re.compile(r"^(\S+?)(?: \([^)]*\))?:(?: |$)")
_PLACEHOLDER = re.compile(r"^(?:|-+|\?+|todo|tbd|n/?a|<[^>]*>|\\<[^>]*>)$", re.I)


def _git(root: Path, *args: str) -> tuple[int, str]:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.returncode, r.stdout


def base(root: Path, cfg: dict) -> str | None:
    """The last commit that changed a log: the unit's work is everything after it. None: no such commit."""
    logs = [cfg["paths"]["change_log"], cfg["paths"]["harness_log"]]
    code, out = _git(root, "log", "-1", "--format=%H", "--", *logs)
    return (out.strip() or None) if code == 0 else None


def changed_paths(root: Path, cfg: dict) -> list[tuple[str, str]]:
    """[(path, tag)] of every file the unit changed. A tag is '', 'created', 'deleted', 'untracked' or
    'moved from <path>'. Committed, staged and working-tree changes are one diff from the base to the tree."""
    since = base(root, cfg) or EMPTY_TREE
    out: dict[str, str] = {}
    code, text = _git(root, "diff", "-M", "--name-status", since)
    if code != 0:
        raise RuntimeError(f"git diff against {since[:12]} failed: the unit's paths cannot be listed")
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status = parts[0][:1]
        if status == "R" and len(parts) == 3:
            out[causal_graph.norm(parts[2])] = f"moved from {causal_graph.norm(parts[1])}"
        elif status == "A":
            out[causal_graph.norm(parts[1])] = "created"
        elif status == "D":
            out[causal_graph.norm(parts[1])] = "deleted"
        else:
            out[causal_graph.norm(parts[-1])] = ""
    code, text = _git(root, "ls-files", "--others", "--exclude-standard")
    if code != 0:
        raise RuntimeError("git ls-files failed: the untracked paths cannot be listed")
    for p in text.splitlines():
        if p.strip():
            out.setdefault(causal_graph.norm(p.strip()), "untracked")
    return sorted(out.items())


def answers(text: str) -> dict[str, str]:
    """{rule: answer} from the rules-read table inside the block, empty when there is no block."""
    m = _BLOCK.search(text)
    out: dict[str, str] = {}
    for line in (m.group(0) if m else "").splitlines():
        row = _ANSWER_ROW.match(line)
        if row and row.group(1) != "rule":
            out[row.group(1)] = row.group(2).strip()
    return out


def answered(answer: str | None) -> bool:
    return answer is not None and not _PLACEHOLDER.match(answer.strip())


def lines_for(full: dict, paths: list[tuple[str, str]]) -> list[str]:
    """The graph's answer for each path, its tag after the path. A moved path is asked under both names."""
    out: list[str] = []
    for path, tag in paths:
        lines = causal_graph.query_files(full, [path])
        if tag.startswith("moved from "):
            old = causal_graph.query_files(full, [tag.removeprefix("moved from ")])
            if ": none (" not in old[0]:
                lines += ["  " + ln for ln in old]   # its history under the old name, indented under the new
        if tag:
            lines[0] = lines[0].replace(f"{path}:", f"{path} ({tag}):", 1)
        out += lines
    return out


def block(full: dict, paths: list[tuple[str, str]], kept: dict[str, str], since: str | None, now: str) -> str:
    lines = lines_for(full, paths)
    rules = list(dict.fromkeys(_RULE_LINE.findall("\n".join(lines))))
    head = (f"Written by `rig lookup --write` at {now}, over {len(paths)} paths changed since "
            + (f"`{since[:12]}`, the last commit that changed a log." if since else "the first commit."))
    table = ["| rule | applied how |", "|---|---|"]
    table += [f"| `{r}` | {kept.get(r, '')} |" for r in rules]
    if not rules:
        table.append("| none surfaced | |")
    return "\n".join([START, head, "", "```", *lines, "```", "",
                      "Each rule the lookup named, and what it changed about the approach:", "",
                      *table, END])


def write(root: Path, cfg: dict, audit: Path, now: str | None = None) -> str:
    """Write or refresh the block in `audit`. Returns a summary line."""
    text = audit.read_text(encoding="utf-8")
    full = causal_graph.with_commits(causal_graph.build(root, cfg), root, cfg)
    paths = changed_paths(root, cfg)
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    new = block(full, paths, answers(text), base(root, cfg), now)
    m = _BLOCK.search(text)
    if m:
        text = text[:m.start()] + new + text[m.end():]
    else:
        h = re.search(rf"^{re.escape(HEADING)}\b.*$", text, re.M)
        if h:
            text = text[:h.end()] + "\n\n" + new + "\n" + text[h.end():]
        else:
            text = text.rstrip("\n") + f"\n\n{HEADING}\n\n{new}\n"
    audit.write_text(text, encoding="utf-8", newline="\n")
    surfaced = len(answers(text))
    return f"wrote the lookup into {audit.as_posix()}: {len(paths)} paths, {surfaced} rules to answer"


def covered(text: str) -> set[str]:
    """The paths the block answers: the unindented path lines inside its code fence."""
    m = _BLOCK.search(text)
    if not m:
        return set()
    out, fenced = set(), False
    for line in m.group(0).splitlines():
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced and line and not line[0].isspace():
            p = _PATH_LINE.match(line)
            if p:
                out.add(p.group(1))
    return out


def problems(text: str, paths: list[str], moves: dict[str, str] | None = None) -> list[str]:
    """What the block in `text` lacks for `paths`: no block, a path not covered, a rule not answered."""
    m = _BLOCK.search(text)
    if not m:
        return [f"has no do-not-repeat lookup block: run `rig lookup --write <audit>`"]
    have = covered(text)
    moves = moves or {}
    out = [f"the lookup does not cover {p}: run `rig lookup --write <audit>` again" for p in paths
           if p not in have and rig_moves.resolve(p, moves) not in have
           and not any(rig_moves.resolve(c, moves) == p for c in have)]
    given = answers(text)
    surfaced = dict.fromkeys(_RULE_LINE.findall(m.group(0)))
    out += [f"rule {r} is not answered in the rules read: say how it was applied, or why it does not apply"
            for r in surfaced if not answered(given.get(r))]
    return out


def check(root: Path, cfg: dict, audit: Path) -> list[str]:
    paths = [p for p, _ in changed_paths(root, cfg)]
    return problems(audit.read_text(encoding="utf-8"), paths, rig_moves.current(root, cfg))


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Write or check the do-not-repeat lookup in an audit record.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", metavar="AUDIT")
    g.add_argument("--check", metavar="AUDIT")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        audit = Path(a.write or a.check)
        audit = audit if audit.is_absolute() else root / audit
        if not audit.is_file():
            print(f"intellirig.lookup: {audit} is not a file: write the audit record first")
            return 1
        if a.write:
            print(write(root, cfg, audit))
            return 0
        found = check(root, cfg, audit)
    except (rig_config.ConfigError, rig_rules.RuleError, ValueError, RuntimeError) as e:
        print(f"intellirig.lookup: {e}")
        return 1
    for p in found:
        print(f"  {p}")
    print(f"lookup: {'ok' if not found else f'{len(found)} problem(s)'}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
