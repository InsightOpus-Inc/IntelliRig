# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The librarian: every document classified, catalogued, and answerable.

WHY: a session that needs a fact finds three documents that state it, written
at different times, and nothing says which one is current. The librarian makes
the documentation a classified corpus with one authority per topic.

  class      every corpus document is `living` (current truth, kept current),
             `record` (true as of a date, never updated), `generated` (built
             from code or data by a tool) or `template`.
  authority  a topic has ONE authority: a document, a code file, or a probe.
             Runtime state is answered with a probe, never with prose.
  catalogue  a generated store of one card per document. A document edited
             without regenerating the catalogue fails the commit, so reads go
             through the librarian and writes go through the catalogue.

A document declares itself in its frontmatter:

    ---
    librarian:
      class: record
      as_of: "2026-03-01"      # records and templates: when it was last true
      topics: [deploys]        # optional
      authority: [deploys]     # only where this document IS the answer
      supersedes: docs/old.md  # optional; superseded_by likewise
    ---

A file that cannot carry frontmatter is classified in rig.config.json
(`librarian.declared`, a glob to a class).

    python -m intellirig.librarian --check        # the gate (inert until librarian.enforce)
    python -m intellirig.librarian --write        # regenerate the catalogue
    python -m intellirig.librarian --ask "..."    # one authoritative answer
    python -m intellirig.librarian --locate "..." # ranked cards
    python -m intellirig.librarian --authority T  # who answers topic T
    python -m intellirig.librarian --conflicts    # open contradictions, settled ones
    python -m intellirig.librarian --classify     # propose classes for unclassified documents
    python -m intellirig.librarian --backfill [--apply]   # write the reviewed proposal into frontmatter

See spec/librarian.md.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import unquote

import yaml

from . import config as rig_config, rules as rig_rules, settlement

RIG = {
    "scope": "harness", "block": "librarian", "role": "gate",
    "fires": ["plan", "edit", "commit-l1", "on-demand"],
    "reads": ["docs", "topics", "rulings", "probes", "rules"], "writes": ["doc-catalog"],
    "summary": "classifies, catalogues and answers for the documentation; --check is a level-1 gate",
}

BLOCK = "librarian"
CLASSES = ("living", "record", "generated", "template")
DATED = ("record", "template")                 # classes that state when they were true
KEYS = {"class", "as_of", "topics", "authority", "supersedes", "superseded_by"}
AUTHORITY_KINDS = ("doc", "code", "probe")

_FRONT = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
_HEADING = re.compile(r"^(#{1,4})\s+(.+?)\s*#*\s*$", re.M)
_LINK = re.compile(r"\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}$")
_STOP = {"the", "a", "an", "is", "are", "was", "or", "and", "of", "to", "in", "on", "for", "how",
         "what", "why", "who", "do", "does", "it", "this", "that", "with", "where", "which"}
_LESSON = {"lesson", "lessons", "learnt", "learned", "gotcha", "gotchas", "mistake", "mistakes",
           "trap", "traps", "pitfall", "pitfalls", "footgun", "footguns"}


class LibrarianError(Exception):
    pass


# ---------------------------------------------------------------------- corpus

def _matches(rel: str, glob: str) -> bool:
    return fnmatch.fnmatch(rel, glob) or (glob.endswith("/**") and rel.startswith(glob[:-2]))


def corpus_paths(root: Path, cfg: dict) -> list[str]:
    """Repository-relative paths of every corpus document, sorted."""
    lib = cfg["librarian"]
    out = set()
    for glob in lib["include"]:
        for p in root.glob(glob):
            if not p.is_file():
                continue
            rel = p.relative_to(root).as_posix()
            if rel.startswith(".git/") or any(_matches(rel, x) for x in lib["exclude"]):
                continue
            out.add(rel)
    return sorted(out)


def read_front(text: str, name: str = "<doc>") -> tuple[dict | None, str]:
    """(frontmatter or None, body). Frontmatter that does not parse is an error:
    a reader that skips what it cannot parse stays green while documents go
    unclassified."""
    m = _FRONT.match(text)
    if not m:
        return None, text
    try:
        front = yaml.safe_load(m.group(1))
    except yaml.YAMLError as e:
        raise LibrarianError(f"{name}: frontmatter is not valid YAML: {e}") from e
    if front is None:
        front = {}
    if not isinstance(front, dict):
        raise LibrarianError(f"{name}: frontmatter must be a mapping")
    return front, text[m.end():]


def _declared(rel: str, root: Path, cfg: dict) -> tuple[str | None, str | None]:
    """(class, who declared it) for a document without its own librarian block."""
    for glob, cls in cfg["librarian"]["declared"].items():
        if _matches(rel, glob):
            return cls, "config"
    # Documents the harness itself defines: the two logs are appended to for
    # the life of the project; a plan is a record of what was approved.
    if rel in (cfg["paths"]["change_log"], cfg["paths"]["harness_log"]):
        return "living", "harness"
    if rel.startswith(cfg["paths"]["plans"].rstrip("/") + "/"):
        return "record", "harness"
    if rel.startswith(cfg["paths"]["scorecards"].rstrip("/") + "/"):
        return "generated", "harness"                     # rendered from the series by rig.scorecard
    return None, None


def _as_list(v) -> list[str]:
    if v is None:
        return []
    return [str(x) for x in v] if isinstance(v, list) else [str(v)]


def _link_target(raw: str) -> str | None:
    """The file part of a link, or None when it is not a repository link."""
    if raw.startswith(("#", "/", "<")) or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", raw):
        return None                                   # anchor, absolute, scheme or drive path
    t = unquote(raw.split("#", 1)[0].split("?", 1)[0])
    return t or None


def slug(heading: str) -> str:
    return re.sub(r"\s+", "-", re.sub(r"[^a-z0-9 _-]", "", heading.lower()).strip())


def build(root: Path, cfg: dict) -> dict:
    """The catalogue: one card per corpus document. Pure function of the files."""
    cards, inbound, broken, unreadable = [], {}, [], []
    root_r = root.resolve()
    for rel in corpus_paths(root, cfg):
        p = root / rel
        text = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        try:
            front, body = read_front(text, rel)
        except LibrarianError as e:
            unreadable.append(str(e))
            front, body = None, text
        lib = (front or {}).get(BLOCK)
        if lib is not None and not isinstance(lib, dict):
            unreadable.append(f"{rel}: the librarian block must be a mapping")
            lib = None
        if lib is not None:
            cls, by = lib.get("class"), "frontmatter"
        else:
            cls, by = _declared(rel, root, cfg)
            lib = {}
            approved = (front or {}).get("approved") if by == "harness" and cls == "record" else None
            if isinstance(approved, dict) and _ISO.match(str(approved.get("at") or "")[:10]):
                lib = {"as_of": str(approved["at"])[:10]}     # a plan is true as of its approval (H-16)
        # Fenced blocks and inline code hold illustrative text; anything
        # link-shaped inside them is not a link.
        scan = re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", body, flags=re.S))
        heads = _HEADING.findall(scan)
        title = next((h for lvl, h in heads if lvl == "#"), p.stem)
        n_links = n_broken = 0
        for raw in _LINK.findall(scan):
            t = _link_target(raw)
            if t is None:
                continue
            n_links += 1
            tgt = p.parent / t
            if tgt.exists():
                try:
                    trel = tgt.resolve().relative_to(root_r).as_posix()
                    inbound[trel] = inbound.get(trel, 0) + 1
                except ValueError:
                    pass
            else:
                n_broken += 1
                broken.append({"in": rel, "target": t})
        cards.append({
            "path": rel, "class": cls, "declared_by": by, "title": title.strip(),
            "topics": _as_list(lib.get("topics")), "authority": _as_list(lib.get("authority")),
            "as_of": None if lib.get("as_of") is None else str(lib.get("as_of")),
            "supersedes": lib.get("supersedes"), "superseded_by": lib.get("superseded_by"),
            "unknown_keys": sorted(set(lib) - KEYS),
            "headings": [h for _, h in heads][:40],
            "links_total": n_links, "links_broken": n_broken,
            # Any edit changes the digest, so any edit makes the stored catalogue stale.
            "digest": hashlib.sha256(text.encode("utf-8")).hexdigest()[:12],
        })
    for c in cards:
        c["inbound"] = inbound.get(c["path"], 0)
    counts: dict[str, int] = {}
    for c in cards:
        key = str(c["class"] or "unclassified")
        counts[key] = counts.get(key, 0) + 1
    return {
        "generated_by": "python -m intellirig.librarian --write",
        "cards": cards,
        "broken_links": sorted(broken, key=lambda b: (b["in"], b["target"])),
        "unreadable": sorted(unreadable),
        "stats": {"documents": len(cards), "by_class": dict(sorted(counts.items())),
                  "broken_links": len(broken)},
    }


def to_text(cat: dict) -> str:
    return json.dumps(cat, indent=1, ensure_ascii=False) + "\n"


def stored(root: Path, cfg: dict) -> str | None:
    p = root / cfg["paths"]["doc_catalog"]
    return p.read_text(encoding="utf-8") if p.is_file() else None


def write(root: Path, cfg: dict, cat: dict | None = None) -> Path:
    p = root / cfg["paths"]["doc_catalog"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(to_text(cat or build(root, cfg)), encoding="utf-8", newline="\n")
    return p


# ---------------------------------------------------------------------- topics

def load_topics(root: Path, cfg: dict) -> dict:
    """{topic: {"aliases": [...], "authority": {"kind", "ref", ...}}}."""
    p = root / cfg["paths"]["topics"]
    if not p.is_file():
        return {}
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise LibrarianError(f"{cfg['paths']['topics']} is not valid JSON: {e}") from e
    if not isinstance(d, dict):
        raise LibrarianError(f"{cfg['paths']['topics']} must hold a JSON object")
    return {k: v for k, v in d.items() if not k.startswith("_")}


def topic_problems(topics: dict) -> list[str]:
    out = []
    for t, v in sorted(topics.items()):
        auth = v.get("authority") if isinstance(v, dict) else None
        if not isinstance(auth, dict) or auth.get("kind") not in AUTHORITY_KINDS \
                or not str(auth.get("ref") or "").strip():
            out.append(f"topic {t}: authority must be {{kind: {'|'.join(AUTHORITY_KINDS)}, ref}}")
        elif not isinstance(v.get("aliases", []), list):
            out.append(f"topic {t}: aliases must be a list")
    return out


def _doc_ref(auth: dict) -> str:
    return str(auth["ref"]).partition("#")[0]


def resolve_topic(topics: dict, query: str) -> tuple[str, dict] | None:
    """Word-boundary matching only: the alias 'gates' must never fire inside
    'aggregates'. When several topics match, the one with more independent
    alias hits wins; total matched length breaks ties."""
    q = re.sub(r"[^a-z0-9 ]", " ", query.lower()).strip()
    q = re.sub(r"\s+", " ", q)
    if not q:
        return None
    if q.replace(" ", "-") in topics:
        k = q.replace(" ", "-")
        return k, topics[k]

    def bounded(needle: str) -> bool:
        needle = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", needle.lower())).strip()
        return bool(needle) and re.search(rf"\b{re.escape(needle)}\b", q) is not None

    for k in sorted(topics):
        if bounded(k):
            return k, topics[k]
    best = None
    for k in sorted(topics):
        hits = [a for a in topics[k].get("aliases", []) if bounded(str(a))]
        # A nested alias ("billing" inside "billing method") counts once.
        hits = [a for a in hits if not any(a != b and a in b for b in hits)]
        if hits:
            key = (len(hits), sum(len(a) for a in hits))
            if best is None or key > best[2]:
                best = (k, topics[k], key)
    return (best[0], best[1]) if best else None


# ------------------------------------------------------------------- conflicts

def load_settled(root: Path, cfg: dict) -> dict[str, dict]:
    return {str(r.get("id")): r for r in settlement.load_rulings(root / cfg["paths"]["rulings"])
            if isinstance(r, dict)}


def conflicts(root: Path, cfg: dict, cat: dict | None = None, topics: dict | None = None) -> dict:
    """Open contradictions, and the ones a recorded ruling settled. A settled
    item is reported with its ruling, never as open and never dropped."""
    cat = cat or build(root, cfg)
    topics = load_topics(root, cfg) if topics is None else topics
    by_path = {c["path"]: c for c in cat["cards"]}
    items = []
    claims: dict[str, set[str]] = {}
    for t, v in topics.items():
        auth = (v.get("authority") if isinstance(v, dict) else None) or {}
        if auth.get("kind") in ("doc", "code") and auth.get("ref"):
            ref = _doc_ref(auth)
            claims.setdefault(t, set()).add(ref)
            if not (root / ref).is_file():
                items.append({"id": f"authority-ref:{t}", "kind": "dangling-authority",
                              "detail": f"topic {t} names {ref}, which does not exist"})
            elif auth["kind"] == "doc" and by_path.get(ref, {}).get("class") in DATED:
                # Not in the source harness: an authority is current truth, and
                # a record or a template states only what was true on a date.
                items.append({"id": f"authority-class:{t}", "kind": "authority-is-a-record",
                              "detail": f"topic {t} names {ref}, a {by_path[ref]['class']}; "
                                        "an authority is a living or generated document"})
    for c in cat["cards"]:
        for t in c["authority"]:
            claims.setdefault(t, set()).add(c["path"])
            if t not in topics:
                items.append({"id": f"authority-unregistered:{t}:{c['path']}", "kind": "unregistered-topic",
                              "detail": f"{c['path']} claims authority for '{t}', which is not in "
                                        f"{cfg['paths']['topics']}; register the topic first"})
    for t, refs in sorted(claims.items()):
        if len(refs) > 1:
            items.append({"id": f"authority:{t}", "kind": "authority-collision",
                          "detail": f"topic {t} has {len(refs)} authorities: {', '.join(sorted(refs))}"})
    for b in cat["broken_links"]:
        # Records are history and may cite what no longer exists.
        if by_path[b["in"]]["class"] == "living":
            items.append({"id": f"link:{b['in']}:{b['target']}", "kind": "broken-living-link",
                          "detail": f"{b['in']} links to {b['target']}, which does not exist"})
    items += closed_but_called_open(root, cfg, cat)
    settled = load_settled(root, cfg)
    from . import rulings as rig_rulings
    doc = rig_rulings.load(root, cfg)
    gone = rig_rulings.superseded(doc)
    return {"open": [i for i in items if i["id"] not in settled],
            "settled": [{**i, "ruling": settled[i["id"]].get("ruling"), "date": settled[i["id"]].get("date")}
                        for i in items if i["id"] in settled],
            # Every ruling, so a reader looking for contradictions also sees what the owner decided (H-16).
            "rulings": [{"id": str(r.get("id")), "date": r.get("date"), "words": r.get("words") or r.get("ruling"),
                         "closes": r.get("closes"), "standing": bool(r.get("standing")),
                         "superseded": str(r.get("id")) in gone} for r in doc["rulings"] if isinstance(r, dict)]}


def closed_but_called_open(root: Path, cfg: dict, cat: dict) -> list[dict]:
    """A record that still lists as open a question a ruling has closed: the record is history, and a reader who
    takes it for the current state raises a settled ruling again (H-16)."""
    from . import rulings as rig_rulings
    done = rig_rulings.closed(rig_rulings.load(root, cfg))
    if not done:
        return []
    out = []
    for c in cat["cards"]:
        if c["class"] not in DATED:
            continue
        try:
            text = (root / c["path"]).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for qid, r in sorted(done.items()):
            if c["as_of"] and str(r.get("date") or "") <= c["as_of"]:
                continue                                  # written after the ruling: not a stale claim
            if re.search(rf"`{re.escape(qid)}`[^\n]{{0,80}}\b(open|pending|undecided|unresolved)\b"
                         rf"|\b(open|pending|undecided|unresolved)\b[^\n]{{0,80}}`{re.escape(qid)}`", text, re.I):
                out.append({"id": f"closed-question:{qid}:{c['path']}", "kind": "record-calls-a-closed-question-open",
                            "detail": f"{c['path']} (as of {c['as_of'] or '?'}) lists `{qid}` as open; ruling "
                                      f"{r['id']} closed it on {r.get('date', '?')}"})
    return out


# ------------------------------------------------------------------------ gate

def card_problems(root: Path, c: dict) -> list[str]:
    """Violations of one card. Pure over the card and the file tree."""
    rel, cls, out = c["path"], c["class"], []
    if cls is None:
        return [f"{rel}: not classified. Add a `librarian:` block with a class to its frontmatter "
                "(or declare it in config librarian.declared), then run --write"]
    if cls not in CLASSES:
        out.append(f"{rel}: class {cls!r} is not one of {', '.join(CLASSES)}")
    if c["declared_by"] == "frontmatter":
        if cls in DATED and not c["as_of"]:
            out.append(f"{rel}: a {cls} states when it was true; add as_of")
        if c["as_of"] and not _ISO.match(c["as_of"]):
            out.append(f"{rel}: as_of {c['as_of']!r} is not a YYYY-MM-DD date")
    out += [f"{rel}: unknown librarian key {k!r}" for k in c["unknown_keys"]]
    for key in ("supersedes", "superseded_by"):
        ref = c[key]
        if ref and not (root / str(ref).partition("#")[0]).is_file():
            out.append(f"{rel}: {key} names {ref}, which does not exist")
    return out


def problems(root: Path, cfg: dict, cat: dict | None = None) -> list[str]:
    """Everything the gate fails on, except a stale catalogue."""
    cat = cat or build(root, cfg)
    out = list(cat["unreadable"])
    try:
        topics = load_topics(root, cfg)
    except LibrarianError as e:
        return out + [str(e)]
    out += topic_problems(topics)
    for c in cat["cards"]:
        out += card_problems(root, c)
    if not topic_problems(topics):
        # A record that calls a closed question open is history, not a defect to edit away: reported, never failed.
        out += [f"{i['kind']}: {i['detail']}" for i in conflicts(root, cfg, cat, topics)["open"]
                if i["kind"] != "record-calls-a-closed-question-open"]
    return out


def check(root: Path, cfg: dict) -> tuple[int, list[str]]:
    cat = build(root, cfg)
    probs = problems(root, cfg, cat)
    s = cat["stats"]
    summary = f"{s['documents']} documents {s['by_class']}"
    if not cfg["librarian"]["enforce"]:
        lines = [f"  would fail: {p}" for p in probs[:20]]
        if len(probs) > 20:
            lines.append(f"  ... and {len(probs) - 20} more")
        return 0, lines + [f"librarian: not enforced (config librarian.enforce is false); {summary}; "
                           f"{len(probs)} problem(s) would fail"]
    if stored(root, cfg) != to_text(cat):
        probs.append(f"{cfg['paths']['doc_catalog']} is "
                     f"{'missing' if stored(root, cfg) is None else 'stale'}: a document changed without "
                     "going through the librarian. Run `python -m intellirig.librarian --write` and stage it")
    if probs:
        return 1, [f"FAIL {p}" for p in probs] + [f"librarian: {len(probs)} violation(s)"]
    return 0, [f"librarian: {summary}; every document classified, authorities unique, living links resolve"]


# --------------------------------------------------------------------- queries

def rank(cat: dict, query: str) -> list[tuple[float, dict]]:
    """Token-scored, so a natural-language question degrades into its content
    words. Terms are weighted by rarity: one that appears in two cards is worth
    far more than one that appears in sixty. Deterministic."""
    terms = [t for t in re.findall(r"[a-z0-9][a-z0-9._-]+", query.lower()) if t not in _STOP and len(t) > 2]
    if not terms:
        return []
    blobs = {c["path"]: " ".join([c["title"], c["path"], *c["headings"], *c["topics"]]).lower()
             for c in cat["cards"]}
    n = max(1, len(cat["cards"]))
    idf = {t: math.log(1 + n / max(1, sum(1 for b in blobs.values() if t in b))) for t in terms}
    scored = []
    for c in cat["cards"]:
        title, path = c["title"].lower(), c["path"].lower()
        score = 0.0
        for t in terms:
            w = idf[t]
            score += 6 * w * (t in title)
            score += 3 * w * sum(1 for h in c["headings"] if t in h.lower())
            score += 2 * w * (t in path)
            score += 2 * w * sum(1 for x in c["topics"] if t in x.lower())
        if score:
            if c["class"] == "record":
                score -= 1                             # current truth outranks history on a tie
            scored.append((round(score, 3), c))
    scored.sort(key=lambda x: (-x[0], x[1]["path"]))
    return scored


def card_line(c: dict) -> str:
    return f"[{c['class'] or 'unclassified'}] {c['path']}" + (f"  as_of {c['as_of']}" if c["as_of"] else "")


def locate(cat: dict, query: str, limit: int = 10) -> str:
    hits = rank(cat, query)[:limit]
    return "\n".join(f"{s:>7}  {card_line(c)}  {c['title']}" for s, c in hits) or "no matches"


def excerpt(root: Path, ref: str, lines: int = 25) -> str:
    path, _, anchor = ref.partition("#")
    p = root / path
    if not p.is_file():
        return f"(the authority {path} does not exist; run --conflicts)"
    _, body = read_front(p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n"), path)
    rows = body.splitlines()
    start = 0
    if anchor:
        for i, row in enumerate(rows):
            m = _HEADING.match(row)
            if m and slug(m.group(2)) == anchor.lower():
                start = i
                break
    kept = [r for r in rows[start:] if r.strip()][:lines]
    return "\n".join(kept)


def lessons(root: Path, cfg: dict, query: str) -> str | None:
    """Compiled lessons live in the rules, not in the documentation. A question
    that asks for lessons is bridged to them."""
    words = set(re.findall(r"[a-z0-9][a-z0-9-]+", query.lower()))
    if not words & _LESSON:
        return None
    rules_dirs = rig_config.rule_folders(root, cfg)
    terms = [w for w in words - _LESSON - _STOP if len(w) > 2]
    if not any(d.dir.is_dir() for d in rules_dirs) or not terms:
        return None
    scored = []
    for name, meta in rig_rules.load_all(rules_dirs).items():
        blob = f"{name} {meta.get('description', '')} {' '.join(_as_list(meta.get('triggers')))}".lower()
        n = sum(1 for t in terms if t in blob)
        if n:
            scored.append((n, name, str(meta.get("description", ""))))
    if not scored:
        return None
    scored.sort(key=lambda x: (-x[0], x[1]))
    out = [f"lessons are compiled into the rules ({', '.join(rig_config.rule_paths(cfg))}); the closest:"]
    out += [f"  {name}: {desc}" for _, name, desc in scored[:5]]
    return "\n".join(out + ["read the rule file for the full reasoning"])


def probe_answer(root: Path, cfg: dict, auth: dict, today: date | None = None) -> list[str]:
    out = ["Runtime state is PROBED, never quoted from prose.", f"probe: {auth['ref']}"]
    name = auth.get("snapshot")
    if not name:
        return out + ["no snapshot name is registered for this topic; run the probe"]
    snaps = [s for s in settlement.load_snapshots(root / cfg["paths"]["probes"]) if s["name"] == name]
    if not snaps:
        return out + [f"NO snapshot named {name} in {cfg['paths']['probes']}. Run the probe and save its "
                      f"output as {cfg['paths']['probes']}/{name}-YYYY-MM-DD.json"]
    newest = max(snaps, key=lambda s: (s["date"], s["file"]))
    try:
        age = ((today or date.today()) - date.fromisoformat(str(newest["date"]))).days
    except ValueError:
        age = None
    limit = cfg["librarian"]["probe_max_age_days"]
    stale = age is not None and age > limit
    out.append(f"latest snapshot: {newest['file']} ({newest['date']}"
               + (f", {age}d old" if age is not None else "")
               + (f"; STALE, older than {limit}d: re-probe before relying on it" if stale else "") + ")")
    data = newest["data"]
    if isinstance(data, dict):
        out += [f"  {k} = {json.dumps(v)}" for k, v in sorted(data.items())][:40]
    return out


def ask(root: Path, cfg: dict, query: str, cat: dict | None = None, today: date | None = None) -> str:
    """ONE authoritative answer per topic."""
    bridged = lessons(root, cfg, query)
    if bridged:
        return bridged
    hit = resolve_topic(load_topics(root, cfg), query)
    if not hit:
        cat = cat or build(root, cfg)
        ranked = rank(cat, query)[:3]
        out = [f"no registered topic matches {query!r}; the closest documents:"]
        out += [f"  {card_line(c)}" for _, c in ranked] or ["  (nothing matched)"]
        return "\n".join(out)
    topic, spec = hit
    auth = spec["authority"]
    out = [f"topic: {topic}  ->  authority: {auth['kind']} {auth['ref']}"]
    if auth["kind"] == "probe":
        out += probe_answer(root, cfg, auth, today)
    elif auth["kind"] == "code":
        out.append(f"The code is the registry: read {auth['ref']}.")
    else:
        out += ["", excerpt(root, str(auth["ref"])), "", f"(full document: {_doc_ref(auth)})"]
    return "\n".join(out)


def authority(root: Path, cfg: dict, topic: str) -> str:
    topics = load_topics(root, cfg)
    hit = resolve_topic(topics, topic)
    if not hit:
        return "no such topic; topics: " + (", ".join(sorted(topics)) or "(none registered)")
    t, v = hit
    return f"{t}: {v['authority']['kind']} {v['authority']['ref']}\naliases: {', '.join(v.get('aliases', []))}"


# ---------------------------------------------------- adoption: classify, backfill

def _git_date(root: Path, rel: str) -> str | None:
    """The UTC day of the last commit that touched the file. Never the committer's local day: a commit made in the
    evening west of Greenwich is the next day in UTC, as every other date the harness records is (H-16)."""
    from datetime import datetime, timezone
    r = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%at", "--", rel],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    stamp = r.stdout.strip()
    return datetime.fromtimestamp(int(stamp), timezone.utc).strftime("%Y-%m-%d") if stamp.isdigit() else None


def classify(root: Path, cfg: dict) -> tuple[Path, int]:
    """Propose a class for every unclassified document, for the owner to
    review. Reviewed entries already in the file are kept as they are."""
    p = root / cfg["paths"]["doc_classification"]
    have = json.loads(p.read_text(encoding="utf-8")).get("docs", {}) if p.is_file() else {}
    added = 0
    for c in build(root, cfg)["cards"]:
        if c["class"] is not None or c["path"] in have:
            continue
        cls = next((k for g, k in cfg["librarian"]["propose"].items() if _matches(c["path"], g)), "living")
        entry = {"class": cls}
        if cls in DATED:
            # The last commit that touched it: a starting point the owner corrects.
            entry["as_of"] = _git_date(root, c["path"])
        have[c["path"]] = entry
        added += 1
    p.parent.mkdir(parents=True, exist_ok=True)
    doc = {"_about": f"Proposed classes for the {cfg['owner_role']} to review. Edit, then run "
                     "`python -m intellirig.librarian --backfill --apply`.",
           "docs": dict(sorted(have.items()))}
    p.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    return p, added


def _block(entry: dict) -> str:
    rows = ["librarian:", f"  class: {entry['class']}"]
    if entry.get("as_of"):
        rows.append(f"  as_of: \"{entry['as_of']}\"")
    return "\n".join(rows) + "\n"


def backfill(root: Path, cfg: dict, apply: bool) -> list[str]:
    """Write the reviewed proposal into each document's frontmatter. A document
    that already carries a librarian block is never rewritten."""
    p = root / cfg["paths"]["doc_classification"]
    if not p.is_file():
        raise LibrarianError(f"{cfg['paths']['doc_classification']} not found; run --classify first")
    out = []
    for rel, entry in sorted(json.loads(p.read_text(encoding="utf-8")).get("docs", {}).items()):
        f = root / rel
        if not f.is_file():
            out.append(f"skip {rel}: no such file")
            continue
        if entry.get("class") not in CLASSES or (entry["class"] in DATED and not _ISO.match(str(entry.get("as_of")))):
            out.append(f"skip {rel}: the proposal needs a valid class" +
                       (" and an as_of date" if entry.get("class") in DATED else ""))
            continue
        raw = f.read_bytes()
        nl = "\r\n" if b"\r\n" in raw else "\n"
        text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
        try:
            front, _ = read_front(text, rel)
        except LibrarianError as e:
            out.append(f"skip {e}")
            continue
        if front is not None and BLOCK in front:
            continue
        if front is None:
            new = "---\n" + _block(entry) + "---\n" + text
        else:
            m = _FRONT.match(text)
            new = "---\n" + m.group(1).rstrip("\n") + "\n" + _block(entry) + "---\n" + text[m.end():]
        out.append(f"{'wrote' if apply else 'would write'} {rel}: {entry['class']}"
                   + (f" as_of {entry['as_of']}" if entry.get("as_of") else ""))
        if apply:
            f.write_bytes(new.replace("\n", nl).encode("utf-8"))
    return out


# ------------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="intellirig.librarian", description=__doc__.splitlines()[0])
    for flag in ("--check", "--write", "--conflicts", "--classify", "--backfill", "--apply"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--ask", metavar="QUESTION")
    ap.add_argument("--locate", metavar="TEXT")
    ap.add_argument("--authority", metavar="TOPIC")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        if a.write:
            p = write(root, cfg)
            print(f"wrote {p.relative_to(root).as_posix()}")
        elif a.ask:
            print(ask(root, cfg, a.ask))
        elif a.locate:
            print(locate(build(root, cfg), a.locate))
        elif a.authority:
            print(authority(root, cfg, a.authority))
        elif a.conflicts:
            print(json.dumps(conflicts(root, cfg), indent=1))
        elif a.classify:
            p, n = classify(root, cfg)
            print(f"proposed {n} class(es) in {p.relative_to(root).as_posix()} for the "
                  f"{cfg['owner_role']} to review")
        elif a.backfill:
            rows = backfill(root, cfg, a.apply)
            print("\n".join(rows + [f"{len([r for r in rows if not r.startswith('skip')])} document(s)"
                                    + ("" if a.apply else "; nothing written without --apply")]))
        else:
            code, lines = check(root, cfg)
            print("\n".join(lines))
            return code
    except (rig_config.ConfigError, LibrarianError, rig_rules.RuleError) as e:
        print(f"intellirig.librarian: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
