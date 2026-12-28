# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The causal grammar: how cause -> effect edges are written into the change
record as data, and the single parser every consumer uses.

Edges are authored inline, in the records a project already writes (change-log
entries, commit messages, rules), never in a separate ledger. Parallel
recording paths drift silently. Prose stays the source of truth, the
annotations live inside it, and any graph is a build product regenerated from
it.

The grammar, in full
--------------------
1. Trigger annotation. One bracket of space-separated key:value tokens, placed
   after **Trigger:** (or on the title line for planned work):

     **Trigger:** [cause:incident from:D-12-1 pattern:fallback-defeats-null] prose ...

     cause:    required; one of the configured cause classes
     from:     comma list of deferral IDs this work grew out of
     resolves: comma list of deferral IDs this work closes
     pattern:  comma list of rule names this occurrence matches. This is the
               strike counter that drives the judgment compiler.
     files:    comma list of repo paths implicated
     plan:     repo path of the plan this change carried out. Citing a plan is
               what closes it.
     plus any token the project lists in config `grammar.required_tokens`
     (for example `audit:` or `runbook:`), whose value is a repo path or the
     literal `waived` with the reason in prose. A duty that leaves no artifact
     is indistinguishable from one that was skipped; a required token makes
     the artifact part of the entry.

2. Deferral IDs. Each deferred item starts with a stable ID and names the
   constraint that makes it "not yet":

     **Deferred:** [D-12-1 blocked_by:soak=7d cat:fix_tested files:src/x.py] ...

   The slug is the work-unit number or a compact date; IDs are never reused or
   renumbered. A deferral is an IOU, and the constraint is what has to move
   before it can be called. `blocked_by` is a closed vocabulary in two scopes:
   external constraints bind every builder at once (the owner scans the world
   for them); internal ones are the repository's own (it can notify itself).
   `cat:` says what kind of work it is, which decides who may settle it.

   The same annotation bracket is honoured in a commit message, on a line of
   its own. A bracket quoted mid-sentence is prose, not data.

3. That is the whole grammar. Anything it cannot express stays prose.
"""
from __future__ import annotations

import re
from pathlib import Path

RIG = {
    "scope": "harness", "block": "causality", "role": "library",
    "reads": ["change-log"],
    "summary": "the one parser of the causal annotation grammar: cause, pattern, deferrals, blocked_by",
}

WAIVED = "waived"
SOAK_REF = re.compile(r"^\d+d$")

# [D-<slug>-<n> ...]. The slug class includes '-' and the match is greedy, so
# the trailing -<n> is always the LAST hyphen group: D-H-3-5 is slug H-3, n 5.
# A narrower class silently drops every ID whose slug contains a hyphen.
#
# Only blocked_by, cat, files and role are tokens (role: the roles a deferral
# waits on, H-25 decision 3). A loose key:value group would read a prose
# bracket that merely quotes an ID as a declaration.
DEFER_ID = re.compile(r"\[D-([A-Za-z0-9.-]+)-(\d+)((?:\s+(?:blocked_by|cat|files|role):[^\s\]]+)*)\s*\]")
_DEFER_TOKEN = re.compile(r"\b(blocked_by|cat|files|role):([^\s\]]+)")

# The annotation bracket must contain "cause:" so markdown links never match.
ANNOT_BLOCK = re.compile(r"\[([^\[\]]*\bcause:[^\[\]]*)\]")
_LIST_KEYS = ("from", "resolves", "pattern", "files", "overturns")
# `overturns:` reverses an earlier ruling: a deferral, a plan's approval, or a
# rule's ruling (`rule:<name>`). `because:` says which kind of reversal it is.
BECAUSE = ("judgment", "world")
# Always understood, required only when a project lists it in required_tokens.
# `plan:` names the plan a change carried out; citing it is what closes the plan.
_OPTIONAL_KEYS = ("plan",)
_DEFERRED_MARK = re.compile(r"\*\*Deferred[^:]{0,50}:\*\*")
# The roadmap ledger: ideas, which are not debt. [R-<slug>-<n>] in a **Roadmap:**
# block. Nothing schedules an idea and nothing scores it; the owner picks.
ROADMAP_ID = re.compile(r"\[R-([A-Za-z0-9.-]+)-(\d+)\]")
_ROADMAP_MARK = re.compile(r"\*\*Roadmap[^:]{0,50}:\*\*")


class Grammar:
    """The grammar bound to one project's vocabularies (config `grammar`)."""

    def __init__(self, gcfg: dict):
        self.adopted: str | None = gcfg.get("adopted")
        self.cause_classes = tuple(gcfg["cause_classes"])
        self.blocked_external = tuple(gcfg["blocked_external"])
        self.blocked_internal = tuple(gcfg["blocked_internal"])
        self.blocked_kinds = self.blocked_external + self.blocked_internal
        self.blocked_scope = ({k: "external" for k in self.blocked_external}
                              | {k: "internal" for k in self.blocked_internal})
        self.blocked_needs_ref = tuple(gcfg["blocked_needs_ref"])
        self.defer_cats = tuple(gcfg["defer_cats"])
        self.defer_eligible = tuple(gcfg["defer_eligible"])
        self.required_tokens: dict[str, str] = dict(gcfg.get("required_tokens") or {})
        self.scalar_keys = tuple(dict.fromkeys((*_OPTIONAL_KEYS, *self.required_tokens)))
        keys = ["cause", "because", *_LIST_KEYS, *self.scalar_keys]
        self._token = re.compile(r"\b(" + "|".join(map(re.escape, keys)) + r"):([^\s\]]+)")

    # ---------------------------------------------------------------- parsing

    def parse_annotation(self, text: str) -> dict | None:
        """First [cause:...] bracket in text as a dict, or None."""
        m = ANNOT_BLOCK.search(text or "")
        if not m:
            return None
        out: dict = {k: [] for k in _LIST_KEYS}
        out.update({k: None for k in (*self.scalar_keys, "because")})
        for key, val in self._token.findall(m.group(1)):
            if key in _LIST_KEYS:
                out[key].extend(v for v in val.split(",") if v)
            else:
                out[key] = val
        return out if out.get("cause") else None

    def overturns_spans(self, text: str) -> list[tuple[int, int]]:
        """Where in `text` the values of the annotation's `overturns:` tokens sit, as (start, end) pairs: the one
        place a plan's path is a ruling being reversed and not a plan being named (H-39, decision 3)."""
        m = ANNOT_BLOCK.search(text or "")
        if not m:
            return []
        return [(m.start(1) + t.start(2), m.start(1) + t.end(2))
                for t in self._token.finditer(m.group(1)) if t.group(1) == "overturns"]

    @staticmethod
    def parse_deferrals(text: str) -> list[dict]:
        """Every deferral in text: {id, kind, ref, cat, files, roles}; None when absent."""
        out = []
        for slug, n, toks in DEFER_ID.findall(text or ""):
            d = {"id": f"D-{slug}-{n}", "kind": None, "ref": None, "cat": None, "files": None, "roles": None}
            for key, val in _DEFER_TOKEN.findall(toks):
                if key == "blocked_by":
                    kind, _, ref = val.partition("=")
                    d["kind"], d["ref"] = kind or None, ref or None
                elif key == "cat":
                    d["cat"] = val
                elif key == "role":
                    d["roles"] = [r for r in val.split(",") if r]
                else:
                    d["files"] = [f for f in val.split(",") if f]
            out.append(d)
        return out

    def parse_defer_ids(self, text: str) -> list[str]:
        return [d["id"] for d in self.parse_deferrals(text)]

    @staticmethod
    def parse_roadmap(text: str) -> list[str]:
        """Idea ids declared in a **Roadmap:** block."""
        m = _ROADMAP_MARK.search(text)
        if not m:
            return []
        block = _DEFERRED_MARK.split(text[m.end():])[0]
        return [f"R-{s}-{n}" for s, n in ROADMAP_ID.findall(block)]

    # --------------------------------------------------------------- checking

    def check_deferral(self, d: dict) -> list[str]:
        """Violations of the closed vocabularies for one parsed deferral."""
        kind, ref = d.get("kind"), d.get("ref")
        if kind:
            if kind not in self.blocked_kinds:
                return [f"{d['id']}: unknown blocked_by kind '{kind}' "
                        f"(one of: {', '.join(self.blocked_kinds)})"]
            if kind in self.blocked_needs_ref and not ref:
                return [f"{d['id']}: blocked_by:{kind} needs a reference (blocked_by:{kind}=<ref>)"]
            if kind == "soak" and not SOAK_REF.match(ref or ""):
                return [f"{d['id']}: blocked_by:soak reference must be a day count like 7d, got '{ref}'"]
        if d.get("cat") and d["cat"] not in self.defer_cats:
            return [f"{d['id']}: unknown cat '{d['cat']}' (one of: {', '.join(self.defer_cats)})"]
        return []

    def exists(self, repo: Path, path: str) -> bool:
        """A path exists in the repository, here or where the moves record says it went."""
        if (repo / path).exists():
            return True
        moves = getattr(self, "moves", None) or {}
        from .moves import resolve
        new = resolve(path, moves)
        return new != path and (repo / new).exists()

    def check_deferral_tags(self, d: dict, repo: Path | None = None) -> list[str]:
        """A deferral says what it is, what blocks it, and where it lives."""
        out = []
        if not d.get("kind"):
            out.append(f"{d['id']}: no blocked_by: -- name the constraint "
                       f"(one of: {', '.join(self.blocked_kinds)}); an IOU without "
                       "its constraint cannot be scheduled")
        if not d.get("cat"):
            out.append(f"{d['id']}: no cat: -- say what kind of work it is "
                       f"({', '.join(self.defer_cats)}), so later work knows whether it may take it")
        elif d["cat"] in self.defer_eligible and not d.get("files"):
            out.append(f"{d['id']}: cat:{d['cat']} is eligible for pickup but names no files: -- "
                       "without them no work on that code will ever be shown it")
        if repo is not None:
            out += [f"{d['id']}: files: {f} does not exist" for f in d.get("files") or []
                    if not self.exists(repo, f)]
        return out

    def check_entry(self, date: str, entry_text: str, known_ids: set[str],
                    known_patterns: set[str], repo: Path | None = None) -> list[str]:
        """Violations for one change-log entry. Empty list = clean.

        Only entries dated on or after `adopted` can fail on missing
        annotations; callers decide how to report legacy entries. References
        that are present are checked whatever the date.
        """
        problems: list[str] = []
        ann = self.parse_annotation(entry_text)
        enforced = bool(self.adopted) and date >= self.adopted

        if enforced:
            if ann is None:
                problems.append("no [cause:...] annotation (use [cause:planned] for roadmap work)")
            elif ann["cause"] not in self.cause_classes:
                problems.append(f"unknown cause class '{ann['cause']}' "
                                f"(one of: {', '.join(self.cause_classes)})")
            if ann:
                for token, since in self.required_tokens.items():
                    if date < since:
                        continue
                    val = ann.get(token)
                    if not val:
                        problems.append(f"no {token}: token -- point it at the artifact, or write "
                                        f"{token}:{WAIVED} with the reason in prose")
                    elif val != WAIVED and repo is not None and not self.exists(repo, val):
                        problems.append(f"{token}:{val} does not exist in the repo")
            block = re.search(_DEFERRED_MARK.pattern + r"\s*(.*)", entry_text, re.S)
            if block and not DEFER_ID.search(block.group(1)):
                problems.append("Deferred block carries no [D-...-n] IDs")
            if block:
                debt = _ROADMAP_MARK.split(block.group(1))[0]
                if ROADMAP_ID.search(debt):
                    problems.append("a [R-...] idea is declared in the Deferred block: an idea is not a debt; "
                                    "put it in a **Roadmap:** block, or declare it as a [D-...] with its constraint")
            road = _ROADMAP_MARK.search(entry_text)
            if road and DEFER_ID.search(_DEFERRED_MARK.split(entry_text[road.end():])[0]):
                problems.append("a [D-...] deferral is declared in the Roadmap block: a debt is scheduled and "
                                "scored; declare it in the **Deferred:** block")
            for d in self.parse_deferrals(entry_text):
                problems.extend(self.check_deferral(d) or self.check_deferral_tags(d, repo))

        if ann:
            for token in self.scalar_keys:
                val = ann.get(token)
                if (val and val != WAIVED and token not in self.required_tokens
                        and repo is not None and not self.exists(repo, val)):
                    problems.append(f"{token}:{val} does not exist in the repo")
            for key in ("from", "resolves"):
                problems += [f"{key}:{ref} does not resolve to any declared deferral ID"
                             for ref in ann[key] if ref not in known_ids]
            for ref in ann["overturns"]:
                known = (ref in known_ids or (ref.startswith("rule:") and ref[5:] in known_patterns)
                         or (repo is not None and "/" in ref and (repo / ref).is_file()))
                if not known:
                    problems.append(f"overturns:{ref} names no deferral, plan path or rule:<name> on the record")
            if ann["overturns"] and ann.get("because") not in BECAUSE:
                problems.append("overturns: needs because:judgment (the ruling was wrong on the evidence it had) "
                                "or because:world (it was right then, and things changed)")
            if ann.get("because") and not ann["overturns"]:
                problems.append("because: says why a ruling is overturned; it needs overturns:<what>")
            problems += [f"pattern:{pat} matches no rule" for pat in ann["pattern"]
                         if known_patterns and pat not in known_patterns]
        return problems
