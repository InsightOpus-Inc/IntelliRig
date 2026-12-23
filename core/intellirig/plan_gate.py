# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""No code change without a plan the owner approved, whatever its size.

Nothing here weighs size: "small" is the judgement that failed every time this
rule was broken, so the harness does not make it. A commit that stages code is
allowed only while there is an OPEN plan that carries an approval record:

    ---
    approved:
      by: "<git user.name> <<git user.email>>"
      at: "<UTC, to the second, of the approving message>"
      message: "<the approving message, verbatim>"
      kind: plan_deferral        # optional: the owner deferred the plan
      iou: D-<slug>-<n>          # required with kind: plan_deferral
    ---

A plan is OPEN until a change-log entry cites it (`plan:<path>` in the entry's
annotation). What counts as code is everything not matched by config
`code.not_code`: an unknown file is code, never waved through.

This commit gate checks what a commit can check:

  * the record is complete and well formed, and `by` is the repository's git
    identity;
  * the plan has every required section, and its acceptance table is well formed;
  * the plan still says what was approved: its sealed sections match the
    approval's fingerprint, and every `## Amendment N` section has the owner's
    ruling, approved or deferred (see approve.py);
  * no acceptance row of a blocking kind is still unsettled. Approval to build
    is not approval to commit: the person accountable verifies first.
  * at a release, no acceptance row is unsettled, whatever its kind, except the
    kinds that can only be checked after the commit leaves the machine (config
    `plan.post_release_kinds`). Every commit that reaches the shared branch is a
    tested commit (Article 19). A release is what `rig gates` calls one: a commit
    staging one of `release.trigger_paths`, or one forced by `release.force_env`.

It cannot prove that the approving message was really typed by a person. That
proof needs the session's transcript, which only an agent adapter's session
guard can read; see `adapters/`.

The one exemption is the owner's plan deferral, recorded the same way and owed:
it names the deferral under which the full plan will be written.

    python -m intellirig.plan_gate            # the gate (active when the COMMITTED config sets plan.enforce)
    python -m intellirig.plan_gate --status   # which plan is open, and what it still lacks
"""
from __future__ import annotations

import fnmatch
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml

from . import acceptance_table as at, approve, changelog, config as rig_config, units
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "artifacts", "role": "gate", "fires": ["commit-l1"],
    "reads": ["plans", "change-log"],
    "summary": "a commit that stages code needs an open, approved plan with its blocking acceptance rows settled",
}

_IOU_ID = re.compile(r"^D-([A-Za-z0-9.-]+)-(\d+)$")
_FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
_HEADING = re.compile(r"^##\s+(.*?)\s*$", re.M)
_DEFER_REF = re.compile(r"\bD-([A-Za-z0-9.-]+)-(\d+)\b")


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def norm(path: str) -> str:
    """Forward slashes, no leading "./". A leading dot that is part of the name
    (.gitignore, .githooks/) stays."""
    p = path.replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


def relative(path: str, root: Path) -> str | None:
    """A path relative to the repository, or None when it lies outside it."""
    p = Path(path)
    try:
        return (p if p.is_absolute() else root / p).resolve().relative_to(root.resolve()).as_posix()
    except (ValueError, OSError):
        return None


def is_code(rel_path: str, cfg: dict) -> bool:
    """Everything is code unless a not_code glob matches it. The classification file is not code (H-30, decision
    14): it travels with the harness or with a product change, and the classification gate judges every change to
    it."""
    rel = norm(rel_path)
    stores = (cfg.get("classification") or {}).get("file")
    if stores and rel == norm(stores):
        return False
    for glob in cfg["code"]["not_code"]:
        if fnmatch.fnmatch(rel, glob) or (glob.endswith("/**") and rel.startswith(glob[:-2])):
            return False
    return True


def is_release(root: Path, cfg: dict, env: dict | None = None) -> bool:
    """The same test `rig gates` uses to choose level 2."""
    env = os.environ if env is None else env
    rel = cfg["release"]
    staged = {f.strip() for f in _git(root, "diff", "--cached", "--name-only").splitlines() if f.strip()}
    return any(p in staged for p in rel["trigger_paths"]) or env.get(rel["force_env"]) == "1"


def release_pending(text: str, cfg: dict) -> list[str]:
    """What a release still has open: every unsettled row but the post-release kinds, named with kind and status."""
    return [f"{rid} ({kind}, {status or 'no status'})"
            for rid, kind, status in at.unsettled_except(text, cfg["plan"]["post_release_kinds"])]


def staged_code(root: Path, cfg: dict) -> list[str]:
    files = _git(root, "diff", "--cached", "--name-only").splitlines()
    return [f for f in (x.strip() for x in files) if f and is_code(f, cfg)]


# ------------------------------------------------------------------ open plans

def log_text(root: Path, cfg: dict, log: str, rev: str = "HEAD") -> str:
    """A log as of `rev` ("" is the staged copy). A personal setup commits no log (H-20, decision 7): its working
    copy is the only one, and is read whatever `rev` asks."""
    if rig_config.personal(cfg):
        path = root / log
        return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    r = subprocess.run(["git", "-C", str(root), "show", f"{rev}:{log}"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def cited_plans(root: Path, cfg: dict, rev: str = "HEAD") -> set[str]:
    """Plans cited by either log AS COMMITTED. The entry that closes a plan
    is often staged together with the plan's last code, and that commit must
    still count as being under the plan. A plan for a change to the harness
    is closed by its entry in the harness log. In personal mode, the working logs."""
    grammar = Grammar(cfg["grammar"])
    out = set()
    for log in (cfg["paths"]["change_log"], cfg["paths"]["harness_log"]):
        for e in changelog.entries(log_text(root, cfg, log, rev)):
            ann = grammar.parse_annotation(e["text"]) or {}
            if ann.get("plan"):
                out.add(norm(ann["plan"]))
    return out


def open_plans(root: Path, cfg: dict) -> list[Path]:
    """Plans no change-log entry cites yet, newest first by file time."""
    plans_dir = root / cfg["paths"]["plans"]
    if not plans_dir.is_dir():
        return []
    cited = cited_plans(root, cfg)
    out = [p for p in plans_dir.glob("*.md")
           if p.name.lower() != "readme.md" and p.relative_to(root).as_posix() not in cited]
    return sorted(out, key=lambda p: p.stat().st_mtime, reverse=True)


# ------------------------------------------------------------- approval record

def approval_record(plan_text: str) -> dict | None:
    """The frontmatter `approved:` mapping, or None. Parsed as YAML, never matched."""
    m = _FRONT.match(plan_text)
    if not m:
        return None
    try:
        front = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return None
    rec = front.get("approved") if isinstance(front, dict) else None
    return rec if isinstance(rec, dict) else None


def record_problems(rec: dict | None) -> list[str]:
    if rec is None:
        return ["no approval record (`approved:` in the plan's frontmatter)"]
    out = [f"`approved.{k}` is empty" for k in ("by", "at", "message")
           if not isinstance(rec.get(k), str) or not rec[k].strip()]
    if not out:
        try:
            datetime.strptime(rec["at"], "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            out.append("`approved.at` is not UTC RFC 3339 to the second (YYYY-MM-DDTHH:MM:SSZ)")
    kind = rec.get("kind")
    if kind not in (None, "approval", "plan_deferral"):
        out.append(f"`approved.kind` {kind!r} is not `approval` or `plan_deferral`")
    if kind == "plan_deferral" and not _IOU_ID.match(str(rec.get("iou") or "")):
        out.append("a plan deferral needs `approved.iou` (the deferral under which the full plan is owed)")
    return out


def git_identity(root: Path) -> str:
    return f"{_git(root, 'config', 'user.name')} <{_git(root, 'config', 'user.email')}>"


NO_IDENTITY = ("this repository has no git identity (`user.name` and `user.email` are unset), so the approval cannot "
               "be matched to the person committing")


def identity_problems(by: str, root: Path) -> list[str]:
    """Is the approver the person at this terminal? Judged by `rig gates --ci` (RIG_CI=1) there is no such person:
    a runner has no git identity, or one of its own, so the comparison stands aside there, as the other local-only
    checks do (H-33, decision 3). The record and its seal are still judged, and each amendment's ruling and seal
    (`approve.problems`, which stands its own identity comparison aside the same way: Amendment 1)."""
    if os.environ.get("RIG_CI") == "1":
        return []
    identity = git_identity(root).strip()
    if identity == "<>":
        return [NO_IDENTITY]
    if str(by).strip() != identity:
        return [f"`approved.by` is {by!r}, but the repository's git identity is {identity!r}"]
    return []


def section_problems(plan_text: str, required: list[str]) -> list[str]:
    """A required heading may carry a verdict ("## Rollout: NONE"); it may not be
    absent, because an absent section looks the same as one nobody considered."""
    have = [h.lower() for h in _HEADING.findall(plan_text)]
    return [f"no `## {name}` section" for name in required
            if not any(h == name.lower() or h.startswith(name.lower() + " ")
                       or h.startswith(name.lower() + ":") for h in have)]


def plan_problems(plan: Path, root: Path, cfg: dict) -> tuple[list[str], dict | None]:
    """(what stops code from being committed under this plan, its approval record)."""
    text = plan.read_text(encoding="utf-8", errors="replace")
    rec = approval_record(text)
    out = record_problems(rec)
    if not out:
        out += identity_problems(rec["by"], root)
    if rec and rec.get("kind") == "plan_deferral":
        return out, rec                      # the plan itself is owed; nothing else to check yet
    out += section_problems(text, cfg["plan"]["required_sections"])
    if rec is not None and not record_problems(rec):
        # The approval names a text. What was added since is an amendment, with a ruling of its own.
        out += approve.problems(text, root, plan.relative_to(root).as_posix(), cfg, git_identity(root))
    if at.find_table(text):
        out += at.problems(text)
    out += recall_problems(text, rec, root, cfg)
    return out, rec


def _since(rec: dict | None, key: str | None) -> bool:
    """Was the plan approved on or after the date `key` names?"""
    return bool(key) and rec is not None and not record_problems(rec) and str(rec["at"])[:10] >= str(key)


def recall_problems(text: str, rec: dict | None, root: Path, cfg: dict) -> list[str]:
    """H-16: a plan approved since `plan.standing_from` names the standing rulings its work touches; one approved
    since `memory.refresh_from` carries the recall refresh, current, before code."""
    out = []
    if _since(rec, cfg["plan"]["standing_from"]):
        out += [p.replace("section", "section, naming each standing ruling the work touches, or NONE")
                for p in section_problems(text, ["Standing rulings"])]
    if _since(rec, cfg["memory"]["refresh_from"]):
        from .memory import refresh_problems
        out += refresh_problems(root, cfg, text)
    return out


def section(plan_text: str, name: str) -> str:
    """The body of `## <name>...`, up to the next second-level heading."""
    m = re.search(rf"^##\s+{re.escape(name)}\b[^\n]*\n(.*?)(?=^##\s|\Z)", plan_text, re.S | re.M | re.I)
    return m.group(1) if m else ""


_ID = r"D-[A-Za-z0-9.-]+-\d+"


def _named(line: str) -> list[str]:
    """The deferral a line of a plan's deferral section names as its subject: the first cell of a table
    row, the first word of a list item, or every id on a line of ids alone. An id in a sentence names
    nothing, and a quoted line (the template's note) is not read."""
    t = line.strip()
    if not t or t.startswith(">"):
        return []
    if t.startswith("|"):
        first = t.strip("|").split("|")[0].strip().strip("`[]")
        return [first] if re.fullmatch(_ID, first) else []
    m = re.match(rf"^[-*+]\s+[\[`]?({_ID})(?![\w.-])", t)
    if m:
        return [m.group(1)]
    if re.fullmatch(rf"`?{_ID}`?(?:\s*,\s*`?{_ID}`?)*\s*,?", t):
        return re.findall(_ID, t)
    return []


def taken_ids(plan_text: str) -> set[str]:
    """The deferrals a plan takes: named, as `_named` reads a line, under `## Deferrals taken`."""
    return {i for line in section(plan_text, "Deferrals taken").splitlines() for i in _named(line)}


def left_ids(plan_text: str, cfg: dict) -> set[str]:
    """The deferrals a plan marks as left by the owner: rows under `## Deferrals on the path` that name
    one and read `leave (<owner role>)`."""
    leave = f"leave ({cfg['owner_role']})".lower()
    return {i for line in section(plan_text, "Deferrals on the path").splitlines() if leave in line.lower()
            for i in _named(line)}


def recorded_left(plan_text: str) -> set[str] | None:
    """The deferrals the owner's rulings record as left (the approval's `left` and each amendment
    ruling's), or None when the approval carries no such list: it was recorded before rulings did,
    and its rows are read as they stand."""
    m = _FRONT.match(plan_text)
    try:
        front = (yaml.safe_load(m.group(1)) or {}) if m else {}
    except yaml.YAMLError:
        return None
    rec = front.get("approved") if isinstance(front, dict) else None
    if not isinstance(rec, dict) or not isinstance(rec.get("left"), list):
        return None
    out = {str(i) for i in rec["left"]}
    for a in (front.get("amendments") or {}).values() if isinstance(front.get("amendments"), dict) else []:
        if isinstance(a, dict) and isinstance(a.get("left"), list):
            out |= {str(i) for i in a["left"]}
    return out


DISPOSITIONS = ("take", "leave", "propose")


def path_rows(plan_text: str, cfg: dict) -> list[tuple[list[str], str | None, str]]:
    """(ids in its first cell, its disposition or None, the line) for each data row of the table under
    `## Deferrals on the path`. A disposition is a cell reading `take`, `leave` or `propose (<owner role>)`."""
    owner = cfg["owner_role"].lower()
    out = []
    for line in section(plan_text, "Deferrals on the path").splitlines():
        t = line.strip()
        if not t.startswith("|"):
            continue
        cells = [c.strip().strip("`").strip() for c in t.strip("|").split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c) or cells[0].lower() == "id":
            continue
        ids = re.findall(_ID, cells[0])
        disp = next((d for d in DISPOSITIONS for c in cells[1:] if c.lower() == f"{d} ({owner})"), None)
        out.append((ids, disp, t))
    return out


def path_row_problems(plan_text: str, cfg: dict) -> list[str]:
    """A path row names one deferral and one of the three dispositions (H-18, decision 5)."""
    owner = cfg["owner_role"]
    out = []
    for ids, disp, line in path_rows(plan_text, cfg):
        if len(ids) != 1:
            out.append(f"a row under `## Deferrals on the path` names {len(ids)} deferrals; one id per row: {line}")
        elif disp is None:
            out.append(f"the row for {ids[0]} under `## Deferrals on the path` reads none of `take ({owner})`, "
                       f"`leave ({owner})`, `propose ({owner})`: {line}")
    return out


def disposed(plan_text: str, cfg: dict, disposition: str) -> set[str]:
    return {ids[0] for ids, d, _ in path_rows(plan_text, cfg) if len(ids) == 1 and d == disposition}


def proposed_ids(plan_text: str, cfg: dict) -> set[str]:
    """The deferrals the owner proposes for a unit of their own: rows reading `propose (<owner role>)`."""
    return disposed(plan_text, cfg, "propose")


def recorded_proposed(plan_text: str) -> set[str] | None:
    """The deferrals the owner's rulings record as proposed (`proposed:`, beside `left:`). None when the approval
    carries no `left` list, as `recorded_left` reads it."""
    m = _FRONT.match(plan_text)
    try:
        front = (yaml.safe_load(m.group(1)) or {}) if m else {}
    except yaml.YAMLError:
        return None
    rec = front.get("approved") if isinstance(front, dict) else None
    if not isinstance(rec, dict) or not isinstance(rec.get("left"), list):
        return None
    out = {str(i) for i in rec.get("proposed") or []}
    for a in (front.get("amendments") or {}).values() if isinstance(front.get("amendments"), dict) else []:
        if isinstance(a, dict):
            out |= {str(i) for i in a.get("proposed") or []}
    return out


def acceptance_ref_problems(text: str, scope: str) -> list[str]:
    """Acceptance ids `scope` names that no table in the plan defines (D-H-12-3). An id is read only in the
    letters the acceptance table uses, so a reference of another kind (R10, P2 in a runbook) is not one."""
    defined = {r["id"].strip("* ").strip() for r in at.rows(text)}
    letters = {i[0] for i in defined if i}
    tables = {ln.strip().strip("|").split("|")[0].strip().strip("`* ") for ln in text.splitlines()
              if ln.strip().startswith("|")}
    named = re.findall(r"(?<![\w-])([A-Z]\d+[a-z]?)(?![\w-])", scope)
    missing = sorted({n for n in named if n[0] in letters and n not in defined and n not in tables},
                     key=lambda s: (s[0], int(re.sub(r"\D", "", s))))
    return [f"the text names acceptance row {n}, which the table under `## Acceptance` lacks" for n in missing]


def on_path(graph: dict, code_files: list[str]) -> list[str]:
    """Every open deferral, of any category, whose files the change touches (H-18, decision 5)."""
    files = {norm(f) for f in code_files}
    return sorted(k for k, n in graph["nodes"].items()
                  if n["type"] == "deferral" and n["open"] and files & set(n.get("files") or []))


def riding_along(root: Path, cfg: dict, graph: dict, entries: list[dict]) -> dict[str, str]:
    """{deferral: rule} for each rule the staged entries strike whose `enforcement.planned` deferral is open:
    the ruled, unbuilt check rides along with the unit that strikes it (H-18, decision 4)."""
    from . import rules as rig_rules
    grammar = Grammar(cfg["grammar"])
    struck = {p for e in entries for p in (grammar.parse_annotation(e["text"]) or {}).get("pattern", [])}
    if not struck:
        return {}
    rules = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    out = {}
    for slug in sorted(struck):
        planned = str(((rules.get(slug) or {}).get("enforcement") or {}).get("planned") or "")
        if graph["nodes"].get(planned, {}).get("open"):
            out[planned] = slug
    return out


def _matches(path: str, globs: list[str]) -> bool:
    name = path.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatch(path, g) or fnmatch.fnmatch(name, g) for g in globs)


def evidence_problems(plan_text: str, cfg: dict, graph: dict, resolved: list[str], changed: list[str]) -> list[str]:
    """Each resolved deferral has the evidence its category asks for, from the files the unit changed
    (H-18, decision 3). A deferral this graph does not know is the grammar's to name."""
    from . import separation
    tests = cfg["settlement"]["evidence"]["tests"]
    manual_pass = [r for r in at.rows(plan_text) if r["kind"].strip() == "manual" and at.is_settled(r["status"])
                   and r["status"].strip().upper().startswith("PASS")]
    out = []
    for did in resolved:
        n = graph["nodes"].get(did)
        if not n or n["type"] != "deferral":
            continue
        cat, files = n.get("cat"), set(n.get("files") or [])
        if cat == "fix_tested":
            ok, sought = any(_matches(p, tests) for p in changed), f"a changed test file ({', '.join(tests)})"
        elif cat == "harness":
            ok = any(p in files or separation.is_machinery(p, cfg) for p in changed)
            sought = "a change to a file it names" + (f" ({', '.join(sorted(files))})" if files else "") + \
                     " or to a harness file"
        elif cat == "fix_visual":
            ok, sought = bool(manual_pass), "a `manual` acceptance row of the plan reading PASS"
        elif cat == "dependency":
            ok, sought = any(separation.is_requirement_file(p) for p in changed), \
                "a changed dependency manifest or lockfile"
        else:
            continue
        if not ok:
            out.append(f"{did} (cat:{cat}) is closed without evidence: looked for {sought} among the "
                       f"{len(changed)} files the unit changed, and found none")
    return out


def deferred_amendment_problems(plan_text: str, graph: dict, resolved: set[str]) -> list[str]:
    """An amendment ruled deferred stays owed (D-H-4-6): its deferral is declared and stays open after this
    commit, and none of its `(Amendment N)` acceptance rows reads PASS."""
    front, _ = approve.split(plan_text)
    out = []
    for aid, a in approve.amendment_records(front).items():
        if not isinstance(a, dict) or a.get("kind") != "deferred":
            continue
        iou = str(a.get("iou") or "")
        node = graph["nodes"].get(iou)
        if not node or node["type"] != "deferral":
            out.append(f"Amendment {aid} was deferred under {iou or 'no deferral'}, which no log declares: declare it "
                       "in the entry, so what the amendment owes is on the record")
        elif iou in resolved or not node.get("open"):
            out.append(f"Amendment {aid} was deferred under {iou}, and this commit resolves it: a deferred amendment "
                       "is still owed; build it under an amendment the owner approves before closing its deferral")
        passed = [r["id"].strip("* ").strip() for r in at.rows(plan_text)
                  if f"(amendment {aid})" in " ".join(str(v) for v in r.values()).lower()
                  and r["status"].strip().upper().startswith("PASS")]
        if passed:
            out.append(f"Amendment {aid} was deferred, and its acceptance row(s) {', '.join(passed)} read PASS: a "
                       "deferred amendment is not built, so nothing of it can have passed")
    return out


def pickup(plan_text: str, eligible: list[str], cfg: dict) -> dict:
    """The pickup duty for one plan. `eligible` are the open deferrals of an
    eligible category on the files the change touches.

    The plan owes min(eligible, plan.pickup_max). Each owed one is TAKEN (named
    under "Deferrals taken") or LEFT by the owner (a row under "Deferrals on
    the path" reading `leave (<owner role>)`). An agent cannot leave one on its
    own say-so: debt is passed over only by the person who owns it."""
    taken = taken_ids(plan_text) & set(eligible)
    marked = left_ids(plan_text, cfg) & set(eligible) - taken
    recorded = recorded_left(plan_text)
    left = marked if recorded is None else marked & recorded       # a row no ruling records is not the owner's
    # A deferral the owner proposes for a unit of its own counts as one left (H-18, decision 5).
    proposing = proposed_ids(plan_text, cfg) & set(eligible) - taken - marked
    held = recorded_proposed(plan_text)
    proposed = proposing if held is None else proposing & held
    marked, left = marked | proposing, left | proposed
    owed = min(len(eligible), cfg["plan"]["pickup_max"])
    return {"eligible": sorted(eligible), "owed": owed, "taken": sorted(taken), "left": sorted(left),
            "unrecorded": sorted(marked - left), "met": len(taken) + len(left) >= owed}


def eligible_deferrals(graph: dict, code_files: list[str], cfg: dict) -> list[str]:
    files = {norm(f) for f in code_files}
    return sorted(k for k, n in graph["nodes"].items()
                  if n["type"] == "deferral" and n["open"] and n["cat"] in cfg["grammar"]["defer_eligible"]
                  and files & set(n["files"]))


def declared_here(root: Path, cfg: dict, plan_rel: str | None = None) -> set[str]:
    """The deferral ids the change log declares as staged and not at HEAD: those this commit writes. In personal
    mode, where no log is committed, those of the entries that cite the plan being judged."""
    from .causal_grammar import DEFER_ID
    log = cfg["paths"]["change_log"]

    def ids(text: str) -> set[str]:
        return {f"D-{slug}-{n}" for slug, n, _ in DEFER_ID.findall(text)}
    if rig_config.personal(cfg):
        return ids("\n".join(e["text"] for e in unit_entries(root, cfg, plan_rel)))
    return ids(_git(root, "show", f":{log}")) - ids(_git(root, "show", f"HEAD:{log}"))


def unit_entries(root: Path, cfg: dict, plan_rel: str | None) -> list[dict]:
    """In personal mode, the change-log entries of the unit being judged: those citing its plan."""
    grammar = Grammar(cfg["grammar"])
    out = []
    for e in changelog.entries(log_text(root, cfg, cfg["paths"]["change_log"])):
        ann = grammar.parse_annotation(e["text"]) or {}
        if plan_rel and ann.get("plan") and norm(ann["plan"]) == norm(plan_rel):
            out.append(e)
    return out


def choose(plans: list[Path], subject: str | None, cfg: dict) -> tuple[Path, str]:
    """(the plan a change belongs to, why that one), from the open plans, newest first (H-17, decision 5, D-H-4-12).

    The plan of the unit the commit's subject names; when it names none, or a unit with no open plan, the newest."""
    newest = plans[0]
    unit = units.subject_unit(subject, cfg) if subject else None
    if unit:
        named = [p for p in plans if p.name.lower() == units.plan_name(unit).lower()]
        if named:
            return named[0], f"the plan of {unit}, which the commit's subject names"
        why = f"the subject names {unit}, which has no open plan"
    else:
        why = "the subject names no unit" if subject is not None else "no commit subject to read"
    return newest, (f"{why}; the newest of {len(plans)} open plans was used" if len(plans) > 1 else why)


def approval(root: Path, cfg: dict, code_files: list[str],
             subject: str | None = None) -> tuple[list[str], list[str], Path | None, dict | None]:
    """(failures, notes, the plan, its record): may `code_files` be changed at all?
    This is the part a session guard asks before an edit; `decide` adds what a
    commit must also satisfy. `subject` is the commit's, when it is known."""
    owner = cfg["owner_role"]
    if not code_files:
        return [], ["no code in this change"], None, None
    shown = ", ".join(code_files[:3]) + (f" (+{len(code_files) - 3} more)" if len(code_files) > 3 else "")
    plans = open_plans(root, cfg)
    if not plans:
        return ([f"{shown} is code, and there is no open plan. Write the plan under {cfg['paths']['plans']}/, "
                 f"present it, and wait for the {owner}'s approval (or plan deferral) before changing code"],
                [], None, None)
    plan, why = choose(plans, subject, cfg)
    rel = plan.relative_to(root).as_posix()
    problems, rec = plan_problems(plan, root, cfg)
    if problems:
        return [f"{rel} does not yet allow code: {p}" + (f" (chosen: {why})" if len(plans) > 1 else "")
                for p in problems], [], plan, rec
    notes = [f"plan: {rel}, approved {rec['at']}" + (" (plan deferral)" if rec.get("kind") == "plan_deferral" else "")]
    if len(plans) > 1:
        notes.append(f"chosen: {why}")
    return [], notes, plan, rec


def decide(root: Path, cfg: dict, code_files: list[str], env: dict | None = None,
           subject: str | None = None) -> tuple[list[str], list[str]]:
    """(failures, notes) for a COMMIT that stages `code_files`, whose subject is `subject` when it is known.
    Once the plan allows code at all, every check runs and every failure is reported in one run (H-20,
    decision 21), so a missing path row shows while the acceptance rows are still open."""
    env = os.environ if env is None else env
    failures, notes, plan, _ = approval(root, cfg, code_files, subject)
    if failures or plan is None:
        return failures, notes
    rel = plan.relative_to(root).as_posix()
    # A finished unit is closed before the next one is committed. Left open, it is never scored, and an
    # approved plan with nothing left to verify would go on allowing code.
    closing_now = cited_plans(root, cfg, rev="")          # the logs as staged: this commit may be what closes it
    for other in open_plans(root, cfg):
        if other == plan or other.relative_to(root).as_posix() in closing_now:
            continue
        text = other.read_text(encoding="utf-8", errors="replace")
        rec = approval_record(text)
        if rec and not record_problems(rec) and not at.unsettled(text, cfg["plan"]["blocking_kinds"]):
            o = other.relative_to(root).as_posix()
            failures.append(f"{o} is finished and not closed: it is approved, its acceptance is settled, and no log "
                            f"entry cites it. Write the entry for that work with plan:{o} in its annotation. Commit it "
                            "first, or stage it with this commit")
    plan_text = plan.read_text(encoding="utf-8", errors="replace")
    pending = at.unsettled(plan_text, cfg["plan"]["blocking_kinds"])
    line = ""
    if pending:
        line = (f"{rel}: acceptance still open for {', '.join(pending)}. The work is unverified by its own "
                f"plan; report what is ready and what needs the {cfg['owner_role']}, and commit when the rows "
                "are settled")
    elif is_release(root, cfg, env):
        open_rows = release_pending(plan_text, cfg)
        if open_rows:
            after = ", ".join(cfg["plan"]["post_release_kinds"])
            line = (f"{rel}: this is a release, and acceptance is still open for {'; '.join(open_rows)}. Every "
                    f"commit that reaches the shared branch is a tested commit (Article 19): settle each row, or, "
                    f"if it can only be checked after the commit leaves the machine, make it one of {after} in an "
                    f"amendment the {cfg['owner_role']} approves")
    if line:
        if env.get(cfg["plan"]["allow_unverified_env"]) == "1":
            notes.append(f"WAIVED by {cfg['plan']['allow_unverified_env']}=1: {line}")
        else:
            failures.append(line)
    text = plan.read_text(encoding="utf-8", errors="replace")
    rec = approval_record(text) or {}
    if rec.get("kind") == "plan_deferral":
        return failures, notes
    from . import causal_graph as cg
    graph = cg.build(root, cfg)
    # Debt is what was open before this commit: a deferral the staged log declares and HEAD's log does not is
    # the unit's own, written in this very commit, and it owes nothing on it. The scorecard judges the same way.
    own = declared_here(root, cfg, rel)
    duty = pickup(text, [i for i in eligible_deferrals(graph, code_files, cfg) if i not in own], cfg)
    if not duty["met"]:
        open_ones = [i for i in duty["eligible"] if i not in duty["taken"] and i not in duty["left"]]
        failures.append(f"{rel}: this change touches files that carry {len(duty['eligible'])} open deferral(s) it could "
                f"settle, and the plan owes {duty['owed']}. It takes {len(duty['taken'])} and the "
                f"{cfg['owner_role']} left {len(duty['left'])}. Take one in a row of the table under `## Deferrals taken`, "
                f"or a line listing its id, or have the "
                f"{cfg['owner_role']} mark it `leave ({cfg['owner_role']})` under `## Deferrals on the path`"
                + (f". {', '.join(duty['unrecorded'])} is marked leave ({cfg['owner_role']}), but no approval of the "
                   f"plan records it: the {cfg['owner_role']} leaves a deferral by approving the plan, or an amendment, "
                   "while the row is there. Still owed" if duty["unrecorded"] else "")
                + f": {', '.join(open_ones)}")
    if duty["eligible"]:
        notes.append(f"pickup: owed {duty['owed']}, took {len(duty['taken'])}, left by the {cfg['owner_role']} {len(duty['left'])}")
    staged_log = _git(root, "show", f":{cfg['paths']['change_log']}")
    from .causal_grammar import Grammar
    from . import changelog
    grammar = Grammar(cfg["grammar"])
    before = {e["text"].split("\n", 1)[0] for e in changelog.entries(_git(root, "show", f"HEAD:{cfg['paths']['change_log']}"))}
    new_entries = ([e for e in changelog.entries(staged_log) if e["text"].split("\n", 1)[0] not in before]
                   if not rig_config.personal(cfg) else unit_entries(root, cfg, rel))
    # Every open deferral on the path has a row, and so does a ruled check the staged entries' strikes carry along
    # (H-18, decisions 4 and 5): what the unit passes over is passed over by the owner, by name.
    rides = riding_along(root, cfg, graph, new_entries)
    # A leave or propose row is the owner's only when a ruling records it; a take needs no ruling.
    by_owner = {"leave": recorded_left(text), "propose": recorded_proposed(text)}
    rowed = taken_ids(text) | {ids[0] for ids, d, _ in path_rows(text, cfg) if len(ids) == 1 and d and
                               (d == "take" or by_owner[d] is None or ids[0] in by_owner[d])}
    missing = [i for i in on_path(graph, code_files) if i not in own and i not in rowed]
    missing += [i for i in rides if i not in rowed and i not in missing]
    if missing:
        why = "; ".join(f"{i} rides along with rule {rides[i]}, which the entry strikes" for i in missing if i in rides)
        failures.append(f"{rel}: the change touches files with open deferrals the plan has no row for: "
                        f"{', '.join(missing)}. Give each a row under `## Deferrals on the path` reading "
                        f"`take ({cfg['owner_role']})`, `leave ({cfg['owner_role']})` or "
                        f"`propose ({cfg['owner_role']})`, in an amendment the {cfg['owner_role']} rules on"
                        + (f" ({why})" if why else ""))
    resolved_now = {r for e in new_entries for r in (grammar.parse_annotation(e["text"]) or {}).get("resolves", [])}
    release = is_release(root, cfg, env)
    if release:
        deferred = deferred_amendment_problems(text, graph, resolved_now)
        failures += [f"{rel}: {p}" for p in deferred]
    # A deferral the plan took is settled by the entry that closes the plan, and that entry resolves nothing else
    # (H-18, decision 6), on evidence of the kind its category asks for (decision 3).
    for e in changelog.entries(staged_log):
        ann = grammar.parse_annotation(e["text"]) or {}
        if norm(str(ann.get("plan") or "")) != rel:
            continue
        named = taken_ids(text)
        unresolved = sorted(i for i in named if graph["nodes"].get(i, {}).get("open"))
        if unresolved:
            failures.append(f"{rel} took {', '.join(unresolved)}, and the change-log entry that closes the plan does "
                            "not resolve it. Add it to the entry's `resolves:`, or move it out of `## Deferrals taken`")
        resolves = list(dict.fromkeys(ann.get("resolves") or []))
        declared = {d["id"] for d in grammar.parse_deferrals(e["text"])}
        extra = [i for i in resolves if i not in named and i not in declared]
        if extra:
            failures.append(f"{rel}: the entry that closes the plan resolves {', '.join(extra)}, which the plan does "
                            "not take. The plan and the entry hold one taken set: take it in an amendment the "
                            f"{cfg['owner_role']} rules on, or leave it out of `resolves:`")
        if release:
            from . import lookup
            try:
                changed = [p for p, _ in lookup.changed_paths(root, cfg)]
            except RuntimeError as err:
                failures.append(f"{rel}: {err}")
                continue
            failures += [f"{rel}: {p}" for p in evidence_problems(text, cfg, graph, resolves, changed)]
    return failures, notes


def enforced(root: Path, cfg: dict) -> tuple[bool, bool]:
    """(plans required for this commit, whether that came from a committed config).

    A commit is judged by the rules in force before it (config.committed): so a
    commit may turn plans on by itself, and a commit that turns them off needs a
    plan. Only with no committed config (the commit that installs the harness)
    does the working copy decide. A committed config that cannot be read counts
    as enforcing."""
    got = rig_config.committed(root)
    if got is None:
        return bool(cfg["plan"]["enforce"]), False
    return bool(got[0]["plan"]["enforce"]), True


def _working_enforce(root: Path, cfg: dict) -> bool:
    try:
        return bool(rig_config.working(root)["plan"]["enforce"])
    except (OSError, rig_config.ConfigError):
        return bool(cfg["plan"]["enforce"])


# The manifests and lock files a dependency bot changes (H-20, decision 15.3).
DEPENDENCY_FILES = ("package.json", "package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml",
                    "Pipfile", "Pipfile.lock", "poetry.lock", "uv.lock", "pyproject.toml", "go.mod", "go.sum",
                    "Cargo.toml", "Cargo.lock", "Gemfile", "Gemfile.lock", "composer.json", "composer.lock")
DEPENDENCY_BOT = re.compile(r"^(?:\d+\+)?(?:dependabot|renovate)(?:\[bot\])?@", re.I)


def is_dependency_file(path: str) -> bool:
    name = norm(path).rsplit("/", 1)[-1]
    return name in DEPENDENCY_FILES or bool(re.fullmatch(r"requirements[\w.-]*\.(?:txt|in)", name))


def dependency_bot_change(root: Path) -> str | None:
    """Why this commit is exempt from the plan gate: a dependency bot's, changing only manifests and lock files.
    The author is the one `rig gates --ci` names for the commit it judges; a local commit is the committer's own."""
    author = os.environ.get("RIG_JUDGED_AUTHOR", "")
    if not DEPENDENCY_BOT.match(author):
        return None
    staged = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only"], capture_output=True,
                            text=True, stdin=subprocess.DEVNULL).stdout.split()
    if staged and all(is_dependency_file(p) for p in staged):
        return (f"a dependency bot's change ({author}) to manifests and lock files only: no plan is required; the "
                "supply-chain checks judge it")
    return None


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    subject = argv[1] if len(argv) == 2 and argv[0] == "--subject" else None
    if argv not in ([], ["--status"]) and subject is None:
        print("usage: python -m intellirig.plan_gate [--status | --subject <the commit's subject>]")
        return 2
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.plan_gate: {e}")
        return 1
    if argv == ["--status"]:
        plans = open_plans(root, cfg)
        for p in plans:
            problems, _ = plan_problems(p, root, cfg)
            pending = at.unsettled(p.read_text(encoding="utf-8", errors="replace"), cfg["plan"]["blocking_kinds"])
            print(f"{p.relative_to(root).as_posix()}: "
                  + ("; ".join(problems) if problems else "approved")
                  + (f"; acceptance open: {', '.join(pending)}" if pending else ""))
        on, _ = enforced(root, cfg)
        wc = _working_enforce(root, cfg)
        change = "" if on == wc else f" (the working copy turns it {'on' if wc else 'off'} with its commit)"
        print(f"{len(plans)} open plan(s); enforcement is {'on' if on else 'off'}{change}")
        return 0
    on, committed = enforced(root, cfg)
    wc = _working_enforce(root, cfg)
    # H-17, decision 5: with one open plan the choice is made at pre-commit. With several, the plan is the one the
    # commit's subject names, and only the commit-msg gate can read the subject: it runs this with --subject.
    several = len(open_plans(root, cfg)) > 1
    if argv and not several:
        return 0                                        # pre-commit judged it, against the one open plan
    if not on:
        if argv:
            return 0
        print("intellirig.plan_gate: plan.enforce is false" + (" in the committed config" if committed else "")
              + ", so nothing is required" + ("; plans are required from the next commit"
                                               if committed and wc else ""))
        return 0
    if committed and not wc:
        print("intellirig.plan_gate: this commit turns plans off, and is judged by the committed config, which requires them")
    added = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only", "--diff-filter=A"],
                           capture_output=True, text=True, stdin=subprocess.DEVNULL).stdout.split()
    code = staged_code(root, cfg)
    bot = dependency_bot_change(root)
    if bot:
        print(f"intellirig.plan_gate: {bot}")
        return 0
    if not committed and "rig.config.json" in added:
        # The harness cannot be planned under itself: this commit is what brings the plan gate into being.
        # It is exempt only while it adds files and changes no code that was already there.
        from . import separation
        new = {norm(p) for p in added}

        def declares_requirement(p: str) -> bool:     # the line in an existing manifest that names IntelliRig
            return separation.is_requirement_file(p) and separation.requirement_only(subprocess.run(
                ["git", "-C", str(root), "diff", "--cached", "-U0", "--", p], capture_output=True, text=True,
                encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL).stdout)

        if all(norm(p) in new or norm(p) in separation.NEUTRAL or separation.is_machinery(p, cfg)
               or declares_requirement(p) for p in code):
            if not argv:
                print("intellirig.plan_gate: this commit installs the harness, the one change no plan can precede. "
                      "Plans are required from the next commit")
            return 0
    if several and not argv and code:
        print(f"intellirig.plan_gate: {len(open_plans(root, cfg))} plans are open: the commit-msg gate judges this "
              "change against the plan its subject names")
        return 0
    failures, notes = decide(root, cfg, code, subject=subject)
    for n in notes:
        print(f"intellirig.plan_gate: {n}")
    for f in failures:
        print(f"FAIL: {f}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
