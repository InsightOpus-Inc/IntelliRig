# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The deferral ledger as a settlement schedule.

Every `[D-...]` in the change log is an IOU: work deferred because some
constraint made it unreachable, and each names that constraint (`blocked_by:`).
This module asks which IOUs are outstanding and which constraints have just
moved, by evaluating every open IOU against evidence in the repository:

  soak=Nd          the calendar: the declared date plus N days
  model            the model named in commit trailers: the generation at
                   declaration against the newest commit
  flag=NAME        dated snapshots <probes>/flags-YYYY-MM-DD[-component].json
                   (a mapping of flag to value): the value changed since declared
  traffic=PROBE    dated snapshots <probes>/PROBE-YYYY-MM-DD.json: a truthy
                   value since declared
  consent=ID       the rulings file: a ruling whose id contains ID, dated on or
                   after the declaration
  recurrence=RULE  a later entry or commit tagged pattern:RULE (called); a later
                   change to the declaring entry's files is reported as watch
  vendor[=NAME]    a later cause:vendor entry mentioning NAME
  anything else    no trigger in the repository: listed, never predicted

Statuses: CALLED (the constraint moved: settle it, here is the evidence and the
date), WAITING, LISTED, UNCONSTRAINED (no blocked_by).

External constraints bind every builder at once, so the owner scans the world
for them; internal ones are the repository's own. `--scope` gives one side.

    python -m intellirig.settlement
    python -m intellirig.settlement --scope external

Pure functions over the graph, the probe files and version control. Nothing is
written.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import causal_graph as cg, config as rig_config

RIG = {
    "scope": "harness", "block": "causality", "role": "tool", "fires": ["on-demand"],
    "reads": ["causal-graph", "probes", "rulings", "commits"],
    "summary": "the deferral ledger as a settlement schedule: every open IOU's constraint evaluated now",
}

CALLED, WAITING, LISTED, UNCONSTRAINED = "called", "waiting", "listed", "unconstrained"
_DATE_IN_NAME = re.compile(r"(\d{4}-\d{2}-\d{2})")
_SOAK = re.compile(r"^(\d+)d$")
MODEL_TRAILER = "Co-Authored-By"


def _d(s) -> date | None:
    try:
        return date.fromisoformat(str(s)[:10]) if s else None
    except ValueError:
        return None


# ------------------------------------------------------------------- evidence

def load_snapshots(probes_dir: Path) -> list[dict]:
    """Every dated probe file as {name, date, component, data, file}. A file that
    does not parse is skipped here and reported by `unreadable_snapshots`."""
    out = []
    for p in sorted(probes_dir.glob("*.json")) if probes_dir.is_dir() else []:
        m = _DATE_IN_NAME.search(p.name)
        if not m:
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        out.append({"name": p.name[: m.start()].rstrip("-_"), "date": m.group(1),
                    "component": p.name[m.end():].lstrip("-_").rsplit(".", 1)[0] or None,
                    "data": data, "file": p.name})
    return out


def unreadable_snapshots(probes_dir: Path) -> list[str]:
    bad = []
    for p in sorted(probes_dir.glob("*.json")) if probes_dir.is_dir() else []:
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            bad.append(p.name)
    return bad


def load_rulings(path: Path) -> list[dict]:
    if not path.exists():
        return []
    d = json.loads(path.read_text(encoding="utf-8"))
    rows = d.get("rulings", []) if isinstance(d, dict) else list(d)
    return [r for r in rows if isinstance(r, dict)]


def model_trailers(root: Path) -> list[dict]:
    """The model named in each commit's trailer, newest first."""
    r = subprocess.run(["git", "log", f"--format=%cs|%(trailers:key={MODEL_TRAILER},valueonly,separator=%x2C)"],
                       cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       stdin=subprocess.DEVNULL)
    out = []
    for line in (r.stdout if r.returncode == 0 else "").splitlines():
        day, _, val = line.partition("|")
        name = re.sub(r"\s*<.*", "", val.split(",")[0]).strip()
        if name:
            out.append({"date": day, "model": name})
    return out


def model_at(trailers: list[dict], on: str | None) -> str | None:
    """The model in use on a date: the newest attributed commit on or before it."""
    for t in trailers if on else []:                      # newest first
        if t["date"] <= on:
            return t["model"]
    return None


# ----------------------------------------------------------------- evaluation

def evaluate(did: str, d: dict, ctx: dict) -> dict:
    """One open IOU as {id, status, evidence, since, ...}."""
    kind, ref = d.get("blocked_by"), d.get("ref")
    declared = _d(d.get("declared"))
    today: date = ctx["today"]
    base = {"id": did, "declared": d.get("declared"), "declared_by": d.get("declared_by"), "kind": kind,
            "ref": ref, "scope": d.get("scope"), "cat": d.get("cat"),
            "age_days": (today - declared).days if declared else None}

    def out(status, evidence, since=None):
        return base | {"status": status, "evidence": evidence, "since": since}

    if not kind:
        return out(UNCONSTRAINED, "no blocked_by: on this deferral; name the constraint")
    later = [(nid, n) for nid, n in ctx["changes"] if declared and (_d(n.get("date")) or date.min) > declared]

    if kind == "soak":
        m = _SOAK.match(ref or "")
        if not m or not declared:
            return out(WAITING, f"unparseable soak reference {ref!r}")
        due_on = declared + timedelta(days=int(m.group(1)))
        if today >= due_on:
            return out(CALLED, f"soak {ref} elapsed on {due_on}", due_on.isoformat())
        return out(WAITING, f"soak {ref}: due {due_on} ({(due_on - today).days} days left)")

    if kind == "model":
        trailers = ctx["trailers"]
        then, now = model_at(trailers, d.get("declared")), (trailers[0]["model"] if trailers else None)
        if then and now and then != now:
            first = next((t for t in reversed(trailers) if t["model"] == now and t["date"] >= d["declared"]), None)
            return out(CALLED, f"model changed: {then} at declaration, {now} now", first["date"] if first else None)
        return out(WAITING, f"model unchanged ({now or 'no model named in any commit trailer'})")

    if kind == "flag":
        snaps = [s for s in ctx["snapshots"] if s["name"] == "flags" and isinstance(s["data"], dict)]
        before = [s for s in snaps if declared and _d(s["date"]) <= declared]
        after = [s for s in snaps if declared and _d(s["date"]) > declared]
        base_val = before[-1]["data"].get(ref) if before else None
        for s in after:
            v = s["data"].get(ref)
            if v is not None and (base_val is None or v != base_val):
                return out(CALLED, f"{ref}={v!r} in {s['file']} (baseline {base_val!r})", s["date"])
        if not snaps:
            return out(WAITING, "no flag snapshots in the probes folder; nothing can call this until one is taken")
        return out(WAITING, f"{len(after)} snapshot(s) since declaration; {ref} baseline {base_val!r}")

    if kind == "traffic":
        snaps = [s for s in ctx["snapshots"] if s["name"] == ref]
        after = [s for s in snaps if declared and _d(s["date"]) > declared]
        for s in after:
            v = s["data"].get("value") if isinstance(s["data"], dict) else s["data"]
            if v:
                return out(CALLED, f"{ref}={v!r} in {s['file']}", s["date"])
        if not snaps:
            return out(WAITING, f"no snapshots named {ref} in the probes folder; nothing can call this until one is taken")
        return out(WAITING, f"{len(after)} snapshot(s) since declaration, none truthy")

    if kind == "consent":
        gone = {str(r.get("supersedes")) for r in ctx["rulings"] if isinstance(r, dict) and r.get("supersedes")}
        for r in ctx["rulings"]:
            if not isinstance(r, dict) or str(r.get("id", "")) in gone:
                continue
            named = ref and (ref in str(r.get("id", "")) or ref == str(r.get("closes", "")))
            if named and (_d(r.get("date")) or date.min) >= (declared or date.min):
                return out(CALLED, f"ruling {r['id']} on {r.get('date')}: {str(r.get('ruling', ''))[:80]}", r.get("date"))
        return out(WAITING, f"no ruling matching '{ref}' since declaration")

    if kind == "recurrence":
        for nid, n in later:
            if (nid, f"rule:{ref}") in ctx["strikes"]:
                return out(CALLED, f"second strike: {n.get('date')} {n.get('title', nid)} tagged pattern:{ref}",
                           n.get("date"))
        src_files = set(ctx["nodes"].get(d.get("declared_by"), {}).get("files") or [])
        touch = [n.get("date") or nid for nid, n in later if src_files & set(n.get("files") or [])]
        return out(WAITING, f"no later pattern:{ref}; {len(touch)} later change(s) touched the same files"
                   + (f" ({', '.join(touch[:3])}): watch" if touch else ""))

    if kind == "vendor":
        for nid, n in later:
            if n.get("cause") == "vendor" and (not ref or ref.lower() in str(n.get("title", "")).lower()):
                return out(CALLED, f"vendor entry {n.get('date')}: {str(n.get('title', ''))[:70]}", n.get("date"))
        return out(WAITING, f"no later cause:vendor entry mentioning {ref or 'the vendor'}")

    where = "scan the world for it" if d.get("scope") == "external" else f"open {base['age_days']} day(s)"
    return out(LISTED, f"{kind}{'=' + ref if ref else ''}: no trigger in the repository; {where}")


def due(root: Path, cfg: dict, today: date | None = None, scope: str | None = None,
        graph: dict | None = None) -> list[dict]:
    """Every open IOU, evaluated: called first, then waiting, listed, unconstrained."""
    graph = graph or cg.with_commits(cg.build(root, cfg), root, cfg)
    changes = [(nid, n) for nid, n in graph["nodes"].items() if n["type"] in ("entry", "commit")]
    ctx = {"nodes": graph["nodes"], "changes": changes,
           "strikes": {(e["f"], e["t"]) for e in graph["edges"] if e["kind"] == "occurrence_of"},
           "snapshots": load_snapshots(root / cfg["paths"]["probes"]),
           "rulings": load_rulings(root / cfg["paths"]["rulings"]),
           "trailers": model_trailers(root),
           "today": today or datetime.now(timezone.utc).date()}
    rows = [evaluate(did, d, ctx) for did, d in cg.open_deferrals(graph)]
    if scope:
        rows = [r for r in rows if r["scope"] == scope]
    order = {CALLED: 0, WAITING: 1, LISTED: 2, UNCONSTRAINED: 3}
    return sorted(rows, key=lambda r: (order[r["status"]], r["declared"] or "", r["id"]))


_HEAD = {
    "external": "EXTERNAL: constraints that bind every builder at once; scan the world for these",
    "internal": "INTERNAL: the repository's own constraints, evaluated from its own records",
    None: "UNCONSTRAINED: no blocked_by; name the constraint",
}


def render(rows: list[dict]) -> str:
    if not rows:
        return "no open IOUs"
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    L = [f"{len(rows)} open IOU(s): " + ", ".join(f"{k} {v}" for k, v in counts.items())]
    for scope in ("external", "internal", None):
        group = [r for r in rows if r["scope"] == scope]
        if not group:
            continue
        L += ["", f"== {_HEAD[scope]} ({len(group)})"]
        for r in group:
            tag = f"blocked_by:{r['kind']}" + (f"={r['ref']}" if r["ref"] else "") if r["kind"] else "unconstrained"
            L.append(f"[{r['status'].upper():<13}] {r['id']:<12} {r['declared']}  {tag}"
                     + (f"  since {r['since']}" if r["since"] else ""))
            L.append(f"                {r['evidence']}")
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Which deferrals have come due.")
    ap.add_argument("--scope", choices=("external", "internal"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        if rig_config.personal(cfg):
            from . import personal
            print(personal.history_note("settlement"))
            return 0
        rows = due(root, cfg, scope=a.scope)
    except (rig_config.ConfigError, ValueError, json.JSONDecodeError) as e:
        print(f"intellirig.settlement: {e}")
        return 1
    print(json.dumps(rows, indent=1) if a.json else render(rows))
    for name in unreadable_snapshots(root / cfg["paths"]["probes"]):
        print(f"intellirig.settlement: probe file {name} is not valid JSON and was not read")
    return 0


if __name__ == "__main__":
    sys.exit(main())
