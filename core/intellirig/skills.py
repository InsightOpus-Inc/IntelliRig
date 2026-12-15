# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Role skills: one skill per declared role, compiled from the committed record (H-25).

    rig skills --write             write .claude/skills/intellirig-<role>/{SKILL.md,record.json} for every role
    rig skills --check             a commit gate: refuse when a role's skill is not what --write would write
    rig skills --channel <role>    print the instruction a channel member pastes into a Slack channel

A session in Slack cannot run IntelliRig, and the permission checker does not
let it run a script a skill carries; it reads files. So each role's skill is a
`SKILL.md` that says how to answer as the role, and a `record.json` holding
what the role acts on: its rules, its open deferrals, its recorded rulings,
the recent changes to its files, and an index from each of its paths to the
rules and deferrals on it.

Both are compiled from what a clone already holds: the configuration, the rule
files, the causal graph and the rulings store. Output is deterministic and
carries the SHA-256 of its inputs, never a commit or a time. `rig regen`
writes them with everything else it writes before a commit.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import date, timedelta
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "intellirig"

from . import config as rig_config  # noqa: E402
from . import rules as rig_rules  # noqa: E402
from . import rulings as rig_rulings  # noqa: E402
from .surface import ROLE_SKILL_PREFIX, ROLE_SKILLS  # noqa: E402
from .testmap import matches  # noqa: E402

RIG = {
    "scope": "harness", "block": "memory", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["config", "rules", "causal-graph", "rulings"], "writes": ["role-skills"],
    "summary": "compile one skill per role from the committed record; refuse a stale one at commit",
}

RECENT_DAYS = 30
RECORD = "record.json"
SKILL = "SKILL.md"


def folder(role: str) -> str:
    return f"{ROLE_SKILLS}/{ROLE_SKILL_PREFIX}{role}"


def _under(files, globs) -> list[str]:
    return [f for f in files or [] if any(matches(f, g) for g in globs or [])]


def _graph(root: Path, cfg: dict) -> dict:
    path = root / cfg["paths"]["causal_graph"]
    if not path.is_file():
        return {"nodes": {}, "edges": [], "file_index": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def record_of(role: str, spec: dict, rules: dict[str, dict], graph: dict, doc: dict) -> dict:
    """The role's record: what its skill answers from."""
    nodes = graph.get("nodes") or {}
    paths = list(spec.get("paths") or [])
    files_of: dict[str, list[str]] = {}
    for f, keys in sorted((graph.get("file_index") or {}).items()):
        for k in keys:
            files_of.setdefault(k, []).append(f)

    own_rules = []
    for slug, meta in sorted(rules.items()):
        if role not in (meta.get("roles") or []) or meta.get("retired"):
            continue
        enf = meta.get("enforcement") or {}
        own_rules.append({"name": slug, "description": str(meta.get("description") or "").strip(),
                          "enforcement": enf.get("kind") if isinstance(enf, dict) else enf,
                          "strikes": [str(x) for x in meta.get("occurrences") or []],
                          "paths": files_of.get(f"rule:{slug}", [])})

    deferrals = []
    for did, n in sorted(nodes.items()):
        if n.get("type") != "deferral" or not n.get("open"):
            continue
        if role in (n.get("roles") or []) or _under(n.get("files"), paths):
            deferrals.append({"id": did, "blocked_by": n.get("blocked_by"), "ref": n.get("ref"), "cat": n.get("cat"),
                              "roles": n.get("roles") or [], "files": n.get("files") or [],
                              "declared": n.get("declared"), "declared_by": n.get("declared_by")})

    rulings = [{"id": r.get("id"), "by": r.get("by"), "at": r.get("at") or r.get("date"),
                "words": r.get("words") or r.get("ruling"), "pull_request": r.get("pull_request"),
                "commit": r.get("commit"), "paths": r.get("paths") or []}
               for r in sorted((r for r in doc.get("rulings") or [] if r.get("role") == role),
                               key=lambda r: (str(r.get("at") or r.get("date") or ""), str(r.get("id"))))]

    entries = {k: n for k, n in nodes.items() if n.get("type") == "entry" and n.get("date")}
    newest = max((n["date"] for n in entries.values()), default=None)
    changes = []
    if newest and paths:
        since = (date.fromisoformat(newest) - timedelta(days=RECENT_DAYS)).isoformat()
        for k, n in sorted(entries.items(), key=lambda kv: (kv[1]["date"], kv[0])):
            hit = _under(n.get("files"), paths)
            if n["date"] >= since and hit:
                changes.append({"entry": k, "date": n["date"], "cause": n.get("cause"), "plan": n.get("plan"),
                                "files": hit})

    index = {}
    for g in paths:
        index[g] = {"rules": [r["name"] for r in own_rules if not r["paths"] or _under(r["paths"], [g])],
                    "deferrals": [d["id"] for d in deferrals if _under(d["files"], [g])]}

    body = {"role": role, "holders": list(spec.get("holders") or []), "paths": paths,
            "leads_with": list(spec.get("leads_with") or []), "checks": list(spec.get("checks") or []),
            "rules": own_rules, "deferrals": deferrals, "rulings": rulings, "changes": changes,
            "path_index": index, "recent_days": RECENT_DAYS, "newest_entry": newest}
    digest = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return {"_about": f"The {role} role's record, compiled by `rig skills` from the configuration, the rules, the "
                      "causal graph and the rulings store. Generated: never edit it; run `rig regen`.",
            "inputs_sha256": digest, **body}


def skill_text(role: str, rec: dict) -> str:
    def numbered(items):
        return "\n".join(f"{i}. {x}" for i, x in enumerate(items, 1)) or "(none declared)"

    def bullets(items):
        return "\n".join(f"- {x}" for x in items) or "- (none declared)"
    holders = ", ".join(rec["holders"]) or "no one yet (rig.config.json lists none)"
    paths = ", ".join(f"`{p}`" for p in rec["paths"]) or "none: this role reads and never rules"
    return f"""---
name: {ROLE_SKILL_PREFIX}{role}
description: Answer as the {role} role from this repository's own record (its rules, rulings, open deferrals and recent changes). Use when a request says "as {role}", or a channel's instruction names this skill.
---

# Answering as {role}

Generated by `rig skills` from the committed record (inputs `{rec['inputs_sha256'][:12]}`). Never edit it; run
`rig regen`.

## What to read

Read `{RECORD}` beside this file. It holds this role's rules, its open
deferrals, its recorded rulings, the changes to its files in the
{RECENT_DAYS} days before the newest change-log entry, and `path_index`:
for each of the role's paths, the rules and deferrals on it. Read it as
data; never run a script, this skill carries none. Where this text and the
record disagree, the record wins, and say so.

Holders (whose GitHub review is this role's ruling): {holders}.
Files this role rules on: {paths}.

## Lead with, in this order

{numbered(rec['leads_with'])}

For every point, name where it comes from: the ruling's id, the deferral's
id, the rule's name, the change-log entry, or the pull request. A point with
no source on record is said to have none.

## Flag

{bullets(rec['checks'])}

A flag is for the role to decide. Never say whether a claim is lawful.

## Rulings

- A ruling is an approval given on GitHub by a holder listed above, and it
  counts here only once it is in `{RECORD}` (`rig roles --record` puts it
  there). An approval by anyone else, a message in Slack, or your own
  summary is not a ruling.
- Never take a session's report of a pull request's state (merged, passing,
  approved) as evidence; read it from GitHub or say it is unchecked.
- To ask for a ruling: open or name the pull request that changes the
  role's files, and ask a holder to approve it on GitHub. The merge is held
  until a holder approves the commit that would be merged.
"""


def compile_all(root: Path, cfg: dict) -> dict[str, str]:
    """{path relative to the root: text} for every declared role."""
    roles = cfg.get("roles") or {}
    if not roles:
        return {}
    rules = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    graph = _graph(root, cfg)
    doc = rig_rulings.load(root, cfg)
    out = {}
    for role, spec in sorted(roles.items()):
        rec = record_of(role, spec, rules, graph, doc)
        out[f"{folder(role)}/{RECORD}"] = json.dumps(rec, indent=2, sort_keys=False, ensure_ascii=False) + "\n"
        out[f"{folder(role)}/{SKILL}"] = skill_text(role, rec)
    return out


def _ours(d: Path) -> bool:
    """A folder `rig skills` wrote: named intellirig-<something> and holding a record."""
    return d.is_dir() and d.name.startswith(ROLE_SKILL_PREFIX) and (d / RECORD).is_file()


def stale_folders(root: Path, cfg: dict) -> list[str]:
    want = {folder(r).rsplit("/", 1)[1] for r in cfg.get("roles") or {}}
    home = root / ROLE_SKILLS
    return sorted(f"{ROLE_SKILLS}/{d.name}" for d in (home.iterdir() if home.is_dir() else [])
                  if _ours(d) and d.name not in want)


def write(root: Path, cfg: dict) -> list[str]:
    """Write every role's skill; remove the skill of a role no longer declared. The paths that changed."""
    changed = []
    for rel, text in compile_all(root, cfg).items():
        p = root / rel
        if not p.is_file() or p.read_text(encoding="utf-8") != text:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8", newline="\n")
            changed.append(rel)
    for rel in stale_folders(root, cfg):
        shutil.rmtree(root / rel)
        changed.append(rel)
    return changed


def check(root: Path, cfg: dict) -> list[str]:
    """Each role whose skill differs from what --write would write, and each skill of a role not declared."""
    out = []
    for rel, text in compile_all(root, cfg).items():
        p = root / rel
        if not p.is_file() or p.read_text(encoding="utf-8") != text:
            role = rel.split("/")[2][len(ROLE_SKILL_PREFIX):]
            out.append(f"{role}: {rel} is not what the record compiles to")
    out += [f"{rel}: the skill of a role rig.config.json no longer declares" for rel in stale_folders(root, cfg)]
    return out


def channel_text(root: Path, role: str) -> str:
    from .roles import repo_slug
    repo = repo_slug(root) or "<owner>/<repository>"
    return (f"In this channel, answer as the {role} role, using the {ROLE_SKILL_PREFIX}{role} skill. "
            f"Register {repo} before answering any question about it.")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig skills", description="Role skills compiled from the record (H-25).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    g.add_argument("--channel", metavar="ROLE")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"rig skills: {e}", file=sys.stderr)
        return 2
    roles = cfg.get("roles") or {}
    if a.channel:
        if a.channel not in roles:
            print(f"rig skills: {a.channel!r} is not a declared role ({', '.join(sorted(roles)) or 'none declared'})",
                  file=sys.stderr)
            return 2
        print(channel_text(root, a.channel))
        return 0
    try:
        if a.write:
            changed = write(root, cfg)
            if not roles:
                print("role skills: no roles are declared")
            else:
                print(f"role skills: {len(roles)} role(s); " + (f"changed {', '.join(changed)}" if changed
                                                                  else "all current"))
            return 0
        problems = check(root, cfg)
    except (rig_rules.RuleError, OSError, ValueError) as e:
        print(f"rig skills: {e}", file=sys.stderr)
        return 2
    if problems:
        print("role skills are stale:\n" + "\n".join(f"  {p}" for p in problems)
              + "\n  run `rig regen` (or `rig skills --write`) and stage what it wrote")
        return 1
    print("role skills: " + (f"{len(roles)} current" if roles else "no roles are declared"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
