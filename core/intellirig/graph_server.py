# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The causal graph and the rules as MCP query tools.

Start it by path, so any agent can register it without setting an environment:

    python -m intellirig.graph_server <repo>

It follows the MCP lifecycle contract (spec/mcp-lifecycle.md):

  0. its own code is current   a changed source makes every tool refuse
  1. check_freshness           fresh | stale | broken, with a canary
  2. rebuild                   cheap, so every query refreshes a stale store itself
  3. queries                   each reply carries the store's generation

It imports the build and query functions from `causal_graph` and never
reimplements them, so a query here gives the same text as the command line.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

if __package__ in (None, ""):                             # started by path, not with -m
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "intellirig"
    import intellirig                                            # noqa: F401

from . import causal_graph as cg, config as rig_config, memory, rules as rig_rules, settlement
from .mcp_lifecycle import SourceGuard
from .mcp_server import StdioServer, ToolError, schema

RIG = {
    "scope": "harness", "block": "causality", "role": "mcp-server", "fires": ["plan", "edit", "on-demand"],
    "reads": ["causal-graph", "rules", "change-log"], "writes": ["causal-graph"],
    "summary": "MCP: the causal graph and the rules as query tools",
}

NAME = "rig-graph"
DISCOVER = """rig-graph: why past changes happened, and the rules compiled from them.

Lifecycle: check_freshness, then query. Queries refresh a stale store themselves.
A reply that starts with "refused" means this server's code changed on disk:
restart it. Do not continue on a text search instead.

When to use each tool
  query_files     BEFORE editing a file: every past entry, open deferral and rule
                  that touched it. Pass every path you will touch. A path that
                  comes back "none" has no recorded history; record that too.
  rules_for_task  AFTER a plan is approved and before the first edit: the rules that
                  match the work. Describe the ACTION in verbs (what changes, what it
                  touches, what you will assert), not the feature, and pass the files.
  query_rule      one rule: metadata, strikes, related rules, the entries that struck it
  find_rules      filter rules by transfer, origin, enforcement, applies_to or text
  rule_content    the full text of one rule, after query_files or find_rules named it
  open_deferrals  work that is owed, with the constraint each one waits on
  due             the same list as a settlement schedule: which constraints have
                  moved (CALLED, with the evidence), which are waiting
  graph_stats     counts, for a quick picture of the record
  check_freshness the store against its sources, with a canary
  rebuild         regenerate the stored graph
"""

TOOLS = [
    {"name": "discover", "description": "READ THIS FIRST. What this server is, the lifecycle "
     "(check_freshness, then query), and when to use each tool.", "inputSchema": schema()},
    {"name": "check_freshness", "description": "Rebuilds the graph in memory and compares it with the "
     "stored graph. Returns status fresh|stale|broken, the generation, and a canary: the most-connected "
     "rule read back through the query path. A broken canary means an empty result proves nothing.",
     "inputSchema": schema()},
    {"name": "rebuild", "description": "Regenerates the stored graph from the change log and the rules. "
     "Queries refresh a stale store themselves, so this is rarely needed.", "inputSchema": schema()},
    {"name": "query_files", "description": "The do-not-repeat-the-mistake lookup. For each repository path: "
     "every past change-log entry, open deferral and rule that touched it, or 'none'. Run it before "
     "modifying a file, over EVERY path you will touch, and read the rules it names.",
     "inputSchema": schema({"paths": {"type": "array", "items": {"type": "string"}}}, ("paths",))},
    {"name": "rules_for_task", "description": "Rules ranked for a description of the work, over each rule's "
     "name, description, body and trigger phrases, with a boost for rules the record ties to the given "
     "files. The wording dominates: describe the action in verbs, not the feature. A high score is "
     "lexical overlap, not a judgement that the rule applies; read the rules it names.",
     "inputSchema": schema({"work": {"type": "string"}, "files": {"type": "array", "items": {"type": "string"}},
                            "limit": {"type": "integer"}}, ("work",))},
    {"name": "query_rule", "description": "One rule: description, transfer, origin, enforcement, strikes, "
     "related rules in both directions, and the entries that struck it.",
     "inputSchema": schema({"name": {"type": "string"}}, ("name",))},
    {"name": "find_rules", "description": "Filter rules. Every argument is optional and all given must "
     "match: transfer (practice|craft|ecosystem|codebase), origin (induced|ruled|adopted|contained), "
     "enforcement (prose|gate|hook|oracle|test), applies_to (a language or platform), text (searched in "
     "the name, description and body).",
     "inputSchema": schema({k: {"type": "string"} for k in
                            ("transfer", "origin", "enforcement", "applies_to", "text")})},
    {"name": "rule_content", "description": "The full text of one rule file.",
     "inputSchema": schema({"name": {"type": "string"}}, ("name",))},
    {"name": "open_deferrals", "description": "Deferrals declared and not yet resolved, each with the "
     "constraint it waits on, its scope and its category.", "inputSchema": schema()},
    {"name": "due", "description": "The settlement schedule: every open deferral's constraint evaluated "
     "now. CALLED means the constraint moved and the deferral can be settled, with the evidence and the "
     "date. Optional scope: external (scan the world for these) or internal (the repository's own).",
     "inputSchema": schema({"scope": {"type": "string", "enum": ["external", "internal"]}})},
    {"name": "graph_stats", "description": "Counts: entries with and without a cause, deferrals open and "
     "resolved, rules by enforcement, edges by kind.", "inputSchema": schema()},
]


class GraphServer:
    def __init__(self, start: Path | None = None):
        self.root, self.cfg = rig_config.load(start or project_start())
        self.guard = SourceGuard([Path(__file__).resolve().parent])
        self.store = self.root / self.cfg["paths"]["causal_graph"]
        self.rules_dirs = rig_config.rule_folders(self.root, self.cfg)

    # ------------------------------------------------------------- lifecycle

    @staticmethod
    def generation(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    def canary(self, graph: dict) -> dict:
        """Self-calibrating: the most-connected rule must resolve through the
        query path, and every file of an entry that struck it must index back."""
        rules = [k for k, n in graph["nodes"].items() if n["type"] == "rule"]
        if not graph["nodes"]:
            return {"ok": True, "reason": "the sources are empty: no rules and no entries"}
        if not rules:
            # A project set up with no seeds has entries and, until it writes one, no rule (H-17): nothing to probe.
            # Rule files on disk that the store does not hold are a broken build, counted apart from the loader.
            on_disk = [p for d in self.rules_dirs if d.dir.is_dir()
                       for p in d.dir.rglob("*.md") if p.name.lower() != "readme.md"]
            if not on_disk:
                return {"ok": True, "reason": "no rule exists yet: nothing to probe"}
            return {"ok": False, "reason": "entries exist but the store holds no rules"}
        degree = dict.fromkeys(rules, 0)
        for e in graph["edges"]:
            for k in (e["f"], e["t"]):
                if k in degree:
                    degree[k] += 1
        top = max(sorted(degree), key=degree.get)
        resolves = bool(self.query_rule(graph, top.removeprefix("rule:"), strict=False))
        struck = [graph["nodes"][e["f"]] for e in graph["edges"]
                  if e["kind"] == "occurrence_of" and e["t"] == top and e["f"] in graph["nodes"]]
        back = all(top in graph["file_index"].get(f, []) for n in struck for f in n.get("files", []))
        return {"ok": resolves and back, "probe": top.removeprefix("rule:"), "degree": degree[top],
                "resolves": resolves, "files_index_back": back}

    def freshness(self) -> tuple[dict, dict | None, str | None]:
        """(report, fresh graph, fresh text). The graph is None when the server must not serve."""
        code = self.guard.reason()
        if code:
            return ({"status": "broken", "generation": "code-stale", "drift": [code],
                     "canary": {"ok": False, "reason": "server code outdated"}}, None, None)
        graph = cg.build(self.root, self.cfg)
        text = cg.to_text(graph)
        stored = self.store.read_text(encoding="utf-8") if self.store.exists() else None
        canary = self.canary(graph)
        drift = [] if stored == text else ["the stored graph is missing" if stored is None
                                           else "the stored graph differs from a fresh build"]
        status = "broken" if not canary["ok"] else "stale" if drift else "fresh"
        return ({"status": status, "generation": self.generation(text), "drift": drift,
                 "canary": canary}, graph, text)

    def ensure_fresh(self) -> tuple[dict, str]:
        """The graph to serve, and the header every reply carries."""
        report, graph, text = self.freshness()
        if graph is None:
            raise ToolError(f"refused: {report['drift'][0]}")
        if report["status"] == "broken":
            raise ToolError(f"refused: the canary is broken ({report['canary']}); an answer from this "
                            "store would prove nothing")
        refreshed = report["status"] == "stale"
        if refreshed:
            self.store.parent.mkdir(parents=True, exist_ok=True)
            self.store.write_text(text, encoding="utf-8")
        head = (f"[{NAME} gen={report['generation']} store=fresh"
                f"{' refreshed=true' if refreshed else ''}]\n")
        return cg.with_commits(graph, self.root, self.cfg), head

    # ---------------------------------------------------------------- queries

    def query_rule(self, graph: dict, name: str, strict: bool = True) -> str:
        key = f"rule:{name.removeprefix('rule:')}"
        n = graph["nodes"].get(key)
        if n is None:
            if strict:
                raise ToolError(f"no rule named {name}; use find_rules")
            return ""
        out = [f"{key.removeprefix('rule:')}: {n['description']}",
               f"  transfer {n['transfer']} | origin {n['origin']} | enforcement {n['enforcement']} | "
               f"{len(n['strikes'])} strikes" + (f" ({', '.join(n['strikes'])})" if n["strikes"] else "")]
        if n.get("seed"):
            out.append(f"  seed {n['seed']}" + (", with the project's overlay (its strikes and rulings)"
                                                 if n.get("source") == "overlay" else ", as published"))
        for e in graph["edges"]:
            if e["f"] == key and e["kind"].startswith("relates:"):
                out.append(f"  {e['kind'].removeprefix('relates:')} -> {e['t'].removeprefix('rule:')}")
            elif e["t"] == key and e["kind"].startswith("relates:"):
                out.append(f"  {e['kind'].removeprefix('relates:')} <- {e['f'].removeprefix('rule:')}")
            elif e["t"] == key and e["kind"] == "occurrence_of":
                src = graph["nodes"].get(e["f"], {})
                out.append(f"  struck by {src.get('date', '?')} {src.get('title', e['f'])}")
        return "\n".join(out)

    def find_rules(self, args: dict) -> str:
        files = rig_rules.load_all(self.rules_dirs)
        text = str(args.get("text") or "").lower()
        hits = []
        for path in rig_rules.files(self.rules_dirs) if text else []:
            if path.stem in files and text in path.read_text(encoding="utf-8").lower():
                hits.append(path.stem)
        out = []
        for slug, m in sorted(files.items()):
            if args.get("transfer") and m.get("transfer") != args["transfer"]:
                continue
            if args.get("origin") and m.get("origin") != args["origin"]:
                continue
            if args.get("enforcement") and (m.get("enforcement") or {}).get("kind") != args["enforcement"]:
                continue
            if args.get("applies_to") and args["applies_to"].lower() not in \
                    [str(a).lower() for a in (m.get("applies_to") or [])]:
                continue
            if text and slug not in hits and text not in slug.lower():
                continue
            out.append(f"{slug}: {m.get('description', '')}")
        return "\n".join(out + [f"{len(out)} of {len(files)} rules match"])

    def rule_content(self, name: str) -> str:
        rule = rig_rules.load(self.rules_dirs, everything=True).get(name) if name else None
        if not rule or "/" in name or "\\" in name or name.startswith("."):
            raise ToolError(f"no rule named {name}; use find_rules")
        if rule["source"] == "own":
            return rule["text"]
        (seed_file, *overlay), (seed_path, *overlay_path) = rule["files"], rule["paths"]
        out = (f"<!-- the seed's text: {rule['seed']}, {seed_file}; never edited in this project -->\n"
               + seed_path.read_text(encoding="utf-8"))
        if overlay:
            out += (f"\n<!-- the project's overlay: {overlay[0]}; its strikes, rulings and additions -->\n"
                    + overlay_path[0].read_text(encoding="utf-8"))
        return out

    @staticmethod
    def stats(graph: dict) -> str:
        n = list(graph["nodes"].values())
        entries = [x for x in n if x["type"] == "entry"]
        deferrals = [x for x in n if x["type"] == "deferral"]
        rules = [x for x in n if x["type"] == "rule"]
        by_enf: dict[str, int] = {}
        for r in rules:
            by_enf[str(r["enforcement"])] = by_enf.get(str(r["enforcement"]), 0) + 1
        by_kind: dict[str, int] = {}
        for e in graph["edges"]:
            by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1
        return json.dumps({
            "entries": {"total": len(entries), "with_cause": sum(1 for e in entries if e["cause"])},
            "commits_with_annotation": sum(1 for x in n if x["type"] == "commit"),
            "deferrals": {"open": sum(1 for d in deferrals if d["open"]),
                          "resolved": sum(1 for d in deferrals if not d["open"])},
            "rules": {"total": len(rules), "by_enforcement": dict(sorted(by_enf.items())),
                      "with_strikes": sum(1 for r in rules if r["strikes"])},
            "edges": dict(sorted(by_kind.items())), "files_indexed": len(graph["file_index"]),
        }, indent=1)

    # --------------------------------------------------------------- dispatch

    def dispatch(self, name: str, args: dict) -> str:
        if name == "discover":
            return DISCOVER
        if name == "check_freshness":
            return json.dumps(self.freshness()[0], indent=1)
        if name == "rebuild":
            report, graph, text = self.freshness()
            if graph is None:
                raise ToolError(f"refused: {report['drift'][0]}")
            self.store.parent.mkdir(parents=True, exist_ok=True)
            self.store.write_text(text, encoding="utf-8")
            return f"wrote {self.store.relative_to(self.root).as_posix()}\ngeneration={report['generation']}"
        graph, head = self.ensure_fresh()
        if name == "query_files":
            paths = [str(p) for p in (args.get("paths") or [])]
            if not paths:
                raise ToolError("query_files needs at least one path")
            return head + "\n".join(cg.query_files(graph, paths))
        if name == "rules_for_task":
            work = str(args.get("work") or "").strip()
            if not work:
                raise ToolError("rules_for_task needs a description of the work")
            rows = memory.for_task(self.root, self.cfg, work, [str(f) for f in args.get("files") or []],
                                   int(args.get("limit") or 8), graph)
            return head + memory.render_ranked(rows, work)
        if name == "query_rule":
            return head + self.query_rule(graph, str(args.get("name") or ""))
        if name == "find_rules":
            return head + self.find_rules(args)
        if name == "rule_content":
            return head + self.rule_content(str(args.get("name") or ""))
        if name == "open_deferrals":
            rows = cg.open_deferrals(graph)
            lines = [cg.deferral_line(did, d) for did, d in rows]
            return head + "\n".join(lines + [f"{len(rows)} open"])
        if name == "due":
            scope = args.get("scope") or None
            if scope not in (None, "external", "internal"):
                raise ToolError("scope must be external or internal")
            return head + settlement.render(settlement.due(self.root, self.cfg, scope=scope, graph=graph))
        if name == "graph_stats":
            return head + self.stats(graph)
        raise ToolError(f"unknown tool: {name}")


def project_start() -> Path:
    """Where to look for the project: the folder given as the first argument (rig join writes it into the
    server registration), else this file's own tree (the IntelliRig repository runs its source), else the
    current folder."""
    if len(sys.argv) > 1 and sys.argv[1].strip():
        return Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    if any((d / "rig.config.json").is_file() for d in (here, *here.parents)):
        return here
    return Path.cwd()


def main() -> int:
    try:
        server = GraphServer()
    except rig_config.ConfigError as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 1
    StdioServer(NAME, "0.1.0", TOOLS, server.dispatch).serve()
    return 0


if __name__ == "__main__":
    sys.exit(main())
