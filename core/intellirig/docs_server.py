# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The librarian as MCP query tools.

Start it by path, so any agent can register it without setting an environment:

    python -m intellirig.docs_server <repo>

It follows the MCP lifecycle contract (spec/mcp-lifecycle.md): its own code is
current, then check_freshness with a canary, then rebuild, then queries, each
reply carrying the store's generation.

It imports the build and query functions from `librarian` and never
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

from . import config as rig_config, librarian as lb
from .mcp_lifecycle import SourceGuard
from .mcp_server import StdioServer, ToolError, schema

RIG = {
    "scope": "harness", "block": "librarian", "role": "mcp-server", "fires": ["plan", "edit", "on-demand"],
    "reads": ["docs", "topics", "rulings", "probes", "rules"], "writes": ["doc-catalog"],
    "summary": "MCP: the documentation as query tools, one authority per topic",
}

NAME = "rig-docs"
DISCOVER = """rig-docs: the project's documentation, classified, with one authority per topic.

Classes: living (current truth) | record (true as of its as_of date, never
updated) | generated (built by a tool) | template.

Lifecycle: check_freshness, then query. Queries refresh a stale store themselves.
A reply that starts with "refused" means this server's code changed on disk:
restart it. Do not continue on a text search instead.

The rules of the room
  - One authority per topic. ask returns it. If two documents disagree, the
    one that is not the authority is history or a defect: see conflicts.
  - Runtime state comes from PROBES, never from prose. ask returns the probe
    command, the latest snapshot and its age.
  - A record is history: cite it WITH its as_of date, never as current truth.
  - A document you write or edit carries a `librarian:` block in its
    frontmatter, and the catalogue is regenerated in the same commit.

When to use each tool
  ask             what is X, where is X documented: one authoritative answer
  read_doc        the full text of one corpus document, after ask or locate named it
  locate          ranked documents for free text
  authority       who answers a topic
  conflicts       what is contradictory now, and what a ruling settled
  check_freshness the store against the documents, with a canary
  rebuild         regenerate the stored catalogue
"""

TOOLS = [
    {"name": "discover", "description": "READ THIS FIRST. The corpus, the classes, the lifecycle "
     "(check_freshness, then query), and when to use each tool.", "inputSchema": schema()},
    {"name": "check_freshness", "description": "Rebuilds the catalogue in memory and compares it with the "
     "stored one. Returns status fresh|stale|broken, the generation, and a canary: the most-linked "
     "document read back through the query path, and every doc authority resolved. A broken canary "
     "means an empty result proves nothing.", "inputSchema": schema()},
    {"name": "rebuild", "description": "Regenerates the stored catalogue from the documents. Queries "
     "refresh a stale store themselves, so this is rarely needed.", "inputSchema": schema()},
    {"name": "ask", "description": "ONE authoritative answer for a topic or question. A document "
     "authority answers with its opening; a code authority names the file to read; a probe authority "
     "answers with the probe command, the latest snapshot and its age. A question about lessons or "
     "gotchas is bridged to the rules. With no registered topic, the closest documents are listed.",
     "inputSchema": schema({"question": {"type": "string"}}, ("question",))},
    {"name": "locate", "description": "Ranked document cards for free text: score, class, path, as_of, "
     "title. Records rank below living documents on a tie.",
     "inputSchema": schema({"text": {"type": "string"}}, ("text",))},
    {"name": "authority", "description": "The authority pointer for a topic: its kind (doc, code or "
     "probe), its reference and its aliases. An unknown topic lists the registered ones.",
     "inputSchema": schema({"topic": {"type": "string"}}, ("topic",))},
    {"name": "read_doc", "description": "The full text of one corpus document by repository path. The "
     "first line states its class, and for a record the date it was true.",
     "inputSchema": schema({"path": {"type": "string"}}, ("path",))},
    {"name": "conflicts", "description": "Open contradictions: a topic with two authorities, an "
     "authority that does not exist or is a record, a claim for an unregistered topic, a broken link "
     "in a living document. Items a recorded ruling settled are listed with the ruling.",
     "inputSchema": schema()},
]


class DocsServer:
    def __init__(self, start: Path | None = None):
        self.root, self.cfg = rig_config.load(start or project_start())
        self.guard = SourceGuard([Path(__file__).resolve().parent])
        self.store = self.root / self.cfg["paths"]["doc_catalog"]

    # ------------------------------------------------------------- lifecycle

    @staticmethod
    def generation(text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]

    def canary(self, cat: dict) -> dict:
        """Self-calibrating: the most-linked document must read back through
        the query path, and every document or code authority must exist."""
        if not cat["cards"]:
            return {"ok": True, "reason": "the corpus is empty"}
        top = max(cat["cards"], key=lambda c: (c["inbound"], c["path"]))
        try:
            reads = bool(self.read_doc(cat, top["path"]))
        except ToolError:
            reads = False
        try:
            topics = lb.load_topics(self.root, self.cfg)
        except lb.LibrarianError as e:
            return {"ok": False, "reason": str(e)}
        if lb.topic_problems(topics):
            return {"ok": False, "reason": lb.topic_problems(topics)[0]}
        dangling = sorted(t for t, v in topics.items() if v["authority"]["kind"] in ("doc", "code")
                          and not (self.root / str(v["authority"]["ref"]).partition("#")[0]).is_file())
        first = sorted(topics)[0] if topics else None
        resolves = first is None or (lb.resolve_topic(topics, first) or (None,))[0] == first
        return {"ok": reads and resolves and not dangling, "probe": top["path"], "inbound": top["inbound"],
                "reads_back": reads, "topics": len(topics), "first_topic_resolves": resolves,
                "dangling_authorities": dangling}

    def freshness(self) -> tuple[dict, dict | None, str | None]:
        """(report, fresh catalogue, fresh text). The catalogue is None when the server must not serve."""
        code = self.guard.reason()
        if code:
            return ({"status": "broken", "generation": "code-stale", "drift": [code],
                     "canary": {"ok": False, "reason": "server code outdated"}}, None, None)
        cat = lb.build(self.root, self.cfg)
        text = lb.to_text(cat)
        have = lb.stored(self.root, self.cfg)
        canary = self.canary(cat)
        drift = [] if have == text else ["the stored catalogue is missing" if have is None
                                         else "the stored catalogue differs from a fresh build"]
        status = "broken" if not canary["ok"] else "stale" if drift else "fresh"
        return ({"status": status, "generation": self.generation(text), "drift": drift,
                 "canary": canary, "stats": cat["stats"]}, cat, text)

    def ensure_fresh(self) -> tuple[dict, str]:
        report, cat, text = self.freshness()
        if cat is None:
            raise ToolError(f"refused: {report['drift'][0]}")
        if report["status"] == "broken":
            raise ToolError(f"refused: the canary is broken ({report['canary']}); an answer from this "
                            "store would prove nothing")
        refreshed = report["status"] == "stale"
        if refreshed:
            lb.write(self.root, self.cfg, cat)
        return cat, (f"[{NAME} gen={report['generation']} store=fresh"
                     f"{' refreshed=true' if refreshed else ''}]\n")

    # ---------------------------------------------------------------- queries

    def read_doc(self, cat: dict, path: str) -> str:
        rel = path.replace("\\", "/").removeprefix("./")
        card = next((c for c in cat["cards"] if c["path"] == rel), None)
        if card is None:                                  # only catalogued paths: no traversal
            raise ToolError(f"{rel!r} is not in the documentation corpus; use locate")
        head = f"[{card['class'] or 'unclassified'}"
        if card["class"] == "record":
            head += f", true as of {card['as_of'] or 'an unstated date'}: history, not current truth"
        if card["superseded_by"]:
            head += f"; superseded by {card['superseded_by']}"
        return head + "]\n" + (self.root / rel).read_text(encoding="utf-8", errors="replace")

    # --------------------------------------------------------------- dispatch

    def dispatch(self, name: str, args: dict) -> str:
        if name == "discover":
            return DISCOVER
        if name == "check_freshness":
            return json.dumps(self.freshness()[0], indent=1)
        if name == "rebuild":
            report, cat, _ = self.freshness()
            if cat is None:
                raise ToolError(f"refused: {report['drift'][0]}")
            lb.write(self.root, self.cfg, cat)
            return f"wrote {self.store.relative_to(self.root).as_posix()}\ngeneration={report['generation']}"
        cat, head = self.ensure_fresh()
        try:
            if name == "ask":
                q = str(args.get("question") or "").strip()
                if not q:
                    raise ToolError("ask needs a question")
                return head + lb.ask(self.root, self.cfg, q, cat)
            if name == "locate":
                return head + lb.locate(cat, str(args.get("text") or ""))
            if name == "authority":
                return head + lb.authority(self.root, self.cfg, str(args.get("topic") or ""))
            if name == "read_doc":
                return head + self.read_doc(cat, str(args.get("path") or ""))
            if name == "conflicts":
                return head + json.dumps(lb.conflicts(self.root, self.cfg, cat), indent=1)
        except lb.LibrarianError as e:
            raise ToolError(str(e)) from e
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
        server = DocsServer()
    except rig_config.ConfigError as e:
        print(f"{NAME}: {e}", file=sys.stderr)
        return 1
    StdioServer(NAME, "0.1.0", TOOLS, server.dispatch).serve()
    return 0


if __name__ == "__main__":
    sys.exit(main())
