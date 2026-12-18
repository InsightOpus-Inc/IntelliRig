# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The guard reads a rig command by how it is started (H-28, section A; closes D-H-20-11).

Every case is a command string judged by the guard's function, or by a compiled pattern, in this process.
No command is started: the script check, the one kind that starts a child process, is skipped here.
"""
import re
import sys
import time
from pathlib import Path

import pytest

ADAPTER =Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ADAPTER))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import guard_lint                                         # noqa: E402
import rig_form_cases as cases                            # noqa: E402
import rig_guard                                          # noqa: E402

PERSON_ONLY = ("[a-person-makes-the-ruling]", "[never-bypass-a-gate]")


def judged(command: str, tool: str = "Bash") -> tuple[str, str]:
    out = rig_guard.evaluate({"tool_name": tool, "tool_input": {"command": command}, "session_id": "forms"},
                             skip_kinds=("script_check",))
    spec = out["hookSpecificOutput"]
    return spec["permissionDecision"], spec.get("permissionDecisionReason", "") + spec.get("additionalContext", "")


def test_every_seed_entry_that_names_a_rig_tool_is_in_the_matrix():
    """A1: the matrix is built from what the seed names, so a new entry cannot stay out of it."""
    seed = cases.seed_entries()
    assert seed, "no seed entry uses {rig:}"
    assert {(rid, tool) for rid, e in seed.items() for tool in cases.named(e)} == set(cases.TAILS)


def test_a1_every_way_of_starting_the_tool_matches_the_entrys_pattern():
    seed = cases.seed_entries()
    rx = {rid: re.compile(rig_guard.pattern_of(e)) for rid, e in seed.items()}
    missed = [(entry, command) for entry, command in cases.every_case() if not rx[entry].search(command)]
    assert len(cases.every_case()) > 5000 and not missed, missed[:10]


def test_a1_a_long_command_that_is_no_rig_command_is_given_up_at_once():
    """Each prefix is read one way only. Read two ways, twelve options after `uv run` took a minute to give
    up and sixteen took longer than a session lasts; the small size comes first, so that fails and does not hang."""
    rx = [re.compile(rig_guard.pattern_of(e)) for e in cases.seed_entries().values()]
    for size, limit in ((10, 2.0), (2000, 20.0)):
        started = time.monotonic()
        for text in cases.long_commands(size):
            for r in rx:
                r.search(text)
        assert time.monotonic() - started < limit, (size, time.monotonic() - started)


@pytest.mark.parametrize("entry,command", cases.thin_cases())
def test_a1_the_guard_gives_the_entrys_decision(entry, command):
    e = cases.seed_entries()[entry]
    for tool in ("Bash", "PowerShell"):
        decision, why = judged(command, tool)
        assert f"[{e['rule']}]" in why, (tool, command, decision, why)
        if e["decision"] == "deny":
            assert decision == "deny", (tool, command, why)


@pytest.mark.parametrize("command", cases.mentions())
def test_a2_a_mention_and_a_harmless_tool_are_not_a_person_only_command(command):
    """D-H-20-11."""
    seed = cases.seed_entries()
    for rid in ("person_only_rulings", "gate_bypass"):
        hit = re.search(rig_guard.pattern_of(seed[rid]), command)
        assert not hit, (rid, command, hit.group(0))
    _, why = judged(command)
    assert not any(tag in why for tag in PERSON_ONLY), (command, why)


def test_a2_the_repairs_stay_open():
    """Decision 8: `rig update`, in each form, is matched by no entry that names a rig tool."""
    seed = cases.seed_entries()
    for launch in cases.launches("update"):
        for command in cases.wrapped(launch):
            for rid, e in seed.items():
                assert not re.search(rig_guard.pattern_of(e), command), (rid, command)


def test_a3_the_lint_holds_the_form():
    tools = guard_lint.rig_tools()
    assert tools and {"constitution", "enforcers", "remove", "leave", "join", "sweep"} <= tools
    bad = {"spelled": {"pattern": "\\b(?:intelli)?rig\\s+approve\\b"},
           "dotted": {"pattern": "python -m intellirig\\.gates"},
           "unknown": {"pattern": "{tool}\\s+x"},
           "typo": {"pattern": "{rig:constituton}"},
           "paths": {"pattern": "cat\\s+{paths}", "basenames": ["*.env"]},
           "quantifier": {"pattern": "a{2,3}b\\{c\\}"}}
    said = guard_lint.pattern_problems(bad, bad, tools)
    assert len(said) == 4, said
    for rid, words in (("spelled", "spells the rig command out"), ("dotted", "spells the rig command out"),
                       ("unknown", "`{tool}` is not a placeholder"), ("typo", "names constituton")):
        assert any(f"guard entry {rid}" in line and words in line for line in said), (rid, said)
    # A project's own entry may spell the command out as before; a `{rig:}` naming no tool is still refused.
    own = {"old": {"pattern": "\\b(?:intelli)?rig\\s+approve\\b"}, "typo": {"pattern": "{rig:nosuch}"}}
    assert [line.split(":")[0] for line in guard_lint.pattern_problems({}, own, tools)] == ["guard entry typo"]


def test_a3_the_shipped_seed_passes_and_every_pattern_compiles_expanded():
    rules = rig_guard._read_rules(cases.SEED)
    assert guard_lint.pattern_problems(rules, rules, guard_lint.rig_tools()) == []
    for rid, e in rules.items():
        if e.get("pattern"):
            expanded = rig_guard.pattern_of(e)
            assert "{rig:" not in expanded, rid
            re.compile(expanded)
