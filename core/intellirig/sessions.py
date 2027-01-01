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
    boundary          `asked`: the times the guard put a new plan to the person because the session had already
                      closed a unit; `written`: how many of those plans exist when the line is written (H-29)

Nothing is guessed. The model is read from what the agent recorded: for Claude Code its transcript's assistant
entries, each call counted once by its message id (the transcript repeats one call over several entries), then the
model the session start named, then `unknown`. For Codex it is read from the usage records of the session's own
file, each response counted once, then from the hook calls, which each name the model (H-41, Amendment 2). Cursor
names it on every hook call. A field the agent did not report is left out of the line, never written as zero, and no
dollar figure is computed: the code holds no price list and no list of model names. Claude Code does not document its
transcript's format and Codex says its own may change, so each field is read only when present.

A line holds no prompt, no tool content, no path, no transcript path and no session id or hash, and names no
person. The store's bin under the classification template is `institution`: the project's record of how its work
was done (spec/self-evaluation.md).

The lines written into the ledger are dropped from the local log. One marker per session stays there, holding the
time it was last written, so its next line starts where this one ended.

The marker is also where "this session closed a unit" is kept (H-29, decisions 7 and 8), since a ledger line names
no session. A commit closes a unit when a log it stages cites a plan the log as committed does not. The marker of
each session that worked since the previous commit then holds `closed`, the plans' file names, and `closed_at`,
and every marker holds `peak` and `compactions` once a line of its session held them. A later write carries the
four forward. A window in which the session's context started anew (a `SessionStart` whose source is `clear` or
`startup`) starts them anew as well, from what the window holds after that start. The marker stays in the local
log; no ledger line holds any of it.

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
# A compaction is a row the guard wrote when one had completed (`PostCompact`), or a `PreCompact` row left in a
# clone's log from before 0.23.0. The guard writes one of the two, so none is counted twice (H-29, Amendment 1).
COMPACTED = ("PostCompact", "PreCompact")
NO_RULE = "(none)"                      # a refusal the guard gave without a rule: a halt
SOURCES = ("transcript", "session-start", "hook", UNKNOWN)
TRANSCRIPT_AGENT = "claude-code"        # the agent a log row with no agent's name belongs to
CODEX = "codex"
# A ledger token field, and the name Claude Code's transcript gives it under `message.usage`.
TOKENS = {"input": "input_tokens", "output": "output_tokens", "cache_read": "cache_read_input_tokens",
          "cache_write": "cache_creation_input_tokens"}
CONTEXT = ("input", "cache_read", "cache_write")
REQUIRED = ("from", "to", "parent", "agent", "agent_version", "models", "model_source", "calls", "refusals", "asks",
            "gate_failures")
OPTIONAL = ("start_model", "context_peak", "compactions", "effort", "boundary")
BOUNDARY = ("asked", "written")         # the two counts of a line's `boundary`, and no other name (H-29, decision 21)
FRESH = ("clear", "startup")            # a SessionStart of these sources begins a new context: what it held is gone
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


def codex_calls(path: Path) -> tuple[list[dict], str | None]:
    """(each model response a Codex session's file records, once: {at, model, usage, version, id, turn}; the version
    of Codex that started the session). Nothing, and no version, when the file cannot be read.

    Codex writes one `token_usage_record` for each response (H-41, Amendment 2). A record of another thread is one
    a forked session copied from its parent, and is left out. Codex counts the tokens read from and written to the
    cache inside its input; here they are counted apart, as the ledger holds them. The file also holds the
    conversation and account ids: nothing is taken from it but what is named here."""
    try:
        f = path.open(encoding="utf-8", errors="replace")
    except OSError:
        return [], None
    calls: list[dict] = []
    meta: dict | None = None
    with f:
        for line in f:
            if '"token_usage_record"' not in line and (meta is not None or '"session_meta"' not in line):
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            body = row.get("payload") if isinstance(row, dict) else None
            if not isinstance(body, dict):
                continue
            if row.get("type") == "session_meta" and meta is None:
                meta = body
            at = moment(row.get("timestamp"))
            if row.get("type") != "token_usage_record" or at is None:
                continue
            model, usage = body.get("model"), body.get("usage") if isinstance(body.get("usage"), dict) else {}
            count = {k: v for k, v in usage.items() if isinstance(v, int) and not isinstance(v, bool) and v >= 0}
            read, wrote = count.get("cached_input_tokens"), count.get("cache_write_input_tokens")
            ours = {"cache_read_input_tokens": read, "cache_creation_input_tokens": wrote,
                    "output_tokens": count.get("output_tokens")}
            if "input_tokens" in count:
                ours["input_tokens"] = max(count["input_tokens"] - (read or 0) - (wrote or 0), 0)
            calls.append({"at": at, "model": model if isinstance(model, str) and model else UNKNOWN,
                          "usage": {k: v for k, v in ours.items() if v is not None}, "version": None,
                          "id": body.get("response_id"), "turn": body.get("turn_id"), "thread": body.get("thread_id")})
    version, own = (meta or {}).get("cli_version"), (meta or {}).get("id")
    version = version if isinstance(version, str) and version else None
    seen, out = set(), []
    for call in calls:
        thread = call.pop("thread")
        if (own and thread and thread != own) or (call["id"] and call["id"] in seen) or not _tokens(call["usage"]):
            continue
        seen.add(call["id"])
        if not _empty(call["usage"]):
            out.append({**call, "version": version})
    return out, version


def codex_window(rows: list[dict], start: datetime, end: datetime, opened: bool) -> tuple[list[dict], str | None]:
    """(the responses of a Codex session that fall in a line's window, the version). The files are those its log rows
    name: a subagent's calls name its own.

    Codex has no hook here at a session's start, so the first logged call comes just after the response that asked for
    it. A window with no earlier line therefore opens with the turn of that response, not with the call."""
    calls, version, seen = [], None, set()
    for where in dict.fromkeys(str(r["transcript"]) for r in rows if r.get("transcript")):
        found, said = codex_calls(Path(where))
        version = version or said
        calls += [c for c in found if not (c["id"] and c["id"] in seen)]
        seen |= {c["id"] for c in found}
    calls.sort(key=lambda c: c["at"])
    turn = None
    if opened:                                          # the log's times are whole seconds, the file's are not
        before = [c for c in calls if c["at"] < start + timedelta(seconds=1)]
        turn = before[-1]["turn"] if before else None
    inside = [c for c in calls if c["at"] <= end and (
        (start <= c["at"] or (turn is not None and c["turn"] == turn)) if opened else start < c["at"])]
    return inside, version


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
    return _line(root, cfg, agent, marker, rows, at, parent)[0]


def _line(root: Path, cfg: dict, agent: str, marker: dict | None, rows: list[dict], at: str,
          parent: str | None) -> tuple[dict, list[dict]]:
    """(the ledger line, the model calls of the agent's own record that fall in its window)."""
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
    inside: list[dict] = []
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
    elif agent == CODEX:
        inside, version = codex_window(rows, start, end, opened)
        if inside:
            models, peak, _ = models_from(inside)
            source = "transcript"
    if agent != TRANSCRIPT_AGENT and not models:
        named = Counter(str(r["model"]) if r.get("model") else UNKNOWN for r in judged)
        if any(r.get("model") for r in judged):
            models, source = {name: {"calls": n} for name, n in sorted(named.items())}, "hook"
        version = version or next((str(r["agent_version"]) for r in reversed(rows) if r.get("agent_version")), None)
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
    compactions = Counter(str(r.get("trigger") or UNKNOWN) for r in rows if r.get("event") in COMPACTED)
    if compactions:
        line["compactions"] = dict(sorted(compactions.items()))
    effort = Counter(str(r["effort"]) for r in rows if r.get("effort"))
    if effort:
        line["effort"] = dict(sorted(effort.items()))
    # H-29, decision 21: the guard names the plan it asked about on its log row. The line holds two counts and no
    # path: how often a person was asked, and how many of the plans asked about are there now.
    asked = [r["plan"] for r in judged if r["decision"] == "ask" and isinstance(r.get("plan"), str) and r["plan"]]
    if asked:
        line["boundary"] = {"asked": len(asked), "written": sum((root / p).is_file() for p in sorted(set(asked)))}
    return line, inside


# ------------------------------------------------------------------ a session that closed a unit (H-29)

def closed_by_commit(root: Path, cfg: dict) -> list[str]:
    """The plans the commit being made closes, by file name: those a log cites as staged and not as committed
    (H-29, decision 7), which is the commit the plan gate takes as closing them. A commit that stages no log, or a
    log with no new citation, closes none. Nor does one in personal mode, where no log is committed and the staged
    log and the committed one are the same file (decision 10)."""
    if rig_config.personal(cfg):
        return []
    from . import plan_gate
    new = plan_gate.cited_plans(root, cfg, "") - plan_gate.cited_plans(root, cfg, "HEAD")
    return sorted({Path(p).name for p in new})


def closing_note(closed: list[str]) -> str:
    """The one line `rig gates` prints at a commit that closes a unit (H-29, decision 9). It is said, never
    enforced."""
    plans = ", ".join(closed)
    return (f"rig gates: this commit closes {plans}. The next unit starts best in a new session: the plan, the "
            "change log and the memory index hold what it needs. `rig status` shows what this session has carried")


def _carried(last: dict | None) -> dict:
    """What a session's last marker held of the four, each only in the form a write gives it."""
    last = last or {}
    out: dict = {}
    names = last.get("closed")
    if isinstance(names, list) and names and all(isinstance(n, str) for n in names) and isinstance(last.get("closed_at"), str):
        out.update({"closed": list(names), "closed_at": last["closed_at"]})
    for key in ("peak", "compactions"):
        if _count(last.get(key)):
            out[key] = last[key]
    return out


def closed_here(root: Path) -> list[dict]:
    """The sessions of this machine's local log whose marker says they closed a unit (H-29, decision 22), oldest
    first: the agent, the plans and when, what the marker carried, and the hook calls the guard judged since that
    marker. `fresh` says a cleared or new context has started since, so the context that closed the unit is gone and
    `calls` counts the new one's. No log: none. A log that is there and cannot be read raises OSError, or ValueError
    when its bytes are not text."""
    log = log_path(root)
    if not log.exists():
        return []
    held: dict[tuple[str, str], dict] = {}
    for row in rows_of(log.read_text(encoding="utf-8")):
        key = (str(row.get("agent") or TRANSCRIPT_AGENT), str(row.get("session") or ""))
        one = held.setdefault(key, {"marker": None, "calls": 0, "fresh": False})
        if row.get("event") == WRITTEN:
            one.update({"marker": row, "calls": 0, "fresh": False})
        elif row.get("event") == "SessionStart" and row.get("source") in FRESH:
            one.update({"calls": 0, "fresh": True})
        elif row.get("decision"):
            one["calls"] += 1
    out = []
    for (agent, _), one in held.items():
        carried = _carried(one["marker"])
        if "closed" in carried:
            out.append({"agent": agent, "closed": carried["closed"], "closed_at": carried["closed_at"],
                        "calls": one["calls"], "fresh": one["fresh"], "peak": carried.get("peak"),
                        "compactions": carried.get("compactions")})
    return sorted(out, key=lambda r: (r["closed_at"], r["agent"]))


def marker_for(session: str, agent: str, at: str, line: dict, calls: list[dict], rows: list[dict],
               last: dict | None, closed: list[str] | None) -> dict:
    """The marker a write leaves for a session: when it was written, and what the session has closed and carried
    (H-29, decision 8). `closed` is what this commit closes; `last` is the session's marker before this write."""
    marker = {"at": at, "session": session, "agent": agent, "event": WRITTEN}
    if line.get("start_model"):
        marker["model"] = line["start_model"]
    anew = [i for i, r in enumerate(rows) if r.get("event") == "SessionStart" and r.get("source") in FRESH]
    if not anew:
        held = _carried(last)
        peak = line.get("context_peak")
        compacted = sum(line["compactions"].values()) if "compactions" in line else None
    else:
        # The context that closed a unit is gone, and so is what it carried: only what follows the start counts.
        held = {}
        since = moment(rows[anew[-1]].get("at"))
        peak = models_from([c for c in calls if since is None or c["at"] >= since])[1]
        compacted = sum(r.get("event") in COMPACTED for r in rows[anew[-1]:]) or None
    if closed:
        names = held.get("closed") or []
        held.update({"closed": names + [n for n in closed if n not in names], "closed_at": at})
    if peak is not None:
        held["peak"] = max(peak, held.get("peak", peak))
    if compacted is not None:
        held["compactions"] = held.get("compactions", 0) + compacted
    marker.update(held)
    return marker


# ------------------------------------------------------------------ the write, at commit time

def write(root: Path, cfg: dict, at: str | None = None, closed: list[str] | None = None) -> list[dict]:
    """Turn the local log's lines into ledger lines, one per session, append them, and drop them from the log.
    Returns the lines written. `at` is the time of the write (now), which closes every window. `closed` names the
    plans the commit being made closes: each session that gets a line has them put on its marker."""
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
        line, calls = _line(root, cfg, agent, held["marker"], held["rows"], at, parent)
        lines.append(line)
        markers.append(marker_for(session, agent, at, line, calls, held["rows"], held["marker"], closed))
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


def at_commit(root: Path, cfg: dict, closed: list[str] | None = None) -> tuple[list[dict], bool]:
    """What the commit hook does: write the ledger and put it into the commit being made. Only in a commit hook;
    in personal mode the ledger is the member's own and git does not see it. `closed` names the plans this commit
    closes (`closed_by_commit`). Returns (lines, staged)."""
    from . import test_runs
    if not test_runs.in_commit_hook():
        return [], False
    lines = write(root, cfg, closed=closed)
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
        if "boundary" in line:
            held = line["boundary"]
            if not isinstance(held, dict):
                say("`boundary` is not a count for each name")
                continue
            for key in sorted(set(held) - set(BOUNDARY)):
                say(f"`boundary` holds `{key}`, which is not one of {', '.join(BOUNDARY)} (a line holds no plan's name)")
            if not all(_count(v) for v in held.values()):
                say("`boundary` is not a count for each name")
    return problems


def _count(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def describe(line: dict) -> str:
    models = ", ".join(f"{name} ({(entry or {}).get('calls', 0)} calls)" for name, entry in (line.get("models") or {}).items())
    refused = sum((line.get("refusals") or {}).values())
    compacted = sum((line.get("compactions") or {}).values())
    asked = line["boundary"] if isinstance(line.get("boundary"), dict) else {}
    return (f"{line.get('from')} to {line.get('to')}: {line.get('agent')} {line.get('agent_version')}, {models} "
            f"[{line.get('model_source')}]; {line.get('calls')} tool calls, {refused} refused, {line.get('asks')} asked, "
            f"{line.get('gate_failures')} gate failures"
            + (f", {compacted} compactions" if "compactions" in line else "")
            + (f", largest context {line['context_peak']} tokens" if "context_peak" in line else "")
            + (f", asked {asked.get('asked', 0)} time(s) at a new plan after closing a unit ({asked.get('written', 0)} "
               "written)" if asked else "")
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
