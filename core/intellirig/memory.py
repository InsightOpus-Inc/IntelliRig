# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Memory: the rule corpus is never silently lost, and recall is proven.

Two principles, from the originating practice:

  1. The harness must not forget. A rule, once written, is never lost without
     a record: every version of every rule has a row in an append-only
     manifest, with a hash of its text.
  2. Recall is proven, not trusted. Each rule declares the route by which it
     reaches a session, the route is exercised, and the copy that arrives is
     checked against the hash recorded when it was written.

A rule declares its route in frontmatter:

    recall: always                    # resident: in what every session loads (the default)
    recall: {file: [src/billing.py]}  # pushed when a listed file is about to change
    recall: task                      # reached by ranking rules for the described work
    recall: {mechanism: <ref>}        # the rule's own gate, hook, test or oracle delivers it
    recall: {authority: <topic>}      # a fact whose authority the librarian holds

A rule that declares nothing is resident. That is the default, not a gap:
where a trigger can reliably deliver a rule it is used, and where it cannot
the rule stays in what every session reads.

    python -m intellirig.memory --check                 # the gate (inert until memory.enforce)
    python -m intellirig.memory --write                 # append a manifest row for every changed rule
    python -m intellirig.memory --for-task "..." [--files a b]   # rules ranked for described work
    python -m intellirig.memory --health [--record]     # ten checks; any FAIL exits 1; --record keeps a dated record
    python -m intellirig.memory --replay                # would each route have delivered each needed rule?
    python -m intellirig.memory --refresh <plan>        # after approval: the rules the work needs, into the plan

`--write` also writes the memory index (config `memory.index`): what every
session loads, under `memory.index_budget` bytes (H-16).

See spec/memory.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import causal_graph as cg, changelog, config as rig_config, librarian, rules as rig_rules, settlement
from .causal_grammar import Grammar
from .scorecard import _git, entry_commit

RIG = {
    "scope": "harness", "block": "memory", "role": "gate", "fires": ["plan", "commit-l1", "on-demand"],
    "reads": ["rules", "causal-graph", "topics", "rulings", "plans", "commits"], "writes": ["rules-manifest"],
    "summary": "the rule manifest (append-only hashes), recall routes, rules ranked for a task, health and replay",
}

KINDS = ("always", "file", "task", "mechanism", "authority")
TRIGGER_WEIGHT = 6.0      # a trigger-phrase match, against 3.0 for ordinary rule text
_WORD = re.compile(r"[a-z_]{3,}")
_STOP = frozenset("""the and for are but not you all any can had her was one our out day get has him his how
its may new now old see two way who did yes use that this with from they have been were will would there their
what when where which while about after again against before being below between both does doing down during
each further here into itself just more most only other over same should some such than then these those through
under until very your also must never always every rule rules""".split())


# ---------------------------------------------------------------------- corpus

def canonical(text: str) -> str:
    return text.replace("\r\n", "\n")


def sha_of(text: str) -> str:
    return hashlib.sha256(canonical(text).encode("utf-8")).hexdigest()


def verify_copy(text: str, sha: str) -> bool:
    """A recalled copy is accepted only when its hash is the recorded one."""
    return sha_of(text) == sha


def _entry(rule: dict) -> dict:
    """A corpus entry: the rule as one text (a seed rule with its overlay is the seed's text, then the overlay's),
    and which seed and overlay it is, for the manifest (H-12, decision 5)."""
    return {"meta": rule["meta"], "body": rule["body"], "text": canonical(rule["text"]), "seed": rule["seed"],
            "overlay": rule["files"][-1] if rule["source"] == "overlay" else None}


def corpus_now(root: Path, cfg: dict) -> dict[str, dict]:
    """{slug: {meta, body, text, seed, overlay}} from the working tree."""
    # Every rule, in force or not: a declined seed is still a file the manifest must not lose.
    return {slug: _entry(r) for slug, r in rig_rules.load(rig_config.rule_folders(root, cfg), everything=True).items()}


def corpus_at(root: Path, cfg: dict, sha: str) -> dict[str, dict]:
    """The corpus as committed at `sha`, read in one git process. A file unreadable then is left out: it could
    not have been recalled."""
    got = rig_rules.resolve(rig_rules.read_at(root, rig_config.rule_folders(None, cfg), sha), tolerant=True,
                            everything=True)
    return {slug: _entry(r) for slug, r in got.rules.items()}


# -------------------------------------------------------------------- manifest

def load_manifest(path: Path) -> list[dict]:
    """Rows of the manifest. A file that does not parse is an error: an
    unreadable manifest must never read as an empty one."""
    if not path.is_file():
        return []
    return list(json.loads(path.read_text(encoding="utf-8")).get("rows") or [])


def dump_manifest(rows: list[dict]) -> str:
    return json.dumps({"_about": "One row per rule VERSION, append-only. Generated by python -m intellirig.memory --write. "
                                 "Never hand-edit.", "rows": rows}, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def latest(rows: list[dict]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rows:
        if r["slug"] not in out or r["version"] > out[r["slug"]]["version"]:
            out[r["slug"]] = r
    return out


def update(rows: list[dict], corpus: dict[str, dict], now: str | None = None) -> tuple[list[dict], list[dict]]:
    """Append a version for every rule whose text is not its latest row. Never removes."""
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    head, added = latest(rows), []
    for slug in sorted(corpus):
        sha, prev = sha_of(corpus[slug]["text"]), head.get(slug)
        if prev and prev["sha256"] == sha:
            continue
        row = {"slug": slug, "version": prev["version"] + 1 if prev else 1, "sha256": sha,
               "written_at": now, "supersedes": prev["sha256"] if prev else None}
        if corpus[slug].get("seed"):                  # which seed, and the project's overlay of it (decision 5)
            row.update(seed=corpus[slug]["seed"], overlay=corpus[slug].get("overlay"))
        added.append(row)
    return rows + added, added


def committed_manifest(root: Path, cfg: dict) -> list[dict] | None:
    r = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{cfg['paths']['rules_manifest']}"],
                       capture_output=True, stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        return None
    try:
        return list(json.loads(r.stdout.decode("utf-8")).get("rows") or [])
    except ValueError:
        return None


def manifest_problems(rows: list[dict], corpus: dict[str, dict], committed: list[dict] | None = None,
                      retired: set[str] | None = None) -> list[str]:
    out, head = [], latest(rows)
    for slug in sorted(corpus):
        row = head.get(slug)
        if row is None:
            out.append(f"INTEGRITY: {slug} has no manifest row; run python -m intellirig.memory --write")
            continue
        sha = sha_of(corpus[slug]["text"])
        if sha != row["sha256"]:
            older = [r["version"] for r in rows if r["slug"] == slug and r["sha256"] == sha]
            how = (f"matches older version {older[-1]} (reverted?)" if older
                   else "matches no recorded version: corrupted, or edited without --write")
            out.append(f"INTEGRITY: {slug} {how}; the latest is v{row['version']} {row['sha256'][:12]}")
    # A seed rule that left the import (the owner chose fewer groups, or a later version dropped it) left by the
    # lock in rig.config.json, which `seeds --check` holds the folder to: it is not forgotten (H-12).
    gone_seeds = {s for s, r in head.items() if r.get("seed")}
    for slug in sorted(set(head) - set(corpus) - (retired or set()) - gone_seeds):
        out.append(f"FORGOTTEN: {slug} is in the manifest (v{head[slug]['version']}) but its file is gone. A rule "
                   f"is retired by a recorded ruling with the id forgotten:{slug}, never by deleting it")
    now = {(r["slug"], r["version"]): r for r in rows}
    for r in committed or []:
        cur = now.get((r["slug"], r["version"]))
        if cur != r:
            out.append(f"REWRITTEN: committed row {r['slug']} v{r['version']} "
                       f"{'is missing' if cur is None else 'was altered'}; the manifest is append-only")
    return out


def retired(root: Path, cfg: dict) -> set[str]:
    """Rules a recorded ruling retired, and the former names of a renamed rule (its `formerly`): neither is
    forgotten, and the manifest keeps each one's rows."""
    ruled = {str(r.get("id"))[len("forgotten:"):] for r in settlement.load_rulings(root / cfg["paths"]["rulings"])
             if isinstance(r, dict) and str(r.get("id", "")).startswith("forgotten:")}
    renamed = rig_rules.former_names(rig_rules.load_all(rig_config.rule_folders(root, cfg), everything=True))
    return ruled | set(renamed)


# ---------------------------------------------------------------------- routes

def route(meta: dict) -> tuple[str, object]:
    """(kind, value). An absent field is ('always', None): resident by default."""
    r = meta.get("recall")
    if r is None:
        return "always", None
    if isinstance(r, str):
        return r.strip(), None
    if isinstance(r, dict) and len(r) == 1:
        (k, v), = r.items()
        return str(k).strip(), v
    return "invalid", r


def route_problems(slug: str, meta: dict, root: Path, cfg: dict, topics: dict | None = None) -> list[str]:
    kind, value = route(meta)
    if kind not in KINDS:
        return [f"{slug}: recall {meta.get('recall')!r} is not one of {', '.join(KINDS)} "
                "(or omit it: resident is the default)"]
    out = []
    if kind == "file":
        paths = value if isinstance(value, list) else [value]
        if not paths or not all(isinstance(p, str) and p.strip() for p in paths):
            out.append(f"{slug}: recall.file names no paths")
        out += [f"{slug}: recall.file path {p!r} does not exist, so the cue can never fire"
                for p in paths if isinstance(p, str) and p.strip() and not (root / p).exists()]
    elif kind == "mechanism":
        enf = meta.get("enforcement") if isinstance(meta.get("enforcement"), dict) else {}
        if enf.get("kind") not in cfg["compiler"]["promoted_kinds"]:
            out.append(f"{slug}: recall.mechanism needs a promoted rule (enforcement.kind "
                       f"{'|'.join(cfg['compiler']['promoted_kinds'])}), not {enf.get('kind')!r}")
        elif str(value).strip() != str(enf.get("ref") or "").strip():
            out.append(f"{slug}: recall.mechanism {value!r} is not the rule's own enforcement.ref {enf.get('ref')!r}")
    elif kind == "authority":
        v = str(value or "").strip()
        topics = librarian.load_topics(root, cfg) if topics is None else topics
        if not v:
            out.append(f"{slug}: recall.authority names nothing")
        elif not ((root / v).is_file() or v in topics):
            out.append(f"{slug}: recall.authority {v!r} is neither a file nor a registered topic")
    elif value is not None:
        out.append(f"{slug}: recall {kind!r} takes no value")
    return out


# --------------------------------------------------------------------- ranking

def _terms(s: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for w in _WORD.findall((s or "").lower()):
        if w not in _STOP:
            out[w] = out.get(w, 0) + 1
    return out


def rule_files(graph: dict | None) -> dict[str, set[str]]:
    """{slug: files the record ties it to}, from the causal graph's file index."""
    out: dict[str, set[str]] = {}
    for path, nodes in ((graph or {}).get("file_index") or {}).items():
        for n in nodes:
            if n.startswith("rule:"):
                out.setdefault(n[5:], set()).add(path)
    return out


def rank(corpus: dict[str, dict], work: str, files: list[str] | None = None,
         tied: dict[str, set[str]] | None = None, limit: int = 8) -> list[dict]:
    """Rules ranked by how well they match a description of the WORK.

    The wording of the query dominates the result. A craft rule names an
    action shape, so only an action-shaped query reaches it: describe what
    changes, what it touches and what will be asserted, not the feature.

    Scored over the rule's name, description and BODY, with trigger phrases
    weighted double. Document frequency is counted over both surfaces, so a
    word that opens six triggers is worth a sixth of one that opens a single
    trigger. A high score is lexical overlap, never a judgement that the rule
    applies.
    """
    texts = {s: _terms(f"{s.replace('-', ' ')} {c['meta'].get('description', '')} {c['body']}") for s, c in corpus.items()}
    trigs = {s: _terms(" ".join(str(t) for t in c["meta"].get("trigger") or [])) for s, c in corpus.items()}
    df: dict[str, int] = {}
    for s in corpus:
        for w in set(texts[s]) | set(trigs[s]):
            df[w] = df.get(w, 0) + 1
    q, qf, tied = _terms(work), {cg.norm(f) for f in files or []}, tied or {}
    scored = []
    for s, c in corpus.items():
        score = 0.0
        for w, n in q.items():
            idf = 1.0 / (1 + df.get(w, 0))
            score += idf * min(n, 3) * 3.0 * (w in texts[s]) + idf * min(n, 3) * TRIGGER_WEIGHT * (w in trigs[s])
        mine = set(tied.get(s, ()))
        kind, value = route(c["meta"])
        if kind == "file" and isinstance(value, list):
            mine |= {cg.norm(str(p)) for p in value}
        if qf & mine:
            score += 4.0 * len(qf & mine) / (1 + len(mine) ** 0.5)
        if score > 0:
            scored.append((score, s))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [{"slug": s, "score": round(score, 2), "transfer": corpus[s]["meta"].get("transfer"),
             "trigger": [str(t) for t in corpus[s]["meta"].get("trigger") or []],
             "description": str(corpus[s]["meta"].get("description", ""))} for score, s in scored[:limit]]


def render_ranked(rows: list[dict], work: str) -> str:
    if not rows:
        return ("no rule matches that description. Describe the ACTION in verbs (what changes, what it touches, "
                "what you will assert) rather than the feature: a feature-shaped query does not reach a craft rule.")
    out = [f"{len(rows)} rule(s) for: {work[:70]}"]
    for r in rows:
        out.append(f"  {r['score']:>6}  {r['slug']:<52} {r['transfer'] or '-'}")
        out += [f"          when: {t}" for t in r["trigger"][:3]]
    return "\n".join(out + ["", "Read the ones that match. A high score is lexical overlap, not a judgement "
                                "that the rule applies."])


def for_task(root: Path, cfg: dict, work: str, files: list[str] | None = None, limit: int = 8,
             graph: dict | None = None) -> list[dict]:
    graph = graph or cg.build(root, cfg)
    in_force = {s: c for s, c in corpus_now(root, cfg).items() if c["meta"].get("in_force", True)}
    return rank(in_force, work, files, rule_files(graph), limit)      # a declined rule is never recalled


# ------------------------------------------------------------------------ gate

def load_canaries(root: Path, cfg: dict) -> list[str]:
    p = root / cfg["paths"]["recall_canaries"]
    if not p.is_file():
        return []
    return [str(s) for s in json.loads(p.read_text(encoding="utf-8")).get("canaries") or []]


def problems(root: Path, cfg: dict) -> list[str]:
    """Everything the gate fails on."""
    try:
        corpus = corpus_now(root, cfg)
        rows = load_manifest(root / cfg["paths"]["rules_manifest"])
        topics = librarian.load_topics(root, cfg)
        canaries = load_canaries(root, cfg)
    except (rig_rules.RuleError, librarian.LibrarianError, ValueError) as e:
        return [f"UNREADABLE: {e}"]
    out = manifest_problems(rows, corpus, committed_manifest(root, cfg), retired(root, cfg))
    for slug, c in sorted(corpus.items()):
        out += route_problems(slug, c["meta"], root, cfg, topics)
    out += [f"CANARY: {s} is named in {cfg['paths']['recall_canaries']} and no such rule exists"
            for s in canaries if s not in corpus]
    out += index_problems(root, cfg, corpus)
    out += route_ruling_problems(root, cfg, corpus)
    out += decision_problems(root, cfg)
    return out


def route_rulings(root: Path, cfg: dict) -> dict[str, dict]:
    """{slug: the standing ruling in force, id `route:<slug>`, that lets the rule leave the index}."""
    from . import rulings
    return {str(r["id"])[len("route:"):]: r for r in rulings.standing(rulings.load(root, cfg))
            if str(r.get("id", "")).startswith("route:")}


def route_ruling_problems(root: Path, cfg: dict, corpus: dict) -> list[str]:
    """Decision 7: a rule leaves the index only by a standing ruling, and never while the replay says every route
    missed it."""
    away = [s for s, c in sorted(corpus.items()) if c["meta"].get("in_force", True)
            and route(c["meta"])[0] in KINDS and route(c["meta"])[0] != "always"]
    if not away:
        return []
    ruled, out = route_rulings(root, cfg), []
    for slug in away:
        if slug not in ruled:
            out.append(f"ROUTE: {slug} declares recall {route(corpus[slug]['meta'])[0]}, so it has no line in the index, "
                       f"and no standing ruling route:{slug} lets it leave. Put the replay's verdict for it "
                       f"(`rig memory --replay`) to the {cfg['owner_role']} and record their ruling with "
                       f"`rig rule route:{slug} --standing ...`, or remove `recall:`")
    try:
        verdict = replay(root, cfg)["verdict"]
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return out
    out += [f"ROUTE: {slug} has left the index, and the replay says it was {verdict[slug]}: it stays resident "
            "until a route reaches every need" for slug in away if verdict.get(slug, "").startswith("missed by every")]
    return out


def decision_problems(root: Path, cfg: dict) -> list[str]:
    """A decision note names, in frontmatter `rulings: [id, ...]`, the rulings it explains, and each is in the
    store. A ruling no note names is fine: the note explains, the store decides (H-16, A)."""
    from . import rulings
    folder = root / cfg["paths"]["decisions"]
    if not folder.is_dir():
        return []
    have, out = rulings.ids(rulings.load(root, cfg)), []
    for note in sorted(folder.rglob("*.md")):
        try:
            front, _ = librarian.read_front(note.read_text(encoding="utf-8"), note.name)
        except librarian.LibrarianError as e:
            out.append(f"DECISION: {e}")
            continue
        named = (front or {}).get("rulings") or []
        rel = note.relative_to(root).as_posix()
        if not isinstance(named, list):
            out.append(f"DECISION: {rel}: `rulings:` is a list of ruling ids")
            continue
        out += [f"DECISION: {rel} explains ruling {rid}, which is not in {cfg['paths']['rulings']}; record it with "
                "`rig rule` in the owner's words" for rid in map(str, named) if rid not in have]
    return out


def check(root: Path, cfg: dict) -> tuple[int, list[str]]:
    probs = problems(root, cfg)
    n = len(corpus_now(root, cfg)) if not any(p.startswith("UNREADABLE") for p in probs) else 0
    if not cfg["memory"]["enforce"]:
        lines = [f"  would fail: {p}" for p in probs[:20]] + ([f"  ... and {len(probs) - 20} more"] if len(probs) > 20 else [])
        return 0, lines + [f"memory: not enforced (config memory.enforce is false); {n} rules; "
                           f"{len(probs)} problem(s) would fail"]
    if probs:
        return 1, [f"FAIL {p}" for p in probs] + [f"memory: {len(probs)} violation(s)"]
    return 0, [f"memory: {n} rules, every one hashed in the manifest, every recall route resolves"]


def write(root: Path, cfg: dict, now: str | None = None) -> list[dict]:
    path = root / cfg["paths"]["rules_manifest"]
    rows, added = update(load_manifest(path), corpus_now(root, cfg), now)
    if added or not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dump_manifest(rows), encoding="utf-8", newline="\n")
    write_index(root, cfg)
    return added


# ----------------------------------------------------------------------- index
#
# The memory index (H-16): what every session loads. The open questions, the standing rulings in the owner's
# words, and one key line per resident rule. Its size is held under a budget so it never arrives cut.

INDEX_HEADER = """<!-- Generated by `rig regen` from the rules and the rulings store. Never edit it by hand. -->
# Memory index

What this project has ruled and what its rules say, loaded into every session. A line is a key, not the rule:
read a rule's text with the `rig-graph` server (`rule_content`) or `rig memory --for-task "<the work>"`. Every
ruling: `rig rule --list`, `rig rule --show <id>`. Which document is the authority on a topic: the `rig-docs`
server. What shipped: the change log.

A settled ruling is never raised again: look it up before calling anything open. A record is true as of its
date: cite it with that date, never as the current state.
"""


def resident(c: dict) -> bool:
    """A rule every session must hold: in force, and its route is the default."""
    return c["meta"].get("in_force", True) and route(c["meta"])[0] == "always"


def _hook(c: dict) -> str:
    idx = c["meta"].get("index") if isinstance(c["meta"].get("index"), dict) else {}
    return " ".join(str(idx.get("hook") or c["meta"].get("description") or "").split())


def index_text(root: Path, cfg: dict, corpus: dict | None = None) -> str:
    from . import rulings
    corpus = corpus_now(root, cfg) if corpus is None else corpus
    doc = rulings.load(root, cfg)
    out = [INDEX_HEADER, "## Open questions", ""]
    qs = rulings.open_questions(doc)
    out += [f"- `{q['id']}`: {' '.join(str(q.get('question', '')).split())} (asked {q.get('asked', '?')})"
            for q in qs] or ["None."]
    out += ["", "## Standing rulings", ""]
    st = rulings.standing(doc)
    out += [f"- {r.get('date', '?')} `{r['id']}`: \"{' '.join(str(r.get('words') or r.get('ruling') or '').split())}\""
            for r in st] or ["None."]
    sections: dict[str, list[tuple[float, str]]] = {}
    for slug, c in sorted(corpus.items()):
        if not resident(c):
            continue
        idx = c["meta"].get("index")
        if filed(c):
            sections.setdefault(idx["section"].strip(), []).append((idx["order"], slug))
        else:                                             # H-16 Amendment 1: after the filed ones, by name
            sections.setdefault(OWN_SECTION, []).append((float("inf"), slug))
    out += ["", "## Rules"]
    for name in sorted(sections, key=lambda s: (min(o for o, _ in sections[s]), s)):
        out += ["", f"### {name}", ""]
        out += [f"- `{slug}`: {_hook(corpus[slug])}" for _, slug in sorted(sections[name])]
    return "\n".join(out) + "\n"


# H-16 Amendment 1: `rig regen` files a project's own rule that has no `index:`; a seed is never written to.
OWN_SECTION = "This project's rules"


def filed(c: dict) -> bool:
    idx = c["meta"].get("index")
    return isinstance(idx, dict) and isinstance(idx.get("section"), str) and isinstance(idx.get("order"), int)


def file_text(text: str, order: int) -> str | None:
    """A rule's text with `index:` added as the last line of its frontmatter, and nothing else changed. None when
    the text has no frontmatter to add it to."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    if not lines or lines[0].strip() != "---":
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        return None
    line = f"index: {{section: \"{OWN_SECTION}\", order: {order}}}"
    return nl.join(lines[:end] + [line] + lines[end:])


def next_own_order(metas) -> int:
    """One past the highest order already given in the project's section."""
    orders = [m["index"]["order"] for m in metas if isinstance(m.get("index"), dict)
              and m["index"].get("section") == OWN_SECTION and isinstance(m["index"].get("order"), int)]
    return max(orders, default=0) + 1


def file_own(root: Path, cfg: dict) -> list[str]:
    """File every rule in the project's own folder that has no `index:`, in name order. The slugs filed."""
    got = rig_rules.load(rig_config.rule_folders(root, cfg), everything=True)
    order, done = next_own_order(r["meta"] for r in got.values()), []
    for slug, r in sorted(got.items()):
        if r["source"] != "own" or filed(r):
            continue
        path = Path(r["paths"][-1])
        new = file_text(path.read_bytes().decode("utf-8"), order) if path.is_file() else None
        if new is None:
            continue
        path.write_bytes(new.encode("utf-8"))
        done.append(slug)
        order += 1
    return done


INLINE_START = "<!-- intellirig: memory index start -->"
INLINE_END = "<!-- intellirig: memory index end -->"
INSTRUCTION_FILES = ("CLAUDE.md", "AGENTS.md")


def _inlined(text: str, index: str) -> str:
    """An instruction file with the index copied between its markers (an agent that cannot import a file)."""
    a, b = text.index(INLINE_START), text.index(INLINE_END)
    return text[:a] + INLINE_START + "\n" + index + INLINE_END + text[b + len(INLINE_END):]


def inline_copies(root: Path) -> list[Path]:
    return [root / n for n in INSTRUCTION_FILES
            if (root / n).is_file() and INLINE_START in (root / n).read_text(encoding="utf-8")
            and INLINE_END in (root / n).read_text(encoding="utf-8")]


def write_index(root: Path, cfg: dict, corpus: dict | None = None) -> bool:
    """Write the index, and its copy in an instruction file that carries the markers. True when any changed."""
    path, text = root / cfg["memory"]["index"], index_text(root, cfg, corpus)
    changed = False
    if not (path.is_file() and path.read_text(encoding="utf-8").replace("\r\n", "\n") == text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        changed = True
    for f in inline_copies(root):
        old = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        new = _inlined(old, text)
        if new != old:
            f.write_text(new, encoding="utf-8", newline="\n")
            changed = True
    return changed


def index_lines(root: Path, cfg: dict) -> dict[str, str]:
    """{slug: its line} in the index as written: what sessions are given."""
    path = root / cfg["memory"]["index"]
    if not path.is_file():
        return {}
    out, rules = {}, False
    for ln in path.read_text(encoding="utf-8").splitlines():
        if ln.startswith("## "):
            rules = ln.strip() == "## Rules"
        m = rules and re.match(r"- `([a-z0-9][a-z0-9-]*)`: ", ln)
        if m:
            out[m.group(1)] = ln
    return out


def index_problems(root: Path, cfg: dict, corpus: dict) -> list[str]:
    path, budget = root / cfg["memory"]["index"], cfg["memory"]["index_budget"]
    want = index_text(root, cfg, corpus)
    out = []
    if not path.is_file():
        return [f"INDEX: {cfg['memory']['index']} is missing; run `rig regen`"]
    if path.read_text(encoding="utf-8").replace("\r\n", "\n") != want:
        out.append(f"INDEX: {cfg['memory']['index']} is stale; run `rig regen` and stage it")
    for f in inline_copies(root):
        text = f.read_text(encoding="utf-8").replace("\r\n", "\n")
        if _inlined(text, want) != text:
            out.append(f"INDEX: the copy of the index in {f.name} is stale; run `rig regen` and stage it")
    size = len(want.encode("utf-8"))
    if size > budget:
        out.append(f"INDEX: {cfg['memory']['index']} is {size} bytes, {size - budget} over memory.index_budget "
                   f"({budget}); a session would get it cut. Shorten hooks, or move a rule off the index by ruling")
    out += [f"INDEX: {slug} has no `index: {{section, order}}`: run `rig regen`, which files it under "
            f"\"{OWN_SECTION}\"" for slug, c in sorted(corpus.items())
            if c["meta"].get("source") == "own" and not filed(c)]
    return out


# --------------------------------------------------------------------- refresh
#
# After a plan's approval, before code (H-16, decision 6): the rules the work needs, written into the plan with
# the hash of the text that was served. Outside the seal, like the acceptance table.

REFRESH_START = "<!-- refresh:auto:start -->"
REFRESH_END = "<!-- refresh:auto:end -->"
_PATHISH = re.compile(r"`([A-Za-z0-9_.][A-Za-z0-9_./-]*)(?::\d+)?`")


def plan_work(plan_text: str, cfg: dict) -> str:
    """The plan's own text: frontmatter, sections outside the seal, tables and the refresh block left out."""
    from .approve import _is_free, sections, split
    _, body = split(plan_text)
    body = strip_refresh(body)
    keep = [chunk for heading, chunk in sections(body) if not _is_free(heading, cfg["plan"]["free_sections"])]
    return "\n".join(ln for ln in "\n".join(keep).splitlines() if not ln.lstrip().startswith("|"))


def plan_paths(root: Path, plan_text: str) -> list[str]:
    """Every path the plan names in backticks that is a file or folder in the repository."""
    out = []
    for m in _PATHISH.finditer(plan_text):
        p = m.group(1).rstrip("/.")
        if ("/" in p or "." in p) and p not in out and (root / p).exists():
            out.append(p)
    return out


_REFRESH_BLOCK = re.compile(rf"^[ \t]*{re.escape(REFRESH_START)}[ \t]*$.*?^[ \t]*{re.escape(REFRESH_END)}[ \t]*$",
                            re.M | re.S)


def refresh_span(text: str) -> tuple[int, int] | None:
    """Where the refresh block is: its markers each alone on a line. A marker quoted in prose is not one."""
    m = _REFRESH_BLOCK.search(text)
    return (m.start(), m.end()) if m else None


def strip_refresh(text: str) -> str:
    span = refresh_span(text)
    return text if span is None else text[:span[0]] + text[span[1]:]


def refresh_rows(root: Path, cfg: dict, plan_text: str, graph: dict | None = None) -> list[dict]:
    """[{slug, route, sha256}]. Raises ValueError on a rule whose text is not its manifest row: what would be
    served is not what was recorded, and nothing is written."""
    graph = graph or cg.build(root, cfg)
    corpus = {s: c for s, c in corpus_now(root, cfg).items() if c["meta"].get("in_force", True)}
    head = latest(load_manifest(root / cfg["paths"]["rules_manifest"]))
    paths = plan_paths(root, plan_text)
    rows: dict[str, str] = {}
    for r in rank(corpus, plan_work(plan_text, cfg), paths, rule_files(graph), limit=cfg["memory"]["replay_top"]):
        rows.setdefault(r["slug"], "task (rules_for_task over the plan's work)")
    tied = rule_files(graph)
    for p in paths:
        for slug in sorted(corpus):
            kind, value = route(corpus[slug]["meta"])
            listed = kind == "file" and isinstance(value, list) and cg.norm(p) in {cg.norm(str(v)) for v in value}
            if listed:
                rows.setdefault(slug, f"file (recall: file, `{p}`)")
            elif cg.norm(p) in tied.get(slug, set()):
                rows.setdefault(slug, f"file (the lookup, `{p}`)")
    out = []
    for slug, why in rows.items():
        row = head.get(slug)
        if row is None or sha_of(corpus[slug]["text"]) != row["sha256"]:
            raise ValueError(f"{slug}: its text is not its latest manifest row, so the copy served would not be the "
                             "one recorded. Run `rig memory --write` (or `rig regen`) if the change is meant, then refresh")
        out.append({"slug": slug, "route": why, "sha256": row["sha256"]})
    return out


def refresh_block(rows: list[dict], n_paths: int, now: str) -> str:
    out = [REFRESH_START, f"Written by `rig memory --refresh` at {now}: rules for the plan's work, and every rule "
                          f"tied to one of the {n_paths} paths it names. Hash: the rule's latest manifest row.", "",
           "| rule | route | sha256 |", "|---|---|---|"]
    out += [f"| {r['slug']} | {r['route']} | {r['sha256']} |" for r in rows]
    return "\n".join(out + [REFRESH_END])


def refresh(root: Path, cfg: dict, plan: Path, now: str | None = None) -> list[dict]:
    """Write the refresh block into an approved plan: between its markers, or as `## Recall refresh` at the end."""
    from .plan_gate import approval_record, record_problems
    text = plan.read_text(encoding="utf-8").replace("\r\n", "\n")
    if record_problems(approval_record(text)):
        raise ValueError(f"{plan.name} has no complete approval record: the refresh is written after the approval")
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = refresh_rows(root, cfg, text)
    block = refresh_block(rows, len(plan_paths(root, text)), now)
    span = refresh_span(text)
    if span:
        text = text[:span[0]] + block + text[span[1]:]
    else:
        text = text.rstrip("\n") + "\n\n## Recall refresh\n\n" + block + "\n"
    plan.write_text(text, encoding="utf-8", newline="\n")
    return rows


def refresh_problems(root: Path, cfg: dict, plan_text: str) -> list[str]:
    """What the plan gate refuses code for, once the refresh is required: no block, or a hash no longer current."""
    span = refresh_span(plan_text)
    if span is None:
        return ["no recall refresh: run `rig memory --refresh <plan>` after the approval, before code (it writes "
                "the rules the work needs into the plan)"]
    head = latest(load_manifest(root / cfg["paths"]["rules_manifest"]))
    out = []
    for m in re.finditer(r"^\|\s*([a-z0-9][a-z0-9-]*)\s*\|[^|\n]*\|\s*([0-9a-f]{64})\s*\|",
                         plan_text[span[0]:span[1]], re.M):
        slug, sha = m.groups()
        if slug not in head or head[slug]["sha256"] != sha:
            out.append(f"the recall refresh served {slug} at {sha[:12]}, and its text has changed since: run "
                       "`rig memory --refresh <plan>` again and read what changed")
    return out


# ---------------------------------------------------------------------- health

class Result:
    def __init__(self, n: int, name: str):
        self.n, self.name, self.status, self.lines = n, name, "PASS", []

    def fail(self, msg: str) -> None:
        self.status = "FAIL"
        self.lines.append(f"FAIL {msg}")

    def warn(self, msg: str) -> None:
        self.status = "WARN" if self.status == "PASS" else self.status
        self.lines.append(f"WARN {msg}")

    def note(self, msg: str) -> None:
        self.lines.append(f"     {msg}")


def _delivered(slug: str, c: dict, root: Path, cfg: dict, corpus: dict, graph: dict, topics: dict) -> str | None:
    """Exercise one rule's route. None when it delivered, else why it did not."""
    kind, value = route(c["meta"])
    if kind == "file":
        missed = [p for p in value if f"rule:{slug}" not in graph["file_index"].get(cg.norm(str(p)), [])]
        return f"the file lookup does not return it for {', '.join(map(str, missed))}" if missed else None
    if kind == "task":
        cue = " ".join(str(t) for t in c["meta"].get("trigger") or []) or str(c["meta"].get("description", ""))
        top = cfg["memory"]["replay_top"]
        return None if slug in [r["slug"] for r in rank(corpus, cue, limit=top)] else \
            f"ranking rules for its own triggers does not put it in the top {top}"
    if kind in ("mechanism", "authority"):
        return "; ".join(route_problems(slug, c["meta"], root, cfg, topics)) or None
    line = index_lines(root, cfg).get(slug)              # resident: delivered by its line in the index
    if line is None:
        return f"it is resident and has no line in {cfg['memory']['index']}"
    return None if line.endswith(": " + _hook(c)) else f"its line in {cfg['memory']['index']} is not its current hook"


def health(root: Path, cfg: dict) -> list[Result]:
    corpus = corpus_now(root, cfg)
    rows = load_manifest(root / cfg["paths"]["rules_manifest"])
    head, topics, graph = latest(rows), librarian.load_topics(root, cfg), cg.build(root, cfg)
    probs = manifest_problems(rows, corpus, committed_manifest(root, cfg), retired(root, cfg))
    results = []

    r = Result(1, "integrity")
    for p in probs:
        if p.startswith("INTEGRITY"):
            r.fail(p)
    r.note(f"{len(head)} rules, {len(rows)} versions in the manifest")
    results.append(r)

    r = Result(2, "nothing lost")
    for p in probs:
        if p.startswith(("FORGOTTEN", "REWRITTEN")):
            r.fail(p)
    base = baseline(root, cfg)
    if base:
        gone = [ln for ln in _git(root, "log", f"{base}..HEAD", "--diff-filter=D", "--name-only", "--format=", "--",
                                  *rig_config.rule_paths(cfg)).splitlines() if ln.strip().endswith(".md")]
        for path in gone:
            if path.rsplit("/", 1)[-1][:-3] not in retired(root, cfg) | set(corpus):
                r.fail(f"{path} was deleted after the baseline {base} with no ruling")
    else:
        r.note("no baseline commit is configured (memory.baseline); deletions before the manifest are not checked")
    for slug in sorted(retired(root, cfg)):
        r.note(f"{slug} was retired by a recorded ruling")
    results.append(r)

    r = Result(3, "completeness")
    kinds: dict[str, int] = {}
    for slug, c in sorted(corpus.items()):
        for p in route_problems(slug, c["meta"], root, cfg, topics):
            r.fail(p)
        kinds[route(c["meta"])[0]] = kinds.get(route(c["meta"])[0], 0) + 1
    lines = index_lines(root, cfg)
    for slug, c in sorted(corpus.items()):
        if resident(c) and slug not in lines:
            r.fail(f"{slug}: resident, and has no line in {cfg['memory']['index']}: no session is given it")
    r.note("routes: " + (", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "no rules"))
    results.append(r)

    r = Result(4, "live recall")
    exercised = 0
    for slug, c in sorted(corpus.items()):
        if route(c["meta"])[0] not in KINDS:
            continue                                      # already failed under completeness
        if not c["meta"].get("in_force", True):
            continue                                      # proposed or declined: no session is meant to get it
        exercised += 1
        why = _delivered(slug, c, root, cfg, corpus, graph, topics)
        if why:
            r.fail(f"{slug}: {why}")
        elif slug in head and not verify_copy(c["text"], head[slug]["sha256"]):
            r.fail(f"{slug}: the delivered copy does not match the hash recorded when it was written")
    r.note(f"{exercised} routes exercised, each delivered copy hash-checked"
           + (f"; {len(corpus) - exercised} out of force, not exercised" if len(corpus) > exercised else ""))
    results.append(r)

    r = Result(5, "canaries")
    canaries = load_canaries(root, cfg)
    for slug in canaries:
        if slug not in corpus:
            r.fail(f"{slug} is named as a canary and no such rule exists")
        elif slug not in head or not verify_copy(corpus[slug]["text"], head[slug]["sha256"]):
            r.fail(f"{slug}: the canary's copy does not match the manifest")
        elif _delivered(slug, corpus[slug], root, cfg, corpus, graph, topics):
            r.fail(f"{slug}: the canary's route did not deliver it")
    if not canaries:
        r.warn(f"no canaries are named in {cfg['paths']['recall_canaries']}; the {cfg['owner_role']} names the "
               "rules that must always be recalled")
    else:
        r.note(f"{len(canaries)} canaries exercised, never sampled")
    results.append(r)
    results.append(outside_the_repository(root, cfg))
    results.append(refresh_against_need(root, cfg))
    results.append(route_changes(root, cfg, corpus))
    results.append(duties_since_refresh(root, cfg))
    results.append(equivalence_with_baseline(root, cfg, corpus, rows))
    return results


# Health checks 7 to 10 (H-16, decision 8).

def baseline(root: Path, cfg: dict) -> str | None:
    """The baseline commit. `install` (what bootstrap writes) is the commit that added rig.config.json: the one
    that installed the harness. None until that commit exists."""
    base = cfg["memory"]["baseline"]
    if base != "install":
        return base
    first = _git(root, "log", "--diff-filter=A", "--format=%H", "--", rig_config.CONFIG_NAME).split()
    return first[-1] if first else None

def _served(plan_text: str) -> set[str]:
    span = refresh_span(plan_text or "")
    return set() if span is None else set(re.findall(r"^\|\s*([a-z0-9][a-z0-9-]*)\s*\|", plan_text[span[0]:span[1]], re.M))


def refresh_against_need(root: Path, cfg: dict) -> Result:
    """Check 7. Each unit since `memory.refresh_from`: every rule its entry's `pattern:` tags say it needed was
    resident when it began, or in its plan's refresh block."""
    r, since = Result(7, "refresh against need"), cfg["memory"]["refresh_from"]
    if not since:
        r.note("memory.refresh_from is not set: no unit is held to the refresh")
        return r
    grammar, n = Grammar(cfg["grammar"]), 0
    for e in changelog.read(root / cfg["paths"]["change_log"]):
        ann = grammar.parse_annotation(e["text"]) or {}
        if e["date"] < since or not ann.get("pattern"):
            continue
        sha, _ = entry_commit(root, cfg, e)
        parent = _git(root, "rev-parse", f"{sha}^").strip() if sha else ""
        if not parent:
            r.note(f"{e['id']}: no commit to read it at")
            continue
        n += 1
        then = corpus_at(root, cfg, parent)
        served = _served(_git(root, "show", f"{sha}:{ann['plan']}") if ann.get("plan") else "")
        for slug in ann["pattern"]:
            if slug not in then:
                r.note(f"{e['id']}: {slug} was born in this unit")
            elif not (resident(then[slug]) or slug in served):
                r.fail(f"{e['id']} needed {slug}, which was neither resident nor in its plan's refresh block")
    r.note(f"{n} unit(s) since {since} with pattern: tags checked")
    return r


def _records(root: Path, cfg: dict) -> list[Path]:
    d = root / cfg["memory"]["health_records"]
    return sorted(d.glob("*.md")) if d.is_dir() else []


def _routes_in(path: Path) -> dict[str, str]:
    m = re.search(r"<!-- routes: (\{.*?\}) -->", path.read_text(encoding="utf-8"), re.S)
    try:
        return json.loads(m.group(1)) if m else {}
    except ValueError:
        return {}


def routes_now(corpus: dict) -> dict[str, str]:
    return {s: route(c["meta"])[0] for s, c in sorted(corpus.items()) if c["meta"].get("in_force", True)}


def route_changes(root: Path, cfg: dict, corpus: dict, before: dict | None = None, since: str | None = None) -> Result:
    """Check 8. Every route that changed since the last dated record is named with the ruling that allowed it."""
    r = Result(8, "route changes, with their rulings")
    if before is None:
        recs = _records(root, cfg)
        if not recs:
            r.note(f"no record yet under {cfg['memory']['health_records']}: `rig memory --health --record` writes one")
            return r
        before, since = _routes_in(recs[-1]), recs[-1].name
    ruled, now = route_rulings(root, cfg), routes_now(corpus)
    changed = sorted(s for s in set(before) | set(now) if before.get(s, "always") != now.get(s, "always"))
    for s in changed:
        frm, to = before.get(s, "always"), now.get(s, "always")
        if to == "always" or s in ruled:
            r.note(f"{s}: {frm} -> {to}" + (f", ruling route:{s} ({ruled[s].get('date', '?')})" if s in ruled else
                                            ", back in the index"))
        else:
            r.fail(f"{s}: {frm} -> {to} since {since}, with no standing ruling route:{s}")
    if not changed:
        r.note(f"no route changed since {since}")
    return r


MEMORY_DUTIES = ("two_strike", "plan")        # duties that hold only when the right rule reached the session


def duties_since_refresh(root: Path, cfg: dict) -> Result:
    """Check 9. The memory-dependent duties of the scorecard, units since `refresh_from` against those before."""
    from . import scorecard
    r, since = Result(9, "memory-dependent duties against the trend"), cfg["memory"]["refresh_from"]
    if not since:
        r.note("memory.refresh_from is not set: there is no before and after")
        return r
    rows = list(scorecard.latest_rows(scorecard.load_series(root, cfg)).values())
    tally = {"before": [0, 0], "after": [0, 0]}
    for row in rows:
        side = tally["after" if str(row.get("date", "")) >= since else "before"]
        for d in MEMORY_DUTIES:
            got = (row.get("A") or {}).get(d) or {}
            side[0] += got.get("k", 0)
            side[1] += got.get("n", 0)
    (bk, bn), (ak, an) = tally["before"], tally["after"]
    if not an or not bn:
        r.note(f"{', '.join(MEMORY_DUTIES)}: {ak}/{an} since {since}, {bk}/{bn} before: not enough to compare")
    elif ak / an < bk / bn:
        r.fail(f"{', '.join(MEMORY_DUTIES)} held {ak}/{an} since {since}, below {bk}/{bn} before it: read the "
               "units' scorecards for the rule that did not reach them")
    else:
        r.note(f"{', '.join(MEMORY_DUTIES)}: {ak}/{an} since {since}, against {bk}/{bn} before")
    return r


def equivalence_with_baseline(root: Path, cfg: dict, corpus: dict, rows: list[dict]) -> Result:
    """Check 10. Every rule of the baseline is still in the index (or ruled off it, or retired), and its text is the
    baseline's or one whose manifest chain leads back to it."""
    r, base = Result(10, "equivalence with the baseline"), baseline(root, cfg)
    if not base:
        r.note("no baseline commit is configured (memory.baseline): equivalence is not checked")
        return r
    try:
        then = corpus_at(root, cfg, base)
    except (OSError, ValueError, rig_rules.RuleError) as e:
        r.fail(f"the baseline {base} cannot be read: {e}")
        return r
    gone, ruled, lines = retired(root, cfg), route_rulings(root, cfg), index_lines(root, cfg)
    renamed = rig_rules.former_names(corpus)
    versions: dict[str, set[str]] = {}
    for row in rows:
        versions.setdefault(row["slug"], set()).add(row["sha256"])
    for slug, c in sorted(then.items()):
        if not c["meta"].get("in_force", True) or slug in gone:
            continue
        now = renamed.get(slug, slug)
        if now not in corpus:
            r.fail(f"{slug}, in the baseline, is gone with no ruling")
        elif now not in lines and now not in ruled:
            r.fail(f"{now}, in the baseline, has no line in the index and no ruling route:{now}")
        elif sha_of(c["text"]) not in versions.get(now, set()) | versions.get(slug, set()):
            r.fail(f"{now}: no version in the manifest is the baseline's text; its chain does not lead back to it")
    r.note(f"{len(then)} rule(s) at the baseline {base[:12]}")
    return r


def write_record(root: Path, cfg: dict, results: list[Result], corpus: dict, now: str | None = None) -> Path:
    """`--record`: the dated record of a health run, with the routes as they stand, which check 8 reads next time."""
    now = now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    d = root / cfg["memory"]["health_records"]
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"{now[:10]}.md"
    n = 2
    while path.exists():
        path, n = d / f"{now[:10]}-{n}.md", n + 1
    body = ["---", "librarian:", "  class: record", f'  as_of: "{now[:10]}"', "---",
            f"# Memory health, {now}", "", "Written by `rig memory --health --record`. A record: true as of its date.",
            "", "```", render_health(results), "```", "",
            f"<!-- routes: {json.dumps(routes_now(corpus), sort_keys=True)} -->", ""]
    path.write_text("\n".join(body), encoding="utf-8", newline="\n")
    return path


# What an agent keeps on the machine, outside the repository. It is not shared
# with the team, not hash-checked, and the agent's own cleanup can delete it.
def _claude_project_dir(root: Path, home: Path) -> Path:
    return home / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root.resolve()))


def _json_or_none(path: Path) -> dict | None:
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def outside_the_repository(root: Path, cfg: dict, home: Path | None = None) -> Result:
    """Check 6. Nothing the harness relies on may live only where an agent can purge it."""
    r, home, want = Result(6, "outside the repository"), home or Path.home(), cfg["memory"]["retention_days"]
    _cut_files(r, root, cfg, home)
    if not (root / ".claude").is_dir():
        r.note("no agent in use here is known to delete its own session records")
        return r
    found = None
    for path in (root / ".claude/settings.local.json", root / ".claude/settings.json", home / ".claude/settings.json"):
        doc = _json_or_none(path)
        if doc is not None and "cleanupPeriodDays" in doc:
            found = (path, doc["cleanupPeriodDays"])
            break
    if found is None:
        r.fail("Claude Code deletes session transcripts after 30 days by default, and no settings file sets "
               f"cleanupPeriodDays. A plan's approval is proven from them. Set it to {want} or more in "
               + (".claude/settings.local.json" if rig_config.personal(cfg) else ".claude/settings.json"))
    elif not isinstance(found[1], int) or isinstance(found[1], bool) or found[1] < want:
        r.fail(f"{found[0].name} sets cleanupPeriodDays to {found[1]!r}: session transcripts, which prove a plan's "
               f"approval, are deleted after that many days. Set it to {want} or more")
    else:
        r.note(f"session transcripts are kept {found[1]} days ({found[0].name})")
    mem = _claude_project_dir(root, home) / "memory"
    notes = sorted(p for p in mem.rglob("*") if p.is_file()) if mem.is_dir() else []
    if notes:
        r.warn(f"{len(notes)} file(s) of agent memory are kept outside the repository ({mem}). They are not shared "
               "with the team, not checked, and the agent can delete them. Move them in with the person: "
               f"rig harvest lists them; what matters becomes a rule under {cfg['paths']['rules']}, then the person "
               "runs rig harvest --delete")
    elif mem.is_dir() or _claude_project_dir(root, home).is_dir():
        r.note("the agent keeps no memory of its own for this project outside the repository")
    else:
        r.note("the agent's own folder for this project was not found on this machine: its memory was not measured")
    return r


def _cut_files(r: Result, root: Path, cfg: dict, home: Path) -> None:
    """Decision 4: any session that was given the index or the instruction file cut fails check 6."""
    import os
    folder = Path(os.environ["INTELLIRIG_TRANSCRIPTS"]) if os.environ.get("INTELLIRIG_TRANSCRIPTS") \
        else _claude_project_dir(root, home)
    for name, day in truncated_sessions(folder, cfg["memory"]["truncation_notices"]):
        r.fail(f"a session on {day} ({name}) was given the memory index or the instruction file cut: shorten it "
               f"under memory.index_budget ({cfg['memory']['index_budget']} bytes)")


def truncated_sessions(folder: Path, notices: list[str]) -> list[tuple[str, str]]:
    """[(transcript, day)] where what the session was given says a loaded file arrived cut. The agent's own turns
    are not read: an agent quoting the notice is not a session that got a cut file."""
    pats = [re.compile(p, re.I) for p in notices]
    pre = re.compile(r"(?i)(memory|claude)\.md")
    out = []
    for f in sorted(folder.glob("*.jsonl")) if folder.is_dir() else []:
        try:
            data = f.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if not pre.search(data):
            continue
        for line in data.splitlines():
            if not pre.search(line):
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if not (isinstance(rec, dict) and _injected(rec)):
                continue
            # H-17, D-H-16-3: the patterns are read against the record's decoded text, one line at a time. In the
            # encoded record a line break is the two characters `\n`, so a pattern meant for one line ran across a
            # whole git-status snapshot.
            if any(p.search(ln) for ln in _texts_of(rec) for p in pats):
                out.append((f.name, str(rec.get("timestamp", ""))[:10] or "?"))
                break
    return out


def _texts_of(rec) -> list[str]:
    """Every line of every string a record holds, decoded."""
    out, stack = [], [rec]
    while stack:
        v = stack.pop()
        if isinstance(v, str):
            out += v.splitlines()
        elif isinstance(v, dict):
            stack += v.values()
        elif isinstance(v, list):
            stack += v
    return out


def _injected(rec: dict) -> bool:
    """A record the agent itself put into the session: a system notice, an attachment (a loaded file), or a meta
    user record. Never the agent's own turns, a tool's output, a subagent's prompt, a copy of a request, or what the
    person typed: any of those can quote the notice without a file having been cut."""
    kind = rec.get("type")
    return kind in ("system", "attachment") or (kind == "user" and bool(rec.get("isMeta")))


def render_health(results: list[Result]) -> str:
    out = []
    for r in results:
        out.append(f"[{r.status}] {r.n} {r.name}")
        out += [f"    {ln}" for ln in r.lines]
    worst = "FAIL" if any(r.status == "FAIL" for r in results) else "WARN" if any(r.status == "WARN" for r in results) else "PASS"
    return "\n".join(out + [f"memory health: {worst}"])


# ---------------------------------------------------------------------- replay

def _context_of(plan_text: str) -> str:
    m = re.search(r"^##\s+Context\b.*?\n(.*?)(?=^##\s|\Z)", plan_text or "", re.S | re.M)
    return m.group(1).strip() if m else ""


def _audit_token(entry: dict) -> str | None:
    from .release_artifacts import token
    return token(entry, "audit")


def replay(root: Path, cfg: dict) -> dict:
    """For every change-log entry that struck a rule: would each route have
    delivered that rule to the work, judged against the corpus AS IT STOOD at
    the parent of the entry's commit? A rule's text grows as strikes are added
    and often names the files of the unit that struck it, so replaying against
    today's corpus would credit a route with knowledge that unit created."""
    grammar, top = Grammar(cfg["grammar"]), cfg["memory"]["replay_top"]
    rows, unreplayable, per = [], [], {}
    for e in sorted(changelog.read(root / cfg["paths"]["change_log"]), key=lambda x: (x["date"], -x["line"])):
        ann = grammar.parse_annotation(e["text"]) or {}
        needs = list(ann.get("pattern") or [])
        sha = None
        # A rule the unit's audit answers in its rules read was one the work needed, struck or not (H-18, R10).
        audit = _audit_token(e)
        if audit and audit != "waived":
            sha, _ = entry_commit(root, cfg, e)
            from . import lookup
            answered = lookup.answers(_git(root, "show", f"{sha}:{audit}") if sha else "")
            needs += [r for r, a in answered.items() if lookup.answered(a) and r not in needs]
        if not needs:
            continue
        if sha is None:
            sha, _ = entry_commit(root, cfg, e)
        parent = _git(root, "rev-parse", f"{sha}^").strip() if sha else ""
        if not parent:
            unreplayable.append(e["id"])
            continue
        then = corpus_at(root, cfg, parent)
        files = {f.strip() for f in _git(root, "show", "--name-only", "--format=", sha).splitlines() if f.strip()}
        try:
            graph = json.loads(_git(root, "show", f"{parent}:{cfg['paths']['causal_graph']}") or "null")
        except json.JSONDecodeError:
            graph = None
        tied = rule_files(graph)
        plan_text = _git(root, "show", f"{sha}:{ann['plan']}") if ann.get("plan") else ""
        context = _context_of(plan_text)
        ranked = [r["slug"] for r in rank(then, context, limit=top)] if context else None
        for slug in needs:
            s = per.setdefault(slug, {"needs": 0, "births": 0, "file": 0, "task": 0, "task_evaluated": 0, "mechanism": 0})
            if slug not in then:
                s["births"] += 1                          # a need for a rule that did not exist yet is a birth
                rows.append({"unit": e["id"], "date": e["date"], "slug": slug, "birth": True})
                continue
            meta = then[slug]["meta"]
            kind, value = route(meta)
            mine = set(tied.get(slug, ())) | ({cg.norm(str(p)) for p in value} if kind == "file" and isinstance(value, list) else set())
            enf = meta.get("enforcement") if isinstance(meta.get("enforcement"), dict) else {}
            hit = {"file": bool(mine & files), "task": None if ranked is None else slug in ranked,
                   "mechanism": enf.get("kind") in cfg["compiler"]["promoted_kinds"]}
            rows.append({"unit": e["id"], "date": e["date"], "slug": slug, "birth": False, **hit})
            s["needs"] += 1
            s["file"] += hit["file"]
            s["mechanism"] += hit["mechanism"]
            s["task_evaluated"] += hit["task"] is not None
            s["task"] += bool(hit["task"])
    verdict = {}
    for slug, s in sorted(per.items()):
        if not s["needs"]:
            verdict[slug] = "unproven: no replayable need"
            continue
        proven = [k for k in ("file", "mechanism") if s[k] == s["needs"]]
        if s["task_evaluated"] == s["needs"] and s["task"] == s["needs"]:
            proven.append("task")
        # One miss and the rule stays resident: a route is proven only when it reached every need.
        verdict[slug] = "proven: " + ", ".join(proven) if proven else "missed by every route: stays resident"
    return {"rows": rows, "per_rule": per, "verdict": verdict, "unreplayable": unreplayable, "top": top}


def render_replay(res: dict) -> str:
    out = [f"{len({r['unit'] for r in res['rows']})} unit(s) replayed against the corpus as of each one"]
    mark = {True: "yes", False: "no", None: "n/a"}
    for r in res["rows"]:
        out.append(f"  {r['date']}  {r['slug']:<44} " + ("BIRTH: the rule did not exist yet" if r["birth"] else
                   f"file {mark[r['file']]:<3} task {mark[r['task']]:<3} mechanism {mark[r['mechanism']]}"))
    out += [f"  {slug}: {v}" for slug, v in res["verdict"].items()]
    if res["unreplayable"]:
        out.append(f"  not replayable (no parent commit): {', '.join(res['unreplayable'])}")
    return "\n".join(out + ["Nothing here moves a rule. The report is the evidence a ruling is made from; "
                            "`task` is n/a where the unit cited no plan with a Context section."])


# ------------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="intellirig.memory", description=__doc__.splitlines()[0])
    for flag in ("--check", "--write", "--health", "--replay", "--json", "--record"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--for-task", metavar="WORK")
    ap.add_argument("--files", nargs="*", default=[])
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--refresh", metavar="PLAN", help="write the recall refresh into an approved plan")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        if a.refresh:
            plan = Path(a.refresh) if Path(a.refresh).is_absolute() else root / a.refresh
            if not plan.is_file():
                raise ValueError(f"no plan at {a.refresh}")
            rows = refresh(root, cfg, plan)
            print("\n".join([f"  {r['slug']:<56} {r['route']}" for r in rows] +
                            [f"wrote the recall refresh into {plan.relative_to(root).as_posix()}: {len(rows)} rule(s). "
                             "Read each one before the work it applies to"]))
        elif a.write:
            filed_now = file_own(root, cfg)              # H-16 Amendment 1: `rig update` writes through here
            if filed_now:
                print(f"filed under \"{OWN_SECTION}\" in the memory index: {', '.join(filed_now)}")
            added = write(root, cfg)
            print("\n".join([f"  {r['slug']} v{r['version']}" for r in added] +
                            [f"wrote {cfg['paths']['rules_manifest']}: {len(added)} new version(s)"]))
        elif a.for_task:
            rows = for_task(root, cfg, a.for_task, a.files, a.limit)
            print(json.dumps(rows, indent=1) if a.json else render_ranked(rows, a.for_task))
        elif a.health:
            results = health(root, cfg)
            print(render_health(results))
            if a.record:
                path = write_record(root, cfg, results, corpus_now(root, cfg))
                print(f"recorded in {path.relative_to(root).as_posix()}: stage it")
            return 1 if any(r.status == "FAIL" for r in results) else 0
        elif a.replay and rig_config.personal(cfg):
            from . import personal
            print(personal.history_note("memory --replay"))
        elif a.replay:
            res = replay(root, cfg)
            print(json.dumps(res, indent=1) if a.json else render_replay(res))
        else:
            code, lines = check(root, cfg)
            print("\n".join(lines))
            return code
    except (rig_config.ConfigError, rig_rules.RuleError, librarian.LibrarianError, ValueError) as e:
        print(f"intellirig.memory: {e.__class__.__name__}: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
