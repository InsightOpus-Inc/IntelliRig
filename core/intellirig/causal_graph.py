# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The causal graph: why every change happened, built from the records.

The graph is a build product. Its sources are the change log, the rule files
and annotated commit messages; nobody edits the graph by hand. A commit gate
(`--check`) fails when the stored graph differs from a fresh build, so the
graph cannot drift from the records it is built from.

    python -m intellirig.causal_graph --write               # rebuild the stored graph
    python -m intellirig.causal_graph --check               # gate: stored graph is current
    python -m intellirig.causal_graph --query-files a.py b.py
    python -m intellirig.causal_graph --open                # deferrals declared and not resolved

Nodes
    entry:<date>-<hash>   a change-log entry
    D-<slug>-<n>          a deferral (an IOU)
    rule:<name>           a rule
    commit:<sha>          a commit whose message carries an annotation on a line of its own

Edges (f -> t)
    declares         entry  -> deferral
    grew_from        entry  -> deferral      the entry's from: token
    resolves         entry  -> deferral      the entry's resolves: token
    occurrence_of    entry  -> rule          the entry's pattern: token, a strike
    relates:<kind>   rule   -> rule

`--query-files` is the do-not-repeat-the-mistake lookup: every entry, open
deferral and rule that has touched a file. It prints a line for EVERY path
asked about, including the ones with no history, because an empty result is a
result and leaving it out looks the same as never having looked.

Commit nodes are computed from version control on every run and are not part of
the stored graph: a commit cannot contain a graph that already includes it.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import changelog, config as rig_config, moves as rig_moves, rules as rig_rules
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "causality", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["change-log", "rules", "commits"], "writes": ["causal-graph"],
    "summary": "builds the causal graph from the records; --check is a commit gate; --query-files is the lookup",
}

# A path-like token in backticks. Only tokens that exist in the repository are kept.
_TICKED_PATH = re.compile(r"`([\w./\-]+\.[A-Za-z0-9]{1,6})`")
# An annotation that stands on a line of its own. Quoted mid-sentence it is prose.
_STANDALONE = re.compile(r"^\s*\[[^\[\]]*\bcause:[^\[\]]*\]\s*$", re.M)


def norm(path: str) -> str:
    """Forward slashes, no leading "./". A leading dot that is part of the name
    (.gitignore, .githooks/) stays."""
    p = path.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


def ignored_paths(root: Path, paths) -> set[str]:
    """The paths among `paths` that git ignores, asked of git once. A file git
    ignores is never committed, so a graph that counted it would differ between
    the machine that has it and a clean checkout (H-14). Outside a git
    repository, or if git cannot be run, nothing is ignored."""
    paths = sorted({norm(p) for p in paths})
    if not paths:
        return set()
    # NUL-separated bytes: in text mode Windows would send each name with a carriage return, which git
    # takes as part of the name and so never matches.
    try:
        r = subprocess.run(["git", "check-ignore", "-z", "--stdin"], cwd=root,
                           input="\0".join(paths).encode("utf-8") + b"\0", capture_output=True)
    except OSError:
        return set()
    # 0: some are ignored; 1: none is; anything else (not a repository) means nothing is known to be ignored.
    if r.returncode != 0:
        return set()
    return {norm(p) for p in r.stdout.decode("utf-8", errors="replace").split("\0") if p.strip()}


def mine_paths(text: str, root: Path, moved: dict[str, str] | None = None,
               ignored: set[str] | None = None) -> list[str]:
    """Backticked paths in prose that are files that can be committed: here, or
    where the moves record says they went, and not ignored by git."""
    moved, ignored = moved or {}, ignored or set()
    return sorted({norm(p) for p in _TICKED_PATH.findall(text)
                   if norm(p) not in ignored
                   and ((root / norm(p)).is_file() or (root / rig_moves.resolve(norm(p), moved)).is_file())})


def commit_nodes(root: Path, grammar: Grammar, limit: int = 2000) -> list[dict]:
    """Commits whose message has an annotation on its own line."""
    r = subprocess.run(["git", "log", f"-{limit}", "--format=%H%x1f%cs%x1f%B%x1e"], cwd=root,
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL)
    out = []
    for rec in (r.stdout if r.returncode == 0 else "").split("\x1e"):
        parts = rec.strip().split("\x1f")
        if len(parts) != 3:
            continue
        sha, date, body = parts
        m = _STANDALONE.search(body)
        ann = grammar.parse_annotation(m.group(0)) if m else None
        if ann:
            out.append({"id": f"commit:{sha[:10]}", "date": date,
                        "title": body.strip().split("\n", 1)[0][:160], "annotation": ann})
    return out


def build(root: Path, cfg: dict) -> dict:
    """The stored graph: everything derivable from the change log and the rules."""
    grammar = Grammar(cfg["grammar"])
    rule_files = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    formerly = rig_rules.former_names(rule_files)          # a renamed rule's old names (rig seeds rename-local)
    nodes: dict[str, dict] = {}
    edges: set[tuple[str, str, str]] = set()
    file_index: dict[str, set[str]] = {}
    moved = rig_moves.current(root, cfg)

    def here(path: str) -> str:
        return rig_moves.resolve(norm(path), moved)

    def was(paths) -> dict[str, str]:
        """{current path: the path the record wrote}, for each that has moved since."""
        return {here(f): norm(f) for f in paths if here(f) != norm(f)}

    def touch(path: str, node: str) -> None:
        file_index.setdefault(here(path), set()).add(node)

    for slug, meta in rule_files.items():
        refused = sorted(rig_rules.dates(meta.get("refused")))      # H-40, Amendment 1: days, as `strikes` are
        nodes[f"rule:{slug}"] = {
            "type": "rule", "description": str(meta.get("description") or "")[:200],
            "transfer": meta.get("transfer"), "origin": meta.get("origin"),
            "enforcement": (meta.get("enforcement") or {}).get("kind"),
            "strikes": sorted(rig_rules.dates(meta.get("occurrences"))),
            # H-28: the strikes the rule's check refused; the key is there only for a rule that has one.
            **({"refused": refused} if refused else {}),
            # Whose text it is: the project's own, a seed's, or a seed's with the project's overlay (H-12).
            "source": meta.get("source") or "own", "seed": meta.get("seed"),
        }
        for rel in meta.get("relates") or []:
            if isinstance(rel, dict) and rel.get("to") in rule_files:
                edges.add((f"rule:{slug}", f"relates:{rel.get('kind')}", f"rule:{rel['to']}"))
        # A rule that declares `recall: {file: [...]}` is returned by the lookup
        # for those files. Without this the route would be a promise nothing keeps.
        recall = meta.get("recall")
        if isinstance(recall, dict) and isinstance(recall.get("file"), list):
            for f in recall["file"]:
                touch(str(f), f"rule:{slug}")

    # Oldest first, so a deferral's first appearance is its declaration.
    log = changelog.read_all(root, cfg)
    ignored = ignored_paths(root, [p for e in log for p in _TICKED_PATH.findall(e["text"])])
    for e in sorted(log, key=lambda x: (x["date"], -x["line"])):
        ann = grammar.parse_annotation(e["text"]) or {}
        written = {norm(f) for f in ann.get("files", [])} | set(mine_paths(e["text"], root, moved, ignored))
        files = sorted({here(f) for f in written})
        nodes[e["id"]] = {"type": "entry", "date": e["date"], "title": e["title"],
                          "cause": ann.get("cause"), "plan": ann.get("plan"), "files": files}
        if was(written):
            nodes[e["id"]]["moved"] = was(written)
        for f in files:
            touch(f, e["id"])
        for idea in grammar.parse_roadmap(e["text"]):
            if idea not in nodes:
                nodes[idea] = {"type": "idea", "declared": e["date"], "declared_by": e["id"]}
                edges.add((e["id"], "proposes", idea))
        for d in grammar.parse_deferrals(e["text"]):
            # A bracket that only quotes an existing ID is a mention, not a second declaration.
            if d["id"] in nodes:
                continue
            nodes[d["id"]] = {"type": "deferral", "declared": e["date"], "declared_by": e["id"],
                              "blocked_by": d["kind"], "ref": d["ref"], "cat": d["cat"],
                              "scope": grammar.blocked_scope.get(d["kind"]),
                              "files": sorted(here(f) for f in d["files"] or [])}
            if d.get("roles"):
                nodes[d["id"]]["roles"] = sorted(set(d["roles"]))
            if was(d["files"] or []):
                nodes[d["id"]]["moved"] = was(d["files"] or [])
            edges.add((e["id"], "declares", d["id"]))
            for f in d["files"] or []:
                touch(f, d["id"])
        for key, kind in (("from", "grew_from"), ("resolves", "resolves")):
            for ref in ann.get(key, []):
                edges.add((e["id"], kind, ref))
        for pat in ann.get("pattern", []):
            pat = formerly.get(pat, pat)                  # struck under a name the rule has since left
            edges.add((e["id"], "occurrence_of", f"rule:{pat}"))
            for f in files:
                touch(f, f"rule:{pat}")

    resolved = {t for _, kind, t in edges if kind == "resolves"}
    for nid, n in nodes.items():
        if n["type"] == "deferral":
            n["open"] = nid not in resolved
    return {
        "_about": "GENERATED by python -m intellirig.causal_graph --write. Never hand-edit.",
        "nodes": {k: nodes[k] for k in sorted(nodes)},
        "edges": [{"f": f, "kind": k, "t": t} for f, k, t in sorted(edges)],
        "file_index": {k: sorted(v) for k, v in sorted(file_index.items())},
    }


def with_commits(graph: dict, root: Path, cfg: dict) -> dict:
    """The stored graph plus commit nodes, for queries. Commits can settle IOUs too."""
    grammar = Grammar(cfg["grammar"])
    nodes = dict(graph["nodes"])
    edges = list(graph["edges"])
    for c in commit_nodes(root, grammar):
        ann = c["annotation"]
        nodes[c["id"]] = {"type": "commit", "date": c["date"], "title": c["title"],
                          "cause": ann.get("cause"), "files": sorted(norm(f) for f in ann["files"])}
        edges += [{"f": c["id"], "kind": "resolves", "t": r} for r in ann["resolves"]]
        edges += [{"f": c["id"], "kind": "grew_from", "t": r} for r in ann["from"]]
        edges += [{"f": c["id"], "kind": "occurrence_of", "t": f"rule:{p}"} for p in ann["pattern"]]
    resolved = {e["t"] for e in edges if e["kind"] == "resolves"}
    for nid, n in nodes.items():
        if n["type"] == "deferral":
            nodes[nid] = {**n, "open": nid not in resolved}
    return {**graph, "nodes": nodes, "edges": edges}


def to_text(graph: dict) -> str:
    return json.dumps(graph, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def deferral_line(did: str, d: dict) -> str:
    constraint = (d["blocked_by"] or "untagged") + (f"={d['ref']}" if d["ref"] else "")
    return (f"{did}  blocked_by:{constraint}  scope:{d['scope'] or '-'}  cat:{d['cat'] or '-'}  "
            f"declared {d['declared']}")


def open_deferrals(graph: dict) -> list[tuple[str, dict]]:
    return [(k, n) for k, n in sorted(graph["nodes"].items()) if n["type"] == "deferral" and n["open"]]


def _as(node: dict, path: str) -> str:
    """` (as <old path>)` when the record named this file before it moved."""
    old = (node.get("moved") or {}).get(path)
    return f" (as {old})" if old else ""


def query_files(graph: dict, paths: list[str]) -> list[str]:
    """Lines of the lookup, one block per path QUERIED."""
    out = []
    for raw in paths:
        path = norm(raw)
        hits = graph["file_index"].get(path, [])
        live = [h for h in hits if not (graph["nodes"].get(h, {}).get("type") == "deferral"
                                        and not graph["nodes"][h]["open"])]
        if not live:
            out.append(f"{path}: none (no entry, open deferral or rule has touched this file)")
            continue
        out.append(f"{path}:")
        for h in live:
            n = graph["nodes"].get(h)
            if n is None:
                out.append(f"  [RULE ] {h.removeprefix('rule:')} (tagged, but no such rule file)")
            elif n["type"] == "rule":
                out.append(f"  [RULE ] {h.removeprefix('rule:')} ({len(n['strikes'])} strikes, "
                           f"{n['enforcement']}): {n['description']}")
            elif n["type"] == "deferral":
                constraint = n["blocked_by"] + (f"={n['ref']}" if n["ref"] else "") if n["blocked_by"] else "untagged"
                out.append(f"  [OPEN ] {h} blocked_by:{constraint} cat:{n['cat']} (declared {n['declared']}){_as(n, path)}")
            else:
                out.append(f"  [ENTRY] {n['date']} {n['cause'] or 'unannotated'}: {n['title']}{_as(n, path)}")
    return out


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Build, check and query the causal graph.")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--query-files", nargs="+", metavar="PATH")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        graph = build(root, cfg)
    except (rig_config.ConfigError, rig_rules.RuleError, ValueError) as e:
        print(f"intellirig.causal_graph: {e}")
        return 1
    store = root / cfg["paths"]["causal_graph"]
    fresh = to_text(graph)
    n = graph["nodes"]
    summary = (f"{sum(1 for x in n.values() if x['type'] == 'entry')} entries, "
               f"{sum(1 for x in n.values() if x['type'] == 'deferral')} deferrals, "
               f"{sum(1 for x in n.values() if x['type'] == 'rule')} rules, {len(graph['edges'])} edges")

    if a.write:
        store.parent.mkdir(parents=True, exist_ok=True)
        store.write_text(fresh, encoding="utf-8")
        print(f"wrote {store.relative_to(root).as_posix()}: {summary}")
        return 0
    if a.check:
        stored = store.read_text(encoding="utf-8") if store.exists() else None
        if stored != fresh:
            print(f"causal graph is {'missing' if stored is None else 'stale'}: run "
                  f"python -m intellirig.causal_graph --write and stage {store.relative_to(root).as_posix()}")
            return 1
        print(f"causal graph is current: {summary}")
        return 0
    full = with_commits(graph, root, cfg)
    if a.query_files:
        print("\n".join(query_files(full, a.query_files)))
        return 0
    if a.open:
        rows = open_deferrals(full)
        for did, d in rows:
            print(deferral_line(did, d))
        print(f"{len(rows)} open")
        return 0
    print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
