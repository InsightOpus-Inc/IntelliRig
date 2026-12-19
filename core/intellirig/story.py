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
    "reads": ["change-log", "harness-log", "rules", "plans", "scorecards", "causal-graph", "sessions", "rulings",
              "test-runs"], "writes": ["story-page"],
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


# ----------------------------------------------- a rule's life after its check (H-28, decision 31)
#
# A strike dated after a rule's check is one of two things: the mistake got through, or the check refused the
# attempt and nothing went wrong. The record tells them apart (`refused` on the rule), and so do these words. They
# are decided here, so the page and the text summary cannot differ and a test reads them.

WORDS = {"quiet": "without a repeat",
         "refused": "Tried {n} since: refused each time",
         "again": "Happened again after the check",
         "refused_strike": "Tried again: the check refused it",
         "ledger": "The session guard refused under this rule {n} in the sessions recorded since its check",
         "none_through": "None of those mistakes has got past its check since the check went in.",
         # H-29, decisions 2 and 3: the attempts a check refused are one step, with their dates behind it.
         "attempts": "The check refused {n}",
         "every_date": "Every date",
         # H-29, decision 23: what the sessions ledger counts of the prompt at a new plan ({n} times, {m} a number).
         "boundary": ("A session that had already closed a unit went to write the next plan {n}, and the person was "
                      "asked each time; {m} written in that session")}


def refused_marks(strikes: list[str], refused: list[str]) -> list[bool]:
    """For each strike, in order, whether its check refused it. A day listed twice in `refused` marks two strikes
    of that day."""
    left = list(refused)
    out = []
    for s in strikes:
        hit = s in left
        if hit:
            left.remove(s)
        out.append(hit)
    return out


def since_check(strikes: list[str], refused: list[str], promoted: str | None) -> list[dict]:
    """How the rule's last step reads from each day on, for a rule with a check: `quiet` from the day of the check;
    `refused` from the first strike after it that the check refused, with the count so far; `again` from the first
    one that got through, and from then on. Empty for a rule with no check."""
    if not promoted:
        return []
    steps, tried = [{"from": promoted, "kind": "quiet", "text": WORDS["quiet"]}], 0
    for day, was_refused in zip(strikes, refused_marks(strikes, refused)):
        if day <= promoted:
            continue                                     # the day of the check counts as before it, as it always has
        if not was_refused:
            steps.append({"from": day, "kind": "again", "text": WORDS["again"]})
            break
        tried += 1
        steps.append({"from": day, "kind": "refused",
                      "text": WORDS["refused"].format(n=f"{tried} time{'' if tried == 1 else 's'}")})
    return steps


def attempts_after_check(strikes: list[str], refused: list[str], promoted: str | None) -> list[str]:
    """The days of the strikes after a rule's check that the check refused, in order, whether or not a mistake got
    through between them (H-29, decision 1). The page draws them as one step, never one each. Empty for a rule with
    no check; a strike on the day of the check counts as before it, as in `since_check`."""
    if not promoted:
        return []
    return [day for day, was_refused in zip(strikes, refused_marks(strikes, refused)) if was_refused and day > promoted]


def since_text(rule: dict, today: str) -> str | None:
    """A rule row's last step, in words, as of `today`. None for a rule with no check by then."""
    steps = [s for s in rule.get("since") or [] if s["from"] <= today]
    if not steps:
        return None
    last = steps[-1]
    if last["kind"] != "quiet":
        return last["text"]
    days = (datetime.fromisoformat(today) - datetime.fromisoformat(rule["promoted"])).days
    return f"{days} day{'' if days == 1 else 's'} {last['text']}"


def attempts_text(rule: dict, today: str) -> str:
    """What the text summary says after a rule's last step, as of `today`, of the attempts its check refused: the
    day, or the first and the last, and their count where a mistake also got through (H-29, decision 4). Empty
    when there was none by then."""
    days = [a for a in rule.get("attempts") or [] if a <= today]
    steps = [s for s in rule.get("since") or [] if s["from"] <= today]
    if not days or not steps:
        return ""
    when = days[0] if days[0] == days[-1] else f"{days[0]} to {days[-1]}"
    if steps[-1]["kind"] != "again":
        return f" ({when})"
    said = WORDS["attempts"].format(n=f"{len(days)} attempt{'' if len(days) == 1 else 's'}")
    return f"; {said[0].lower()}{said[1:]} ({when})"


def ledger_refusals(lines: list[dict], slug: str, since: str | None) -> int:
    """How often the session guard refused under this rule in the sessions the ledger holds that ended on or after
    `since`, under the name the guard wrote (H-26: `refusals` by rule)."""
    if not since:
        return 0
    return sum(int((ln.get("refusals") or {}).get(slug) or 0) for ln in lines if str(ln.get("to") or "")[:10] >= since)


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
    # H-26, decisions 9 and 10: who did the work, from the sessions ledger, and what each model cost in judgment.
    from . import sessions
    ledger = sessions.by_commit(root, cfg)
    ledger_lines = [ln for lines in ledger.values() for ln in lines]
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
        refused = sorted(str(d)[:10] for d in meta.get("refused") or [])
        rules.append({"name": slug, "desc": str(meta.get("description") or ""), "origin": origin,
                      "source": rule["source"], "seed": rule["seed"] or "",
                      "transfer": str(meta.get("transfer") or ""), "kind": kind, "learned": learned,
                      "written": written or (strikes[-1] if learned and strikes else adopted_day), "strikes": strikes,
                      "promoted": promoted, "owed": owed,
                      # H-28, decision 31: which strikes the check refused, how the last step reads from each day
                      # on, and what the sessions ledger counts for the rule since its check.
                      "refused": refused, "since": since_check(strikes, refused, promoted),
                      # H-29, decision 1: the refused attempts after the check, which the page folds into one step.
                      "attempts": attempts_after_check(strikes, refused, promoted),
                      "ledger_refusals": ledger_refusals(ledger_lines, slug, promoted)})

    units = [{"date": r["date"], "unit": r["unit"], "title": r.get("title", ""), "k": r["adherence"]["k"],
              "n": r["adherence"]["n"], "models": scorecard.row_models(r)}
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
    return {"project": root.name, "generated": today, "example": False, "words": WORDS,
            "first": min(days, default=today), "last": max(days + [today]) if days else today,
            "models": model_days(ledger), "boundary": boundary_days(ledger),
            "releases": [{"date": e["date"], "title": e["title"]} for e in sorted(entries, key=lambda e: e["date"])
                         if e["log"] == "product"],
            "model_cost": model_cost(units, entries, rulings, ledger, store=ruling_days(root, cfg),
                                     waivers=waiver_days(root), dollars=tier3_dollars(root, cfg)),
            "entries": sorted(entries, key=lambda e: e["date"]), "units": units, "rules": rules,
            "seed_rulings": [r for r in seed_rulings if r["date"]],
            "deferrals": deferrals, "rulings": sorted(rulings, key=lambda r: r["date"]),
            "files": {f: ids for f, ids in sorted(graph.get("file_index", {}).items())}}


# ------------------------------------------------------- what each model cost

TOO_FEW = 3          # a model with fewer units than this shows its figures marked "too few to compare"
TOKEN_KEYS = ("input", "output", "cache_read", "cache_write")


def model_days(ledger: dict[str, list[dict]]) -> list[dict]:
    """Per day, the models of the ledger lines closed that day, with their calls: the story's model bands."""
    from . import sessions
    days: dict[str, dict[str, int]] = {}
    for line in (ln for lines in ledger.values() for ln in lines):
        day = str(line.get("to") or "")[:10]
        for name, calls in sessions.model_calls([line]).items():
            days.setdefault(day, {})[name] = days.get(day, {}).get(name, 0) + calls
    return [{"date": day, "models": dict(sorted(models.items()))} for day, models in sorted(days.items()) if day]


def boundary_days(ledger: dict[str, list[dict]]) -> list[dict]:
    """Per day, what the ledger lines closed that day count of the prompt at a new plan (H-29, decision 23): how
    often a session that had closed a unit was asked, and how many of those plans were written. A line with no
    `boundary`, or one that is not two counts, adds nothing; a day with no prompt is not listed."""
    days: dict[str, dict[str, int]] = {}
    for line in (ln for lines in ledger.values() for ln in lines):
        day, held = str(line.get("to") or "")[:10], line.get("boundary")
        if not day or not isinstance(held, dict):
            continue
        asked, written = held.get("asked"), held.get("written")
        if not all(isinstance(x, int) and not isinstance(x, bool) and x >= 0 for x in (asked, written)) or not asked:
            continue
        one = days.setdefault(day, {"asked": 0, "written": 0})
        one["asked"] += asked
        one["written"] += written
    return [{"date": day, **counts} for day, counts in sorted(days.items())]


def boundary_text(d: dict) -> str:
    """The sentence for every prompt on the record, in `WORDS`' words; empty when there was none."""
    asked = sum(b["asked"] for b in d.get("boundary") or [])
    written = sum(b["written"] for b in d.get("boundary") or [])
    return WORDS["boundary"].format(n=f"{asked} time{'' if asked == 1 else 's'}", m=written) if asked else ""


def ruling_days(root: Path, cfg: dict) -> list[str]:
    """The day of each ruling in the rulings store."""
    from . import rulings
    try:
        doc = rulings.load(root, cfg)
    except Exception:
        return []
    return sorted(str(r.get("date") or r.get("at") or "")[:10] for r in doc.get("rulings") or []
                  if isinstance(r, dict) and (r.get("date") or r.get("at")))


def waiver_days(root: Path) -> list[str]:
    """The UTC day of each commit whose message records a waiver (`Waived-by:` with the owner's words, or
    `Unit-waived: yes`), as the commit-msg gate writes them."""
    out = _git(root, "log", "--format=%ct", "-i", "-E", "--grep=^(Waived-by|Unit-waived):")
    return sorted(_utc_day(stamp) for stamp in out.split())


def tier3_dollars(root: Path, cfg: dict) -> dict[str, dict]:
    """What tier 3 runs reported each model cost, from the test-run log: {model: {usd, runs}}. Dollars are shown
    only from here, where an agent reported them; nothing is priced by the code."""
    from . import test_runs
    out: dict[str, dict] = {}
    try:
        lines = test_runs.read(root, cfg)
    except Exception:
        return out
    for line in lines:
        for name, m in ((line.get("matrix") or {}).get("models") or {}).items() if isinstance(line, dict) else []:
            if isinstance(m, dict) and isinstance(m.get("cost_usd"), (int, float)) and not isinstance(m["cost_usd"], bool):
                got = out.setdefault(str(name), {"usd": 0.0, "runs": 0})
                got["usd"] = round(got["usd"] + m["cost_usd"], 4)
                got["runs"] += int(m.get("runs") or 0)
    return out


def model_cost(units: list[dict], entries: list[dict], rulings: list[dict], ledger: dict[str, list[dict]],
               store: list[str] = (), waivers: list[str] = (), dollars: dict | None = None) -> list[dict]:
    """What each model cost in judgment (H-26, decision 10): one record per model, each figure with its count and
    the window it covers. A unit worked on by several models counts toward each. A unit scored before the
    sessions ledger existed names no model and counts under `unknown`.

    `units`: the scored units, each {date, unit, k, n, models}; `entries`: the log entries, each {id, cause, plan};
    `rulings`: the plan approvals on the record, each {kind, ref}; `ledger`: the sessions ledger's lines by commit;
    `store` and `waivers`: the day of each ruling in the rulings store and of each commit made under a waiver. A
    ruling or a waiver counts toward the unit that closed next on or after its day."""
    entry = {e["id"]: e for e in entries}
    ordered = sorted(units, key=lambda u: (u["date"], u["unit"]))
    closing = lambda day: next((u["unit"] for u in ordered if u["date"] >= day), None)       # noqa: E731
    lines = [(commit, line) for commit, found in ledger.items() for line in found]
    names = sorted({m for u in units for m in u.get("models") or {}} | {m for _, ln in lines for m in ln.get("models") or {}})
    out = []
    for name in names:
        mine = [u for u in ordered if name in (u.get("models") or {})]
        ids = {u["unit"] for u in mine}
        own = [(c, ln) for c, ln in lines if name in (ln.get("models") or {})]
        days = [u["date"] for u in mine] + [str(ln.get(k) or "")[:10] for _, ln in own for k in ("from", "to")]
        days = [d for d in days if d]
        calls = sum(int(ln.get("calls") or 0) for _, ln in own)
        by_rule: dict[str, int] = {}
        for _, ln in own:
            for rule, n in (ln.get("refusals") or {}).items():
                by_rule[rule] = by_rule.get(rule, 0) + int(n)
        refused, commits = sum(by_rule.values()), len({c for c, _ in own})
        failures = sum(int(ln.get("gate_failures") or 0) for _, ln in own)
        plans = {entry[u]["plan"] for u in ids if (entry.get(u) or {}).get("plan")}
        decided = {"approvals": sum(1 for r in rulings if r.get("kind") == "approved" and str(r.get("ref")).split("#")[0] in plans),
                   "rulings": sum(1 for d in store if closing(d) in ids),
                   "waivers": sum(1 for d in waivers if closing(d) in ids),
                   "asks": sum(int(ln.get("asks") or 0) for _, ln in own)}
        total = sum(decided.values())
        rec = {"model": name, "units": len(mine), "few": len(mine) < TOO_FEW,
               "window": [min(days), max(days)] if days else None,
               "adherence": {"k": sum(u["k"] for u in mine), "n": sum(u["n"] for u in mine), "units": len(mine)},
               "drift": {"refusals": refused, "calls": calls, "per_1000": round(1000 * refused / calls, 1) if calls else None,
                         "by_rule": dict(sorted(by_rule.items(), key=lambda kv: (-kv[1], kv[0]))),
                         "gate_failures": failures, "commits": commits,
                         "per_commit": round(failures / commits, 2) if commits else None},
               "rework": {"incidents": sum(1 for u in ids if (entry.get(u) or {}).get("cause") == "incident"),
                          "units": len(mine)},
               "decisions": {**decided, "total": total, "changes": len(mine),
                             "per_change": round(total / len(mine), 1) if mine else None}}
        reported = [ln["models"][name] for _, ln in own if isinstance(ln["models"][name], dict)]
        used = {k: sum(int(m[k]) for m in reported if k in m) for k in TOKEN_KEYS if any(k in m for m in reported)}
        if used:
            carried = sum(used.get(k, 0) for k in ("input", "cache_read", "cache_write"))
            peaks = [int(ln["context_peak"]) for _, ln in own if "context_peak" in ln]
            compacted = [sum((ln["compactions"] or {}).values()) for _, ln in own if "compactions" in ln]
            tokens = {"total": sum(used.values()), **used, "changes": len(mine),
                      "per_change": round(sum(used.values()) / len(mine)) if mine else None}
            if "cache_read" in used and carried:
                tokens["cache_share"] = round(used["cache_read"] / carried, 3)
            if peaks:
                tokens["context_peak"] = max(peaks)
            if compacted:
                tokens["compactions"] = sum(compacted)
                tokens["compactions_per_unit"] = round(sum(compacted) / len(mine), 1) if mine else None
            rec["tokens"] = tokens
        if (dollars or {}).get(name):
            rec["dollars"] = dict(dollars[name])                 # from tier 3 runs alone
        out.append(rec)
    return out


def cost_figures(rec: dict) -> list[tuple[str, str]]:
    """One model's figures as (name, sentence), in the order of decision 10: tokens last, and never a figure
    without what it was counted over. The first is the model with its window and its units."""
    n = lambda v: f"{v:,}"                                                                   # noqa: E731
    a, d, r, h, t = rec["adherence"], rec["drift"], rec["rework"], rec["decisions"], rec.get("tokens")
    window = f"{rec['window'][0]} to {rec['window'][1]}" if rec["window"] else "no dated record"
    rules = ", ".join(f"{rule} {count}" for rule, count in d["by_rule"].items())
    out = [("model", f"{rec['model']}  ({window}; {n(rec['units'])} unit(s)" + (", too few to compare" if rec["few"] else "") + ")"),
           ("adherence", f"{n(a['k'])} of {n(a['n'])} duties met, over {n(a['units'])} unit(s)"),
           ("drift caught", f"{n(d['refusals'])} refusal(s) in {n(d['calls'])} call(s)"
            + (f" ({d['per_1000']} per 1,000)" if d["per_1000"] is not None else "") + (f": {rules}" if rules else "")
            + f"; {n(d['gate_failures'])} gate failure(s) in {n(d['commits'])} commit(s)"
            + (f" ({d['per_commit']} per commit)" if d["per_commit"] is not None else "")),
           ("rework", f"{n(r['incidents'])} of {n(r['units'])} unit(s) answered an incident"),
           ("human decisions", f"{n(h['total'])} over {n(h['changes'])} accepted change(s)"
            + (f" ({h['per_change']} each)" if h["per_change"] is not None else "")
            + f": {h['approvals']} approval(s), {h['rulings']} ruling(s), {h['waivers']} waiver(s), {h['asks']} ask(s)")]
    if t:
        out.append(("tokens", f"{n(t['total'])} over {n(t['changes'])} accepted change(s)"
                    + (f" ({n(t['per_change'])} each)" if t["per_change"] is not None else "")
                    + (f", {round(100 * t['cache_share'])}% of what was sent read from cache" if "cache_share" in t else "")
                    + (f"; largest context {n(t['context_peak'])}" if "context_peak" in t else "")
                    + (f"; {n(t['compactions'])} compaction(s)"
                       + (f" ({t['compactions_per_unit']} per unit)" if t.get("compactions_per_unit") is not None else "")
                       if "compactions" in t else "")))
    else:
        out.append(("tokens", "not reported by the agent"))
    if rec.get("dollars"):
        out.append(("dollars", f"${rec['dollars']['usd']:,.2f} over {n(rec['dollars']['runs'])} tier 3 run(s), as the runs reported"))
    return out


def cost_text(rec: dict) -> list[str]:
    figures = cost_figures(rec)
    return ["  " + figures[0][1]] + [f"    {name:<16} {text}" for name, text in figures[1:]]


def model_cost_now(root: Path, cfg: dict, graph: dict | None = None) -> list[dict]:
    """The figures of `model_cost` over this project's record, without the rest of the story: what `rig status`
    shows, a row per model."""
    from . import sessions
    grammar = Grammar(cfg["grammar"])
    entries = []
    for e in changelog.read_all(root, cfg):
        ann = grammar.parse_annotation(e["text"]) or {}
        entries.append({"id": e["id"], "date": e["date"], "cause": ann.get("cause"), "plan": ann.get("plan")})
    units = [{"date": r["date"], "unit": r["unit"], "k": r["adherence"]["k"], "n": r["adherence"]["n"],
              "models": scorecard.row_models(r)}
             for r in scorecard.latest_rows(scorecard.load_series(root, cfg)).values()]
    try:
        found = bench.rulings(root, cfg, graph)[0]
    except Exception:
        found = []
    return model_cost(units, entries, found, sessions.by_commit(root, cfg), store=ruling_days(root, cfg),
                      waivers=waiver_days(root), dollars=tier3_dollars(root, cfg))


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
    # An invented switch of model half way through the year, drawn from its own sequence so the rest stays as it was.
    other = random.Random(seed + 1)
    ledger = {}
    for i, u in enumerate(units):
        name = "example-model-one" if u["date"] < day(180) else "example-model-two"
        u["models"] = {name: other.randrange(40, 400)}
        sent = other.randrange(2_000_000, 9_000_000)
        ledger[f"c{i}"] = [{"from": u["date"] + "T09:00:00Z", "to": u["date"] + "T17:00:00Z", "calls": other.randrange(60, 600),
                            "models": {name: {"calls": u["models"][name], "input": sent // 50, "output": sent // 40,
                                              "cache_read": sent, "cache_write": sent // 12}},
                            "refusals": {"an-invented-rule": other.choice([1, 1, 2])} if other.random() < .4 else {},
                            "asks": other.choice([1, 1, 2, 3]), "gate_failures": other.choice([0, 0, 0, 1]),
                            "context_peak": other.randrange(90_000, 400_000),
                            "compactions": {"auto": other.choice([0, 1, 2])}}]
    for r in rules:                                      # the fields of a real row (H-28); the example refuses nothing
        r.update({"refused": [], "since": since_check(r["strikes"], [], r["promoted"]), "attempts": [],
                  "ledger_refusals": 0})
    return {"project": "an invented example", "generated": day(364), "example": True, "first": day(0), "last": day(364),
            "words": WORDS, "boundary": boundary_days(ledger),
            "models": model_days(ledger), "releases": [{"date": e["date"], "title": e["title"]} for e in entries],
            "model_cost": model_cost(units, [{**e, "id": u["unit"]} for e, u in zip(entries, units)], rulings, ledger),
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
    if boundary_text(d):                                 # H-29, decision 23: the same words as the page's sentence
        lines.append(f"  sessions    {boundary_text(d)}")
    checked = [r for r in learned if r.get("since")]
    if checked:                                          # H-28, decision 31: the same words as the page's last step
        lines += ["", "Rules written here that became a check, and what has happened since"]
        for r in checked:
            n = r.get("ledger_refusals") or 0
            lines.append(f"  {r['name']}: a check since {r['promoted']}. Since then: {since_text(r, d['generated'])}"
                         + attempts_text(r, d["generated"])
                         + ("" if not n else ". " + WORDS["ledger"].format(n=f"{n} time{'' if n == 1 else 's'}")))
    if d.get("model_cost"):
        lines += ["", "What each model cost in judgment (each figure with its count and window; tokens last)"]
        for rec in d["model_cost"]:
            lines += cost_text(rec)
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
