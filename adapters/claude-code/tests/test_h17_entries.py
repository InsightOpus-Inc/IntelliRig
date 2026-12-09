# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-17 A15 (decision 12): the guard warns on plan narration and on a probe of a live system, and refuses an
agent's own publish tool unless the person asked in that turn."""
import json
import sys
from pathlib import Path

import pytest

ADAPTER = Path(__file__).resolve().parents[1]
ROOT = ADAPTER.parents[1]
sys.path.insert(0, str(ADAPTER))

import rig_guard                                          # noqa: E402


def decide(tool, ti, transcript=None):
    payload = {"tool_name": tool, "tool_input": ti, "session_id": "s-h17"}
    if transcript is not None:
        payload["transcript_path"] = transcript
    spec = rig_guard.evaluate(payload, rig_guard.REGISTRY)["hookSpecificOutput"]
    return spec["permissionDecision"], spec.get("permissionDecisionReason", "") + spec.get("additionalContext", "")


def said_by_person(tmp_path, text):
    recs = [{"type": "user", "message": {"content": text}},
            {"type": "assistant", "message": {"content": [{"type": "text", "text": "on it"}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}]
    path = tmp_path / "t.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    return str(path)


def test_a_plan_that_narrates_its_history_is_warned(project):
    plan = str(project / "docs" / "records" / "plans" / "H-99-plan.md")
    decision, why = decide("Write", {"file_path": plan, "content": "## Context\n\nWe first tried a cache; it turned "
                                                                  "out to be slow.\n"})
    assert decision == "allow" and "[plan-states-the-settled-end-state]" in why
    decision, why = decide("Write", {"file_path": plan, "content": "## Context\n\nThe cache is keyed by tenant.\n"})
    assert "plan-states-the-settled-end-state" not in why


@pytest.mark.parametrize("command,hit", [
    ("curl -s https://api.production.example.com/health", True),
    ("psql -h db-prod.internal -c 'select 1'", True),
    ("kubectl exec -n production api-0 -- ls", True),
    ("curl -s http://localhost:8000/health", False),
])
def test_a_probe_of_a_live_system_is_warned(command, hit):
    decision, why = decide("Bash", {"command": command})
    assert decision == "allow" and ("[no-active-probes-in-production]" in why) is hit


def test_an_agents_publish_tool_is_refused_unless_the_person_asked(tmp_path):
    tool = "mcp__claude-artifacts__publish_version"
    decision, why = decide(tool, {"content": "<!DOCTYPE html>"}, said_by_person(tmp_path, "write h-17 and present"))
    assert decision == "deny" and "[no-outward-publish-without-asking]" in why and "does not ask to publish" in why
    decision, _ = decide(tool, {"content": "<!DOCTYPE html>"}, said_by_person(tmp_path, "publish the report as a page"))
    assert decision == "allow"
    decision, why = decide(tool, {"content": "<!DOCTYPE html>"})                       # nothing shows they asked
    assert decision == "deny" and "no transcript" in why
    assert decide("mcp__rig-graph__query_files", {"paths": ["a"]}, said_by_person(tmp_path, "look it up"))[0] == "allow"
