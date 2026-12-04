# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The bench: who has ruled on each class of decision, and how often they were reversed.

    rig bench                 # depth per decision class, and each person's record
    rig bench --class harness # the rulings in one class
    rig bench --json          # the same facts, for a program

A team that works under a harness makes rulings: this is deferred, that
deferral is settled, this plan may be built, this rule stays prose. Each one
is already on the record. This tool reads them, attributes each to the person
who made it, and reports two things.

**Bench depth.** For each decision class, the number of people with a
qualifying record of ruling in it. A depth of one is a concentration: every
ruling in that class rests on one person. A depth of zero with work owed in
the class is critical.

**Reversal rate.** For each person, the share of their rulings later
overturned because the judgment was wrong. A ruling overturned because the
world changed is listed and not counted. The rate is not a measure of
competence by itself: a ruling nobody examined may hold an error nobody has
found.

Nobody declares a role or a seniority. Standing is what the record shows.

The decision classes are the deferral categories (config `grammar.defer_cats`).
A ruling is attributed from git and from the approval record, never from what
a person says about themselves:

    deferred   a deferral declared in a log entry    its category   the entry's author
    settled    a log entry that resolves a deferral  its category   the entry's author
    approved   a plan's approval record              decision       `approved.by`
    ruled      a rule ruled to stay prose            harness        whoever wrote the ruling
    delegated  an enforcer leased from an authority  its class      `delegated.by`
    ratified   a signature on the constitution       decision       the signer

A ruling is overturned by a log entry that says so:

    [cause:audit overturns:D-export-2 because:judgment] It should not have been deferred: ...

`overturns:` names a deferral, a plan's path, or `rule:<name>`. `because:` is
`judgment` (wrong on the evidence available then) or `world` (right then,
and things changed).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import approve, causal_graph as cg, changelog, config as rig_config, constitution, enforcers, plan_gate
from . import rules as rig_rules
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "self-eval", "role": "report", "fires": ["learn", "on-demand"],
    "reads": ["change-log", "plans", "rules", "git-history"],
    "summary": "bench depth per decision class and each person's reversal rate, read from the record of rulings",
}

PLAN_CLASS, RULE_CLASS = "decision", "harness"
CRITICAL, NONE, CONCENTRATION, DEEP = "critical", "no bench", "concentration", "ok"
_WHO = re.compile(r"^\s*(.*?)\s*<([^<>]+)>\s*$")
_UNCOMMITTED = "not.committed.yet"


def _git(root: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL)
    except OSError:
        return ""
    return r.stdout if r.returncode == 0 else ""


def blame(root: Path, rel: str) -> dict[int, tuple[str, str]]:
    """line number -> (name, email) of whoever last wrote that line. A line not
    yet committed belongs to this clone's git identity."""
    out, n, name, mail = {}, 0, "", ""
    me = (_git(root, "config", "user.name").strip(), _git(root, "config", "user.email").strip())
    for line in _git(root, "blame", "--line-porcelain", "--", rel).splitlines():
        if line.startswith("author "):
            name = line[7:]
        elif line.startswith("author-mail "):
            mail = line[12:].strip("<>")
        elif line.startswith("\t"):
            n += 1
            out[n] = me if mail == _UNCOMMITTED else (name, mail)
    return out


class People:
    """One person per email address, after the project's aliases."""

    def __init__(self, cfg: dict):
        self.alias = {str(k).lower(): str(v).lower() for k, v in cfg["bench"]["aliases"].items()}
        self.names: dict[str, str] = {}

    def key(self, name: str, mail: str) -> str | None:
        mail = (mail or "").strip().lower()
        if not mail:
            return None
        mail = self.alias.get(mail, mail)
        if name:
            self.names[mail] = name
        return mail

    def parse(self, text: str) -> str | None:
        m = _WHO.match(text or "")
        return self.key(m.group(1), m.group(2)) if m else None


def rulings(root: Path, cfg: dict, graph: dict | None = None) -> tuple[list[dict], list[dict], People]:
    """(every ruling on the record, every overturning, the people). A ruling:
    {kind, cls, ref, date, who}. `who` is None when the record does not say."""
    grammar, people = Grammar(cfg["grammar"]), People(cfg)
    graph = graph or cg.build(root, cfg)
    nodes = graph["nodes"]
    out, over = [], []
    paths = {"product": cfg["paths"]["change_log"], "harness": cfg["paths"]["harness_log"]}
    lines = {log: blame(root, rel) for log, rel in paths.items()}
    entries = {e["id"]: e for e in changelog.read_all(root, cfg)}

    def author(e: dict) -> str | None:
        return people.key(*lines[e["log"]].get(e["line"], ("", "")))

    for nid, n in sorted(nodes.items()):
        if n["type"] == "deferral" and n.get("declared_by") in entries:
            out.append({"kind": "deferred", "cls": n.get("cat"), "ref": nid, "date": n["declared"],
                        "who": author(entries[n["declared_by"]])})
    for e in sorted(entries.values(), key=lambda x: (x["date"], -x["line"])):
        ann = grammar.parse_annotation(e["text"]) or {}
        for ref in ann.get("resolves", []):
            if nodes.get(ref, {}).get("type") == "deferral":
                out.append({"kind": "settled", "cls": nodes[ref].get("cat"), "ref": ref, "date": e["date"], "who": author(e)})
        for ref in ann.get("overturns", []):
            over.append({"ref": ref, "because": ann.get("because"), "date": e["date"], "by": author(e), "entry": e["id"]})

    plans = root / cfg["paths"]["plans"]
    for p in sorted(plans.glob("*.md")) if plans.is_dir() else []:
        rec = plan_gate.approval_record(p.read_text(encoding="utf-8", errors="replace"))
        if rec and not plan_gate.record_problems(rec):
            out.append({"kind": "approved", "cls": PLAN_CLASS, "ref": p.relative_to(root).as_posix(),
                        "date": rec["at"][:10], "who": people.parse(rec["by"])})
        # An amendment is a ruling of its own: approved into the unit, or deferred out of it.
        for a in approve.rulings(p.read_text(encoding="utf-8", errors="replace")):
            out.append({"kind": "deferred" if a.get("kind") == "deferred" else "approved", "cls": PLAN_CLASS,
                        "ref": f"{p.relative_to(root).as_posix()}#amendment-{a['id']}",
                        "date": str(a["at"])[:10], "who": people.parse(str(a["by"]))})

    for name, rec, _ in enforcers.load(root, cfg):
        d = (rec or {}).get("delegated") if isinstance((rec or {}).get("delegated"), dict) else None
        if d and d.get("by") and d.get("at"):
            out.append({"kind": "delegated", "cls": rec.get("class"), "ref": f"enforcer:{name}", "date": str(d["at"])[:10],
                        "who": people.parse(str(d["by"]))})

    for row in constitution.ratifications(root, cfg):
        if row.get("by") and row.get("at"):
            out.append({"kind": "ratified", "cls": PLAN_CLASS, "ref": f"constitution:{str(row.get('sha256'))[:12]}",
                        "date": str(row["at"])[:10], "who": people.parse(str(row["by"]))})

    rules_dir = root / cfg["paths"]["rules"]
    for path in sorted(rules_dir.rglob("*.md")) if rules_dir.is_dir() else []:
        try:
            meta, _ = rig_rules.parse(path.read_text(encoding="utf-8"), str(path))
        except Exception:
            continue
        decided = str((meta.get("enforcement") or {}).get("decided") or "")
        if not decided:
            continue
        rel = path.relative_to(root).as_posix()
        at = next((i for i, ln in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
                   if re.match(r"\s*decided\s*:", ln)), None)
        out.append({"kind": "ruled", "cls": RULE_CLASS, "ref": f"rule:{path.stem}", "date": decided.rsplit(",", 1)[-1].strip(),
                    "who": people.key(*blame(root, rel).get(at, ("", "")))})
    return out, over, people


def report(root: Path, cfg: dict, graph: dict | None = None) -> dict:
    graph = graph or cg.build(root, cfg)
    all_rulings, over, people = rulings(root, cfg, graph)
    need = cfg["bench"]["qualifying_rulings"]
    classes = list(cfg["grammar"]["defer_cats"])

    # An overturning lands on the latest ruling about that thing made before it.
    for o in over:
        hit = [r for r in all_rulings if r["ref"] == o["ref"] and r["date"] <= o["date"]]
        if hit:
            hit[-1].setdefault("overturned", []).append({"because": o["because"], "date": o["date"], "entry": o["entry"]})

    owed = {}
    for _, n in cg.open_deferrals(graph):
        owed[n.get("cat")] = owed.get(n.get("cat"), 0) + 1

    by_class = []
    for cls in classes:
        mine = [r for r in all_rulings if r["cls"] == cls]
        counts: dict[str, int] = {}
        for r in mine:
            if r["who"]:
                counts[r["who"]] = counts.get(r["who"], 0) + 1
        bench = sorted((w for w, c in counts.items() if c >= need), key=lambda w: (-counts[w], w))
        depth = len(bench)
        state = DEEP if depth >= 2 else CONCENTRATION if depth == 1 else CRITICAL if owed.get(cls) else NONE
        by_class.append({"class": cls, "depth": depth, "state": state, "open_deferrals": owed.get(cls, 0),
                         "rulings": len(mine), "bench": [{"who": w, "name": people.names.get(w, w), "rulings": counts[w]} for w in bench],
                         "building": [{"who": w, "name": people.names.get(w, w), "rulings": c}
                                      for w, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])) if c < need]})

    persons = []
    for who in sorted({r["who"] for r in all_rulings if r["who"]}):
        mine = [r for r in all_rulings if r["who"] == who]
        wrong = [r for r in mine if any(o["because"] == "judgment" for o in r.get("overturned", []))]
        world = [r for r in mine if r.get("overturned") and r not in wrong]
        per = {}
        for r in mine:
            per[r["cls"]] = per.get(r["cls"], 0) + 1
        persons.append({"who": who, "name": people.names.get(who, who), "rulings": len(mine),
                        "by_class": dict(sorted(per.items(), key=lambda kv: (-kv[1], str(kv[0])))),
                        "on_bench_for": [c["class"] for c in by_class if any(b["who"] == who for b in c["bench"])],
                        "reversed_on_judgment": len(wrong), "overturned_by_the_world": len(world),
                        "reversal_rate": round(len(wrong) / len(mine), 3) if mine else None})
    persons.sort(key=lambda p: (-p["rulings"], p["who"]))
    return {"qualifying_rulings": need, "classes": by_class, "people": persons,
            "rulings": all_rulings, "unattributed": sum(1 for r in all_rulings if not r["who"]),
            "shallow": [c["class"] for c in by_class if c["depth"] < 2],
            "critical": [c["class"] for c in by_class if c["state"] == CRITICAL]}


def problems(root: Path, cfg: dict, rep: dict | None = None) -> list[str]:
    """What fails when config `bench.enforce` is on: work owed in a class nobody can rule on."""
    rep = rep or report(root, cfg)
    return [f"{c['class']}: {c['open_deferrals']} open deferral(s) and nobody with {rep['qualifying_rulings']} "
            "rulings in that class" for c in rep["classes"] if c["state"] == CRITICAL]


def render(rep: dict, only: str | None = None) -> str:
    L = [f"bench: {len(rep['classes']) - len(rep['shallow'])} of {len(rep['classes'])} decision classes have two or more "
         f"people who can rule (a person qualifies with {rep['qualifying_rulings']} rulings in the class)", ""]
    L.append(f"  {'class':<13} {'depth':<6} {'state':<14} {'rulings':<8} who")
    for c in rep["classes"]:
        who = ", ".join(f"{b['name']} ({b['rulings']})" for b in c["bench"]) or "nobody yet"
        more = ", ".join(f"{b['name']} ({b['rulings']})" for b in c["building"])
        L.append(f"  {c['class']:<13} {c['depth']:<6} {c['state']:<14} {c['rulings']:<8} {who}"
                 + (f"; building: {more}" if more else "")
                 + (f"; {c['open_deferrals']} deferral(s) owed" if c["open_deferrals"] else ""))
    L += ["", f"  {'person':<28} {'rulings':<8} {'reversed':<9} {'rate':<7} on the bench for"]
    for p in rep["people"]:
        rate = f"{p['reversal_rate']:.0%}" if p["reversal_rate"] is not None else "n/a"
        L.append(f"  {p['name'][:27]:<28} {p['rulings']:<8} {p['reversed_on_judgment']:<9} {rate:<7} "
                 + (", ".join(p["on_bench_for"]) or "none yet")
                 + (f"  ({p['overturned_by_the_world']} overturned by the world, not counted)" if p["overturned_by_the_world"] else ""))
    if not rep["people"]:
        L.append("  no rulings on the record yet")
    if rep["unattributed"]:
        L.append(f"\n  {rep['unattributed']} ruling(s) could not be attributed to a person (no git history for the line)")
    L += ["", "  Reversed counts rulings overturned because the judgment was wrong. A low rate is not proof of sound",
          "  rulings: one that nobody examined may hold an error nobody has found."]
    if only:
        L += ["", f"  rulings in {only}:"] + [
            f"    {r['date']}  {r['kind']:<9} {r['ref']}  {r['who'] or 'unattributed'}"
            + ("  OVERTURNED (" + ", ".join(o["because"] or "?" for o in r["overturned"]) + ")" if r.get("overturned") else "")
            for r in rep["rulings"] if r["cls"] == only] or ["    none"]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig bench", description=__doc__.split("\n\n")[0])
    ap.add_argument("--class", dest="cls", help="also list the rulings in this decision class")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true", help="exit 1 on a critical class, when config bench.enforce is on")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.bench: {e}")
        return 1
    rep = report(root, cfg)
    if a.check:
        bad = problems(root, cfg, rep)
        for b in bad:
            print(f"bench: {b}")
        if not bad:
            print("bench: no class with work owed is without someone who can rule on it")
        return 1 if bad and cfg["bench"]["enforce"] else 0
    print(json.dumps(rep, indent=2) if a.json else render(rep, a.cls))
    return 0


if __name__ == "__main__":
    sys.exit(main())
