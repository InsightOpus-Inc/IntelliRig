# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Judgment receipts: what the record shows about how the work was governed.

Every figure is computed from the record, at a commit, so an edition can be
re-derived later and compared with what was published.

COUNTS ONLY. Nothing here returns text from a record.

Definitions (one place; a report quotes these)

  changes       commits reachable at the as-of commit
  releases      change-log entries dated on or before the as-of date
  continuity    ISO weeks that hold recorded work (a commit, a change-log entry
                or a dated strike on a rule), over the weeks spanned since the
                first of them
  plans         plan files in the plans folder at the as-of commit
  rulings       entries in the rulings file dated on or before the as-of date
  rules         rule files at the as-of commit, by origin
  mistakes      every dated strike on a rule, by the rule's origin
  corrections   dated strikes, not deduplicated, on rules whose origin is in
                `receipts.correction_origins` (by default the owner's rulings)
  discipline    duty adherence over the last `receipts.discipline_window`
                scored units, the latest scorecard row per unit
  verification  acceptance rows of a blocking kind recorded PASS, over all
                such rows, across every plan at the as-of commit
  integrity     commits since this machine's run log began that have a gate
                run within `receipts.integrity_window_minutes` either side of
                the commit time; None on a machine without a run log
  score         the equal-weighted mean of the four percentages that could be
                measured; the ones that could not are named, never zeroed

    python -m intellirig.receipts
    python -m intellirig.receipts --as-of 2026-10-08
    python -m intellirig.receipts --json

Typed turns, hours and words are read from an agent's session transcripts and
are the adapter's to supply. They are not computed here.

See spec/self-evaluation.md.
"""
from __future__ import annotations

import argparse
import bisect
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import acceptance_table as at, approve, changelog, config as rig_config, plan_gate, rules as rig_rules, scorecard
from .scorecard import _git, at_commit, parse_ts

RIG = {
    "scope": "harness", "block": "self-eval", "role": "report", "fires": ["on-demand"],
    "reads": ["commits", "change-log", "plans", "rulings", "rules", "scorecards", "run-log"],
    "summary": "judgment receipts: counts from the record at a commit, with one definition each",
}


def _pct(k: int, n: int) -> int | None:
    return round(100 * k / n) if n else None


def _week(d: str) -> tuple[int, int]:
    return date.fromisoformat(d[:10]).isocalendar()[:2]


def _tree(root: Path, ref: str, prefix: str) -> list[str]:
    return [p for p in _git(root, "ls-tree", "-r", "--name-only", ref, "--", prefix).splitlines() if p.strip()]


def as_of_ref(root: Path, through: str | None) -> tuple[str | None, str]:
    """(the last commit on or before the date, the date)."""
    if through:
        sha = _git(root, "rev-list", "-1", f"--before={through}T23:59:59Z", "HEAD").strip()
        return (sha or None), through
    sha = _git(root, "rev-parse", "HEAD").strip()
    # Dates on the record are UTC. The commit's own clock may be hours behind it:
    # read in local time, an entry written this evening would be dated tomorrow and left out.
    stamp = _git(root, "log", "-1", "--format=%ct", "HEAD").strip()
    day = datetime.fromtimestamp(int(stamp), timezone.utc).date().isoformat() if stamp.isdigit() else ""
    return (sha or None), day or datetime.now(timezone.utc).date().isoformat()


def rules_at(root: Path, cfg: dict, ref: str, through: str) -> dict:
    origins = cfg["receipts"]["correction_origins"]
    by_origin: dict[str, int] = {}
    strikes = []
    struck: dict[str, int] = {}                           # every dated strike, by the origin of the rule it is on
    # One rule per seed and its overlay: the overlay holds the project's strikes, the seed its origin.
    got = rig_rules.resolve(rig_rules.read_at(root, rig_config.rule_folders(None, cfg), ref), tolerant=True,
                            everything=True)
    unreadable = got.unreadable
    for rule in got.rules.values():
        meta = rule["meta"]
        origin = str(meta.get("origin"))
        by_origin[origin] = by_origin.get(origin, 0) + 1
        dated = [str(d)[:10] for d in meta.get("occurrences") or [] if str(d)[:10] <= through]
        if dated:
            struck[origin] = struck.get(origin, 0) + len(dated)
        if origin in origins:
            strikes += dated
    return {"rules": sum(by_origin.values()), "by_origin": dict(sorted(by_origin.items())),
            "corrections": len(strikes), "strikes_by_origin": dict(sorted(struck.items())),
            "strike_dates": sorted(strikes), "unreadable": unreadable}


def verification(root: Path, cfg: dict, ref: str) -> tuple[int, int]:
    kinds = set(cfg["plan"]["blocking_kinds"])
    passed = total = 0
    for path in _tree(root, ref, cfg["paths"]["plans"]):
        if not path.endswith(".md"):
            continue
        for r in at.rows(at_commit(root, ref, path) or ""):
            # A row that does not apply here (a deferred amendment's, say) counts neither for nor against.
            if r["kind"].strip() in kinds and r["status"].strip() != "N/A":
                total += 1
                passed += r["status"].strip() == "PASS"          # the whole cell, never a search inside it
    return passed, total


def discipline(root: Path, cfg: dict, through: str) -> tuple[int, int, int]:
    rows = [r for r in scorecard.latest_rows(scorecard.load_series(root, cfg)).values() if r["date"] <= through]
    rows = sorted(rows, key=lambda r: (r["date"], r["unit"]))[-cfg["receipts"]["discipline_window"]:]
    return sum(r["adherence"]["k"] for r in rows), sum(r["adherence"]["n"] for r in rows), len(rows)


def integrity(root: Path, cfg: dict, ref: str, through: str) -> tuple[int, int] | None:
    p = root / cfg["paths"]["run_log"]
    if not p.is_file():
        return None
    runs = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            ts = parse_ts(str(json.loads(line).get("ts", "")))
        except (json.JSONDecodeError, AttributeError):
            continue
        if ts:
            runs.append(ts)
    if not runs:
        return None
    runs.sort()
    window = timedelta(minutes=cfg["receipts"]["integrity_window_minutes"])
    covered = total = 0
    for stamp in _git(root, "log", "--format=%cI", ref).splitlines():
        ts = parse_ts(stamp)
        if not ts or ts < runs[0] - window or stamp[:10] > through:
            continue
        total += 1
        i = bisect.bisect_left(runs, ts - window)
        covered += i < len(runs) and runs[i] <= ts + window
    return covered, total


def continuity(dates: list[str]) -> tuple[int, int]:
    """(weeks holding recorded work, weeks spanned)."""
    if not dates:
        return 0, 0
    days = sorted(date.fromisoformat(d[:10]) for d in dates)
    monday = lambda d: d - timedelta(days=d.weekday())                    # noqa: E731
    span = (monday(days[-1]) - monday(days[0])).days // 7 + 1
    return len({_week(d.isoformat()) for d in days}), span


def build(root: Path, cfg: dict, through: str | None = None) -> dict:
    ref, through = as_of_ref(root, through)
    if not ref:
        return {"as_of": through, "commit": None, "note": "no commit on or before this date"}
    commit_days = [s[:10] for s in _git(root, "log", "--format=%cI", ref).splitlines() if s.strip()]
    entries = [e for e in changelog.entries(at_commit(root, ref, cfg["paths"]["change_log"]) or "")
               if e["date"] <= through]
    rules = rules_at(root, cfg, ref, through)
    try:
        rulings = json.loads(at_commit(root, ref, cfg["paths"]["rulings"]) or "{}")
        rulings = rulings.get("rulings", []) if isinstance(rulings, dict) else list(rulings)
    except json.JSONDecodeError:
        rulings = []
    # A plan's approval and each amendment's ruling are rulings too, read from the plans as committed.
    decided = []
    for path in _tree(root, ref, cfg["paths"]["plans"]):
        text = at_commit(root, ref, path) or "" if path.endswith(".md") else ""
        rec = plan_gate.approval_record(text) if text else None
        if rec and not plan_gate.record_problems(rec):
            decided.append({"date": rec["at"]})
        decided += [{"date": a["at"]} for a in (approve.rulings(text) if text else [])]
    rulings = list(rulings) + decided
    held, span = continuity(commit_days + [e["date"] for e in entries] + rules.pop("strike_dates"))
    vk, vn = verification(root, cfg, ref)
    dk, dn, units = discipline(root, cfg, through)
    integ = integrity(root, cfg, ref, through)
    parts = {"continuity": _pct(held, span), "discipline": _pct(dk, dn), "verification": _pct(vk, vn),
             "integrity": _pct(*integ) if integ else None}
    measured = {k: v for k, v in parts.items() if v is not None}
    plans = [p for p in _tree(root, ref, cfg["paths"]["plans"])
             if p.endswith(".md") and p.rsplit("/", 1)[-1].lower() != "readme.md"]
    return {
        "as_of": through, "commit": ref, "owner_role": cfg["owner_role"],
        "changes": len(commit_days), "releases": len(entries),
        "weeks_spanned": span, "weeks_with_work": held,
        "plans": len(plans),
        "rulings": sum(1 for r in rulings if isinstance(r, dict) and str(r.get("date", ""))[:10] <= through),
        **rules,
        "discipline": {"k": dk, "n": dn, "units": units},
        "verification": {"passed": vk, "rows": vn},
        "integrity": {"covered": integ[0], "commits": integ[1]} if integ else None,
        "percent": parts,
        "score": round(sum(measured.values()) / len(measured)) if measured else None,
        "score_excludes": sorted(set(parts) - set(measured)),
    }


def cfg_owner(r: dict) -> str:
    return r.get("owner_role") or "owner"


def render(r: dict) -> str:
    if not r.get("commit"):
        return f"as of {r['as_of']}: {r['note']}"
    p = r["percent"]
    show = lambda v: "not measured" if v is None else f"{v}%"                 # noqa: E731
    integ = r["integrity"]
    lines = [
        f"Judgment receipts as of {r['as_of']} (commit {r['commit'][:7]})",
        f"  changes       {r['changes']} commits, {r['releases']} change-log entries",
        f"  continuity    {r['weeks_with_work']} of {r['weeks_spanned']} weeks hold recorded work ({show(p['continuity'])})",
        f"  plans         {r['plans']}",
        f"  rulings       {r['rulings']}",
        f"  rules         {r['rules']} " + ", ".join(f"{k} {v}" for k, v in r["by_origin"].items()),
        # A correction is the owner's: a strike on a rule the owner ruled. A strike on a rule induced from a
        # failure, or on an adopted one, is a mistake the record caught, and is shown beside it, not hidden.
        f"  mistakes      {sum(r['strikes_by_origin'].values())} dated strike(s) on rules"
        + (": " + ", ".join(f"{k} {v}" for k, v in r["strikes_by_origin"].items()) if r["strikes_by_origin"] else ""),
        f"  corrections   {r['corrections']} of those are on rules the {cfg_owner(r)} ruled",
        (f"  discipline    {r['discipline']['k']}/{r['discipline']['n']} duty bits over the last "
         f"{r['discipline']['units']} scored unit(s) ({show(p['discipline'])})" if r["discipline"]["units"] else
         "  discipline    not measured: no unit of work has been closed yet. A unit closes when a change-log entry "
         "cites its plan (rig status lists plans waiting to be closed)" if not r["releases"] else
         f"  discipline    not measured: {r['releases']} unit(s) closed and none scored yet. Score them and commit "
         "the record:  rig scorecard --all --write"),
        f"  verification  {r['verification']['passed']}/{r['verification']['rows']} blocking acceptance rows passed "
        f"({show(p['verification'])})",
        "  integrity     " + (f"{integ['covered']}/{integ['commits']} commits with a gate run beside them "
                              f"({show(p['integrity'])})" if integ else "not measured: no run log on this machine"),
        f"  score         {show(r['score'])}" + (f", excluding {', '.join(r['score_excludes'])}"
                                                 if r["score_excludes"] else ""),
    ]
    if r["unreadable"]:
        lines.append(f"  {r['unreadable']} rule file(s) could not be read at this commit and are not counted")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="intellirig.receipts", description=__doc__.splitlines()[0])
    ap.add_argument("--as-of", metavar="YYYY-MM-DD")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
        if a.as_of:
            date.fromisoformat(a.as_of)
    except (rig_config.ConfigError, ValueError) as e:
        print(f"intellirig.receipts: {e}")
        return 1
    if rig_config.personal(cfg):
        from . import personal
        print(personal.history_note("receipts"))
        return 0
    r = build(root, cfg, a.as_of)
    print(json.dumps(r, indent=1) if a.json else render(r))
    return 0


if __name__ == "__main__":
    sys.exit(main())
