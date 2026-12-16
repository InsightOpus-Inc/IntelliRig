# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The sessions ledger: which model did the work, and what the session held (H-26, decisions 3 to 7).

The session guard appends one line for every hook call to a local log, `rig/reports/sessions.local.jsonl`, which
git ignores. At each commit the commit hook (through `rig gates`) turns the lines since the previous commit into
one line per session in `rig/records/sessions.jsonl` (config `paths.sessions`) and stages it, so the record of who
did the work is committed with the work. In personal mode the ledger is the member's own file and is never staged.

A ledger line holds:

    from, to          the window it covers: from the session's previous line (or its first hook call) to this commit
    parent            the commit the new one goes on
    agent             claude-code, codex or cursor
    agent_version     as the agent gave it, else `unknown`
    models            each model's name with its calls and, when the agent reported them, its input, output,
                      cache_read and cache_write tokens
    model_source      where the names came from: `transcript`, `session-start`, `hook` or `unknown`
    start_model       the model the session started on, when the agent said
    calls             the tool calls the guard judged
    refusals          the guard's refusals, by rule
    asks              the calls the guard handed to the person
    gate_failures     the failing gate checks in the window
    context_peak      the largest context one model call carried (input, cache-read and cache-write tokens)
    compactions       the compactions, by trigger
    effort            the hook calls, by the reasoning effort they named

Nothing is guessed. The model is read from what the agent recorded: for Claude Code its transcript's assistant
entries, each call counted once by its message id (the transcript repeats one call over several entries), then the
model the session start named, then `unknown`. Codex and Cursor name the model on every hook call. A field the
agent did not report is left out of the line, never written as zero, and no dollar figure is computed: the code
holds no price list and no list of model names. Claude Code does not document its transcript's format, so each
field of it is read only when present.

A line holds no prompt, no tool content, no path, no transcript path and no session id or hash, and names no
person. The store's bin under the classification template is `institution`: the project's record of how its work
was done (spec/self-evaluation.md).

The lines written into the ledger are dropped from the local log. One marker per session stays there, holding the
time it was last written, so its next line starts where this one ended.

    rig sessions [--show]     print the ledger
    rig sessions --check      validate its lines
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "self-eval", "role": "tool", "fires": ["commit-l1", "on-demand"],
    "reads": ["sessions-log", "transcripts", "config"], "writes": ["sessions"],
    "summary": "the sessions ledger: one line per session and commit, with its models, tokens, refusals and "
               "compactions, read from what the agent recorded",
}

# The guard's local log, as the guard names it (rig_guard.sessions_log, and guard.prepare for an installed project).
LOG = "rig/reports/sessions.local.jsonl"
WRITTEN = "Written"                     # the marker a write leaves in the local log, one per session
MARKER_DAYS = 30                        # a marker older than this is dropped; the session's next line starts afresh
UNKNOWN = "unknown"
NO_RULE = "(none)"                      # a refusal the guard gave without a rule: a halt
SOURCES = ("transcript", "session-start", "hook", UNKNOWN)
TRANSCRIPT_AGENT = "claude-code"        # the one agent whose transcript this module reads
# A ledger token field, and the name Claude Code's transcript gives it under `message.usage`.
TOKENS = {"input": "input_tokens", "output": "output_tokens", "cache_read": "cache_read_input_tokens",
          "cache_write": "cache_creation_input_tokens"}
CONTEXT = ("input", "cache_read", "cache_write")
REQUIRED = ("from", "to", "parent", "agent", "agent_version", "models", "model_source", "calls", "refusals", "asks",
            "gate_failures")
OPTIONAL = ("start_model", "context_peak", "compactions", "effort")
UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def moment(value) -> datetime | None:
    """A timestamp as an aware UTC time, or None: the log's `...Z`, the transcript's `....123Z`, the checks log's
    `...+00:00`."""
    if not isinstance(value, str) or not value:
        return None
    try:
        t = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t if t.tzinfo else t.replace(tzinfo=timezone.utc)).astimezone(timezone.utc)


# ------------------------------------------------------------------ the files

def log_path(root: Path) -> Path:
    return root / LOG


def ledger_path(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["sessions"]


def rows_of(text: str) -> list[dict]:
    """The lines of a JSON-lines text that hold an object; a line that does not is passed over."""
    out = []
    for line in text.splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if isinstance(row, dict):
            out.append(row)
    return out


def read_file(path: Path) -> list[dict]:
    try:
        return rows_of(path.read_text(encoding="utf-8"))
    except OSError:
        return []


def read(root: Path, cfg: dict) -> list[dict]:
    """The ledger's lines. Every reader of the ledger reads it here."""
    return read_file(ledger_path(root, cfg))


def by_commit(root: Path, cfg: dict) -> dict[str, list[dict]]:
    """The ledger's lines by the commit that added them, oldest commit first."""
    rel = cfg["paths"]["sessions"]
    r = subprocess.run(["git", "-C", str(root), "log", "--reverse", "--format=%x00%H", "-p", "--no-color",
                        "--no-ext-diff", "--no-textconv", "--unified=0", "--", rel],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    out: dict[str, list[dict]] = {}
    if r.returncode:
        return out
    for block in r.stdout.split("\x00")[1:]:
        commit, _, diff = block.partition("\n")
        added = "\n".join(ln[1:] for ln in diff.splitlines() if ln.startswith("+") and not ln.startswith("+++"))
        out[commit.strip()] = rows_of(added)
    return out


# ------------------------------------------------------------------ what the agent recorded

def transcript_calls(path: Path) -> list[dict] | None:
    """Each model call a Claude Code transcript holds, once: {at, model, usage, version}. None when the file
    cannot be read. The transcript repeats one call over several entries (one for each block of the answer), all
    with the same message id and the same usage, so a call is known by its message id and its request id. An
    entry the agent marked as an error message, or whose usage holds no token at all, reached no model."""
    try:
        f = path.open(encoding="utf-8", errors="replace")
    except OSError:
        return None
    calls: dict[tuple, dict] = {}
    with f:
        for n, line in enumerate(f):
            if '"assistant"' not in line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if not isinstance(row, dict) or row.get("type") != "assistant" or row.get("isApiErrorMessage"):
                continue
            message = row.get("message") if isinstance(row.get("message"), dict) else {}
            model, at = message.get("model"), moment(row.get("timestamp"))
            if not (isinstance(model, str) and model) or at is None:
                continue
            usage = message.get("usage") if isinstance(message.get("usage"), dict) else None
            key = (message["id"], row.get("requestId")) if isinstance(message.get("id"), str) else ("", n)
            call = calls.get(key)
            if call is None:
                call = calls[key] = {"at": at, "model": model, "usage": None, "version": None}
            if usage is not None:
                call["usage"] = usage
            if isinstance(row.get("version"), str) and row["version"]:
                call["version"] = row["version"]
    return [c for c in calls.values() if not _empty(c["usage"])]


def _tokens(usage: dict | None) -> dict[str, int]:
    """The token counts a usage holds, under the ledger's names; a count it does not hold is absent."""
    out = {}
    for name, theirs in TOKENS.items():
        value = (usage or {}).get(theirs)
        if isinstance(value, int) and not isinstance(value, bool) and value >= 0:
            out[name] = value
    return out


def _empty(usage: dict | None) -> bool:
    counts = _tokens(usage)
    return len(counts) == len(TOKENS) and not any(counts.values())


def models_from(calls: list[dict]) -> tuple[dict, int | None, str | None]:
    """(models, the largest context one call carried, the agent's version at the last call) of these calls."""
    models: dict[str, dict] = {}
    peak, version = None, None
    for call in sorted(calls, key=lambda c: c["at"]):
        entry = models.setdefault(call["model"], {"calls": 0})
        entry["calls"] += 1
        counts = _tokens(call["usage"])
        for name, value in counts.items():
            entry[name] = entry.get(name, 0) + value
        if any(name in counts for name in CONTEXT):
            context = sum(counts.get(name, 0) for name in CONTEXT)
            peak = context if peak is None else max(peak, context)
        version = call["version"] or version
    return models, peak, version


def gate_failures(root: Path, cfg: dict, start: datetime, end: datetime) -> int:
    """The failing lines of the per-check log (written by `rig gates`) after `start` and up to `end`."""
    count = 0
    for row in read_file(root / cfg["paths"]["run_log"]):
        at = moment(row.get("ts"))
        if row.get("status") == "fail" and at is not None and start < at <= end:
            count += 1
    return count


# ------------------------------------------------------------------ one session's line

def line_for(root: Path, cfg: dict, agent: str, marker: dict | None, rows: list[dict], at: str,
             parent: str | None) -> dict:
    """The ledger line for one session's log rows since its last line. `marker` is what the last write left."""
    end = moment(at)
    first = moment(rows[0].get("at")) or end
    start = moment((marker or {}).get("at")) if marker else None
    opened = start is None                              # no earlier line: the window opens at the first hook call
    start = start or first
    judged = [r for r in rows if r.get("decision")]
    refusals: Counter = Counter()
    for r in judged:
        if r["decision"] == "deny":
            refusals.update([str(x) for x in r.get("rules") or []] or [NO_RULE])
    start_model = next((r["model"] for r in rows if r.get("event") == "SessionStart" and r.get("model")),
                       (marker or {}).get("model"))
    line: dict = {"from": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "to": at, "parent": parent, "agent": agent}
    models: dict[str, dict] = {}
    source, version, peak = UNKNOWN, None, None
    if agent == TRANSCRIPT_AGENT:
        where = next((r["transcript"] for r in reversed(rows) if r.get("transcript")), None)
        calls = transcript_calls(Path(where)) if where else None
        # A window after an earlier line starts just past that line's end. One with no earlier line opens at the
        # session's first logged hook call: what the session did before the guard logged it is not counted.
        inside = [c for c in calls or [] if (start <= c["at"] if opened else start < c["at"]) and c["at"] <= end]
        if inside:
            models, peak, version = models_from(inside)
            source = "transcript"
        elif start_model:
            models, source = {str(start_model): {"calls": len(judged)}}, "session-start"
    else:
        named = Counter(str(r["model"]) if r.get("model") else UNKNOWN for r in judged)
        if any(r.get("model") for r in judged):
            models, source = {name: {"calls": n} for name, n in sorted(named.items())}, "hook"
        version = next((str(r["agent_version"]) for r in reversed(rows) if r.get("agent_version")), None)
    if not models:
        models = {UNKNOWN: {"calls": len(judged)}}
    line.update({"agent_version": version or UNKNOWN, "models": dict(sorted(models.items())), "model_source": source})
    if start_model:
        line["start_model"] = str(start_model)
    line.update({"calls": len(judged), "refusals": dict(sorted(refusals.items())),
                 "asks": sum(r["decision"] == "ask" for r in judged),
                 "gate_failures": gate_failures(root, cfg, start, end)})
    if peak is not None:
        line["context_peak"] = peak
    compactions = Counter(str(r.get("trigger") or UNKNOWN) for r in rows if r.get("event") == "PreCompact")
    if compactions:
        line["compactions"] = dict(sorted(compactions.items()))
    effort = Counter(str(r["effort"]) for r in rows if r.get("effort"))
    if effort:
        line["effort"] = dict(sorted(effort.items()))
    return line


# ------------------------------------------------------------------ the write, at commit time

def write(root: Path, cfg: dict, at: str | None = None) -> list[dict]:
    """Turn the local log's lines into ledger lines, one per session, append them, and drop them from the log.
    Returns the lines written. `at` is the time of the write (now), which closes every window."""
    at = at or now()
    log = log_path(root)
    try:
        text = log.read_text(encoding="utf-8")
    except OSError:
        return []
    sessions: dict[tuple[str, str], dict] = {}
    for row in rows_of(text):
        key = (str(row.get("agent") or TRANSCRIPT_AGENT), str(row.get("session") or ""))
        held = sessions.setdefault(key, {"marker": None, "rows": []})
        if row.get("event") == WRITTEN:
            held["marker"] = row
        else:
            held["rows"].append(row)
    parent = _git(root, "rev-parse", "--verify", "--quiet", "HEAD") or None
    lines, markers = [], []
    cutoff = moment(at) - timedelta(days=MARKER_DAYS)
    for (agent, session), held in sorted(sessions.items(), key=lambda kv: str((kv[1]["rows"] or [{}])[0].get("at"))):
        if not held["rows"]:
            if (moment(held["marker"].get("at")) or cutoff) > cutoff:
                markers.append(held["marker"])
            continue
        line = line_for(root, cfg, agent, held["marker"], held["rows"], at, parent)
        lines.append(line)
        marker = {"at": at, "session": session, "agent": agent, "event": WRITTEN}
        if line.get("start_model"):
            marker["model"] = line["start_model"]
        markers.append(marker)
    if not lines:
        return []
    ledger = ledger_path(root, cfg)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8", newline="\n") as f:
        for line in lines:
            f.write(json.dumps(line, sort_keys=True) + "\n")
    _rewrite(log, text, markers)
    return lines


def _rewrite(log: Path, taken: str, markers: list[dict]) -> None:
    """Leave the markers in the local log, and whatever a hook call appended while the ledger was being written."""
    try:
        current = log.read_text(encoding="utf-8")
    except OSError:
        current = taken
    tail = current[len(taken):] if current.startswith(taken) else ""
    text = "".join(json.dumps(m, sort_keys=True) + "\n" for m in markers) + tail
    temp = log.with_name(log.name + ".tmp")
    try:
        temp.write_text(text, encoding="utf-8", newline="\n")
        os.replace(temp, log)
    except OSError:
        log.write_text(text, encoding="utf-8", newline="\n")      # the log was held open: write it in place
        try:
            temp.unlink()
        except OSError:
            pass


def at_commit(root: Path, cfg: dict) -> tuple[list[dict], bool]:
    """What the commit hook does: write the ledger and put it into the commit being made. Only in a commit hook;
    in personal mode the ledger is the member's own and git does not see it. Returns (lines, staged)."""
    from . import test_runs
    if not test_runs.in_commit_hook():
        return [], False
    lines = write(root, cfg)
    if not lines or rig_config.personal(cfg):
        return lines, False
    r = subprocess.run(["git", "-C", str(root), "add", "--", cfg["paths"]["sessions"]],
                       capture_output=True, stdin=subprocess.DEVNULL)
    return lines, r.returncode == 0


# ------------------------------------------------------------------ reading it back

def model_calls(lines: list[dict]) -> dict[str, int]:
    """Each model's calls over these lines."""
    out: Counter = Counter()
    for line in lines:
        for name, entry in (line.get("models") or {}).items():
            out[str(name)] += int((entry or {}).get("calls") or 0) if isinstance(entry, dict) else 0
    return dict(sorted(out.items()))


def check(lines: list[dict], raw: list[str] | None = None) -> list[str]:
    """What is wrong with these ledger lines; empty when nothing is."""
    problems = []
    if raw is not None and len([ln for ln in raw if ln.strip()]) != len(lines):
        problems.append("a line is not a JSON object")
    for i, line in enumerate(lines, 1):
        say = lambda what: problems.append(f"line {i}: {what}")          # noqa: E731
        for key in REQUIRED:
            if key not in line:
                say(f"`{key}` is missing")
        for key in sorted(set(line) - set(REQUIRED) - set(OPTIONAL)):
            say(f"`{key}` is not a field of the ledger (a line holds no prompt, path or session id)")
        for key in ("from", "to"):
            if key in line and not (isinstance(line[key], str) and UTC.match(line[key])):
                say(f"`{key}` is not a UTC time, YYYY-MM-DDTHH:MM:SSZ")
        if "model_source" in line and line["model_source"] not in SOURCES:
            say(f"`model_source` is not one of {', '.join(SOURCES)}")
        models = line.get("models")
        if "models" in line and not (isinstance(models, dict) and models):
            say("`models` names no model (a session whose model nobody reported names `unknown`)")
        for name, entry in (models if isinstance(models, dict) else {}).items():
            if not isinstance(entry, dict) or not _count(entry.get("calls")):
                say(f"model {name}: `calls` is not a count")
                continue
            for key, value in entry.items():
                if key != "calls" and (key not in TOKENS or not _count(value)):
                    say(f"model {name}: `{key}` is not a token count the ledger holds")
        for key in ("calls", "asks", "gate_failures", "context_peak"):
            if key in line and not _count(line[key]):
                say(f"`{key}` is not a count")
        for key in ("refusals", "compactions", "effort"):
            if key in line and not (isinstance(line[key], dict) and all(_count(v) for v in line[key].values())):
                say(f"`{key}` is not a count for each name")
    return problems


def _count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def describe(line: dict) -> str:
    models = ", ".join(f"{name} ({(entry or {}).get('calls', 0)} calls)" for name, entry in (line.get("models") or {}).items())
    refused = sum((line.get("refusals") or {}).values())
    compacted = sum((line.get("compactions") or {}).values())
    return (f"{line.get('from')} to {line.get('to')}: {line.get('agent')} {line.get('agent_version')}, {models} "
            f"[{line.get('model_source')}]; {line.get('calls')} tool calls, {refused} refused, {line.get('asks')} asked, "
            f"{line.get('gate_failures')} gate failures"
            + (f", {compacted} compactions" if "compactions" in line else "")
            + (f", largest context {line['context_peak']} tokens" if "context_peak" in line else "")
            + (f", on {str(line['parent'])[:12]}" if line.get("parent") else ""))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig sessions", description="Show the sessions ledger, or validate its lines.")
    ap.add_argument("--show", action="store_true", help="print the ledger (the default)")
    ap.add_argument("--check", action="store_true", help="validate the ledger's lines")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except (OSError, rig_config.ConfigError) as e:
        print(f"rig sessions: {e}")
        return 2
    rel = cfg["paths"]["sessions"]
    lines = read(root, cfg)
    if a.check:
        path = ledger_path(root, cfg)
        raw = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
        problems = check(lines, raw)
        for p in problems:
            print(f"rig sessions: {rel}: {p}")
        if not problems:
            print(f"rig sessions: {rel}: {len(lines)} line(s), each well formed")
        return 1 if problems else 0
    if not lines:
        print(f"rig sessions: {rel} holds no line yet; the commit hook writes one for each session at a commit")
        return 0
    for line in lines:
        print(describe(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
