# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The scorecard: the harness evaluates itself, one row per unit of work.

Run by hand at the end of a unit, never on a schedule: a scheduler's failure
mode is silent. A unit is one change-log entry. Every number is derived from
artifacts already committed, read AT THE ENTRY'S COMMIT (`git show sha:path`),
never at HEAD, so a row can be reproduced later and remediation cannot erase
a miss.

Four cards per unit:

  A  adherence   did this unit follow the harness?      bits per duty
  B  health      is the harness itself working?         counts and timings
  C  learning    does the correction process work?      what was learned, and at what cost
  D  map         is the record growing into a map?      connectivity of the causal graph

A bit is true, false, or null. Null means "does not apply" or "could not be
measured here", and it never counts for or against: an unmeasured duty must
not read as a perfect one.

The one input that is not committed is the local run log. Bits and counts
taken from it are marked as observed on the scoring machine and are left out
of the row's fingerprint, so a machine without the log cannot rewrite a row.

    python -m intellirig.scorecard --unit latest            # print
    python -m intellirig.scorecard --unit latest --write    # append the row, render its record
    python -m intellirig.scorecard --all --write            # every entry since the baseline
    python -m intellirig.scorecard --trend                  # one line per unit
    python -m intellirig.scorecard --check                  # the gate: records match their rows

See spec/self-evaluation.md.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import acceptance_table as at, changelog, config as rig_config, gates as rig_gates, plan_gate, rules as rig_rules, units
from .causal_grammar import Grammar
from .compiler import Compiler

RIG = {
    "scope": "harness", "block": "self-eval", "role": "gate", "fires": ["commit-l1", "learn", "on-demand"],
    "reads": ["change-log", "causal-graph", "doc-catalog", "plans", "rules", "run-log", "commits"],
    "writes": ["scorecards"],
    "summary": "scores each unit's duties at its own commit; --check is a level-1 gate",
}

SERIES_NAME = "adherence.jsonl"
DUTY_ORDER = ("grammar", "two_strike", "plan", "gates", "generated", "librarian", "record")
OBSERVED_HERE = ("gates",)                     # duties read from the local run log
_DEFERRED = re.compile(r"\*\*Deferred[^:\n]{0,50}:\*\*\s*(.*)", re.S)


def bit(name: str, value: bool | None, evidence: str) -> dict:
    return {"bit": name, "value": value, "evidence": evidence}


# ------------------------------------------------------------------------- git

def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def at_commit(root: Path, sha: str | None, path: str) -> str | None:
    if not sha:
        return None
    r = subprocess.run(["git", "-C", str(root), "show", f"{sha}:{path}"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else None


def json_at(root: Path, sha: str | None, path: str) -> dict | None:
    text = at_commit(root, sha, path)
    try:
        return json.loads(text) if text else None
    except json.JSONDecodeError:
        return None


def parse_ts(s: str) -> datetime | None:
    """ISO 8601 with an offset or Z (Python 3.10 rejects a trailing Z)."""
    s = (s or "").strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def entry_commit(root: Path, cfg: dict, entry: dict) -> tuple[str | None, datetime | None]:
    """The commit that first added the entry's title line to the change log."""
    first = entry["text"].split("\n", 1)[0]
    out = _git(root, "log", "--reverse", "--format=%H%x09%cI", f"-S{first}", "--", cfg["paths"]["change_log"])
    line = out.splitlines()[0] if out.strip() else ""
    sha, _, ts = line.partition("\t")
    return (sha or None), parse_ts(ts)


# --------------------------------------------------------------------- context

class Scorer:
    """Everything needed to score entries of one repository."""

    def __init__(self, root: Path, cfg: dict):
        self.root, self.cfg = root, cfg
        self.grammar = Grammar(cfg["grammar"])
        self.compiler = Compiler(cfg)
        self.entries = [self._prepare(e) for e in changelog.read(root / cfg["paths"]["change_log"])]
        self.checks = self._load_checks()
        self._oracles: dict | None = None
        self._level2: dict = {}
        self._config_at: dict = {}
        self._sessions: dict | None = None

    def _prepare(self, e: dict) -> dict:
        sha, ts = entry_commit(self.root, self.cfg, e)
        files = [f.strip() for f in _git(self.root, "show", "--name-only", "--format=", sha).splitlines()
                 if f.strip()] if sha else []
        return {**e, "ann": self.grammar.parse_annotation(e["text"]), "sha": sha, "ts": ts, "files": files}

    def _load_checks(self) -> list[dict] | None:
        """Rows of the local run log, or None when this machine has none."""
        p = self.root / self.cfg["paths"]["run_log"]
        if not p.is_file():
            return None
        rows = []
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(r, dict):
                continue
            r["_ts"] = parse_ts(str(r.get("ts", "")))
            if r["_ts"]:
                rows.append(r)
        return rows

    def unit_commits(self, e: dict) -> list[str]:
        """The commits of `e`'s unit, oldest first, ending with its own. A commit whose subject names a unit
        belongs to that unit, wherever it falls in the history. One that names none belongs to the next entry:
        it counts when it falls after the nearest earlier entry's commit. A unit builds in several commits and
        closes with the one that adds its entry."""
        if not e["sha"]:
            return []
        # H-17, decision 2: a commit belongs to the unit its subject names; the window decides only for a commit
        # that names none, as every commit did before the unit check was on.
        mine = units.subject_unit(e["title"], self.cfg)
        others = {x["sha"] for x in self.entries if x["sha"] and x["sha"] != e["sha"]}
        log = [line.partition("\t") for line in _git(self.root, "log", "--format=%H%x09%s", e["sha"]).splitlines()]
        walked, unnamed, bounded = [], [], False
        for c, _, subject in log[1:]:
            if c in others:
                bounded = True          # another entry's own commit is that entry's, whatever it names
                continue
            named = units.subject_unit(subject, self.cfg)
            if named is not None and named == mine:
                walked.append(c)
            elif named is None and not bounded:
                unnamed.append(c)
        # With no earlier entry there is no window: the unnamed history before the first entry is no unit's.
        keep = set(walked) | (set(unnamed) if bounded else set())
        return [c for c, _, _ in reversed(log[1:]) if c in keep] + [e["sha"]]

    def context(self, e: dict) -> dict:
        parent = _git(self.root, "rev-parse", f"{e['sha']}^").strip() if e["sha"] else ""
        graph_path, cat_path = self.cfg["paths"]["causal_graph"], self.cfg["paths"]["doc_catalog"]
        earlier = [x["ts"] for x in self.entries if x["ts"] and e["ts"] and x["ts"] < e["ts"]]
        commits = self.unit_commits(e)
        base = _git(self.root, "rev-parse", f"{commits[0]}^").strip() if commits else ""
        unit_files = sorted({f.strip() for c in commits for f in _git(self.root, "show", "--name-only", "--format=", c)
                             .splitlines() if f.strip()})
        return {"graph": json_at(self.root, e["sha"], graph_path),
                "parent_graph": json_at(self.root, parent or None, graph_path),
                # What the unit changed, in every commit it made, against the graph before the first of them.
                "unit_files": unit_files if commits else list(e["files"]),
                "base_graph": json_at(self.root, base or None, graph_path),
                "catalog": json_at(self.root, e["sha"], cat_path),
                "parent_catalog": json_at(self.root, parent or None, cat_path),
                "prev_ts": max(earlier, default=None)}

    def rule_at(self, sha: str | None, slug: str) -> dict | None:
        """One rule's metadata as committed, or None."""
        if not sha:
            return None
        cache = self.__dict__.setdefault("_rules_at", {})
        if sha not in cache:
            cache[sha] = rig_rules.resolve(rig_rules.read_at(self.root, rig_config.rule_folders(None, self.cfg), sha),
                                           tolerant=True).rules
        rule = cache[sha].get(slug)                      # a seed rule with its overlay's data on top
        return rule["meta"] if rule else None

    # ----------------------------------------------------------- A. adherence

    def a_grammar(self, e: dict, ctx: dict) -> list[dict]:
        g, ann = self.cfg["grammar"], e["ann"]
        if not g["adopted"]:
            return [bit("cause", None, "the causal grammar is not adopted (grammar.adopted is null)")]
        if e["date"] < g["adopted"]:
            return [bit("cause", None, f"entry dated before adoption ({e['date']} < {g['adopted']})")]
        bits = [bit("cause", bool(ann and ann.get("cause") in g["cause_classes"]),
                    f"cause:{ann.get('cause')}" if ann else "no annotation")]
        # `pattern:` is expected only when a known shape applies: a rule already
        # implicates a file the unit touched, in any of its commits. Otherwise it does not apply.
        index = (ctx["base_graph"] or {}).get("file_index", {})
        implicated = sorted({n.removeprefix("rule:") for f in ctx["unit_files"] for n in index.get(f, [])
                             if n.startswith("rule:")})
        if implicated:
            tagged = bool(ann and ann["pattern"])
            bits.append(bit("pattern", tagged, f"rules implicating touched files: {', '.join(implicated[:4])}"
                            + (f"; tagged {', '.join(ann['pattern'])}" if tagged else "")))
        else:
            bits.append(bit("pattern", None, "no existing rule implicates a touched file"))
        bits.append(bit("files", bool(ann and ann["files"]),
                        f"{len(ann['files'])} path(s)" if ann and ann["files"] else "no files: token"))
        block = _DEFERRED.search(e["text"])
        if block:
            ids = self.grammar.parse_defer_ids(block.group(1))
            bits.append(bit("deferred_ids", bool(ids), f"{len(ids)} id(s)" if ids else "a Deferred block without ids"))
        else:
            bits.append(bit("deferred_ids", None, "no Deferred block"))
        for token, since in sorted(g["required_tokens"].items()):
            if e["date"] < str(since):
                bits.append(bit(token, None, f"{token}: token required from {since}"))
                continue
            val = ann.get(token) if ann else None
            ok = bool(val) and (val == "waived" or at_commit(self.root, e["sha"], val) is not None)
            bits.append(bit(token, ok, f"{token}:{val}" if val else f"no {token}: token"))
        return bits

    def a_two_strike(self, e: dict, ctx: dict) -> list[dict]:
        patterns = (e["ann"] or {}).get("pattern") or []
        if not patterns:
            return [bit("rule_compiled", None, "no pattern: tag on this entry")]
        bits = []
        for slug in patterns:
            meta = self.rule_at(e["sha"], slug)
            bits.append(bit(f"{slug}:rule_exists", meta is not None,
                            "rule file committed with the entry" if meta else "no rule file at this commit"))
            if meta is None:
                continue
            occ = self.compiler.strikes(meta)
            bits.append(bit(f"{slug}:entry_date_in_occurrences", e["date"] in occ, f"occurrences={occ}"))
            if ctx["graph"]:
                declared = sum(1 for r in meta.get("relates") or [] if isinstance(r, dict))
                built = sum(1 for x in ctx["graph"]["edges"]
                            if x["f"] == f"rule:{slug}" and x["kind"].startswith("relates:"))
                bits.append(bit(f"{slug}:edges_built", built == declared,
                                f"{built}/{declared} declared relations in the graph at {e['sha'][:7]}"))
            adopted = self.compiler.adopted
            if adopted and e["date"] >= adopted:
                state = self.compiler.promotion_state(meta)
                bits.append(bit(f"{slug}:promotion_state", state != "due", state))
        return bits

    def a_plan(self, e: dict, ctx: dict) -> list[dict]:
        plan = (e["ann"] or {}).get("plan")
        code = [f for f in ctx["unit_files"] if plan_gate.is_code(f, self.cfg)]     # every commit of the unit
        if not plan:
            if not code:
                return [bit("plan_cited", None, "no code in the unit's commits")]
            if not self.plan_in_force(e["sha"]):
                return [bit("plan_cited", None, "plans were not enforced at the commit")]
            return [bit("plan_cited", False, f"{len(code)} code file(s) committed without a plan: token")]
        text = at_commit(self.root, e["sha"], plan)
        bits = [bit("plan_cited", text is not None, plan if text is not None else f"{plan} is not in the commit")]
        if text is None:
            return bits
        rec = plan_gate.record_problems(plan_gate.approval_record(text))
        bits.append(bit("approval_recorded", not rec, "; ".join(rec) or "approved: by, at and message present"))
        missing = plan_gate.section_problems(text, self.cfg["plan"]["required_sections"])
        bits.append(bit("required_sections", not missing, "; ".join(missing) or "every required section present"))
        if at.find_table(text):
            bad = at.problems(text)
            bits.append(bit("acceptance_well_formed", not bad, "; ".join(bad[:3]) or f"{len(at.rows(text))} row(s)"))
            still = at.unsettled(text, self.cfg["plan"]["blocking_kinds"])
            bits.append(bit("acceptance_settled", not still,
                            f"unsettled at the commit: {', '.join(still[:6])}" if still else "every blocking row settled"))
        else:
            bits.append(bit("acceptance_settled", None, "the plan has no acceptance table"))
        # The pickup duty, against the deferrals that were open before the unit's first commit.
        if ctx["base_graph"]:
            eligible = plan_gate.eligible_deferrals(ctx["base_graph"], code, self.cfg)
            duty = plan_gate.pickup(text, eligible, self.cfg)
            bits.append(bit("deferrals_picked_up", duty["met"], f"owed {duty['owed']} of {len(eligible)} on its files; "
                            f"took {len(duty['taken'])}, left by the {self.cfg['owner_role']} {len(duty['left'])}")
                        if eligible else bit("deferrals_picked_up", None, "no open eligible deferral on its files"))
        else:
            bits.append(bit("deferrals_picked_up", None, "no causal graph at the parent commit"))
        return bits

    def _near(self, e: dict, labels: tuple[str, ...] | None = None) -> list[dict]:
        window = timedelta(minutes=self.cfg["scorecard"]["gate_window_minutes"])
        return [r for r in self.checks or [] if abs(r["_ts"] - e["ts"]) <= window
                and (labels is None or r.get("check") in labels)]

    def a_gates(self, e: dict, ctx: dict) -> list[dict]:
        if self.checks is None:
            return [bit("gates_ran_at_commit", None, "no run log on this machine")]
        if not e["ts"]:
            return [bit("gates_ran_at_commit", None, "the entry's commit was not found")]
        mins = self.cfg["scorecard"]["gate_window_minutes"]
        if not self.checks or e["ts"] < min(r["_ts"] for r in self.checks) - timedelta(minutes=mins):
            return [bit("gates_ran_at_commit", None, "the commit pre-dates this machine's run log")]
        runs = self._near(e)
        bits = [bit("gates_ran_at_commit", bool(runs), f"{len(runs)} gate run(s) within {mins} min of the commit")]
        runs_at, why = self.level2_at(e["sha"])
        if runs_at is None:
            bits.append(bit("release_checks_passed", None, why))
            return bits
        if not runs_at:
            bits.append(bit("release_checks_passed", None, "no level-2 runs are configured at the commit"))
            return bits
        passed = {r["check"] for r in self._near(e) if r.get("status") == "pass"}
        ok, notes = 0, []
        for run in runs_at:
            labels = [x["label"] for x in rig_gates.expand([run])]
            got = sum(1 for x in labels if x in passed)
            ok += got == len(labels)
            if len(labels) > 1:
                notes.append(f"{run['label']}: {got}/{len(labels)} shards")
        bits.append(bit("release_checks_passed", ok == len(runs_at),
                        f"{ok}/{len(runs_at)} level-2 run(s) passed within {mins} min"
                        + (f" ({'; '.join(notes)})" if notes else "")))
        return bits

    def config_at(self, sha: str | None) -> tuple[dict | None, str]:
        """(the config committed at a commit over the defaults, or None; why it is None).
        Cached: a commit's config never changes."""
        if sha in self._config_at:
            return self._config_at[sha]
        text = at_commit(self.root, sha, rig_config.CONFIG_NAME)
        if text is None:
            got: tuple = (None, "no config at the commit")
        else:
            try:
                raw = json.loads(text)
                got = (rig_config.merged(raw if isinstance(raw, dict) else {}), "")
            except (ValueError, KeyError, TypeError, rig_config.ConfigError):
                got = (None, "the config at the commit cannot be read")
        self._config_at[sha] = got
        return got

    def parent(self, sha: str | None) -> str | None:
        return (_git(self.root, "rev-parse", "--verify", "-q", f"{sha}^").strip() or None) if sha else None

    def plan_in_force(self, sha: str | None) -> bool:
        """A commit is held to the plan duty only when plans were on both in the config
        it was judged by (its parent's) and in its own: the commit that turns plans on
        was judged with them off. A commit with no config before it uses its own. A
        config that cannot be read counts as enforcing, as it does for the gates."""
        def on(c: tuple) -> bool:
            return bool(c[0]["plan"]["enforce"]) if c[0] else c[1] != "no config at the commit"
        own, before = self.config_at(sha), self.config_at(self.parent(sha))
        if own[0] is None and own[1] == "no config at the commit":
            own = (rig_config.merged({}), "")
        return on(own) and (before[1] == "no config at the commit" or on(before))

    def level2_at(self, sha: str | None) -> tuple[list[dict] | None, str]:
        """The level-2 runs in force at a commit: those in its committed config that
        were also in the config before it. A unit is held to the release checks that
        existed when it was committed, and a run added by a commit is due from the next."""
        if sha in self._level2:
            return self._level2[sha]
        own, why = self.config_at(sha)
        if own is None:
            got: tuple = (None, why)
        else:
            runs = list(own["release"]["level2"] or [])
            before = self.config_at(self.parent(sha))[0]
            if before is not None:
                had = {r.get("label") for r in before["release"]["level2"] or []}
                runs = [r for r in runs if r.get("label") in had]
            got = (runs, "")
        self._level2[sha] = got
        return got

    def level2_labels(self, sha: str | None) -> set[str]:
        runs = self.level2_at(sha)[0] or []
        return {x["label"] for x in rig_gates.expand(runs)}

    def a_generated(self, e: dict, ctx: dict) -> list[dict]:
        files, paths = set(e["files"]), self.cfg["paths"]
        bits = []
        if ctx["graph"] is None:
            bits.append(bit("graph_regenerated", None, "no causal graph at this commit"))
        else:
            bits.append(bit("graph_regenerated", paths["causal_graph"] in files, "the change log changed"))
        if ctx["catalog"] is None:
            bits.append(bit("catalog_regenerated", None, "no document catalogue at this commit"))
        else:
            cards = {c["path"] for c in ctx["catalog"]["cards"]}
            docs = sorted(files & cards)
            bits.append(bit("catalog_regenerated", paths["doc_catalog"] in files, f"{len(docs)} document(s) changed")
                        if docs else bit("catalog_regenerated", None, "no catalogued document changed"))
        return bits

    def a_librarian(self, e: dict, ctx: dict) -> list[dict]:
        if ctx["catalog"] is None:
            return [bit("docs_classified", None, "no document catalogue at this commit")]
        cards = {c["path"]: c for c in ctx["catalog"]["cards"]}
        docs = [f for f in e["files"] if f in cards]
        unclassified = [f for f in docs if not cards[f].get("class")]
        bits = [bit("docs_classified", not unclassified, f"{len(docs)} document(s) in the commit"
                    + (f"; unclassified: {', '.join(unclassified[:3])}" if unclassified else ""))]
        recs = [f for f in docs if cards[f].get("class") == "record" and cards[f].get("declared_by") == "frontmatter"]
        undated = [f for f in recs if not cards[f].get("as_of")]
        bits.append(bit("records_have_as_of", not undated, f"{len(recs)} record(s) touched") if recs
                    else bit("records_have_as_of", None, "no records touched"))
        if ctx["parent_catalog"]:
            d = ctx["catalog"]["stats"]["broken_links"] - ctx["parent_catalog"]["stats"]["broken_links"]
            bits.append(bit("broken_links_not_up", d <= 0, f"delta {d:+d}"))
        else:
            bits.append(bit("broken_links_not_up", None, "no catalogue at the parent commit"))
        return bits

    def a_record(self, e: dict, ctx: dict) -> list[dict]:
        """The documentary duties (H-18, decision 7): the audit record exists at the commit, its lookup covers
        every file the entry names, and every rule the lookup surfaced is answered. Null before `lookup_from`,
        or with `audit:waived`. A fourth, `docs_swept` (H-20, Amendment 1, item 9): the audit's documentation
        sweep, judged by the function the release check uses; null before `release.docs_sweep_from`."""
        names = ("audit_present", "lookup_complete", "rules_read_answered")
        from .release_artifacts import token
        audit = token(e, "audit")
        text = at_commit(self.root, e["sha"], audit) if audit and audit != "waived" else None
        since = self.cfg["grammar"].get("lookup_from")
        if not since or e["date"] < since:
            bits = [bit(n, None, "before grammar.lookup_from" if since else "grammar.lookup_from is not set")
                    for n in names]
        elif audit == "waived":
            bits = [bit(n, None, "audit:waived") for n in names]
        elif text is None:
            why = f"{audit} is not in the commit" if audit else "the entry cites no audit: record"
            bits = [bit("audit_present", False, why)] + [bit(n, None, "no audit record to read") for n in names[1:]]
        else:
            from . import lookup
            files = [f.replace("\\", "/") for f in (e["ann"] or {}).get("files") or []]
            found = lookup.problems(text, files)
            unanswered = [p for p in found if p.startswith("rule ")]
            gaps = [p for p in found if not p.startswith("rule ")]
            bits = [bit("audit_present", True, audit),
                    bit("lookup_complete", not gaps, "; ".join(gaps[:3]) or f"covers the {len(files)} file(s) it names"),
                    bit("rules_read_answered", None if gaps and not lookup.covered(text) else not unanswered,
                        "; ".join(unanswered[:3]) or "every rule surfaced is answered")]
        return bits + [self.docs_swept(e, audit, text)]

    def docs_swept(self, e: dict, audit: str | None, text: str | None) -> dict:
        """H-20, Amendment 1, item 9: the documentation sweep recorded in the audit at the commit, every unit."""
        from . import release_artifacts as ra
        if not ra.sweep_due(self.cfg, e):
            since = self.cfg["release"].get("docs_sweep_from")
            return bit("docs_swept", None, "before release.docs_sweep_from" if since
                       else "release.docs_sweep_from is not set")
        if audit == "waived":
            return bit("docs_swept", None, "audit:waived")
        if text is None:
            return bit("docs_swept", False, f"{audit} is not in the commit" if audit
                       else "the entry cites no audit: record")
        files = [f.replace("\\", "/") for f in (e["ann"] or {}).get("files") or []]
        raw = at_commit(self.root, e["sha"], self.cfg["paths"]["doc_catalog"])
        try:
            catalog = json.loads(raw) if raw else None
        except ValueError:
            catalog = None
        # H-28, decision 13: an undescribed file the unit removed is owed no document.
        gone = {f for f in ra.undescribed(self.cfg, files) if at_commit(self.root, e["sha"], f) is None}
        found = ra.sweep_problems(text, audit, self.cfg, files, catalog, gone=gone)
        return bit("docs_swept", not found, "; ".join(found[:2]) or "the sweep is recorded")

    def compiled_on(self, slug: str) -> str | None:
        """The date of the commit that added the rule's file, renames followed (H-18, decision 8)."""
        cache = self.__dict__.setdefault("_compiled", {})
        if slug not in cache:
            path = rig_rules.find(rig_config.rule_folders(self.root, self.cfg), slug)
            when = None
            if path is not None:
                rel = Path(path).resolve().relative_to(self.root.resolve()).as_posix() if Path(path).is_absolute() \
                    else Path(path).as_posix()
                dates = _git(self.root, "log", "--follow", "--diff-filter=A", "--format=%as", "--", rel).split()
                when = dates[-1] if dates else None
            cache[slug] = when
        return cache[slug]

    def card_a(self, e: dict, ctx: dict) -> tuple[dict, dict]:
        duties = {"grammar": self.a_grammar, "two_strike": self.a_two_strike, "plan": self.a_plan,
                  "gates": self.a_gates, "generated": self.a_generated, "librarian": self.a_librarian,
                  "record": self.a_record}
        out, K, N = {}, 0, 0
        for duty in DUTY_ORDER:
            bits = duties[duty](e, ctx)
            k = sum(1 for b in bits if b["value"] is True)
            n = sum(1 for b in bits if b["value"] is not None)
            out[duty] = {"k": k, "n": n, "bits": bits}
            K, N = K + k, N + n
        return out, {"k": K, "n": N, "ratio": round(K / N, 3) if N else None,
                     "note": "a trend line only: read the per-duty vector, never this alone"}

    # -------------------------------------------------------------- B. health

    def card_b(self, e: dict, ctx: dict) -> dict:
        here: dict = {"run_log": self.checks is not None}
        if self.checks is not None and e["ts"]:
            lo = ctx["prev_ts"] or e["ts"].replace(hour=0, minute=0, second=0)
            window = [r for r in self.checks if lo < r["_ts"] <= e["ts"]]
            fails = collections.Counter(str(r.get("check")) for r in window if r.get("status") == "fail")
            labels = self.level2_labels(e["sha"])
            secs = {lvl: sorted(float(r.get("seconds") or 0) for r in window if (r.get("check") in labels) == (lvl == 2))
                    for lvl in (1, 2)}
            here.update({
                "gate_runs_in_window": len(window), "gate_fails_by_check": dict(sorted(fails.items())),
                "gate_fail_rate": round(sum(fails.values()) / len(window), 3) if window else None,
                "median_seconds_level1": secs[1][len(secs[1]) // 2] if secs[1] else None,
                "median_seconds_level2": secs[2][len(secs[2]) // 2] if secs[2] else None})
        if self._oracles is None:
            from . import oracles                         # oracles reads the series this module writes
            self._oracles = oracles.summary(self.root, self.cfg)
        here["oracles_as_of_now"] = self._oracles
        out: dict = {"observed_here": here}
        if ctx["graph"]:
            rules = [n for n in ctx["graph"]["nodes"].values() if n["type"] == "rule"]
            t = self.compiler.threshold
            out["rules_at_threshold"] = sum(1 for n in rules if len(n["strikes"]) >= t)
            out["rules_at_threshold_still_prose"] = sum(1 for n in rules if len(n["strikes"]) >= t
                                                        and n["enforcement"] not in self.compiler.promoted_kinds)
        return out

    # ------------------------------------------------------------ C. learning

    def card_c(self, e: dict, ctx: dict) -> dict:
        sc, cause = self.cfg["scorecard"], (e["ann"] or {}).get("cause")
        channel = ("costly" if cause in sc["costly_causes"] else "cheap" if cause in sc["cheap_causes"]
                   else "other" if cause else None)
        out: dict = {"edge_hit": {"cause": cause, "channel": channel}}
        graph = ctx["graph"]
        if not graph:
            return out
        nodes = graph["nodes"]
        struck = []
        for slug in (e["ann"] or {}).get("pattern") or []:
            n = nodes.get(f"rule:{slug}")
            if n:
                compiled = self.compiled_on(slug)
                # H-28, decision 32: a strike after the check that the check refused is counted apart: nothing
                # recurred that day. Which strikes those are is the rule's own `refused` list, at this commit.
                after = [str(s)[:10] for s in n["strikes"] if compiled is not None and str(s)[:10] > compiled]
                left = [str(d)[:10] for d in n.get("refused") or []]
                refused = 0
                for s in after:
                    if s in left:
                        left.remove(s)
                        refused += 1
                struck.append({"rule": slug, "origin": n["origin"], "transfer": n["transfer"],
                               "enforcement": n["enforcement"], "strikes": len(n["strikes"]),
                               "recurrences_after_first": max(len(n["strikes"]) - 1, 0),
                               "compiled": compiled,
                               "recurrences_after_compile": None if compiled is None else len(after) - refused,
                               "refused_after_compile": None if compiled is None else refused})
        out["rules_struck"] = struck
        deferrals = {k: n for k, n in nodes.items() if n["type"] == "deferral"}
        costly = [n for n in nodes.values() if n["type"] == "entry" and n["cause"] in sc["costly_causes"]]
        came_true = []
        for did, d in sorted(deferrals.items()):
            if not d["open"] or not d["files"]:
                continue
            hit = next((c for c in sorted(costly, key=lambda c: c["date"])
                        if c["date"] > d["declared"] and set(c["files"]) & set(d["files"])), None)
            if hit:
                came_true.append({"deferral": did, "entry": f"{hit['date']} {hit['title']}"})
        out["deferrals"] = {"declared_to_date": len(deferrals),
                            "resolved_to_date": sum(1 for d in deferrals.values() if not d["open"]),
                            "open": sum(1 for d in deferrals.values() if d["open"]),
                            "came_true_as_costly_entry": came_true}
        rules = [n for n in nodes.values() if n["type"] == "rule"]
        after = {True: [], False: []}
        for n in rules:
            after[n["enforcement"] in self.compiler.promoted_kinds].append(max(len(n["strikes"]) - 1, 0))
        mean = lambda xs: round(sum(xs) / len(xs), 2) if xs else None            # noqa: E731
        out["rules_at_commit"] = {
            "rules": len(rules),
            "origin_mix": dict(sorted(collections.Counter(str(n["origin"]) for n in rules).items())),
            "enforced": len(after[True]), "prose_only": len(after[False]),
            "recurrence_after_first_enforced": mean(after[True]),
            "recurrence_after_first_prose_only": mean(after[False]),
            "note": ("Compare the two recurrence figures with care. A prose-only rule has no detector, so "
                     "its recurrences are counted only when a person records one. That figure is a floor, "
                     "and a lower number there means less looking, not better adherence."),
        }
        return out

    # ----------------------------------------------------------------- D. map

    def card_d(self, e: dict, ctx: dict) -> dict | None:
        graph = ctx["graph"]
        if not graph:
            return None
        nodes, edges = graph["nodes"], graph["edges"]
        parent = {k: k for k in nodes}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        deg: collections.Counter = collections.Counter()
        for x in edges:
            if x["f"] in nodes and x["t"] in nodes:
                deg[x["f"]] += 1
                deg[x["t"]] += 1
                parent[find(x["f"])] = find(x["t"])
        sizes = sorted(collections.Counter(find(k) for k in nodes).values(), reverse=True)
        ents = [k for k, n in nodes.items() if n["type"] == "entry"]
        rules = [k for k, n in nodes.items() if n["type"] == "rule"]
        struck = {x["t"] for x in edges if x["kind"] == "occurrence_of"}
        fi = graph["file_index"]
        prior = (ctx["parent_graph"] or {}).get("file_index", {})
        code = [f for f in e["files"] if plan_gate.is_code(f, self.cfg)]
        known = [f for f in code if f in prior]
        return {
            "nodes": len(nodes), "edges": len(edges),
            "by_type": dict(sorted(collections.Counter(n["type"] for n in nodes.values()).items())),
            "by_edge_kind": dict(sorted(collections.Counter(x["kind"] for x in edges).items())),
            "edges_per_node": round(len(edges) / len(nodes), 3) if nodes else None,
            "components": len(sizes), "singletons": sum(1 for s in sizes if s == 1),
            "giant_component_share": round(sizes[0] / len(nodes), 3) if nodes else None,
            "entries": len(ents), "entries_linked": sum(1 for k in ents if deg[k]),
            "entries_with_cause": sum(1 for k in ents if nodes[k]["cause"]),
            "rules": len(rules), "rules_struck": sum(1 for k in rules if k in struck),
            "rules_isolated": sum(1 for k in rules if not deg[k]),
            "files_indexed": len(fi),
            "files_with_2plus_entries": sum(1 for v in fi.values() if sum(1 for i in v if i.startswith("entry:")) >= 2),
            "answerability": {"code_files_in_commit": len(code), "with_prior_history": len(known),
                              "ratio": round(len(known) / len(code), 3) if code else None},
        }

    # -------------------------------------------------------------------- row

    def collect(self, e: dict) -> dict:
        ctx = self.context(e)
        A, adherence = self.card_a(e, ctx)
        row = {"unit": e["id"], "date": e["date"], "title": e["title"], "commit": e["sha"],
               "commit_ts": e["ts"].isoformat() if e["ts"] else None,
               "computed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "A": A, "adherence": adherence, "B": self.card_b(e, ctx), "C": self.card_c(e, ctx),
               "D": self.card_d(e, ctx)}
        models = self.models(e)
        if models:                      # H-26, decision 8: a unit whose commits carry no ledger line gains no field
            row["models"] = models
            if sum(calls > 0 for calls in models.values()) > 1:
                row["mixed"] = True
        row["fingerprint"] = fingerprint(row)
        return row

    def models(self, e: dict) -> dict[str, int]:
        """The models that worked on `e`'s unit, each with its calls: those of the sessions-ledger lines the
        unit's commits carry (H-26, decision 8), read through the ledger's own reader."""
        from . import sessions
        if self._sessions is None:
            self._sessions = sessions.by_commit(self.root, self.cfg)
        return sessions.model_calls([line for c in self.unit_commits(e) for line in self._sessions.get(c, [])])

    def select(self, unit: str | None, all_: bool) -> list[dict]:
        ordered = sorted(self.entries, key=lambda x: (x["date"], -x["line"]))
        if all_:
            base = self.cfg["scorecard"]["baseline"] or self.cfg["grammar"]["adopted"] or ""
            return [e for e in ordered if e["date"] >= base]
        if not ordered or not unit:
            return []
        if unit == "latest":
            return ordered[-1:]
        hits = [e for e in ordered if e["id"] == unit or e["id"].removeprefix("entry:") == unit
                or e["date"] == unit or unit.lower() in e["title"].lower()]
        return hits


def fingerprint(row: dict) -> str:
    """Over everything derived from committed artifacts. What was observed on
    the scoring machine (the run log) and when the row was computed stay out,
    so re-running --write is a no-op and a machine without the log cannot
    append a spurious row."""
    slim = {k: v for k, v in row.items() if k not in ("computed_at", "fingerprint", "adherence")}
    slim["A"] = {k: v for k, v in row["A"].items() if k not in OBSERVED_HERE}
    slim["B"] = {k: v for k, v in row["B"].items() if k != "observed_here"}
    return hashlib.sha256(json.dumps(slim, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:16]


# ---------------------------------------------------------------------- series

def out_dir(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["scorecards"]


def load_series(root: Path, cfg: dict) -> list[dict]:
    """Every row ever appended. A line that does not parse is an error: the
    series is the record, and a skipped row is a lost one."""
    p = out_dir(root, cfg) / SERIES_NAME
    if not p.is_file():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def latest_rows(rows: list[dict]) -> dict[str, dict]:
    return {r["unit"]: r for r in rows}


def row_models(row: dict) -> dict[str, int]:
    """The models that worked on a row's unit, each with its calls. A row scored before the ledger existed, or
    for a unit whose commits carry no ledger line, names no model: it reads as `unknown`, with no calls."""
    models = row.get("models")
    return dict(models) if isinstance(models, dict) and models else {"unknown": 0}


def models_text(row: dict) -> str:
    models = row_models(row)
    if "models" not in row:
        return "unknown"
    return ", ".join(f"{name} ({calls} calls)" for name, calls in models.items()) + (" (mixed)" if row.get("mixed") else "")


def append_row(root: Path, cfg: dict, row: dict) -> bool:
    """Append unless the unit's latest row has the same fingerprint. Rows are
    never rewritten: an earlier score stays on the record beside the later one."""
    last = latest_rows(load_series(root, cfg)).get(row["unit"])
    if last and last.get("fingerprint") == row["fingerprint"]:
        return False
    d = out_dir(root, cfg)
    d.mkdir(parents=True, exist_ok=True)
    with (d / SERIES_NAME).open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, sort_keys=True, ensure_ascii=False, default=str) + "\n")
    return True


def record_path(root: Path, cfg: dict, unit: str) -> Path:
    return out_dir(root, cfg) / f"{unit.removeprefix('entry:')}.md"


_MARK = {True: "yes", False: "NO", None: "n/a"}


def _cell(s) -> str:
    return str(s).replace("|", "\\|").replace("\n", " ")


def render_record(row: dict) -> str:
    a = row["adherence"]
    out = [f"# Scorecard: {row['date']} {row['title']}", "",
           "> GENERATED by `rig scorecard --write` from its row in `adherence.jsonl`. Never hand-edit.",
           "", f"- unit: `{row['unit']}`", f"- commit: `{row['commit'] or 'not found'}`",
           f"- adherence: {a['k']}/{a['n']}" + (f" ({a['ratio']})" if a["ratio"] is not None else "")
           + ". A trend line only; read the duties.", f"- fingerprint: `{row['fingerprint']}`",
           # A row scored before the sessions ledger is rendered as it was scored, with no models line.
           *([f"- models: {models_text(row)}"] if "models" in row else []), "",
           "## A. Adherence", "", "| Duty | Bit | Held | Evidence |", "|---|---|---|---|"]
    for duty in DUTY_ORDER:
        d = row["A"].get(duty)
        if d is None:
            continue                    # a row scored before this duty existed is rendered as it was scored
        for b in d["bits"]:
            out.append(f"| {duty} ({d['k']}/{d['n']}) | {_cell(b['bit'])} | {_MARK[b['value']]} | {_cell(b['evidence'])} |")
    out += ["", "The `gates` duty is read from the run log of the machine that scored this unit.", ""]
    for key, title in (("B", "B. Health"), ("C", "C. Learning loop"), ("D", "D. Map")):
        out += [f"## {title}", "", "```json", json.dumps(row[key], indent=1, sort_keys=True, ensure_ascii=False), "```", ""]
    return "\n".join(out)


def write_record(root: Path, cfg: dict, row: dict) -> Path:
    p = record_path(root, cfg, row["unit"])
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(render_record(row), encoding="utf-8", newline="\n")
    return p


_BANNER = re.compile(r"^> GENERATED by .*$", re.M)


def _content(text: str) -> str:
    """A record without its banner: the banner names the command that wrote it, which may since have been renamed."""
    return _BANNER.sub("", text, count=1)


def check(root: Path, cfg: dict) -> list[str]:
    """Every committed record matches the latest series row for its unit."""
    try:
        latest = latest_rows(load_series(root, cfg))
    except (json.JSONDecodeError, KeyError) as e:
        return [f"{cfg['paths']['scorecards']}/{SERIES_NAME} has a row that does not parse: {e}"]
    d, problems = out_dir(root, cfg), []
    rel = lambda p: p.relative_to(root).as_posix()                                 # noqa: E731
    for unit, row in latest.items():
        p = record_path(root, cfg, unit)
        if not p.is_file():
            problems.append(f"{rel(p)} is missing; run --unit {unit} --write")
        elif _content(p.read_text(encoding="utf-8")) != _content(render_record(row)):
            problems.append(f"{rel(p)} differs from its series row; run --unit {unit} --write")
    known = {record_path(root, cfg, u).name for u in latest}
    for p in sorted(d.glob("*.md")) if d.is_dir() else []:
        if p.name not in known and p.name.lower() != "readme.md":
            problems.append(f"{rel(p)} has no series row")
    return problems


def trend(rows: list[dict]) -> str:
    lines = []
    for r in sorted(latest_rows(rows).values(), key=lambda r: (r["date"], r["unit"])):
        a = r["adherence"]
        duties = " ".join(f"{d}={r['A'][d]['k']}/{r['A'][d]['n']}" for d in DUTY_ORDER
                          if d in r["A"] and r["A"][d]["n"])
        lines.append(f"{r['date']}  {a['k']:>2}/{a['n']:<2} {a['ratio'] if a['ratio'] is not None else '  -  '}  "
                     f"{duties}  {r['title'][:50]}")
    return "\n".join(lines) or "no scored units"


def print_row(row: dict) -> str:
    a = row["adherence"]
    out = [f"{row['date']} {row['title']}  [{row['unit']}]  commit {str(row['commit'])[:7]}",
           f"adherence {a['k']}/{a['n']}" + (f" = {a['ratio']}" if a["ratio"] is not None else ""),
           f"models {models_text(row)}"]
    for duty in DUTY_ORDER:
        d = row["A"].get(duty)
        if d is None:
            continue
        out.append(f"  {duty:<11} {d['k']}/{d['n']}")
        out += [f"    {_MARK[b['value']]:<3} {b['bit']}: {b['evidence']}" for b in d["bits"]]
    return "\n".join(out)


# ------------------------------------------------------------------------ main

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(prog="intellirig.scorecard", description=__doc__.splitlines()[0])
    ap.add_argument("--unit", help="'latest', an entry id, a date, or text from the title")
    for flag in ("--all", "--write", "--check", "--trend", "--json"):
        ap.add_argument(flag, action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.scorecard: {e}")
        return 1
    if rig_config.personal(cfg) and (a.trend or a.unit or a.all):
        from . import personal
        print(personal.history_note("scorecard"))
        return 0
    if a.trend:
        print(trend(load_series(root, cfg)))
        return 0
    if a.check or not (a.unit or a.all):
        problems = check(root, cfg)
        print("\n".join([f"DRIFT {p}" for p in problems] or
                        [f"scorecards current ({len(latest_rows(load_series(root, cfg)))} unit(s))"]))
        return 1 if problems else 0
    scorer = Scorer(root, cfg)
    chosen = scorer.select(a.unit, a.all)
    if not chosen:
        print(f"intellirig.scorecard: no change-log entry matches {a.unit!r}" if a.unit else "intellirig.scorecard: no entries to score")
        return 1
    if a.unit and a.unit != "latest" and len(chosen) > 1:
        print("intellirig.scorecard: more than one entry matches; use an id:\n" +
              "\n".join(f"  {e['id']}  {e['title']}" for e in chosen))
        return 1
    for e in chosen:
        row = scorer.collect(e)
        if a.write:
            appended = append_row(root, cfg, row)
            row = latest_rows(load_series(root, cfg))[row["unit"]]        # the record renders the stored row
            p = write_record(root, cfg, row)
            print(f"{'appended' if appended else 'unchanged'} {row['unit']}  -> {p.relative_to(root).as_posix()}")
        else:
            print(json.dumps(row, indent=1, sort_keys=True, default=str) if a.json else print_row(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
