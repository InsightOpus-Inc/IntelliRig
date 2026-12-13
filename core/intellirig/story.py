# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The story of a project under the rig: how it changed over time.

`rig status` is the rig today. This is the rig across its whole record, on one
page a newcomer can read:

  is it learning?     mistakes recorded, rules written from them, rules turned
                      into automatic checks, over time
  one rule's life     first strike, second strike, the rule, the check it owes,
                      the day it became a check, and how long it has been quiet
  what is owed        deferrals by category: opened, settled, still open, and
                      how old, so the debt is seen as a whole and not only by
                      the plan that happens to touch a file
  units of work       each unit and how well it kept to the process
  one file            the changes, rules and deferrals that touch it
  who decided         rulings by person

A slider moves the whole page to any date on the record.

    rig story                 write the page and open it
    rig story --no-open       write it and print its path
    rig story --example       the same page over an invented year of work,
                              to see what a long record looks like
    rig story --json          the facts as JSON; nothing is written

Everything is read from committed records: the two logs, the rules, the
plans, the scorecard series. Nothing is run. A project that has not scored its
units shows them as not scored, never as zero.

See spec/self-evaluation.md.
"""
from __future__ import annotations

import argparse
import json
import random
import re
import subprocess
import sys
import webbrowser
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from . import bench, causal_graph as cg, changelog, config as rig_config, mark, rules as rig_rules, scorecard
from .causal_grammar import Grammar

RIG = {
    "scope": "harness", "block": "self-eval", "role": "report", "fires": ["on-demand"],
    "reads": ["change-log", "harness-log", "rules", "plans", "scorecards", "causal-graph"], "writes": ["story-page"],
    "summary": "the project over time on one page: what was learned, what is owed by category, each rule's life",
}

PAGE_NAME = "story.html"


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def _utc_day(stamp: str) -> str:
    return datetime.fromtimestamp(int(stamp), timezone.utc).date().isoformat()


def _versions(root: Path, *pathspec: str) -> list[tuple[str, dict]]:
    """(UTC day, metadata) of every committed version of the files a pathspec names, in any order."""
    out = []
    sha = stamp = ""
    for line in _git(root, "log", "--format=%H %ct", "--name-only", "--", *pathspec).splitlines():
        parts = line.split()
        if not parts:
            continue
        if len(parts) == 2 and len(parts[0]) == 40 and parts[1].isdigit():
            sha, stamp = parts
            continue
        text = _git(root, "show", f"{sha}:{parts[0]}")
        if not text:                                   # the commit deleted it
            continue
        try:
            out.append((_utc_day(stamp), rig_rules.parse(text, parts[0])[0]))
        except rig_rules.RuleError:
            continue
    return out


def _rel(root: Path, f) -> str:
    """A path the reader returned, as git names it: relative to the root, with forward slashes."""
    p = Path(f)
    if p.is_absolute():
        try:
            p = p.resolve().relative_to(root.resolve())
        except ValueError:
            pass
    return p.as_posix()


def rule_history(root: Path, rels: list[str], slug: str = "", own: str = "") -> dict:
    """A rule's life read from every version of its files: its own file, or a seed and its overlay, and any
    `<slug>.md` that was ever under the project's own rule folder `own`, so a rule that left that folder for the
    seeds keeps its past (H-24, decision 1). Git's rename detection does not reach a move that changed the file.

    Returns {"origin": the oldest version's origin, "written": the oldest version's day, "promoted": the first day
    a version was held by anything but prose (decision 2)}; a key is None when no committed version says."""
    found = [v for rel in rels for v in _versions(root, rel)]
    if slug and own:
        found += _versions(root, f":(glob){own.rstrip('/')}/**/{slug}.md")
    found.sort(key=lambda v: v[0])
    origin = next((str(m["origin"]) for _, m in found if m.get("origin")), None)
    checked = (d for d, m in found if str((m.get("enforcement") or {}).get("kind") or "prose") != "prose")
    return {"origin": origin, "written": found[0][0] if found else None, "promoted": next(checked, None)}


def collect(root: Path, cfg: dict, now: str | None = None) -> dict:
    grammar = Grammar(cfg["grammar"])
    graph = cg.build(root, cfg)
    nodes = graph["nodes"]
    entries = []
    said: dict[str, str] = {}
    for e in changelog.read_all(root, cfg):
        ann = grammar.parse_annotation(e["text"]) or {}
        entries.append({"id": e["id"], "date": e["date"], "title": e["title"], "log": e["log"],
                        "cause": ann.get("cause"), "plan": ann.get("plan")})
        for m in re.finditer(r"\[(D-[A-Za-z0-9.-]+-\d+)\b[^\]]*\]\s*([^\n]*)", e["text"]):
            said.setdefault(m.group(1), m.group(2).strip()[:220])
    settled = {}
    for edge in graph["edges"]:
        if edge["kind"] == "resolves" and edge["t"] in nodes and edge["f"] in nodes:
            day = nodes[edge["f"]].get("date")
            settled[edge["t"]] = min(day, settled.get(edge["t"], day))
    deferrals = [{"id": k, "cat": n.get("cat") or "uncategorised", "blocked_by": n.get("blocked_by"),
                  "declared": n["declared"], "settled": None if n.get("open") else settled.get(k, n["declared"]),
                  "files": n.get("files", []), "what": said.get(k, "")}
                 for k, n in sorted(nodes.items()) if n["type"] == "deferral"]

    adopted_day = str(cfg["grammar"]["adopted"] or (min((e["date"] for e in entries), default=None) or ""))
    rules = []
    got = rig_rules.resolve(rig_rules.read(rig_config.rule_folders(root, cfg)), tolerant=True)
    own = str(cfg["paths"]["rules"])
    for slug, rule in got.rules.items():
        meta = rule["meta"]
        # The project's own file holds what it added: the overlay of a seed rule, else the rule.
        rel = rule["files"][-1]
        strikes = sorted(str(d)[:10] for d in meta.get("occurrences") or [])
        kind = str((meta.get("enforcement") or {}).get("kind") or "prose")
        life = rule_history(root, [_rel(root, f) for f in rule["files"]], slug, own)
        # Learned here: the oldest version says so, across a move to the seeds; with no history, the file does.
        origin = life["origin"] or str(meta.get("origin") or "")
        learned = origin != "adopted"
        written, promoted = (life["written"], life["promoted"]) if (learned or strikes) else (None, None)
        owed = next((d["id"] for d in deferrals if d["settled"] is None and rel in d["files"]), None)
        rules.append({"name": slug, "desc": str(meta.get("description") or ""), "origin": origin,
                      "source": rule["source"], "seed": rule["seed"] or "",
                      "transfer": str(meta.get("transfer") or ""), "kind": kind, "learned": learned,
                      "written": written or (strikes[-1] if learned and strikes else adopted_day), "strikes": strikes,
                      "promoted": promoted, "owed": owed})

    units = [{"date": r["date"], "unit": r["unit"], "title": r.get("title", ""), "k": r["adherence"]["k"],
              "n": r["adherence"]["n"]}
             for r in sorted(scorecard.latest_rows(scorecard.load_series(root, cfg)).values(),
                             key=lambda r: (r["date"], r["unit"]))]
    try:
        found, _, people = bench.rulings(root, cfg, graph)
    except Exception:
        found = []
    rulings = [{"date": r["date"], "kind": r["kind"], "cls": r.get("cls") or "", "ref": r["ref"],
                "who": r.get("who") or "not recorded"}
               for r in found if r.get("date")]
    # When the owner put each seed in force or took it out (H-12, decision 18).
    try:
        choices = rig_config.seed_choices(root)
    except rig_config.ConfigError:
        choices = {"accepted": {}, "declined": {}}
    seed_rulings = sorted(
        [{"key": k, "ruling": "accepted", "date": str(v.get("at") or "")[:10], "by": str(v.get("by") or ""), "reason": ""}
         for k, v in choices["accepted"].items()]
        + [{"key": k, "ruling": "declined", "date": str(v.get("at") or "")[:10], "by": str(v.get("by") or ""),
            "reason": str(v.get("reason") or "")} for k, v in choices["declined"].items()],
        key=lambda r: (r["date"], r["key"]))
    days = [e["date"] for e in entries] + [d["declared"] for d in deferrals] + [s for r in rules for s in r["strikes"]]
    today = now or datetime.now(timezone.utc).date().isoformat()
    return {"project": root.name, "generated": today, "example": False,
            "first": min(days, default=today), "last": max(days + [today]) if days else today,
            "entries": sorted(entries, key=lambda e: e["date"]), "units": units, "rules": rules,
            "seed_rulings": [r for r in seed_rulings if r["date"]],
            "deferrals": deferrals, "rulings": sorted(rulings, key=lambda r: r["date"]),
            "files": {f: ids for f, ids in sorted(graph.get("file_index", {}).items())}}


# -------------------------------------------------------------------- example

def example(seed: int = 7) -> dict:
    """An invented year of work, shaped like a real record, so a newcomer sees a
    long history before their own project has one. Nothing here is real."""
    rnd = random.Random(seed)
    start = date(2025, 1, 6)
    day = lambda n: (start + timedelta(days=n)).isoformat()          # noqa: E731
    cats = ["fix_visual", "test_gap", "tech_debt", "harness", "docs", "security"]
    people = ["Asha", "Ben", "Chidi"]
    stories = [("a-number-zero-shows-as-text", [20, 41], 44, 130), ("a-retry-needs-a-limit", [55, 83], 85, 171),
               ("a-date-is-stored-in-utc", [70, 96, 150], 99, 205), ("a-flag-has-an-owner", [120, 160], 163, None),
               ("a-test-names-what-it-proves", [140, 200, 260], 203, 290), ("a-cache-key-names-the-tenant", [210, 248], 250, None),
               ("a-migration-is-rehearsed", [265, 310], 312, None)]
    rules = [{"name": n, "desc": n.replace("-", " ").capitalize() + ".", "origin": "induced", "transfer": "craft",
              "kind": "gate" if prom else "prose", "learned": True, "written": day(w), "strikes": [day(s) for s in st],
              "promoted": day(prom) if prom else None, "owed": None} for n, st, w, prom in stories]
    rules += [{"name": f"adopted-rule-{i}", "desc": "A rule adopted when the rig was installed.", "origin": "adopted",
               "transfer": "practice", "kind": "prose", "learned": False, "written": day(0),
               "strikes": [day(rnd.randrange(10, 350))] if i % 9 == 0 else [], "promoted": None, "owed": None}
              for i in range(40)]
    entries, units, deferrals, rulings, files = [], [], [], [], {}
    paths = ["src/app/page.tsx", "src/lib/billing.ts", "src/lib/dates.ts", "src/api/orders.ts", "src/components/Table.tsx"]
    major, minor, n = 1, 0, 3
    while n < 362:
        unit = f"Phase {major}.{minor}"
        eid = f"entry:{day(n)}-{len(entries):04x}"
        entries.append({"id": eid, "date": day(n), "title": f"{unit}: " + rnd.choice(
            ["Order history page", "Faster search", "Invoice export", "Team invitations", "Billing fixes", "Audit trail"]),
            "log": "product", "cause": rnd.choice(["planned", "planned", "customer", "incident"]),
            "plan": f"docs/records/plans/phase-{major}.{minor}-plan.md"})
        late = n > 150
        total = 13
        units.append({"date": day(n), "unit": unit, "title": entries[-1]["title"], "n": total,
                      "k": total - (0 if late and rnd.random() < .8 else rnd.choice([0, 1, 1, 2, 3]))})
        touched = rnd.sample(paths, 2)
        for f in touched:
            files.setdefault(f, []).append(eid)
        rulings.append({"date": day(n), "kind": "approved", "cls": "plan", "ref": entries[-1]["plan"], "who": rnd.choice(people)})
        for _ in range(rnd.choice([0, 1, 1, 2])):
            cat = rnd.choices(cats, weights=[3, 4, 6, 2, 2, 1])[0]
            did = f"D-{major}.{minor}-{len(deferrals) + 1}"
            life = None if rnd.random() < (.5 if cat == "tech_debt" else .2) else n + rnd.randrange(9, 120)
            deferrals.append({"id": did, "cat": cat, "blocked_by": rnd.choice(["owner", "vendor", "capacity"]),
                              "declared": day(n), "settled": day(life) if life and life < 362 else None,
                              "files": touched[:1], "what": f"An invented piece of {cat.replace('_', ' ')} work."})
            files[touched[0]].append(did)
            rulings.append({"date": day(n), "kind": "deferred", "cls": cat, "ref": did, "who": rnd.choice(people)})
        n += rnd.randrange(5, 12)
        minor += 1
        if minor > 14:
            major, minor = major + 1, 0
    for d in deferrals:
        if d["settled"]:
            rulings.append({"date": d["settled"], "kind": "settled", "cls": d["cat"], "ref": d["id"], "who": rnd.choice(people)})
    for r in rules[:7]:
        files.setdefault(rnd.choice(paths), []).append("rule:" + r["name"])
    return {"project": "an invented example", "generated": day(364), "example": True, "first": day(0), "last": day(364),
            "entries": entries, "units": units, "rules": rules, "deferrals": deferrals,
            "rulings": sorted(rulings, key=lambda r: r["date"]), "files": files}


# --------------------------------------------------------------------- render

def summary(d: dict) -> str:
    learned = [r for r in d["rules"] if r["learned"]]
    owed = [x for x in d["deferrals"] if x["settled"] is None]
    cats: dict[str, int] = {}
    for x in owed:
        cats[x["cat"]] = cats.get(x["cat"], 0) + 1
    scored = [u for u in d["units"] if u["n"]]
    lines = [f"rig story: {d['project']}, {d['first']} to {d['last']}",
             f"  work        {len(d['entries'])} log entries, {len(d['units'])} scored unit(s)"
             + (f", last kept {scored[-1]['k']}/{scored[-1]['n']} of its duties" if scored else " (none scored yet)"),
             f"  learning    {sum(len(r['strikes']) for r in d['rules'])} recorded mistake(s), {len(learned)} rule(s) written "
             f"here, {sum(1 for r in learned if r['promoted'])} turned into a check",
             f"  owed        {len(owed)} open of {len(d['deferrals'])} deferral(s)"
             + (": " + ", ".join(f"{c} {k}" for c, k in sorted(cats.items(), key=lambda kv: -kv[1])) if cats else ""),
             f"  rulings     {len(d['rulings'])}"]
    return "\n".join(lines)


def render(d: dict) -> str:
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = PAGE.replace("__ICON__", mark.icon_link()).replace("__MARK_CSS__", mark.HEAD_CSS).replace("__MARK__", mark.inline())
    return page.replace("__DATA__", blob)


def write(root: Path, cfg: dict, out: Path | None = None, data: dict | None = None) -> tuple[Path, dict]:
    data = data or collect(root, cfg)
    path = out or (root / cfg["paths"]["run_log"]).parent / PAGE_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(data), encoding="utf-8", newline="\n")
    return path, data


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig story", description=__doc__.split("\n\n")[0])
    ap.add_argument("--no-open", action="store_true", help="write the page and print its path")
    ap.add_argument("--example", action="store_true", help="an invented year of work, not this project's record")
    ap.add_argument("--json", action="store_true", help="print the facts as JSON and write nothing")
    ap.add_argument("--out", help="where to write the page (default: the reports folder)")
    a = ap.parse_args(argv)
    root, cfg = rig_config.load()
    if rig_config.personal(cfg) and not a.example:
        from . import personal
        print(personal.history_note("story"))
        return 0
    data = example() if a.example else collect(root, cfg)
    if a.json:
        print(json.dumps(data, indent=2))
        return 0
    out = Path(a.out).resolve() if a.out else ((root / cfg["paths"]["run_log"]).parent / "story-example.html" if a.example else None)
    path, _ = write(root, cfg, out, data)
    print(summary(data))
    print(f"\npage: {path}")
    if not a.no_open:
        try:
            opened = webbrowser.open(path.as_uri())
        except Exception:
            opened = False
        if not opened:
            print("could not open a browser here: open the page above in a browser or in your editor's preview")
    return 0


PAGE = (Path(__file__).with_name("story_page.html").read_text(encoding="utf-8")
        if Path(__file__).with_name("story_page.html").is_file() else "<!doctype html><title>rig story</title><pre>__DATA__</pre>")


if __name__ == "__main__":
    sys.exit(main())
