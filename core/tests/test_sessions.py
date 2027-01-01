# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The sessions ledger (H-26, decisions 4 to 6): what `sessions.write` makes of the guard's local log and the
agent's transcript. Every fixture here is made up: the model names are placeholders, never a list of real ones."""
import json
import subprocess
import sys
from pathlib import Path

from intellirig import config as rig_config
from intellirig import sessions

DAY = "2026-01-05T"
AT = DAY + "10:10:00Z"
SESSION = "a1b2c3d4e5f60718"


def cfg_of(repo):
    return rig_config.load(repo)[1]


def row(time, event="PreToolUse", session=SESSION, agent="claude-code", **more):
    return {"at": DAY + time + "Z", "session": session, "agent": agent, "event": event, **more}


def write_log(repo, rows, mode="w"):
    path = repo / sessions.LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open(mode, encoding="utf-8", newline="\n") as f:
        f.write("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))


def entry(time, model, ident, usage=None, **more):
    message = {"id": ident, "model": model, "role": "assistant", "content": [{"type": "text", "text": "..."}]}
    if usage is not None:
        message["usage"] = dict(zip(("input_tokens", "output_tokens", "cache_read_input_tokens",
                                     "cache_creation_input_tokens"), usage))
    return {"type": "assistant", "timestamp": DAY + time + "Z", "requestId": "req-" + ident, "message": message,
            **more}


def write_transcript(path, entries):
    path.write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8", newline="\n")
    return path


def a_session(transcript):
    """One Claude Code session's log lines: it starts, is judged four times, compacts three times, and stops."""
    t = {"transcript": str(transcript)}
    return [
        row("10:00:00", "SessionStart", model="model-a", source="startup", effort="high", **t),
        row("10:00:10", tool="Bash", decision="allow", effort="high", **t),
        row("10:01:00", tool="Bash", decision="deny", rules=["rule-x"], **t),
        row("10:01:30", tool="Write", decision="deny", **t),                         # a halt: no rule behind it
        row("10:02:00", tool="Bash", decision="ask", rules=["rule-z"], **t),
        row("10:03:00", "PostCompact", trigger="auto", **t),
        row("10:04:00", "PostCompact", trigger="manual", **t),
        row("10:05:00", "PostCompact", trigger="auto", **t),
        row("10:06:00", "Stop", **t),
    ]


def a_transcript(path, usage=True):
    u = (lambda *counts: counts) if usage else (lambda *counts: None)
    return write_transcript(path, [
        entry("09:59:00.000", "model-a", "m0", u(1000, 1000, 1000, 1000)),           # before the window
        {"type": "user", "timestamp": DAY + "10:00:01.000Z", "message": {"content": 'said "assistant" in passing'}},
        entry("10:00:05.100", "model-a", "m1", u(10, 20, 300, 40)),                  # one call, over three entries
        entry("10:00:05.900", "model-a", "m1", u(10, 20, 300, 40)),
        entry("10:00:06.500", "model-a", "m1", u(10, 20, 300, 40)),
        entry("10:01:30.000", "model-b", "m2", u(5, 7, 1000, 0)),
        entry("10:02:30.000", "model-a", "m3", u(1, 2, 3, 4), version="9.9.9"),
        entry("10:02:40.000", "none-answered", "m4", (0, 0, 0, 0), isApiErrorMessage=True),
        entry("10:02:50.000", "none-answered", "m5", (0, 0, 0, 0)),                  # no token: no model answered
        entry("10:20:00.000", "model-a", "m6", u(7000, 7000, 7000, 7000)),           # after the window
    ])


def checks(repo, cfg, *lines):
    path = repo / cfg["paths"]["run_log"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps({"ts": DAY + t + "+00:00", "check": "x", "status": s}) + "\n"
                            for t, s in lines), encoding="utf-8")


def test_a_session_becomes_one_line_with_what_the_agent_recorded(repo, tmp_path_factory):
    """A6: two models in the window, one call before it and one after."""
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")
    write_log(repo, a_session(transcript))
    checks(repo, cfg, ("09:00:00", "fail"), ("10:01:00", "fail"), ("10:02:00", "pass"))
    (repo / "x.txt").write_text("x")
    repo.git("add", "x.txt")
    repo.git("commit", "-qm", "start")
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()

    lines = sessions.write(repo, cfg, at=AT)

    assert lines == sessions.read(repo, cfg) and len(lines) == 1
    assert lines[0] == {
        "from": DAY + "10:00:00Z", "to": AT, "parent": head, "agent": "claude-code", "agent_version": "9.9.9",
        "models": {"model-a": {"calls": 2, "input": 11, "output": 22, "cache_read": 303, "cache_write": 44},
                   "model-b": {"calls": 1, "input": 5, "output": 7, "cache_read": 1000, "cache_write": 0}},
        "model_source": "transcript", "start_model": "model-a", "calls": 4,
        "refusals": {"rule-x": 1, sessions.NO_RULE: 1}, "asks": 1, "gate_failures": 1,
        "context_peak": 1005,                                    # the largest single call: 5 + 1000 + 0
        "compactions": {"auto": 2, "manual": 1}, "effort": {"high": 2},
    }
    assert sessions.check(lines) == []
    # Nothing that says who or where: no session hash, no transcript path, no tool, no folder.
    text = (repo / cfg["paths"]["sessions"]).read_text(encoding="utf-8")
    for private in (SESSION, str(transcript), transcript.name, json.dumps(str(transcript))[1:-1], "Bash", str(repo)):
        assert private not in text, private
    assert not {"session", "transcript", "tool", "rules", "source"} & set(lines[0])
    # The written lines are dropped; one marker stays, so the session's next line starts where this one ended. It
    # holds what the session has carried since it started (H-29, decision 8): its largest context, its compactions.
    assert sessions.read_file(repo / sessions.LOG) == [
        {"at": AT, "session": SESSION, "agent": "claude-code", "event": sessions.WRITTEN, "model": "model-a",
         "peak": 1005, "compactions": 3}]


def test_a_count_the_agent_did_not_report_is_absent_and_never_zero(repo, tmp_path_factory):
    """A6: a transcript whose entries hold no usage."""
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl", usage=False)
    write_log(repo, [{k: v for k, v in r.items() if k != "effort"} for r in a_session(transcript)
                     if r["event"] not in sessions.COMPACTED])
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["models"] == {"model-a": {"calls": 2}, "model-b": {"calls": 1}} and line["model_source"] == "transcript"
    assert not {"context_peak", "compactions", "effort"} & set(line)
    assert line["gate_failures"] == 0 and line["parent"] is None          # the harness's own counts: a true zero
    assert sessions.check([line]) == []


def test_the_next_line_of_a_session_starts_where_its_last_one_ended(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")
    write_log(repo, a_session(transcript))
    sessions.write(repo, cfg, at=AT)
    # The agent answers (10:20, in the transcript) and only then calls a tool: the answer is in the next window.
    write_log(repo, [row("10:21:00", tool="Read", decision="allow", transcript=str(transcript))], mode="a")
    (line,) = sessions.write(repo, cfg, at=DAY + "10:30:00Z")
    assert (line["from"], line["to"]) == (AT, DAY + "10:30:00Z")
    assert line["models"] == {"model-a": {"calls": 1, "input": 7000, "output": 7000, "cache_read": 7000,
                                          "cache_write": 7000}}
    assert line["start_model"] == "model-a" and line["calls"] == 1 and "compactions" not in line
    assert len(sessions.read(repo, cfg)) == 2
    # Nothing new in the log: nothing is written, and the marker stays.
    assert sessions.write(repo, cfg, at=DAY + "10:40:00Z") == []
    assert [r["event"] for r in sessions.read_file(repo / sessions.LOG)] == [sessions.WRITTEN]


def test_with_no_transcript_the_model_is_the_one_the_session_started_on_and_else_unknown(repo, tmp_path):
    """A7: nothing is guessed."""
    cfg = cfg_of(repo)
    missing = tmp_path / "no-such-transcript.jsonl"
    write_log(repo, a_session(missing))
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["models"] == {"model-a": {"calls": 4}} and line["model_source"] == "session-start"
    assert line["agent_version"] == "unknown" and "context_peak" not in line

    other = [dict(r, session="ffffffffffffffff") for r in a_session(missing) if r["event"] != "SessionStart"]
    for r in other:
        r.pop("transcript")
    write_log(repo, other, mode="a")
    (line,) = sessions.write(repo, cfg, at=DAY + "10:20:00Z")
    assert line["models"] == {"unknown": {"calls": 4}} and line["model_source"] == "unknown"
    assert "start_model" not in line and line["agent_version"] == "unknown"
    assert sessions.check(sessions.read(repo, cfg)) == []


def test_codex_and_cursor_lines_count_the_model_each_hook_call_named(repo):
    """A15, the ledger's half: the model comes from the hook, and nothing is said of tokens or compactions."""
    cfg = cfg_of(repo)
    codex = [row("10:00:01", agent="codex", session="c" * 16, decision="allow", model="model-c"),
             row("10:00:02", agent="codex", session="c" * 16, decision="deny", rules=["rule-x"], model="model-c"),
             row("10:00:03", agent="codex", session="c" * 16, decision="allow", model="model-d"),
             row("10:00:04", agent="codex", session="c" * 16, decision="allow")]
    cursor = [row("10:00:05", "beforeShellExecution", agent="cursor", session="d" * 16, decision="allow",
                  model="Auto", agent_version="1.2.3"),
              row("10:00:06", "preToolUse", agent="cursor", session="d" * 16, decision="ask", agent_version="1.2.3")]
    write_log(repo, codex + cursor)
    first, second = sessions.write(repo, cfg, at=AT)
    assert first["agent"] == "codex" and first["model_source"] == "hook" and first["agent_version"] == "unknown"
    assert first["models"] == {"model-c": {"calls": 2}, "model-d": {"calls": 1}, "unknown": {"calls": 1}}
    assert first["refusals"] == {"rule-x": 1} and first["calls"] == 4
    assert second["agent"] == "cursor" and second["model_source"] == "hook" and second["agent_version"] == "1.2.3"
    assert second["models"] == {"Auto": {"calls": 1}, "unknown": {"calls": 1}} and second["asks"] == 1
    for line in (first, second):
        assert not {"context_peak", "compactions", "start_model"} & set(line)
    assert sessions.check([first, second]) == []


def usage_record(time, model, ident, counts, thread="thread-own", turn="turn-1", **more):
    """One response as a Codex session's file records it (codex-cli 0.174.0), its ids made up. `counts` is Codex's
    input, what of it was read from the cache and written to it, and its output."""
    sent, read, wrote, gave = counts
    usage = {"input_tokens": sent, "cached_input_tokens": read, "cache_write_input_tokens": wrote,
             "output_tokens": gave, "reasoning_output_tokens": 0, "total_tokens": sent + gave}
    body = {"thread_id": thread, "turn_id": turn, "session_id": "thread-own", "root_turn_id": turn,
            "response_id": ident, "model": model, "usage": usage, "turn_token_usage": usage,
            "thread_token_usage": usage, **more}
    return {"timestamp": DAY + time + "Z", "ordinal": 1, "type": "token_usage_record", "payload": body}


def a_codex_file(path, *records):
    meta = {"timestamp": DAY + "09:50:00.000Z", "type": "session_meta",
            "payload": {"id": "thread-own", "session_id": "thread-own", "creator_account_id": "account-made-up",
                        "cli_version": "0.1.2"}}
    said = {"timestamp": DAY + "09:59:58.000Z", "type": "response_item",
            "payload": {"type": "message", "content": 'words that say "token_usage_record"'}}
    return write_transcript(path, [meta, said, *records])


def codex_rows(path, *times):
    return [row(t, agent="codex", decision="allow", model="model-hook", transcript=str(path)) for t in times]


def test_h41_a10_a_codex_line_holds_the_tokens_and_the_version_of_the_sessions_own_file(repo, tmp_path_factory):
    """H-41 A10. The first logged call follows the response that asked for it, so that response counts too."""
    cfg = cfg_of(repo)
    path = a_codex_file(
        tmp_path_factory.mktemp("codex") / "rollout.jsonl",
        usage_record("09:55:00.000", "model-c", "r0", (9000, 0, 0, 9000), turn="turn-0"),        # an earlier turn
        usage_record("09:59:59.500", "model-p", "p1", (8000, 0, 0, 8000), thread="thread-parent"),       # copied
        usage_record("09:59:59.900", "model-c", "r1", (1000, 600, 100, 50)),
        usage_record("10:00:05.000", "model-c", "r2", (2000, 1900, 0, 70)),
        usage_record("10:00:05.000", "model-c", "r2", (2000, 1900, 0, 70)),                      # written twice
        usage_record("10:00:09.000", "model-d", "r3", (500, 0, 0, 5)),
        usage_record("10:20:00.000", "model-c", "r4", (3000, 2500, 0, 30), turn="turn-2"))       # after the window
    write_log(repo, codex_rows(path, "10:00:00", "10:00:06"))
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["models"] == {
        "model-c": {"calls": 2, "input": 400, "cache_read": 2500, "cache_write": 100, "output": 120},
        "model-d": {"calls": 1, "input": 500, "cache_read": 0, "cache_write": 0, "output": 5}}
    assert sum(v for m in line["models"].values() for k, v in m.items() if k != "calls") == 1050 + 2070 + 505
    assert (line["model_source"], line["agent_version"], line["context_peak"]) == ("transcript", "0.1.2", 2000)
    assert line["calls"] == 2 and sessions.check([line]) == []
    written = json.dumps(line)
    assert not [w for w in ("thread-", "turn-", "account-", "words that", "rollout", "r1") if w in written]
    assert marker_of(repo)["peak"] == 2000

    # The next line of the session starts after this one, so nothing is counted twice.
    write_log(repo, codex_rows(path, "10:20:01"), mode="a")
    (after,) = sessions.write(repo, cfg, at=DAY + "10:30:00Z")
    assert after["models"] == {"model-c": {"calls": 1, "input": 500, "cache_read": 2500, "cache_write": 0, "output": 30}}


def test_h41_a10_a_codex_line_with_no_usable_record_is_what_the_hook_said(repo, tmp_path_factory):
    cfg, where = cfg_of(repo), tmp_path_factory.mktemp("codex")
    as_the_hook_said = {"model-hook": {"calls": 1}}
    bare = usage_record("10:00:00.500", "model-c", "r1", (1, 0, 0, 1))
    del bare["payload"]["usage"]
    for path, version in ((where / "gone.jsonl", "unknown"), (where, "unknown"),                 # a folder: unreadable
                          (a_codex_file(where / "none.jsonl"), "0.1.2"),
                          (a_codex_file(where / "bare.jsonl", bare), "0.1.2")):
        write_log(repo, codex_rows(path, "10:00:00"))
        (line,) = sessions.write(repo, cfg, at=AT)
        assert (line["models"], line["model_source"], line["agent_version"]) == (as_the_hook_said, "hook", version), path
        assert "context_peak" not in line and sessions.check([line]) == []

    # A field a record lacks is absent from the line, never a zero, and a record with no model counts as unknown.
    part = usage_record("10:00:00.500", "model-c", "r1", (10, 0, 0, 1))
    del part["payload"]["model"], part["payload"]["usage"]["cached_input_tokens"]
    del part["payload"]["usage"]["cache_write_input_tokens"]
    write_log(repo, codex_rows(a_codex_file(where / "part.jsonl", part), "10:00:00"))
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["models"] == {"unknown": {"calls": 1, "input": 10, "output": 1}}


def test_a_transcript_in_another_agents_form_gives_nothing(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")
    write_log(repo, [row("10:00:10", agent="codex", decision="allow", transcript=str(transcript))])
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["models"] == {"unknown": {"calls": 1}} and line["model_source"] == "unknown"


def test_the_check_names_what_a_line_must_not_hold(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    write_log(repo, a_session(a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")))
    (good,) = sessions.write(repo, cfg, at=AT)
    bad = [dict(good, session=SESSION), dict(good, to="yesterday"), dict(good, model_source="a guess"),
           dict(good, models={"model-a": {"calls": 1, "dollars": 3}}), dict(good, models={}),
           {k: v for k, v in good.items() if k != "calls"}, dict(good, refusals={"rule-x": -1})]
    problems = sessions.check(bad)
    for i, said in enumerate(("`session` is not a field", "`to` is not a UTC time", "`model_source` is not one of",
                              "`dollars` is not a token count", "names no model", "`calls` is missing",
                              "`refusals` is not a count"), 1):
        assert any(p.startswith(f"line {i}: ") and said in p for p in problems), (i, said, problems)
    assert sessions.check([good], raw=["{}", "not json"]) == ["a line is not a JSON object"]


def test_the_ledger_is_read_by_the_commit_that_added_each_line(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")
    rel = cfg["paths"]["sessions"]
    commits = []
    for n, at in enumerate((AT, DAY + "10:30:00Z")):
        write_log(repo, [row("10:00:10" if not n else "10:21:00", tool="Read", decision="allow",
                             transcript=str(transcript))], mode="a")
        sessions.write(repo, cfg, at=at)
        repo.git("add", rel)
        repo.git("commit", "-qm", f"commit {n}")
        commits.append(subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True,
                                      text=True).stdout.strip())
    found = sessions.by_commit(repo, cfg)
    assert list(found) == commits
    assert [[line["to"] for line in lines] for lines in found.values()] == [[AT], [DAY + "10:30:00Z"]]
    # The first window opens at its first logged call (10:00:10), after the call stamped 10:00:05.
    assert sessions.model_calls(sessions.read(repo, cfg)) == {"model-a": 2, "model-b": 1}


def test_what_a_hook_call_appended_during_the_write_is_kept_and_an_old_marker_is_dropped(repo):
    cfg = cfg_of(repo)
    old = {"at": "2025-11-01T00:00:00Z", "session": "0" * 16, "agent": "claude-code", "event": sessions.WRITTEN}
    recent = {"at": DAY + "09:00:00Z", "session": "1" * 16, "agent": "claude-code", "event": sessions.WRITTEN}
    write_log(repo, [old, recent, row("10:00:10", tool="Read", decision="allow")])
    assert len(sessions.write(repo, cfg, at=AT)) == 1
    kept = sessions.read_file(repo / sessions.LOG)
    assert recent in kept and old not in kept and len(kept) == 2
    log = repo / sessions.LOG
    taken = log.read_text(encoding="utf-8")
    late = json.dumps(row("10:10:01", tool="Bash", decision="allow")) + "\n"
    log.write_text(taken + late, encoding="utf-8", newline="\n")
    sessions._rewrite(log, taken, [recent])
    assert log.read_text(encoding="utf-8") == json.dumps(recent, sort_keys=True) + "\n" + late


# ------------------------------------------------------------ a session that closed a unit (H-29)

def marker_of(repo, session=SESSION):
    (found,) = [r for r in sessions.read_file(repo / sessions.LOG)
                if r.get("event") == sessions.WRITTEN and r.get("session") == session]
    return found


def test_h29_a10_the_marker_says_what_a_session_closed_and_carried_until_its_context_starts_anew(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    transcript = a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")
    t = {"transcript": str(transcript)}
    other = "c" * 16                                     # a session whose agent reports no tokens: no context
    write_log(repo, a_session(transcript) + [row("10:00:20", agent="codex", session=other, decision="allow")])
    sessions.write(repo, cfg, at=AT, closed=["H-1-plan.md"])
    assert marker_of(repo) == {"at": AT, "session": SESSION, "agent": "claude-code", "event": sessions.WRITTEN,
                               "model": "model-a", "closed": ["H-1-plan.md"], "closed_at": AT, "peak": 1005,
                               "compactions": 3}
    assert marker_of(repo, other) == {"at": AT, "session": other, "agent": "codex", "event": sessions.WRITTEN,
                                      "closed": ["H-1-plan.md"], "closed_at": AT}          # no `peak`: none was held

    # A commit that closes nothing (records only): both are carried forward. A resumed session is the same context.
    write_log(repo, [row("10:20:30", "SessionStart", source="resume", **t),
                     row("10:21:00", tool="Read", decision="allow", **t)], mode="a")
    sessions.write(repo, cfg, at=DAY + "10:30:00Z")
    held = marker_of(repo)
    assert (held["closed"], held["closed_at"]) == (["H-1-plan.md"], AT) and held["at"] == DAY + "10:30:00Z"
    assert (held["peak"], held["compactions"]) == (21000, 3)            # the largest so far; no new compaction

    # The same plan again, and another: each once, and the time is the last closing commit's.
    write_log(repo, [row("10:31:00", "PostCompact", trigger="auto"), row("10:32:00", tool="Read", decision="allow")],
              mode="a")
    sessions.write(repo, cfg, at=DAY + "10:40:00Z", closed=["H-1-plan.md", "H-2-plan.md"])
    held = marker_of(repo)
    assert (held["closed"], held["closed_at"]) == (["H-1-plan.md", "H-2-plan.md"], DAY + "10:40:00Z")
    assert (held["peak"], held["compactions"]) == (21000, 4)

    # The context is cleared: the one that closed the units is gone, and the marker starts afresh.
    write_log(repo, [row("10:41:00", tool="Read", decision="allow"), row("10:42:00", "PostCompact", trigger="auto"),
                     row("10:43:00", "SessionStart", source="clear")], mode="a")
    sessions.write(repo, cfg, at=DAY + "10:50:00Z")
    assert marker_of(repo) == {"at": DAY + "10:50:00Z", "session": SESSION, "agent": "claude-code",
                               "event": sessions.WRITTEN, "model": "model-a"}
    # What follows a new start counts: the new context compacts once and then closes a unit of its own.
    write_log(repo, [row("10:51:00", tool="Read", decision="allow"), row("10:52:00", "SessionStart", source="startup"),
                     row("10:53:00", "PostCompact", trigger="auto"), row("10:54:00", tool="Read", decision="allow")],
              mode="a")
    sessions.write(repo, cfg, at=DAY + "11:00:00Z", closed=["H-3-plan.md"])
    held = marker_of(repo)
    assert (held["closed"], held["closed_at"], held["compactions"]) == (["H-3-plan.md"], DAY + "11:00:00Z", 1)
    assert "peak" not in held
    # The session that did nothing since keeps its marker as it was, and no ledger line holds any of this.
    assert marker_of(repo, other)["closed"] == ["H-1-plan.md"]
    text = (repo / cfg["paths"]["sessions"]).read_text(encoding="utf-8")
    assert "closed" not in text and "plan.md" not in text and sessions.check(sessions.read(repo, cfg)) == []


def test_h29_a11_a_line_counts_the_prompts_at_a_new_plan_and_the_plans_then_written(repo):
    cfg = cfg_of(repo)
    rel = cfg["paths"]["plans"].rstrip("/")
    (repo / rel).mkdir(parents=True, exist_ok=True)
    (repo / rel / "H-7-plan.md").write_text("# the plan a person allowed\n")
    rule = ["a-new-unit-starts-in-a-new-session"]
    write_log(repo, [row("10:00:10", tool="Write", decision="ask", rules=rule, plan=f"{rel}/H-7-plan.md"),
                     row("10:00:20", tool="Write", decision="ask", rules=rule, plan=f"{rel}/H-8-plan.md"),
                     row("10:00:30", tool="Bash", decision="ask", rules=["rule-z"]),          # another entry's ask
                     row("10:00:40", tool="Write", decision="deny", rules=["rule-x"] + rule,  # refused: no prompt
                         plan=f"{rel}/H-9-plan.md")])
    (line,) = sessions.write(repo, cfg, at=AT)
    assert line["boundary"] == {"asked": 2, "written": 1} and line["asks"] == 3
    assert "asked 2 time(s) at a new plan after closing a unit (1 written)" in sessions.describe(line)
    write_log(repo, [row("10:21:00", tool="Read", decision="allow")], mode="a")
    (plain,) = sessions.write(repo, cfg, at=DAY + "10:30:00Z")
    assert "boundary" not in plain and "new plan" not in sessions.describe(plain)
    assert sessions.check([line, plain]) == []
    problems = sessions.check([dict(line, boundary={"asked": 2, "written": 1, "plan": 1}),
                               dict(line, boundary={"asked": "2", "written": 1}), dict(line, boundary=[2, 1])])
    for i, said in enumerate(("`boundary` holds `plan`, which is not one of asked, written",
                              "`boundary` is not a count for each name", "`boundary` is not a count for each name"), 1):
        assert any(p.startswith(f"line {i}: ") and said in p for p in problems), (i, said, problems)
    text = (repo / cfg["paths"]["sessions"]).read_text(encoding="utf-8")      # no path and no plan's name
    for private in ("H-7-plan", "H-8-plan", "H-9-plan", "plan.md", rel):
        assert private not in text, private


def test_h29_a23_a_compaction_is_counted_once_whichever_event_recorded_it(repo):
    """H-29 A23 (Amendment 1): the guard records a compaction when it has completed, at PostCompact. A clone's log
    may still hold PreCompact rows the guard of 0.20.0 to 0.22.0 wrote; each row is one compaction, by its trigger."""
    cfg = cfg_of(repo)
    assert sessions.COMPACTED == ("PostCompact", "PreCompact")
    for hour, events, counted in (
            ("11", [("PostCompact", "auto"), ("PostCompact", "manual"), ("PostCompact", "auto")], {"auto": 2, "manual": 1}),
            ("12", [("PreCompact", "auto"), ("PreCompact", "manual")], {"auto": 1, "manual": 1}),   # before the update
            ("13", [("PreCompact", "auto"), ("PostCompact", "auto"), ("PostCompact", "manual")], {"auto": 2, "manual": 1})):
        rows = [row(f"{hour}:00:00", tool="Read", decision="allow")]
        rows += [row(f"{hour}:0{n + 1}:00", event, trigger=trigger) for n, (event, trigger) in enumerate(events)]
        write_log(repo, rows, mode="a")
        (line,) = sessions.write(repo, cfg, at=DAY + f"{hour}:30:00Z")
        assert line["compactions"] == counted, (hour, line)
    lines = sessions.read(repo, cfg)
    assert len(lines) == 3 and sessions.check(lines) == []


def test_only_a_commit_hook_writes_the_ledger(repo, monkeypatch):
    cfg = cfg_of(repo)
    write_log(repo, [row("10:00:10", tool="Read", decision="allow")])
    monkeypatch.delenv("GIT_INDEX_FILE", raising=False)
    assert sessions.at_commit(repo, cfg) == ([], False)
    assert not (repo / cfg["paths"]["sessions"]).exists() and len(sessions.read_file(repo / sessions.LOG)) == 1


def test_the_tool_shows_and_checks_the_ledger(repo, tmp_path_factory):
    cfg = cfg_of(repo)
    env = {**__import__("os").environ, "PYTHONPATH": str(Path(sessions.__file__).resolve().parents[1])}
    run = lambda *args: subprocess.run([sys.executable, "-m", "intellirig", "sessions", *args], cwd=repo, env=env,   # noqa: E731
                                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert "holds no line yet" in run().stdout
    write_log(repo, a_session(a_transcript(tmp_path_factory.mktemp("agent") / "session.jsonl")))
    sessions.write(repo, cfg, at=AT)
    shown = run("--show")
    assert shown.returncode == 0 and "model-a (2 calls), model-b (1 calls) [transcript]" in shown.stdout, shown.stdout
    assert "4 tool calls, 2 refused, 1 asked, 0 gate failures, 3 compactions" in shown.stdout, shown.stdout
    ok = run("--check")
    assert ok.returncode == 0 and "1 line(s), each well formed" in ok.stdout, ok.stdout + ok.stderr
    with (repo / cfg["paths"]["sessions"]).open("a", encoding="utf-8") as f:
        f.write(json.dumps({"from": AT, "prompt": "do this"}) + "\n")
    bad = run("--check")
    assert bad.returncode == 1 and "line 2: `prompt` is not a field of the ledger" in bad.stdout, bad.stdout
