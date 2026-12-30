# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Differential oracles: two sources that must agree, compared.

A lint checks one thing against a rule. An oracle compares two things that are
each internally consistent and reports where they disagree: a generated store
and its sources, a rule's prose and its data, the format a document shows and
the format the parser accepts, a duty and the artifact it should have left.

`sweep()` never writes. Each finding carries a triage class:

  AUTO     regenerate only; a build product is behind its sources
  PROPOSE  needs a code or metadata change, made in a session with the owner
  ASK      a policy question for the owner

Detection without a deadline is a backlog. So findings are stamped with the
date they were first seen, and an unacknowledged finding older than
`oracles.stale_after_days` fails `--due`, which a project runs at release.

A finding about immutable history is an observation, not a task: the miss
stays at its commit and cannot be repaired without editing a shipped record.
Acknowledging it, with a reason, stops its clock. It stays in every sweep.

    python -m intellirig.oracles                    # sweep, print findings
    python -m intellirig.oracles --open             # every unacknowledged finding and its days left
    python -m intellirig.oracles --due              # exit 1 when a finding is past the deadline
    python -m intellirig.oracles --acknowledge KEY --reason "..."
    python -m intellirig.oracles --acks

See spec/self-evaluation.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timezone
from pathlib import Path

from . import (causal_graph as cg, config as rig_config, gates, librarian, registry, rules as rig_rules,
               scorecard, settlement)
from .causal_grammar import ANNOT_BLOCK, Grammar
from .compiler import Compiler

RIG = {
    "scope": "harness", "block": "self-eval", "role": "oracle", "fires": ["plan", "release", "on-demand"],
    "reads": ["causal-graph", "registry", "doc-catalog", "rules", "scorecards", "oracle-acks", "docs"],
    "writes": ["oracle-ledger", "oracle-acks"],
    "summary": "differential oracles: two sources that must agree, compared; findings carry a deadline",
}

TRIAGE = ("AUTO", "PROPOSE", "ASK")
_STRIKE = re.compile(r"\bstrike\s+(\d+)\b", re.I)
# A strike number written right after ANOTHER rule's name is that rule's count.
_CITED_STRIKE = re.compile(r"`[a-z0-9-]+`(?:'s)?\s+strike\s+\d+", re.I)


def finding(oracle: str, triage: str, detail: str, evidence: str = "") -> dict:
    return {"oracle": oracle, "triage": triage, "detail": detail, "evidence": evidence}


# --------------------------------------------------------------------- oracles

def generated_store_freshness(root: Path, cfg: dict) -> list[dict]:
    """Each generated store against a fresh build of its sources."""
    out, paths = [], cfg["paths"]

    def stale(path: str, fresh: str, cmd: str) -> None:
        p = root / path
        if p.is_file() and p.read_text(encoding="utf-8") != fresh:
            out.append(finding("generated_store_freshness", "AUTO", f"{path} is behind its sources", f"run {cmd}"))
    stale(paths["causal_graph"], cg.to_text(cg.build(root, cfg)), "python -m intellirig.causal_graph --write")
    reg, problems = registry.build(root, cfg)
    if not problems:
        stale(paths["registry"], registry.render(reg), "python -m intellirig.registry --write")
    stale(paths["doc_catalog"], librarian.to_text(librarian.build(root, cfg)), "python -m intellirig.librarian --write")
    return out


def prose_vs_data(root: Path, cfg: dict) -> list[dict]:
    """A rule whose body says 'strike N' carries at least N occurrences."""
    out = []
    for slug, rule in rig_rules.load(rig_config.rule_folders(root, cfg)).items():
        meta, body = rule["meta"], rule["body"]          # a seed rule with its overlay: one rule
        stated = [int(x) for x in _STRIKE.findall(_CITED_STRIKE.sub("", body))]
        n = len(meta.get("occurrences") or [])
        if stated and max(stated) > n:
            out.append(finding("prose_vs_data", "PROPOSE",
                               f"{slug}: the prose states strike {max(stated)}, occurrences lists {n}",
                               f"add the missing dates to `occurrences` in {rule['files'][-1]}; they are the "
                               "recurrence counter"))
    return out


def documented_examples_parse(root: Path, cfg: dict) -> list[dict]:
    """The causal-grammar examples a document shows are ones the grammar accepts.
    An example with a <placeholder> is a template and is not checked."""
    out, grammar, g = [], Grammar(cfg["grammar"]), cfg["grammar"]
    kinds = set(g["blocked_external"]) | set(g["blocked_internal"])
    for rel in cfg["oracles"]["example_docs"]:
        p = root / rel
        if not p.is_file():
            out.append(finding("documented_examples_parse", "PROPOSE", f"{rel}: listed in oracles.example_docs but missing"))
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        for m in ANNOT_BLOCK.finditer(text):
            raw = m.group(0)
            if "<" in raw:
                continue
            ann = grammar.parse_annotation(raw)
            if not ann or ann["cause"] not in g["cause_classes"]:
                out.append(finding("documented_examples_parse", "PROPOSE",
                                   f"{rel}: the example {raw[:80]} names a cause the grammar does not accept"))
        for d in grammar.parse_deferrals(text):
            bad = []
            if d["kind"] and d["kind"] not in kinds:
                bad.append(f"blocked_by:{d['kind']}")
            if d["cat"] and d["cat"] not in g["defer_cats"]:
                bad.append(f"cat:{d['cat']}")
            if bad and "<" not in f"{d['kind']}{d['cat']}":
                out.append(finding("documented_examples_parse", "PROPOSE",
                                   f"{rel}: the example {d['id']} uses {', '.join(bad)}, outside the vocabulary"))
    return out


def called_deferral_unsettled(root: Path, cfg: dict) -> list[dict]:
    """The settlement schedule says a constraint moved; the deferral is still open."""
    return [finding("called_deferral_unsettled", "PROPOSE", f"{r['id']}: its constraint has been called and it is still open",
                    str(r.get("evidence") or ""))
            for r in settlement.due(root, cfg) if r["status"] == settlement.CALLED]


def rule_due_for_promotion(root: Path, cfg: dict) -> list[dict]:
    """A rule's strike count against what its enforcement records."""
    rules_dirs = rig_config.rule_folders(root, cfg)
    if not any(d.dir.is_dir() for d in rules_dirs):
        return []
    c = Compiler(cfg)
    return [finding("rule_due_for_promotion", "ASK",
                    f"{slug}: {len(c.strikes(m))} strikes and still prose, with no decision and no plan",
                    f"promote it to a check, or record the {cfg['owner_role']}'s decision to keep it prose")
            for slug, m in c.due_rules(rig_rules.load_all(rules_dirs))]


def duty_vs_artifact(root: Path, cfg: dict) -> list[dict]:
    """Every duty a scored unit missed, from the latest scorecard row per unit.
    The run-log duty is skipped: it says where the unit was scored, not what it left."""
    out = []
    for unit, row in sorted(scorecard.latest_rows(scorecard.load_series(root, cfg)).items()):
        for duty in scorecard.DUTY_ORDER:
            d = row["A"].get(duty)
            if d is None or duty in scorecard.OBSERVED_HERE:
                continue
            out += [finding("duty_vs_artifact", "PROPOSE", f"{row['date']} {unit.removeprefix('entry:')}: {duty}.{b['bit']}",
                            b["evidence"]) for b in d["bits"] if b["value"] is False]
    return out


def _deferral_texts(root: Path, cfg: dict, grammar: Grammar) -> dict[str, str]:
    """{deferral id: the words after its bracket}, from where the log declares it."""
    from . import changelog
    out: dict[str, str] = {}
    for e in sorted(changelog.read_all(root, cfg), key=lambda x: (x["date"], -x["line"])):
        for d in grammar.parse_deferrals(e["text"]):
            m = re.search(rf"\[{re.escape(d['id'])}\b[^\]]*\]([^\[]*)", e["text"])
            out.setdefault(d["id"], m.group(1) if m else "")
    return out


# What a path is written in. A full stop is among them, so one that ends a sentence is told apart below.
_IN_A_PATH = r"A-Za-z0-9_./\\-"
_AFTER_A_STOP = r"A-Za-z0-9_/\\-"


def names_path(text: str, path: str) -> bool:
    """Whether `text` names `path` as a whole path (H-38, decision 10), and not as the end or the start of a
    longer one: `README.md` is not named by `adapters/README.md`, nor `src/b.py` by `src/b.py.bak`. The
    character before the path and the character after it are not ones a path holds; a leading `./` is the same
    path; full stops after it end a sentence unless more of a path follows them."""
    return re.search(rf"(?<![{_IN_A_PATH}])(?:\./)?{re.escape(path)}(?!\.*[{_AFTER_A_STOP}])", text) is not None


def missed_pickup(root: Path, cfg: dict) -> list[dict]:
    """What a closed unit passed over without a word (H-18, decision 10). Units closed on or after
    `grammar.lookup_from`, when every deferral on the path came to need a row; before it, none is read.

    ASK: an eligible deferral open on the unit's files when it closed, which its plan neither took, left nor
    proposed. PROPOSE: an open deferral whose text names a file a unit changed, without that file in its files:,
    so no lookup on that file shows it."""
    from . import plan_gate
    since = cfg["grammar"].get("lookup_from")
    if not since:
        return []
    grammar = Grammar(cfg["grammar"])
    graph = cg.build(root, cfg)
    nodes = graph["nodes"]
    resolved_on: dict[str, list[tuple[str, str]]] = {}
    for edge in graph["edges"]:
        if edge["kind"] == "resolves" and edge["f"] in nodes:
            resolved_on.setdefault(edge["t"], []).append((nodes[edge["f"]].get("date") or "", edge["f"]))
    from . import changelog
    # H-40, Amendment 2: the log's order, oldest first, as the graph reads it. A day holds more than one entry, and
    # a deferral declared by a later entry of the unit's own day was not open when the unit closed.
    when = {x["id"]: (x["date"], -x["line"]) for x in changelog.read_all(root, cfg)}
    deferrals = {k: n for k, n in nodes.items() if n["type"] == "deferral"}
    units = sorted(((k, n) for k, n in nodes.items() if n["type"] == "entry" and n.get("plan")
                    and n["date"] >= since), key=lambda x: x[1]["date"])
    out = []
    for eid, e in units:
        plan = root / str(e["plan"])
        if not plan.is_file():
            continue
        text = plan.read_text(encoding="utf-8", errors="replace")
        answered = (plan_gate.taken_ids(text) | plan_gate.left_ids(text, cfg) | plan_gate.proposed_ids(text, cfg)
                    | plan_gate.disposed(text, cfg, "take"))
        mine = set(e["files"])
        for did, d in sorted(deferrals.items()):
            declared, closed = when.get(d["declared_by"]), when.get(eid)
            later = declared > closed if declared and closed else d["declared"] > e["date"]
            if later or d["declared_by"] == eid or did in answered:
                continue
            if any(by != eid and on <= e["date"] for on, by in resolved_on.get(did, [])):
                continue                                          # closed before the unit closed
            hit = sorted(mine & set(d["files"]))
            if d["cat"] in cfg["grammar"]["defer_eligible"] and hit:
                out.append(finding("missed_pickup", "ASK",
                                   f"{did} was open on {', '.join(hit)} when {e['date']} {e['title']} closed, and its "
                                   f"plan {e['plan']} neither took, left nor proposed it",
                                   f"the {cfg['owner_role']} rules: take it in the next unit on those files, or leave it"))
    texts = _deferral_texts(root, cfg, grammar)
    changed = {f for _, e in units for f in e["files"]}
    for did, d in sorted(deferrals.items()):
        if not d["open"]:
            continue
        named = sorted(f for f in changed if f not in d["files"] and names_path(texts.get(did, ""), f))
        if named:
            out.append(finding("missed_pickup", "PROPOSE",
                               f"{did} names {', '.join(named)} in its text, which a unit changed, without it in files:",
                               f"add files:{','.join(named)} to the deferral so the lookup on that file shows it, or "
                               "dismiss the finding"))
    return out


def project_commands(root: Path, cfg: dict) -> list[dict]:
    """The project's own comparisons. A command that exits non-zero is a finding."""
    out = []
    for c in cfg["oracles"]["commands"]:
        try:
            r = subprocess.run(gates.as_argv(c["cmd"]), cwd=root, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
            code, tail = r.returncode, (r.stdout + r.stderr).strip().splitlines()
        except OSError as e:
            code, tail = -1, [f"could not start: {e}"]
        if code != 0:
            out.append(finding(f"command:{c['name']}", c.get("triage", "PROPOSE"), f"{c['name']}: the two sources disagree",
                               tail[-1][:300] if tail else f"exit {code}"))
    return out


ORACLES = (generated_store_freshness, prose_vs_data, documented_examples_parse, called_deferral_unsettled,
           rule_due_for_promotion, duty_vs_artifact, missed_pickup, project_commands)


def sweep(root: Path, cfg: dict, only: list[str] | None = None) -> list[dict]:
    out: list[dict] = []
    for fn in ORACLES:
        if only and fn.__name__ not in only:
            continue
        try:
            out.extend(fn(root, cfg))
        except Exception as e:      # an oracle that crashes is itself a finding, never a silent zero
            out.append(finding(fn.__name__, "PROPOSE", f"oracle crashed: {e.__class__.__name__}: {e}"))
    return out


# ------------------------------------------------------- the deadline and acks

def finding_key(f: dict) -> str:
    """Stable across runs: the oracle and the detail, never the evidence, which
    carries counts that move while the finding itself has not been addressed."""
    return hashlib.sha256(f"{f['oracle']}|{f['detail']}".encode("utf-8")).hexdigest()[:16]


def _today(now: str | None) -> str:
    return now or datetime.now(timezone.utc).date().isoformat()


def load_ledger(root: Path, cfg: dict) -> dict[str, dict]:
    p = root / cfg["paths"]["oracle_ledger"]
    out = {}
    for line in p.read_text(encoding="utf-8").splitlines() if p.is_file() else []:
        try:
            r = json.loads(line)
            out[r["key"]] = r
        except (json.JSONDecodeError, KeyError, TypeError):
            continue                 # a damaged stamp restarts that finding's clock; it cannot hide the finding
    return out


def record_findings(root: Path, cfg: dict, findings: list[dict], now: str | None = None) -> dict[str, dict]:
    """First-seen stamps. An open finding keeps its ORIGINAL stamp, so its age
    cannot be reset by running the sweep again. A finding that disappears and
    returns is a new one."""
    now, known = _today(now), load_ledger(root, cfg)
    rows = {}
    for f in findings:
        key = finding_key(f)
        rows[key] = {"key": key, "first_seen": known.get(key, {}).get("first_seen", now), "last_seen": now,
                     "oracle": f["oracle"], "triage": f["triage"], "detail": f["detail"]}
    p = root / cfg["paths"]["oracle_ledger"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows.values()), encoding="utf-8", newline="\n")
    return rows


def load_acks(root: Path, cfg: dict) -> dict[str, dict]:
    """Acknowledgements are a committed record. A file that does not parse is an
    error: reading it as empty would restart every clock, and reading nothing
    from a damaged file must never look like a clean one."""
    p = root / cfg["paths"]["oracle_acks"]
    if not p.is_file():
        return {}
    return {a["key"]: a for a in json.loads(p.read_text(encoding="utf-8"))["acknowledged"]}


def save_acks(root: Path, cfg: dict, acks: dict[str, dict]) -> None:
    p = root / cfg["paths"]["oracle_acks"]
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "_about": ("Oracle findings accepted as immutable history. These are real misses. Acknowledging one "
                   "does not fix or excuse it; it records that the miss cannot be repaired without editing a "
                   "shipped record. An acknowledged finding stays in every sweep and only stops counting "
                   "toward the deadline."),
        "acknowledged": sorted(acks.values(), key=lambda a: (a.get("detail") or "", a["key"])),
    }
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def open_findings(root: Path, cfg: dict, records: dict[str, dict], now: str | None = None) -> list[dict]:
    """Every unacknowledged finding with its age and days left, soonest first."""
    today, acks, days = date.fromisoformat(_today(now)), load_acks(root, cfg), cfg["oracles"]["stale_after_days"]
    out = []
    for r in records.values():
        if r["key"] in acks:
            continue
        age = (today - date.fromisoformat(r["first_seen"])).days
        out.append({**r, "age_days": age, "days_left": days - age})
    return sorted(out, key=lambda r: (r["days_left"], r["detail"]))


def stale(root: Path, cfg: dict, records: dict[str, dict], now: str | None = None) -> list[dict]:
    return [r for r in open_findings(root, cfg, records, now) if r["days_left"] <= 0]


def acknowledge(root: Path, cfg: dict, records: dict[str, dict], keys: list[str], reason: str,
                now: str | None = None) -> tuple[int, list[str]]:
    """(how many were added, keys that match no current finding)."""
    acks = load_acks(root, cfg)
    wanted = set(keys) or {r["key"] for r in stale(root, cfg, records, now)}
    unknown = sorted(k for k in wanted if k not in records)
    added = 0
    for k in sorted(wanted - set(unknown) - set(acks)):
        r = records[k]
        acks[k] = {"key": k, "oracle": r["oracle"], "detail": r["detail"], "first_seen": r["first_seen"],
                   "acknowledged_on": _today(now), "reason": reason}
        added += 1
    if added:
        save_acks(root, cfg, acks)
    return added, unknown


def summary(root: Path, cfg: dict) -> dict:
    """Counts for the scorecard and the receipts."""
    found = sweep(root, cfg)
    count = lambda key: {k: sum(1 for f in found if f[key] == k) for k in sorted({f[key] for f in found})}   # noqa: E731
    return {"disagreements": len(found), "by_oracle": count("oracle"), "by_triage": count("triage")}


# ------------------------------------------------------------------------ main

def _line(f: dict) -> str:
    return f"[{f['triage']:<7}] {f['oracle']}: {f['detail']}"


def main(argv: list[str] | None = None, env: dict | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="intellirig.oracles", description=__doc__.splitlines()[0])
    for flag in ("--json", "--record", "--due", "--open", "--acks"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--only", nargs="*", metavar="ORACLE")
    ap.add_argument("--acknowledge", nargs="*", metavar="KEY",
                    help="accept findings as immutable history; with no KEY, every finding past the deadline")
    ap.add_argument("--reason", help="why these cannot be fixed; recorded as written")
    a = ap.parse_args(argv)
    env = os.environ if env is None else env
    try:
        root, cfg = rig_config.load()
        if a.acks:
            acks = load_acks(root, cfg)
            print(f"{len(acks)} acknowledged finding(s): real misses, accepted as history")
            for v in sorted(acks.values(), key=lambda v: v.get("detail", "")):
                print(f"  {v['key']}  {v.get('acknowledged_on', '?')}  {v.get('detail', '?')}\n      {v.get('reason', '')}")
            return 0
        found = sweep(root, cfg, a.only)
        days = cfg["oracles"]["stale_after_days"]
        if a.acknowledge is not None:
            if not (a.reason or "").strip():
                print("intellirig.oracles: --acknowledge needs --reason; an unexplained acknowledgement cannot be "
                      "told apart from a waiver")
                return 1
            added, unknown = acknowledge(root, cfg, record_findings(root, cfg, found), a.acknowledge, a.reason)
            for k in unknown:
                print(f"intellirig.oracles: {k} matches no current finding")
            print(f"acknowledged {added} finding(s). They stay in the sweep.")
            return 1 if unknown else 0
        if a.open:
            rows = open_findings(root, cfg, record_findings(root, cfg, found))
            for r in rows:
                left = "OVERDUE" if r["days_left"] <= 0 else f"{r['days_left']}d left"
                print(f"  {left:>9}  age {r['age_days']:>2}d  {r['key']}  {_line(r)}")
            print(f"{len(rows)} open oracle finding(s), {sum(1 for r in rows if r['days_left'] <= 0)} past the "
                  f"{days}-day deadline" if rows else "no open oracle findings")
            return 0
        if a.record or a.due:
            recs = record_findings(root, cfg, found)
            overdue = stale(root, cfg, recs)
            if not a.due:
                print(f"recorded {len(recs)} finding(s); {len(overdue)} past the deadline")
                return 0
            for r in overdue:
                print(f"  {r['age_days']:>3}d  {r['key']}  {_line(r)}")
            if not overdue:
                print(f"no oracle finding older than {days}d ({len(recs)} recorded)")
                return 0
            waiver = cfg["oracles"]["allow_stale_env"]
            if env.get(waiver) == "1":
                print(f"WAIVED by {waiver}=1: {len(overdue)} oracle finding(s) past the {days}-day deadline")
                return 0
            print(f"{len(overdue)} oracle finding(s) past the {days}-day deadline. Fix them, or acknowledge "
                  "immutable history with --acknowledge KEY --reason")
            return 1
        if a.json:
            print(json.dumps(found, indent=1, ensure_ascii=False))
        else:
            for f in found:
                print(_line(f) + (f"\n          {f['evidence']}" if f["evidence"] else ""))
            print(f"{len(found)} disagreement(s) across {len(ORACLES)} oracles")
        return 0
    except (rig_config.ConfigError, json.JSONDecodeError, KeyError) as e:
        print(f"intellirig.oracles: {e.__class__.__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
