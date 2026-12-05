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
    python -m intellirig.memory --health                # six read-only checks; any FAIL exits 1
    python -m intellirig.memory --replay                # would each route have delivered each needed rule?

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
    return added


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
    return None                                           # resident: delivered by being loaded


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
    base = cfg["memory"]["baseline"]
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
    r.note("routes: " + (", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) or "no rules"))
    results.append(r)

    r = Result(4, "live recall")
    for slug, c in sorted(corpus.items()):
        if route(c["meta"])[0] not in KINDS:
            continue                                      # already failed under completeness
        why = _delivered(slug, c, root, cfg, corpus, graph, topics)
        if why:
            r.fail(f"{slug}: {why}")
        elif slug in head and not verify_copy(c["text"], head[slug]["sha256"]):
            r.fail(f"{slug}: the delivered copy does not match the hash recorded when it was written")
    r.note(f"{len(corpus)} routes exercised, each delivered copy hash-checked")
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
    return results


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
               f"cleanupPeriodDays. A plan's approval is proven from them. Set it to {want} or more in .claude/settings.json")
    elif not isinstance(found[1], int) or isinstance(found[1], bool) or found[1] < want:
        r.fail(f"{found[0].name} sets cleanupPeriodDays to {found[1]!r}: session transcripts, which prove a plan's "
               f"approval, are deleted after that many days. Set it to {want} or more")
    else:
        r.note(f"session transcripts are kept {found[1]} days ({found[0].name})")
    mem = _claude_project_dir(root, home) / "memory"
    notes = sorted(p for p in mem.rglob("*") if p.is_file()) if mem.is_dir() else []
    if notes:
        r.warn(f"{len(notes)} file(s) of agent memory are kept outside the repository ({mem}). They are not shared "
               "with the team, not checked, and the agent can delete them. Compile what matters into a rule "
               f"under {cfg['paths']['rules']}")
    elif mem.is_dir() or _claude_project_dir(root, home).is_dir():
        r.note("the agent keeps no memory of its own for this project outside the repository")
    else:
        r.note("the agent's own folder for this project was not found on this machine: its memory was not measured")
    return r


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
        needs = ann.get("pattern") or []
        if not needs:
            continue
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
    for flag in ("--check", "--write", "--health", "--replay", "--json"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--for-task", metavar="WORK")
    ap.add_argument("--files", nargs="*", default=[])
    ap.add_argument("--limit", type=int, default=8)
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        if a.write:
            added = write(root, cfg)
            print("\n".join([f"  {r['slug']} v{r['version']}" for r in added] +
                            [f"wrote {cfg['paths']['rules_manifest']}: {len(added)} new version(s)"]))
        elif a.for_task:
            rows = for_task(root, cfg, a.for_task, a.files, a.limit)
            print(json.dumps(rows, indent=1) if a.json else render_ranked(rows, a.for_task))
        elif a.health:
            results = health(root, cfg)
            print(render_health(results))
            return 1 if any(r.status == "FAIL" for r in results) else 0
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
