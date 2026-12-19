# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The rig's status as one HTML page: every component, where it fires, and its state.

    rig status              # print the summary, write the page, open it in the browser
    rig status --no-open    # the summary in the terminal only; the page is still written
    rig status --json       # the same facts, for a program

(`rig` is `python -m intellirig` when the command is not on PATH.)

The page is one self-contained file (no network, no script) in the reports
folder, which is gitignored: it describes this clone on this machine at this
moment, so it is generated on demand and never committed.

Three properties are held:

- It reads and reports. It runs no gate and repairs nothing.
- Every state is a word as well as a colour.
- A section that could not be read says so. "Not measured" never shows as a
  pass, and a gate that has not run on this machine is not shown as passing.
"""
from __future__ import annotations

import argparse
import html
import json
import subprocess
import sys
import webbrowser
from datetime import datetime, timezone
from pathlib import Path

from . import causal_graph as cg
from . import acceptance_table, bench, changelog, compiler, constitution, enforcers, plan_gate, config as rig_config, join, memory, oracles, registry, scorecard, settlement, surface, verify
from . import gates as rig_gates, mark, rules as rig_rules, rulings, seeds

RIG = {
    "scope": "harness", "block": "self-eval", "role": "report", "fires": ["on-demand"],
    "reads": ["registry", "causal-graph", "rules-manifest", "run-log", "scorecards", "oracle-findings"],
    "writes": ["status-page"],
    "summary": "the rig's status as one HTML page: every component, the stage it fires at, and its state",
}

PAGE_NAME = "status.html"
OK, ATTN, FAIL, OFF, UNKNOWN = "ok", "attention", "failing", "off", "not measured"

# The stage of the work each `fires` value belongs to.
STAGES = (("Plan", ("plan",)), ("Edit", ("edit", "tool-call")), ("Commit", ("commit-l1",)),
          ("Release", ("commit-l2", "release")), ("Learn", ("learn",)))
AGENTS = ((".claude", "Claude Code"), (".codex", "Codex"), (".cursor", "Cursor"))


def plural(n: int, one: str, many: str | None = None) -> str:
    """`1 thing`, `3 things`: a page a person reads does not say thing(s)."""
    return f"{n} {one if n == 1 else (many or one + 's')}"


def listed(items: list) -> str:
    """`9`, `3 and 9`, `1, 3 and 9`."""
    items = [str(i) for i in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _git(root: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def last_runs(root: Path, cfg: dict) -> dict[str, dict]:
    """The newest run-log record for each check."""
    path, out = root / cfg["paths"]["run_log"], {}
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []:
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("check"):
            out[rec["check"]] = rec
    return out


# ------------------------------------------------------------------- sections
# Each returns plain data. collect() runs them one at a time, so a section that
# raises is reported as unreadable and the rest of the page is still drawn.

def s_setup(root, cfg, _):
    rows = [{"state": {"ok": OK, "MISSING": FAIL, "advisory": ATTN}[v], "name": n, "detail": d if v != "ok" else ""}
            for v, n, d in verify.checks(root, cfg)]
    return {"rows": rows}


def s_gates(root, cfg, ctx):
    from . import test_runs
    runs = ctx["runs"]
    quarantined = test_runs.quarantine(root, cfg)
    held_by = {q["test"]: q for q in quarantined}

    def one(label, tool, off=None):
        if off is not None:
            return {"name": label, "tool": tool, "state": OFF, "detail": off or "no reason recorded", "when": ""}
        r = runs.get(label)
        if not r:
            return {"name": label, "tool": tool, "state": UNKNOWN, "detail": "has not run on this machine", "when": ""}
        status = r.get("status")
        # H-20, decision 19: a pass on the retry is flaky, and a quarantined check is shown under its quarantine,
        # never as a plain pass.
        held = held_by.get(label)
        state = OK if status == "pass" else ATTN if status == "flaky" else FAIL
        detail = "" if status == "pass" else str(r.get("detail", ""))
        if status == "flaky":
            detail = f"flaky: {detail}"
        if held:
            state = ATTN
            detail = (f"quarantined ({held['reason']}; decided by {held['by'] or 'no one named'}"
                      + ("" if held["decided"] else ", and no ruling holds their words") + f"); last run: {status}")
        return {"name": label, "tool": tool, "state": state, "detail": detail,
                "when": str(r.get("ts", ""))[:19].replace("T", " "),
                "seconds": r.get("seconds"), "runtime": r.get("runtime", "")}

    l1 = [one(g["command"], g.get("tool"), g.get("off")) for g in registry.fast_gates(root, cfg)]
    def sharded(run):
        # A sharded run is recorded under each shard's label, as the runner names them
        # (gates.expand); a record under the bare label is from before the split.
        label, shards = run["label"], [x["label"] for x in rig_gates.expand([run])]
        for i, s in enumerate(shards, 1):
            if s not in runs:
                return {"name": label, "tool": None, "state": UNKNOWN, "when": "",
                        "detail": f"shard {i}/{len(shards)} has not run on this machine"}
        recs = [runs[s] for s in shards]
        failed = [(s, r) for s, r in zip(shards, recs) if r.get("status") not in ("pass", "flaky")]
        flaky = [s for s, r in zip(shards, recs) if r.get("status") == "flaky"]
        return {"name": label, "tool": None, "state": FAIL if failed else ATTN if flaky else OK,
                "detail": (f"{failed[0][0]}: {failed[0][1].get('detail', '')}" if failed
                           else f"flaky: {', '.join(flaky)} passed only on the retry" if flaky
                           else f"{len(shards)}/{len(shards)} shards"),
                "when": max(str(r.get("ts", "")) for r in recs)[:19].replace("T", " "),
                "seconds": max(float(r.get("seconds") or 0) for r in recs),          # the shards run at once
                "runtime": recs[0].get("runtime", "")}

    l2 = [sharded(g) if int(g.get("shards") or 1) > 1 and g.get("label")
          else one(g.get("label") or g.get("name") or str(g.get("cmd")), None) for g in cfg["release"]["level2"]]
    return {"level1": l1, "level2": l2, "quarantine": quarantined}


def s_switches(root, cfg, _):
    def sw(name, on, what, value=None):
        return {"name": name, "state": OK if on else OFF, "value": value if value is not None else ("on" if on else "off"),
                "what": what}
    asked = []
    if cfg["librarian"]["adopt_requested"] and not cfg["librarian"]["enforce"]:
        asked.append("classifying documents. Run rig librarian --classify, review each proposed class, then set "
                     "librarian.enforce to true")
    return {"asked_for": asked, "rows": [
        sw("grammar.adopted", bool(cfg["grammar"]["adopted"]), "log entries must carry a cause annotation",
           cfg["grammar"]["adopted"] or "not adopted"),
        sw("compiler.promotion_adopted", bool(cfg["compiler"]["promotion_adopted"]),
           "a rule at the strike threshold must be promoted or ruled on", cfg["compiler"]["promotion_adopted"] or "not adopted"),
        sw("plan.enforce", cfg["plan"]["enforce"], "code changes need an approved plan, with deferrals picked up"),
        sw("memory.enforce", cfg["memory"]["enforce"], "a changed or lost rule, or a dead recall route, fails the commit"),
        sw("librarian.enforce", cfg["librarian"]["enforce"], "an unclassified document or stale catalogue fails the commit"),
        sw("separation.enforce", cfg["separation"]["enforce"], "harness changes and product changes go in separate commits"),
    ]}


def s_rules(root, cfg, ctx):
    files = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    comp = compiler.Compiler(cfg)
    open_ids = {k for k, _ in cg.open_deferrals(ctx["graph"])}

    def tally(key):
        out: dict[str, int] = {}
        for m in files.values():
            v = key(m)
            out[v] = out.get(v, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))

    struck = sorted(((len(comp.strikes(m)), slug, comp.promotion_state(m, open_ids)) for slug, m in files.items()
                     if comp.strikes(m)), reverse=True)
    return {"total": len(files), "threshold": comp.threshold,
            "by_source": tally(lambda m: {"seed": "seed", "overlay": "seed, with the project's overlay"}.get(
                str(m.get("source")), "the project's own")),
            "by_origin": tally(lambda m: str(m.get("origin") or "unstated")),
            "by_enforcement": tally(lambda m: str((m.get("enforcement") or {}).get("kind") or "unstated")),
            "by_transfer": tally(lambda m: str(m.get("transfer") or "unstated")),
            "due": [slug for slug, _ in comp.due_rules(files, open_ids)],
            "struck": [{"rule": s, "strikes": n, "state": st, "source": files[s].get("source"),
                        "seed": files[s].get("seed"), "overlay": files[s].get("overlay")} for n, s, st in struck[:12]],
            # Seeds the owner has not ruled on, and those they declined, shown apart from the rules in force (H-12).
            "seeds_waiting": seeds.waiting(root),
            "seeds_declined": [{"key": k, "reason": str(d.get("reason") or ""), "at": str(d.get("at") or "")[:10],
                                "by": str(d.get("by") or "")}
                               for k, d in sorted(rig_config.seed_choices(root)["declined"].items())]}


def s_ledgers(root, cfg, ctx):
    rows = settlement.due(root, cfg, graph=ctx["graph"])
    ideas = [{"id": k, "title": n.get("title") or n.get("text") or "", "declared": n.get("declared") or n.get("date") or ""}
             for k, n in sorted(ctx["graph"]["nodes"].items()) if n["type"] == "idea"]
    return {"deferrals": [{"id": r["id"], "status": r["status"], "declared": r["declared"], "cat": r.get("cat") or "",
                           "blocked_by": (r["kind"] or "unconstrained") + (f"={r['ref']}" if r.get("ref") else ""),
                           "age_days": r.get("age_days"), "evidence": r.get("evidence", "")} for r in rows],
            "pickup_max": cfg["plan"]["pickup_max"], "ideas": ideas}


def s_oracles(root, cfg, _):
    found = oracles.sweep(root, cfg)
    return {"findings": [{"oracle": f["oracle"], "triage": f["triage"], "detail": f["detail"]} for f in found]}


def s_memory(root, cfg, _):
    # `why` is the line that made the check warn or fail. A check prints what is fine first, and the
    # headline must not quote that as the reason.
    rows = [{"name": f"{r.n} {r.name}", "state": {"PASS": OK, "WARN": ATTN, "FAIL": FAIL}[r.status],
             "why": next((ln.strip().removeprefix("WARN ").removeprefix("FAIL ") for ln in r.lines
                          if ln.strip().startswith(("WARN ", "FAIL "))), ""),
             "lines": [ln.strip().removeprefix("WARN ").removeprefix("FAIL ") for ln in r.lines][:8]} for r in memory.health(root, cfg)]
    for r in rows:
        # Naming canaries is an invitation to the owner. Until they do, the check has nothing to test: off, not a fault.
        if r["state"] == ATTN and any("no canaries are named" in ln for ln in r["lines"]):
            r["state"] = OFF
    return {"checks": rows}


def s_surface(root, cfg, _):
    return {"problems": surface.surface_problems(root, cfg)}


def s_servers(root, cfg, ctx):
    reg = ctx["registry"].get("mcp_servers", {})
    registered = {}
    for rel in (".mcp.json", ".cursor/mcp.json"):
        p = root / rel
        if p.is_file():
            try:
                for name in (json.loads(p.read_text(encoding="utf-8")).get("mcpServers") or {}):
                    registered.setdefault(name, []).append(rel)
            except ValueError:
                pass
    expected = join.agents_here(root)

    def row(name):
        if name in registered:
            return OK, "registered in " + ", ".join(registered[name]) + ". An agent loads it when a new session starts"
        if expected:
            return ATTN, f"not registered on this machine: run join, which writes {', '.join(expected)}"
        return OFF, "no agent that reads a project registration is set up here, so there is nowhere to register it"
    return {"rows": [{"name": name, "tools": len(reg.get(name, {}).get("tools", [])), "state": row(name)[0],
                      "detail": row(name)[1]} for name in sorted(cfg["mcp_servers"])]}


def s_agents(root, cfg, _):
    return {"rows": [{"name": label, "state": OK if (root / d).is_dir() else OFF,
                      "detail": f"{d}/ present" if (root / d).is_dir() else "not installed"} for d, label in AGENTS]}


def s_scorecard(root, cfg, _):
    rows = list(scorecard.latest_rows(scorecard.load_series(root, cfg)).values())
    if not rows:
        return {"latest": None, "series": []}
    last = rows[-1]
    return {"latest": {"unit": last["unit"], "title": last["title"], "date": last["date"], "adherence": last["adherence"],
                       "duties": {d: {"k": last["A"][d]["k"], "n": last["A"][d]["n"]} for d in scorecard.DUTY_ORDER
                                  if d in last["A"]}},
            "series": [{"unit": r["unit"], "date": r["date"], "ratio": r["adherence"]["ratio"]} for r in rows[-12:]]}


def s_models(root, cfg, ctx):
    """H-26, decision 10: a row per model that worked here, each figure with its count and window, tokens last."""
    from . import story
    return {"rows": [{"model": rec["model"], "few": rec["few"], "figures": story.cost_figures(rec)}
                     for rec in story.model_cost_now(root, cfg, ctx.get("graph"))]}


def s_closed(root, cfg, _):
    """H-29, decision 22: the sessions on this machine that closed a unit, from the markers of the local session
    log. A log that cannot be read is said here and fails nothing: the section reminds, it does not judge."""
    from . import sessions
    try:
        return {"rows": sessions.closed_here(root)}
    except (OSError, ValueError) as e:
        return {"rows": [], "unread": e.__class__.__name__}


def s_plans(root, cfg, _):
    """Each open plan and where it stands. A plan whose work is done and which no log entry cites is a
    unit that was never closed: it is not scored, and it goes on allowing code."""
    rows = []
    for p in plan_gate.open_plans(root, cfg):
        rel, text = p.relative_to(root).as_posix(), p.read_text(encoding="utf-8", errors="replace")
        rec = plan_gate.approval_record(text)
        if rec is None or plan_gate.record_problems(rec):
            rows.append({"plan": rel, "state": "awaiting approval", "chip": OFF, "detail": "no code may be changed under it yet"})
            continue
        pending = acceptance_table.unsettled(text, cfg["plan"]["blocking_kinds"])
        if pending:
            rows.append({"plan": rel, "state": "in progress", "chip": OK,
                         "detail": f"approved {rec['at']}; acceptance open: {', '.join(pending)}"})
        else:
            rows.append({"plan": rel, "state": "not closed", "chip": ATTN,
                         "detail": f"approved {rec['at']}, acceptance settled, and no log entry cites it. Write the entry for "
                                   f"this work with plan:{rel} in its annotation"})
    return {"rows": rows, "enforce": cfg["plan"]["enforce"]}


def s_constitution(root, cfg, _):
    st = constitution.state(root, cfg)
    return {**st, "blocking": constitution.problems(root, cfg, st)}


def s_enforcers(root, cfg, _):
    word = {"active": OK, "revoked": OFF, "invalid": FAIL, "refused": FAIL, "unavailable": FAIL}
    return {"rows": [{**s, "chip": word[s["state"]]} for s in enforcers.states(root, cfg)]}


def s_bench(root, cfg, ctx):
    rep = bench.report(root, cfg, ctx["graph"])
    return {k: rep[k] for k in ("qualifying_rulings", "classes", "people", "unattributed", "shallow", "critical")}


def s_changes(root, cfg, _):
    entries = sorted(changelog.read_all(root, cfg), key=lambda e: str(e.get("date", "")), reverse=True)
    return {"rows": [{"date": e.get("date", ""), "title": e.get("title", ""), "log": e.get("log", "")} for e in entries[:8]]}


def s_roles(root, cfg, _):
    """H-25, decision 10: each role, its holders and paths, whether its skill is current, its newest rulings, and the
    merged pull requests of the last 30 days that changed its paths with no ruling recorded (GitHub, when a token
    is there)."""
    from . import roles as rig_roles
    from . import skills as rig_skills
    declared = rig_roles.declared(cfg)
    if not declared:
        return {"rows": [], "note": "No roles are declared (rig roles --add <role>)."}
    stale = {line.split(":", 1)[0] for line in rig_skills.check(root, cfg)}
    doc = rulings.load(root, cfg)
    owed, note = None, None
    tok, slug = rig_roles.token(root), rig_roles.repo_slug(root)
    if not tok:
        note = "not checked: no GitHub token"
    elif not slug:
        note = "not checked: the repository is not on GitHub"
    else:
        try:
            owed = rig_roles.owed(root, cfg, rig_roles.http_fetch(tok), slug)
        except (OSError, ValueError, KeyError, rig_roles.RoleError) as e:
            note = f"not checked: GitHub could not be read ({e.__class__.__name__})"
    rows = []
    for name, spec in sorted(declared.items()):
        rows.append({"role": name, "holders": list(spec.get("holders") or []), "paths": list(spec.get("paths") or []),
                     "skill": FAIL if name in stale else OK,
                     "rulings": [{"id": r.get("id"), "by": r.get("by"), "at": r.get("at"), "pr": r.get("pull_request")}
                                 for r in rig_roles.of_role(doc, name)[:5]],
                     "owed": None if owed is None else owed.get(name, []), "owed_note": note})
    return {"rows": rows, "note": ""}


def s_components(root, cfg, ctx):
    """Every declared tool, placed at the stages it fires at, with a state."""
    gate_state = {g["tool"]: g for g in ctx["sections"].get("gates", {}).get("level1", []) if g.get("tool")}
    servers = {r["name"]: r for r in ctx["sections"].get("servers", {}).get("rows", [])}
    by_file = {v["file"]: k for k, v in ctx["registry"].get("mcp_servers", {}).items()}
    stages = {name: [] for name, _ in STAGES}
    on_demand = []
    for rel, d in sorted(ctx["registry"].get("tools", {}).items()):
        if d.get("scope") != "harness" or d.get("role") == "library":
            continue
        # "Installed" is all that is known of a component with no result of its own to read.
        state, detail, word = OK, "present", "Installed"
        if rel in gate_state:
            state, detail = gate_state[rel]["state"], gate_state[rel]["detail"] or "last run passed"
            word = "Passed" if state == OK else None
        elif rel in by_file and by_file[rel] in servers:
            state, detail = servers[by_file[rel]]["state"], servers[by_file[rel]]["detail"]
            word = "Registered" if state == OK else "Not registered" if state == ATTN else "No agent set up"
        elif not registry.locate(root, rel).is_file():        # a package-mode tool lives in the package
            state, detail, word = FAIL, "declared in the registry, missing on disk", "Missing"
        item = {"name": "rig (launcher)" if rel.endswith("__main__.py") else Path(rel).stem if rel.endswith(".py") else Path(rel).name, "word": word, "file": rel, "role": d.get("role"),
                "block": d.get("block"), "summary": d.get("summary", ""), "state": state, "detail": detail}
        fires = d.get("fires") or []
        placed = False
        for name, values in STAGES:
            if any(f in values for f in fires):
                stages[name].append(item)
                placed = True
        if not placed:
            on_demand.append(item)
    return {"stages": stages, "on_demand": on_demand}


SECTIONS = (("setup", s_setup), ("gates", s_gates), ("switches", s_switches), ("rules", s_rules),
            ("ledgers", s_ledgers), ("oracles", s_oracles), ("memory", s_memory), ("surface", s_surface),
            ("servers", s_servers), ("agents", s_agents), ("scorecard", s_scorecard), ("models", s_models), ("closed", s_closed), ("plans", s_plans), ("constitution", s_constitution), ("enforcers", s_enforcers), ("bench", s_bench),
            ("changes", s_changes), ("roles", s_roles),
            ("components", s_components))


def collect(root: Path, cfg: dict, now: str | None = None) -> dict:
    ctx = {"runs": last_runs(root, cfg), "sections": {}}
    try:
        ctx["graph"] = cg.with_commits(cg.build(root, cfg), root, cfg)
    except Exception as e:                                   # the sections that need it will say so
        ctx["graph_error"] = f"{e.__class__.__name__}: {e}"
    try:
        ctx["registry"] = registry.build(root, cfg)[0]
    except Exception:
        ctx["registry"] = {}
    out = {}
    for name, fn in SECTIONS:
        try:
            out[name] = fn(root, cfg, ctx)
        except Exception as e:
            out[name] = {"unreadable": f"{e.__class__.__name__}: {e}"}
        ctx["sections"][name] = out[name] if "unreadable" not in out[name] else {}
    state = {"project": root.name, "root": root.as_posix(), "commit": _git(root, "rev-parse", "--short", "HEAD"),
             "branch": _git(root, "rev-parse", "--abbrev-ref", "HEAD"),
             "generated": now or datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "sections": out}
    state["attention"], state["failing"], state["optional"] = findings(out)
    state["mode"] = cfg.get("mode", "project")
    if rig_config.personal(cfg):
        from . import personal
        state["weaker"] = list(personal.WEAKER)
    state["verdict"] = FAIL if state["failing"] else ATTN if state["attention"] else OK
    return state


def findings(s: dict) -> tuple[list[str], list[str], list[str]]:
    """(what needs a look, what is broken, what is a choice or a next step), a sentence each.

    The third list is not a list of problems. It holds settings the project chose to leave
    off, steps nobody has to take, and facts that are simply true of a new or one-person
    project. A freshly bootstrapped project has several, and nothing wrong with it."""
    attn, fail, opt = [], [], []
    for name, sec in s.items():
        if "unreadable" in sec:
            fail.append(f"{name} could not be read: {sec['unreadable']}")
    for r in s["setup"].get("rows", []):
        (fail if r["state"] == FAIL else opt if r["state"] == ATTN else []).append(f"setup: {r['name']}" + (f" ({r['detail']})" if r["detail"] else ""))
    gates = s["gates"].get("level1", []) + s["gates"].get("level2", [])
    fail += [f"gate failed on its last run: {g['name']}" for g in gates if g["state"] == FAIL]
    attn += [f"gate is switched off: {g['name']} ({g['detail']})" for g in gates if g["state"] == OFF]
    attn += [f"{g['name']}: {g['detail']}" for g in gates if g["state"] == ATTN]
    attn += [f"quarantined: {q['test']} ({q['reason']}; decided by {q['by'] or 'no one named'}"
             + ("" if q["decided"] else ", and no ruling holds their words") + ")"
             for q in s["gates"].get("quarantine", []) if q["test"] not in {g["name"] for g in gates}]
    never = [g for g in s["gates"].get("level1", []) if g["state"] == UNKNOWN]
    if never:
        opt.append(f"{plural(len(never), 'commit gate')} {'has' if len(never) == 1 else 'have'} not run on this machine yet, and will at the next commit")
    wanted = bool(s["switches"].get("asked_for"))
    opt += [f"switch you can turn on: {r['name']} ({r['what']})" for r in s["switches"].get("rows", [])
            if r["state"] == OFF and not (wanted and r["name"] == "librarian.enforce")]
    attn += [f"rule due for promotion: {slug}" for slug in s["rules"].get("due", [])]
    if s["rules"].get("seeds_waiting"):
        attn.append(f"{plural(s['rules']['seeds_waiting'], 'seed waits', 'seeds wait')} for the owner's review: "
                    "rig seeds review")
    called = [d for d in s["ledgers"].get("deferrals", []) if d["status"] == settlement.CALLED]
    attn += [f"deferral called and not settled: {d['id']}" for d in called]
    attn += [f"oracle: {f['detail']}" for f in s["oracles"].get("findings", [])]
    for c in s["memory"].get("checks", []):
        (fail if c["state"] == FAIL else opt if c["state"] == OFF else attn if c["state"] == ATTN else []).append(
            f"memory health: {c['name']}" + (f" ({c.get('why') or c['lines'][0]})" if c["lines"] else ""))
    fail += [f"surface: {p}" for p in s["surface"].get("problems", [])]
    if s["switches"].get("asked_for"):
        attn += [f"chosen at bootstrap and not on yet: {x}" for x in s["switches"]["asked_for"]]
    attn += [f"{r['plan']} is not closed: its work is approved and accepted, and no log entry cites it. Until one does, the "
             f"unit is not scored and the plan goes on allowing code" for r in s.get("plans", {}).get("rows", [])
             if r["state"] == "not closed"]
    # H-29, decision 22: a session that goes on past the unit it closed is the person's choice, never a fault.
    opt += [f"a session that closed {listed(r['closed'])} has gone on for {plural(r['calls'], 'hook call')} since its last "
            "commit: the next unit starts best in a new session" for r in s.get("closed", {}).get("rows", [])
            if r.get("calls") and not r.get("fresh")]
    c = s.get("constitution", {})
    fail += [f"constitution: {p}" for p in c.get("blocking", [])]
    if c.get("state") == constitution.NONE:
        attn.append("this project has no constitution: nothing says what it will never do (rig constitution --init)")
    elif c.get("state") == constitution.DRAFT:
        attn.append("the constitution is a draft: it binds nothing until a person ratifies it (rig constitution)")
        attn += [f"constitution draft: {p}" for p in c.get("problems", [])]
    if c.get("judgment_only") and c.get("state") == constitution.RATIFIED:
        ones = c["judgment_only"]
        opt.append((f"constitution: Article {ones[0]} is a promise kept by people, with no rule or test behind it yet"
                    if len(ones) == 1 else
                    f"constitution: Articles {listed(ones)} are promises kept by people, with no rule or test behind them yet")
                   + " (the table below shows how each article is held)")
    for r in s.get("enforcers", {}).get("rows", []):
        if r["chip"] == FAIL:
            fail.append(f"leased enforcer {r['name']}: {r['state']}. {r['detail']}")
    b = s.get("bench", {})
    fail_or = [f"bench: {c} has deferrals owed and nobody who qualifies to rule on it" for c in b.get("critical", [])]
    attn += fail_or
    if b.get("shallow"):
        opt.append(f"bench: {len(b['shallow'])} of {len(b['classes'])} decision classes rest on one person or none, as they do in "
                   "any new or one-person project (rig bench)")
    attn += [f"server {r['name']}: {r['detail']}" for r in s["servers"].get("rows", []) if r["state"] == ATTN]
    for r in s.get("roles", {}).get("rows", []):
        if r["skill"] == FAIL:
            fail.append(f"role {r['role']}: its skill is stale (rig regen)")
        if r["owed"]:
            attn.append(f"role {r['role']}: merged with no ruling recorded: "
                        + ", ".join(f"#{n}" for n in r["owed"]) + f" (rig roles --record <number>)")
    return attn, fail, opt


# ------------------------------------------------------------------ rendering

CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1c2330;--mute:#5d6878;--line:#dfe3ea;--ok:#1a7f4b;--okbg:#e4f4ea;
--attn:#96600a;--attnbg:#fdf1d8;--fail:#b3261e;--failbg:#fbe4e2;--off:#566173;--offbg:#e8ebf0;--accent:#2f5bd0}
@media(prefers-color-scheme:dark){:root{--bg:#12161d;--card:#1a2029;--ink:#e6eaf0;--mute:#9aa6b8;--line:#2b3441;
--ok:#63d394;--okbg:#153324;--attn:#f0c060;--attnbg:#3a2d10;--fail:#ff8f86;--failbg:#40191a;--off:#a7b2c2;--offbg:#28303c;--accent:#8fb0ff}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:1180px;margin:0 auto;padding:28px 20px 60px}h1{font-size:24px;margin:0}h2{font-size:17px;margin:34px 0 10px}
.sub{color:var(--mute);font-size:13px;margin-top:4px}code{font:13px ui-monospace,Consolas,monospace}
.chip{display:inline-block;padding:1px 9px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap;border:1px solid transparent}
.ok{color:var(--ok);background:var(--okbg)}.attention{color:var(--attn);background:var(--attnbg)}
.failing{color:var(--fail);background:var(--failbg)}.off,.not-measured{color:var(--off);background:var(--offbg)}
.verdict{margin:18px 0 0;padding:16px 18px;border-radius:10px;border:1px solid var(--line);background:var(--card)}
.verdict b{font-size:18px}.verdict ul{margin:8px 0 0;padding-left:20px}.verdict li{margin:2px 0}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-top:16px}
.tile{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
.tile .n{font-size:26px;font-weight:650;line-height:1.2}.tile .l{color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.05em}
.tile .d{font-size:13px;color:var(--mute)}
.lanes{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:10px}
@media(max-width:900px){.lanes{grid-template-columns:1fr}}
.lane{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
.lane h3{margin:0 0 8px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--accent)}
.comp{border-top:1px solid var(--line);padding:7px 0}.comp:first-of-type{border-top:0}
.comp .t{display:flex;justify-content:space-between;gap:6px;align-items:baseline}.comp .s{font-size:12px;color:var(--mute)}td .s{color:var(--mute)}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:4px 14px;overflow-x:auto}
table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:7px 8px;border-top:1px solid var(--line);vertical-align:top;font-size:14px}
tr:first-child th{border-top:0;color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.05em;font-weight:600}
.empty{color:var(--mute);padding:10px 0}.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px}
footer{margin-top:36px;color:var(--mute);font-size:12px}
"""
WORD = {OK: "OK", ATTN: "Attention", FAIL: "Failing", OFF: "Off", UNKNOWN: "Not measured"}
MARK = {OK: "✓", ATTN: "!", FAIL: "✗", OFF: "–", UNKNOWN: "?"}
E = html.escape


def chip(state: str, text: str | None = None) -> str:
    return f'<span class="chip {state.replace(" ", "-")}">{MARK[state]} {E(text or WORD[state])}</span>'


def table(head: list[str], rows: list[list[str]], empty: str) -> str:
    if not rows:
        return f'<div class="card"><div class="empty">{E(empty)}</div></div>'
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return '<div class="card"><table><tr>' + "".join(f"<th>{E(h)}</th>" for h in head) + "</tr>" + body + "</table></div>"


def section(title: str, sec: dict, body) -> str:
    if "unreadable" in sec:
        return (f"<h2>{E(title)}</h2><div class=\"card\"><div class=\"empty\">{chip(FAIL, 'Could not be read')} "
                f"{E(sec['unreadable'])}</div></div>")
    return f"<h2>{E(title)}</h2>" + body(sec)


def tally(d: dict) -> str:
    return ", ".join(f"{E(str(k))} {v}" for k, v in d.items()) or "none"


def render(st: dict) -> str:
    s = st["sections"]
    g1, g2 = s["gates"].get("level1", []), s["gates"].get("level2", [])
    count = lambda rows, state: sum(1 for r in rows if r["state"] == state)   # noqa: E731
    deferrals = s["ledgers"].get("deferrals")
    card = s["scorecard"].get("latest")
    mem = s["memory"].get("checks")
    mem_state = None if mem is None else FAIL if count(mem, FAIL) else ATTN if count(mem, ATTN) else OK

    def tile(label, n, detail=""):
        return f'<div class="tile"><div class="l">{E(label)}</div><div class="n">{n}</div><div class="d">{detail}</div></div>'

    na = chip(UNKNOWN)
    tiles = [
        tile("Commit gates", f"{len(g1) - count(g1, OFF)} on" if "level1" in s["gates"] else na,
             f"{count(g1, OK)} passed last run, {count(g1, FAIL)} failed, {count(g1, UNKNOWN)} not run, {count(g1, OFF)} off"),
        tile("Rules", s["rules"].get("total", na),
             f"{len(s['rules'].get('due', []))} due for promotion" if "total" in s["rules"] else ""),
        tile("Open deferrals", len(deferrals) if deferrals is not None else na,
             f"each plan takes up to {s['ledgers'].get('pickup_max')} on its own files" if deferrals is not None else ""),
        tile("Oracle findings", len(s["oracles"]["findings"]) if "findings" in s["oracles"] else na, "records that disagree"),
        tile("Memory health", chip(mem_state) if mem_state else na, f"{len(mem or [])} checks"),
        tile("Last adherence", f"{card['adherence']['k']}/{card['adherence']['n']}" if card else chip(UNKNOWN, "No scorecard yet"),
             E(f"{card['date']} {card['title']}") if card else "scored when a unit of work closes"),
    ]

    issues = "".join(f"<li>{chip(FAIL)} {E(x)}</li>" for x in st["failing"]) + \
             "".join(f"<li>{chip(ATTN)} {E(x)}</li>" for x in st["attention"])
    choices = "".join(f"<li>{chip(OFF, 'Optional')} {E(x)}</li>" for x in st["optional"])
    if choices:
        issues += (f'</ul><div class="sub" style="margin-top:10px">Choices and next steps. None of these is a fault, and '
                   f'none has to be done:</div><ul>{choices}')
    if st.get("mode") == "personal":
        issues += ('</ul><div class="sub" style="margin-top:10px">Personal mode: this harness is yours, in this clone '
                   'only, and nothing of it is committed. What that costs:</div><ul>'
                   + "".join(f"<li>{chip(ATTN, 'Personal')} {E(x)}</li>" for x in st.get("weaker", [])))
    headline = {OK: "The rig is working.", ATTN: f"The rig is working. {plural(len(st['attention']), 'thing needs', 'things need')} a look.",
                FAIL: f"The rig is not fully working: {plural(len(st['failing']), 'problem')}."}[st["verdict"]]

    def comps(sec):
        lanes = ""
        for name, _ in STAGES:
            items = sec["stages"][name]
            inner = "".join(
                f'<div class="comp" title="{E(c["file"])}"><div class="t"><b>{E(c["name"])}</b>{chip(c["state"], c.get("word"))}</div>'
                f'<div class="s">{E(str(c["role"]))} &middot; {E(str(c["block"]))}</div><div class="s">{E(c["summary"])}</div></div>'
                for c in items) or '<div class="empty">nothing fires here</div>'
            lanes += f'<div class="lane"><h3>{name}</h3>{inner}</div>'
        od = table(["Tool", "Role", "What it does"],
                   [[f"<code>{E(c['name'])}</code>", E(str(c["role"])), E(c["summary"])] for c in sec["on_demand"]], "none")
        return f'<div class="lanes">{lanes}</div><h2>Run on demand</h2>{od}'

    def gates(sec):
        def rows(gs):
            return [[f"<code>{E(g['name'])}</code>", chip(g["state"]), E(g["when"]),
                     E(f"{g['seconds']}s" if g.get("seconds") is not None else ""), E(g["detail"])] for g in gs]
        return ("<div class=\"sub\">Level 1 runs on every commit. Level 2 runs on a release commit.</div>"
                + table(["Level 1 gate", "Last run", "When (UTC)", "Took", "Detail"], rows(sec["level1"]), "no gates in the manifest")
                + ("<div class=\"sub\">Passed means the last run on this machine passed.</div>" if sec["level1"] else "")
                + "<div style=\"height:10px\"></div>"
                + table(["Level 2 run", "Last run", "When (UTC)", "Took", "Detail"], rows(sec["level2"]), "no release runs configured")
                + ("<div style=\"height:10px\"></div>" + table(
                    ["Quarantined test", "Reason", "Decided by", "Ruling"],
                    [[f"<code>{E(q['test'])}</code>", E(q["reason"]), E(q["by"]),
                      E(q["ruling"]) if q["decided"] else chip(FAIL, "no ruling holds their words")]
                     for q in sec.get("quarantine", [])], "")
                   if sec.get("quarantine") else ""))

    def rules(sec):
        def whose(r):
            if r.get("source") == "overlay":
                return (f"the seed's text ({E(r['seed'])}), and the project's strikes and rulings in its overlay "
                        f"<code>{E(r['overlay'])}</code>")
            return f"the seed's ({E(r['seed'])})" if r.get("source") == "seed" else "the project's own"

        struck = table(["Rule", "Strikes", "State", "Whose text"],
                       [[f"<code>{E(r['rule'])}</code>", str(r["strikes"]), E(r["state"]), whose(r)] for r in sec["struck"]],
                       "no rule has a recorded strike yet")
        facts = table(["", ""], [["By source", tally(sec.get("by_source") or {})],
                                 ["By origin", tally(sec["by_origin"])], ["By transfer scope", tally(sec["by_transfer"])],
                                 ["By enforcement", tally(sec["by_enforcement"])],
                                 [f"Due for promotion (threshold {sec['threshold']} strikes)",
                                  ", ".join(f"<code>{E(x)}</code>" for x in sec["due"]) or "none"],
                                 ["Seeds waiting for review", (f"{sec.get('seeds_waiting')}: <code>rig seeds review</code>"
                                                               if sec.get("seeds_waiting") else "none")]], "")
        declined = table(["Declined seed", "Reason", "Date", "By"],
                         [[f"<code>{E(d['key'])}</code>", E(d["reason"]), E(d["at"]), E(d["by"])]
                          for d in sec.get("seeds_declined") or []], "")
        return (f'<div class="cols"><div>{facts}</div><div>{struck}</div></div>'
                + (f"<h2>Declined seeds (not in force; kept as imported)</h2>{declined}" if sec.get("seeds_declined") else ""))

    def ledgers(sec):
        d = table(["Id", "Status", "Declared", "Age", "Category", "Blocked by", "Evidence"],
                  [[f"<code>{E(r['id'])}</code>", chip(ATTN if r["status"] == settlement.CALLED else OFF, r["status"]),
                    E(str(r["declared"] or "")), E(f"{r['age_days']}d" if r["age_days"] is not None else ""), E(r["cat"]),
                    E(r["blocked_by"]), E(r["evidence"])] for r in sec["deferrals"]], "The deferral ledger is empty: nothing is owed.")
        i = table(["Id", "Idea", "Recorded"], [[f"<code>{E(r['id'])}</code>", E(r["title"]), E(str(r["declared"]))]
                                               for r in sec["ideas"]], "No roadmap ideas recorded.")
        return d + '<h2>Roadmap ledger (ideas, never scored)</h2>' + i

    def bench_html(sec):
        word = {bench.DEEP: OK, bench.CONCENTRATION: ATTN, bench.CRITICAL: FAIL, bench.NONE: OFF}
        who = lambda rows: ", ".join(f"{E(b['name'])} ({b['rulings']})" for b in rows)   # noqa: E731
        classes = table(["Decision class", "Depth", "State", "Rulings", "Can rule", "Building a record", "Owed"],
                        [[f"<code>{E(c['class'])}</code>", str(c["depth"]), chip(word[c["state"]], c["state"].capitalize()),
                          str(c["rulings"]), who(c["bench"]) or "nobody yet", who(c["building"]),
                          str(c["open_deferrals"]) if c["open_deferrals"] else ""] for c in sec["classes"]], "")
        people = table(["Person", "Rulings", "Reversed on judgment", "Rate", "Overturned by the world", "On the bench for"],
                       [[E(p["name"]), str(p["rulings"]), str(p["reversed_on_judgment"]),
                         f"{p['reversal_rate']:.0%}" if p["reversal_rate"] is not None else "",
                         str(p["overturned_by_the_world"]), E(", ".join(p["on_bench_for"]) or "none yet")]
                        for p in sec["people"]], "No rulings on the record yet.")
        note = (f'<div class="sub">A person counts toward a class after {sec["qualifying_rulings"]} rulings in it. Depth one is a '
                "concentration. A low reversal rate is not proof of sound rulings: one nobody examined may hold an error "
                "nobody has found."
                + (f" {plural(sec['unattributed'], 'ruling')} could not be attributed." if sec["unattributed"] else "") + "</div>")
        return note + classes + '<div style="height:10px"></div>' + people

    simple = lambda head, key, cells, empty: (lambda sec: table(head, [cells(r) for r in sec[key]], empty))   # noqa: E731
    def constitution_html(sec):
        word = {constitution.NONE: (ATTN, "None written"), constitution.DRAFT: (ATTN, "Draft, not ratified"),
                constitution.RATIFIED: (OK, "Ratified"), constitution.CHANGED: (FAIL, "Changed since ratified")}[sec["state"]]
        who = (f" by {E(', '.join(sec['signers']))}" if sec["signers"] else "") + \
              (f" &middot; quorum {sec['quorum']}" if sec["quorum"] > 1 else "")
        head = f'<div class="sub">{chip(*word)}{who} &middot; <code>{E(sec["path"])}</code>. It ranks above every rule and every instruction given in a session. <b>Enforced</b>: a gate, a test or an enforced rule refuses a breach. <b>Written rule</b>: agents read the rule and are expected to follow it; nothing stops a breach. <b>Kept by people</b>: a promise with no rule or check behind it yet. To strengthen an article, add a rule or a test and name it in the article.</div>'
        def held(h):
            kind, _, ref = h.partition(":")
            if kind == "judgment":                    # a promise people keep reads as a sentence, not as code
                return f'<span class="s">People: {E(ref[:1].upper() + ref[1:])}</span>'
            return f'{E(kind.capitalize())} <code>{E(ref)}</code>'
        rows = [[f"Article&nbsp;{a['n']}", E(a["title"]), "<br>".join(held(h) for h in a["held"]) or chip(FAIL, "Nothing"),
                 {constitution.ENFORCED: chip(OK, "Enforced"), constitution.WRITTEN: chip(OFF, "Written rule"),
                  constitution.PEOPLE: chip(OFF, "Kept by people")}[a["strength"]]] for a in sec["articles"]]
        probs = "".join(f'<div class="sub">{chip(FAIL if sec["state"] != constitution.DRAFT else ATTN, "Problem")} {E(p)}</div>'
                        for p in sec["problems"])
        return head + probs + table(["", "Article", "What holds it", ""], rows,
                                    "A constitution is the short list of things the project holds whatever a task says. "
                                    "Start one: rig constitution --init")

    body = "".join([
        section("Constitution", s["constitution"], constitution_html),
        section("Where each component fires", s["components"], comps),
        section("Gates", s["gates"], gates),
        section("Enforcement switches", s["switches"], simple(
            ["Switch", "State", "When on"], "rows",
            lambda r: [f"<code>{E(r['name'])}</code>", chip(r["state"], str(r["value"])), E(r["what"])], "")),
        section("Plans", s["plans"], simple(
            ["Open plan", "State", "Detail"], "rows",
            lambda r: [f"<code>{E(r['plan'])}</code>", chip(r["chip"], r["state"].capitalize()), E(r["detail"])],
            "No plan is open." + ("" if s["plans"].get("enforce") else " Plans are not required in this project."))),
        section("Sessions that closed a unit", s.get("closed", {"rows": []}), lambda sec: table(
            ["Agent", "Closed", "When (UTC)", "Hook calls since its last commit", "Largest context", "Compactions"],
            [[E(r["agent"]), "<br>".join(f"<code>{E(p)}</code>" for p in r["closed"]), E(r["closed_at"]),
              str(r["calls"]) + (", in a new context" if r["fresh"] else ""),
              f"{r['peak']} tokens" if r.get("peak") is not None else "",
              str(r["compactions"]) if r.get("compactions") is not None else ""] for r in sec.get("rows", [])],
            f"The local session log could not be read ({sec['unread']}), so the sessions that closed a unit here are "
            "not known." if sec.get("unread") else "No session on this machine has closed a unit.")),
        section("Rules", s["rules"], rules),
        section("Deferral ledger (work owed)", s["ledgers"], ledgers),
        section("Oracle findings", s["oracles"], simple(
            ["Oracle", "Triage", "What disagrees"], "findings",
            lambda r: [E(r["oracle"]), E(r["triage"]), E(r["detail"])], "No two records disagree.")),
        section("Memory health", s["memory"], simple(
            ["Check", "State", "Notes"], "checks",
            lambda r: [E(r["name"]), chip(r["state"]), "<br>".join(E(x) for x in r["lines"])], "")),
        section("Setup on this machine", s["setup"], simple(
            ["Check", "State", "Detail"], "rows", lambda r: [E(r["name"]), chip(r["state"]), E(r["detail"])], "")),
        section("Declared surface", s["surface"], lambda sec: table(
            ["Difference from the declared surface"], [[E(p)] for p in sec["problems"]],
            "The harness's files match the declared surface.")),
        '<div class="cols"><div>',
        section("Servers", s["servers"], simple(
            ["Server", "State", "Tools", "Detail"], "rows",
            lambda r: [f"<code>{E(r['name'])}</code>", chip(r["state"]), str(r["tools"]), E(r["detail"])], "No servers configured.")),
        "</div><div>",
        section("Agents", s["agents"], simple(
            ["Agent", "State", "Detail"], "rows", lambda r: [E(r["name"]), chip(r["state"], "Installed" if r["state"] == OK else "Not installed"),
                                                             E(r["detail"])], "")),
        "</div></div>",
        section("Leased enforcers", s["enforcers"], simple(
            ["Enforcer", "Authority", "State", "May judge", "Class", "Delegated by", "Detail"], "rows",
            lambda r: [f"<code>{E(r['name'])}</code>", E(r["authority"]), chip(r["chip"], r["state"].capitalize()), E(r["scope"]),
                       E(r["class"]), E(f"{r['delegated_by']} {r['delegated_at']}"), E(r["detail"])],
            "No gate is leased from an outside authority. rig enforcers says how to lease one.")),
        section("Bench: who can rule on what", s["bench"], bench_html),
        section("Roles", s.get("roles", {"rows": []}), lambda sec: table(
            ["Role", "Holders", "Paths", "Skill", "Recent rulings", "Merged with no ruling (30 days)"],
            [[E(r["role"]), E(", ".join(r["holders"]) or "none"), "<br>".join(f"<code>{E(p)}</code>" for p in r["paths"])
              or "none (reads, never rules)", chip(r["skill"], "Current" if r["skill"] == OK else "Stale"),
              "<br>".join(E(f"{x['at']} {x['by']}" + (f" #{x['pr']}" if x["pr"] else "")) for x in r["rulings"])
              or "none recorded",
              E(r["owed_note"]) if r["owed"] is None else ", ".join(f"#{n}" for n in r["owed"]) or "none"]
             for r in sec.get("rows", [])], sec.get("note") or "No roles are declared.")),
        section("What each model cost in judgment", s.get("models", {"rows": []}), lambda sec: table(
            ["Model, window and units", "Adherence", "Drift caught", "Rework", "Human decisions", "Tokens (last)"],
            [[E(text) + (" " + chip(ATTN, "Too few to compare") if name == "model" and r["few"] else "")
              # Dollars, shown only where a tier 3 run reported them, go with the tokens.
              + ("".join(f"<br>{E(n)}: {E(t)}" for n, t in r["figures"][6:]) if name == "tokens" else "")
              for name, text in r["figures"][:6]]
             for r in sec.get("rows", [])],
            "No model is on the record yet. A commit made through the hooks adds a line for each session that worked on "
            "it (rig sessions), and a scored unit names the models of its commits. rig story draws them over time.")),
        section("Recent changes", s["changes"], simple(
            ["Date", "Change", "Log"], "rows", lambda r: [E(str(r["date"])), E(r["title"]), E(r["log"])], "No entries yet.")),
    ])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rig status: {E(st['project'])}</title>{mark.icon_link()}<style>{CSS}{mark.HEAD_CSS}</style></head><body><main>
<div class="rig-head">{mark.inline()}<h1>Rig status: {E(st['project'])}</h1></div>
<div class="sub">{E(st['branch'] or 'no branch')} at <code>{E(st['commit'] or 'no commit')}</code> &middot; generated {E(st['generated'])} UTC &middot; this clone, this machine</div>
<div class="verdict">{chip(st['verdict'])} <b>{E(headline)}</b>{f'<ul>{issues}</ul>' if issues else ''}</div>
<div class="tiles">{''.join(tiles)}</div>
{body}
<footer>Generated by <code>rig status</code>. This page reads the harness's records and runs nothing.
Gate results come from this machine's run log; a gate that has not run here shows as not measured.</footer>
</main></body></html>
"""


def summary(st: dict) -> str:
    """The same verdict for a terminal: one line per fact, no colour needed."""
    s = st["sections"]
    g1 = s["gates"].get("level1", [])
    n = lambda state: sum(1 for g in g1 if g["state"] == state)   # noqa: E731
    card = s["scorecard"].get("latest")
    out = [f"rig status: {WORD[st['verdict']].lower()}"
           + (f" ({len(st['failing'])} failing, {plural(len(st['attention']), 'needs', 'need')} a look)" if st["verdict"] != OK else ""),
           f"  project     {st['project']}  {st['branch'] or 'no branch'} @ {st['commit'] or 'no commit'}"]
    if st.get("mode") == "personal":
        out.append("  mode        personal: in this clone only, nothing committed; "
                   + "; ".join(st.get("weaker", [])))
    if "level1" in s["gates"]:
        out.append(f"  gates       {len(g1) - n(OFF)} on: {n(OK)} passed last run, {n(FAIL)} failed, {n(UNKNOWN)} not run here, {n(OFF)} off")
    if "total" in s["rules"]:
        out.append(f"  rules       {s['rules']['total']}, {len(s['rules']['due'])} due for promotion")
    if "deferrals" in s["ledgers"]:
        out.append(f"  deferrals   {len(s['ledgers']['deferrals'])} open, {plural(len(s['ledgers']['ideas']), 'roadmap idea')}")
    if "findings" in s["oracles"]:
        out.append(f"  oracles     {plural(len(s['oracles']['findings']), 'finding')}")
    if "checks" in s["memory"]:
        worst = FAIL if any(c["state"] == FAIL for c in s["memory"]["checks"]) else \
            ATTN if any(c["state"] == ATTN for c in s["memory"]["checks"]) else OK
        out.append(f"  memory      {WORD[worst].lower()} ({len(s['memory']['checks'])} checks)")
    if "state" in s.get("constitution", {}):
        c = s["constitution"]
        out.append(f"  constitution {c['state']}" + (f", {plural(len(c['articles']), 'article')}" if c["articles"] else "")
                   + (f", ratified by {', '.join(c['signers'])}" if c["state"] == constitution.RATIFIED else ""))
    if "classes" in s.get("bench", {}):
        b = s["bench"]
        out.append(f"  bench       {len(b['classes']) - len(b['shallow'])} of {len(b['classes'])} decision classes have two or more "
                   f"people who can rule; {len(b['people'])} with rulings on the record")
    if s.get("plans", {}).get("rows"):
        ps = s["plans"]["rows"]
        out.append(f"  plans       {len(ps)} open: " + ", ".join(f"{sum(1 for r in ps if r['state'] == k)} {k}"
                                                               for k in ("awaiting approval", "in progress", "not closed")
                                                               if any(r["state"] == k for r in ps)))
    closed = s.get("closed", {})
    if closed.get("unread"):
        out.append(f"  sessions    the local session log could not be read ({closed['unread']})")
    elif closed.get("rows"):
        on = sum(1 for r in closed["rows"] if r.get("calls") and not r.get("fresh"))
        out.append(f"  sessions    {plural(len(closed['rows']), 'session')} here closed a unit; {on} went on in the same "
                   "context since")
    out.append(f"  adherence   {card['adherence']['k']}/{card['adherence']['n']} ({card['title']})" if card
               else "  adherence   not measured: no unit of work has been scored yet")
    for r in s.get("models", {}).get("rows", []):              # H-26: a row per model, every figure with its count
        out.append("  model       " + "; ".join(text if name == "model" else f"{name}: {text}" for name, text in r["figures"]))
    out += [f"  FAILING     {x}" for x in st["failing"]] + [f"  look at     {x}" for x in st["attention"]]
    if st["optional"]:
        out += ["  optional    choices and next steps; none is a fault:"] + [f"              - {x}" for x in st["optional"]]
    return "\n".join(out)


def write(root: Path, cfg: dict, out: Path | None = None, now: str | None = None) -> tuple[Path, dict]:
    state = collect(root, cfg, now)
    path = out or (root / cfg["paths"]["run_log"]).parent / PAGE_NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render(state), encoding="utf-8", newline="\n")
    return path, state


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig status", description=__doc__.split("\n\n")[0])
    ap.add_argument("--open", action="store_true", help="open the page in the default browser")
    ap.add_argument("--no-open", action="store_true", help="write the page and print its path")
    ap.add_argument("--json", action="store_true", help="print the facts as JSON and write nothing")
    ap.add_argument("--out", help="where to write the page (default: the reports folder)")
    a = ap.parse_args(argv)
    root, cfg = rig_config.load()
    if a.json:
        print(json.dumps(collect(root, cfg), indent=2))
        return 0
    path, state = write(root, cfg, Path(a.out).resolve() if a.out else None)
    print(summary(state))
    print(f"\npage: {path}")
    if a.open and not a.no_open:
        try:
            opened = webbrowser.open(path.as_uri())
        except Exception:
            opened = False
        if not opened:
            print("could not open a browser here: open the page above in a browser or in your editor's preview")
    return 0


if __name__ == "__main__":
    sys.exit(main())
