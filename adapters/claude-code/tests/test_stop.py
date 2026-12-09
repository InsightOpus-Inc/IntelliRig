# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-16 A13: the Stop hook refuses, once, a final message that calls a decision open with no rulings lookup."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))

import rig_guard                                          # noqa: E402

OPEN = "Two things are still open: the publishing decision is still pending, so I stopped there."
PLAIN = "Done: the tests pass and the index is under budget."


def transcript(tmp_path, calls=(), said=OPEN):
    recs = [{"type": "user", "message": {"content": "what is left before we go public?"}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": n, "input": i} for n, i in calls]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": said}]}}]
    path = tmp_path / "s.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    return str(path)


def stop(tmp_path, calls=(), said=OPEN, active=False, last=True):
    payload = {"hook_event_name": "Stop", "stop_hook_active": active,
               "transcript_path": transcript(tmp_path, calls, said)}
    if last:
        payload["last_assistant_message"] = said
    return rig_guard.stop(payload)


def test_a_claim_with_no_lookup_is_refused_once_naming_the_lookup(tmp_path):
    out = stop(tmp_path, calls=[("Bash", {"command": "git status"})])
    assert out["decision"] == "block" and "rig rule --list" in out["reason"] and "still pending" in out["reason"]
    assert stop(tmp_path, active=True) is None                                      # refused once, then allowed


@pytest.mark.parametrize("call", [
    ("Bash", {"command": "python core/intellirig rule --list"}),
    ("PowerShell", {"command": "rig rule --show 2026-12-01-publish"}),
    ("Read", {"file_path": "D:/p/rig/records/rulings.json"}),
    ("mcp__rig-docs__conflicts", {}),
])
def test_a_lookup_in_the_turn_lets_the_claim_stand(tmp_path, call):
    assert stop(tmp_path, calls=[call]) is None


def test_a_message_making_no_such_claim_stops(tmp_path):
    assert stop(tmp_path, said=PLAIN) is None


def test_the_message_is_read_from_the_transcript_when_the_payload_lacks_it(tmp_path):
    assert stop(tmp_path, last=False)["decision"] == "block"


def test_a_lookup_before_the_persons_last_message_does_not_count(tmp_path):
    path = Path(transcript(tmp_path))
    older = [{"type": "user", "message": {"content": "earlier question"}},
             {"type": "assistant", "message": {"content": [
                 {"type": "tool_use", "name": "Bash", "input": {"command": "rig rule --list"}}]}}]
    path.write_text("".join(json.dumps(r) + "\n" for r in older) + path.read_text(encoding="utf-8"), encoding="utf-8")
    out = rig_guard.stop({"hook_event_name": "Stop", "transcript_path": str(path), "last_assistant_message": OPEN})
    assert out["decision"] == "block"


def test_the_hook_entry_point_answers_a_stop(tmp_path):
    payload = {"hook_event_name": "Stop", "transcript_path": transcript(tmp_path), "last_assistant_message": OPEN}
    r = subprocess.run([sys.executable, str(ADAPTER / "rig_guard.py")], input=json.dumps(payload).encode(),
                       capture_output=True)
    assert r.returncode == 0 and json.loads(r.stdout)["decision"] == "block"
