"""The sessions ledger at commit time (H-26, decision 5): the commit hook writes one line for each session that
worked since the previous commit, and the commit carries it. In personal mode the line is the member's own.

Each test builds a team's repository and one member's clone, installs the package from this clone's source the way
it runs installed (tests/test_personal.py does the same), feeds the session guard as an agent's hooks would, and
commits through the installed hooks."""
import json
import os
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
if CORE not in sys.path:
    sys.path.insert(0, CORE)
ENV = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.com",
       "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}
LEDGER = "rig/records/sessions.jsonl"


def git(repo, *args, env=None):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env or ENV,
                          stdin=subprocess.DEVNULL)


def install(target, answers):
    path = target.parent / "answers.json"
    path.write_text(json.dumps(answers))
    return subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(target), "--answers", str(path)],
                          capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)


def team(tmp_path):
    """A team's repository and this member's clone of it."""
    bare, me = tmp_path / "team.git", tmp_path / "me"
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(me))
    (me / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0"\n')
    (me / "app.py").write_text("print(1)\n")
    git(me, "add", "-A")
    git(me, "commit", "-qm", "team start")
    git(me, "push", "-q", "origin", "HEAD")
    return me


def guard(me, payload):
    """One hook call, as the installed settings run it."""
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], cwd=me, capture_output=True,
                       input=json.dumps(payload).encode("utf-8"), env={**ENV, "CLAUDE_PROJECT_DIR": str(me)})
    assert r.returncode == 0, r.stderr
    return r.stdout


def a_session_works(me):
    """A session starts on a model the agent names, lists a folder, and is refused a bypass."""
    base = {"session_id": "the-session-id", "cwd": str(me)}
    assert guard(me, {**base, "hook_event_name": "SessionStart", "source": "startup", "model": "model-a"}) == b""
    for command in ("ls", "git commit --no-verify -m x"):
        guard(me, {**base, "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": command}})


def test_a_commit_carries_the_line_for_the_session_that_worked_on_it(tmp_path):
    """H-26 A8, project mode."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    git(me, "add", "-A")
    c = git(me, "commit", "-m", "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert not (me / LEDGER).exists()                                    # no session worked: no line, no file

    a_session_works(me)
    (me / "notes.txt").write_text("a note\n")
    git(me, "add", "notes.txt")
    c = git(me, "commit", "-m", "H-2: Add the notes")
    assert c.returncode == 0, c.stdout + c.stderr
    assert f"recorded in {LEDGER}, staged into this commit" in c.stdout + c.stderr
    assert sorted(git(me, "show", "--name-only", "--format=", "HEAD").stdout.split()) == ["notes.txt", LEDGER]
    (line,) = [json.loads(x) for x in git(me, "show", f"HEAD:{LEDGER}").stdout.splitlines()]
    assert line["parent"] == git(me, "rev-parse", "HEAD^").stdout.strip()
    assert (line["agent"], line["models"], line["model_source"]) == ("claude-code", {"model-a": {"calls": 2}},
                                                                     "session-start")
    assert line["calls"] == 2 and line["refusals"] == {"never-bypass-a-gate": 1} and line["start_model"] == "model-a"
    assert "the-session-id" not in json.dumps(line) and str(me) not in json.dumps(line)
    assert git(me, "status", "--porcelain").stdout.strip() == ""        # the ledger is in the commit; the log is ignored

    (me / "notes.txt").write_text("a note\nand another\n")               # nobody's session worked on this one
    git(me, "add", "notes.txt")
    c = git(me, "commit", "-m", "H-2: Add to the notes")
    assert c.returncode == 0, c.stdout + c.stderr
    assert git(me, "show", "--name-only", "--format=", "HEAD").stdout.split() == ["notes.txt"]

    from intellirig import config, sessions
    cfg = config.load(me)[1]
    assert list(sessions.by_commit(me, cfg).items()) == [(git(me, "rev-parse", "HEAD^").stdout.strip(), [line])]
    check = subprocess.run([sys.executable, "-m", "intellirig", "sessions", "--check"], cwd=me, capture_output=True,
                           text=True, env=ENV, stdin=subprocess.DEVNULL)
    assert check.returncode == 0 and "1 line(s), each well formed" in check.stdout, check.stdout + check.stderr


def test_in_personal_mode_the_line_is_the_members_own_and_nothing_of_it_is_staged(tmp_path):
    """H-26 A8, personal mode."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    a_session_works(me)
    (me / "app.py").write_text("print(2)\n")
    git(me, "add", "app.py")
    c = git(me, "commit", "-m", "Fix the greeting")
    assert c.returncode == 0, c.stdout + c.stderr
    said = c.stdout + c.stderr
    assert f"recorded in {LEDGER}" in said and "staged into this commit" not in said
    assert git(me, "show", "--name-only", "--format=", "HEAD").stdout.split() == ["app.py"]
    (line,) = [json.loads(x) for x in (me / LEDGER).read_text(encoding="utf-8").splitlines()]
    assert line["models"] == {"model-a": {"calls": 2}} and line["refusals"] == {"never-bypass-a-gate": 1}
    assert git(me, "status", "--porcelain").stdout.strip() == ""        # git sees none of it
    assert git(me, "ls-files", "rig").stdout.strip() == ""


# ------------------------------------------------------------ a commit that closes a unit (H-29, section B)

PLAN = """---
approved:
  by: null
---
# {unit}: a unit

## Context
A change to the product.

## Do-not-repeat lookup
Nothing found.

## Forbidden actions
None.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | run it | it runs | ran |

## Post-implementation audit
## Release runbook: NONE
## Deferred: NONE
"""
CLOSES = "this commit closes"


def rig(me, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=me, capture_output=True, text=True, env=ENV,
                          stdin=subprocess.DEVNULL)


def a_plan(me, unit):
    """An approved plan for `unit`, and its path in the project."""
    from intellirig import config
    rel = f"{config.load(me)[1]['paths']['plans'].rstrip('/')}/{unit}-plan.md"
    (me / rel).parent.mkdir(parents=True, exist_ok=True)
    (me / rel).write_text(PLAN.format(unit=unit))
    r = rig(me, "approve", rel, "--message", "yes, build it")
    assert r.returncode == 0, r.stdout + r.stderr
    return rel


def cite(me, unit, plan):
    """A change-log entry that closes `plan`, the way a unit's last commit carries it."""
    from intellirig import config
    log = me / config.load(me)[1]["paths"]["change_log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    text = log.read_text() if log.is_file() else "# Change log\n"
    log.write_text(text.replace("# Change log\n", f"# Change log\n\n- **2026-12-03** {unit}: a unit\n"
                                f"  **Trigger:** [cause:planned plan:{plan}] the change\n", 1))


def commit_all(me, subject, env=None):
    r = rig(me, "regen")
    assert r.returncode == 0, r.stdout + r.stderr
    git(me, "add", "-A")
    c = git(me, "commit", "-m", subject, env=env)
    assert c.returncode == 0, c.stdout + c.stderr
    return c.stdout + c.stderr


def it_works_on(me):
    """The session that already started goes on: one more tool call, and no new start."""
    guard(me, {"session_id": "the-session-id", "cwd": str(me), "hook_event_name": "PreToolUse", "tool_name": "Bash",
               "tool_input": {"command": "ls"}})


def the_marker(me):
    from intellirig import sessions
    (found,) = [r for r in sessions.read_file(me / sessions.LOG) if r.get("event") == sessions.WRITTEN]
    return found


def test_h29_a12_a_commit_that_closes_a_unit_says_so_once_and_marks_the_session(tmp_path):
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    commit_all(me, "H-1: Bootstrap the harness")
    first = a_plan(me, "U-1")

    a_session_works(me)
    (me / "notes.txt").write_text("a note\n")
    cite(me, "Phase 1.0", first)
    said = commit_all(me, "Phase 1.0: a unit")                          # its staged log newly cites the plan
    assert said.count(CLOSES) == 1 and f"{CLOSES} U-1-plan.md. The next unit starts best in a new session" in said
    assert f"recorded in {LEDGER}, staged into this commit" in said
    marked = the_marker(me)
    assert marked["closed"] == ["U-1-plan.md"] and marked["closed_at"] == marked["at"]

    it_works_on(me)                                                     # a commit that stages no log
    (me / "notes.txt").write_text("a note\nand another\n")
    said = commit_all(me, "H-2: Add to the notes")
    assert CLOSES not in said and f"recorded in {LEDGER}" in said
    later = the_marker(me)
    assert (later["closed"], later["closed_at"]) == (marked["closed"], marked["closed_at"]) and later["at"] > marked["at"]

    it_works_on(me)                                                     # forced to a release, and no new citation
    (me / "notes.txt").write_text("a note\nand another\nand a third\n")
    said = commit_all(me, "H-2: Add a third note", env={**ENV, "RIG_FULL": "1"})
    assert "level 2 (release)" in said and CLOSES not in said and f"recorded in {LEDGER}" in said
    assert (the_marker(me)["closed"], the_marker(me)["closed_at"]) == (marked["closed"], marked["closed_at"])

    before = the_marker(me)                                             # a closing commit, and no session worked on it
    cite(me, "Phase 1.1", a_plan(me, "U-2"))
    said = commit_all(me, "Phase 1.1: a unit")
    assert CLOSES not in said and f"recorded in {LEDGER}" not in said
    assert the_marker(me) == before
    # No ledger line holds what the marker does.
    assert "closed" not in (me / LEDGER).read_text(encoding="utf-8")


def test_h29_a13_the_next_plan_in_that_session_is_put_to_the_person_and_the_ledger_counts_it(tmp_path):
    """Through the installed hooks, end to end: the commit that closes a unit, the guard's question at the next plan,
    and the count in the line of the commit after it."""
    from intellirig import config
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    commit_all(me, "H-1: Bootstrap the harness")
    a_session_works(me)
    (me / "notes.txt").write_text("a note\n")
    cite(me, "Phase 1.0", a_plan(me, "U-1"))
    assert CLOSES in commit_all(me, "Phase 1.0: a unit")
    closed_at = the_marker(me)["closed_at"]

    rule = "[a-new-unit-starts-in-a-new-session]"
    rel = f"{config.load(me)[1]['paths']['plans'].rstrip('/')}/U-2-plan.md"
    base = {"session_id": "the-session-id", "cwd": str(me), "hook_event_name": "PreToolUse"}
    new = {**base, "tool_name": "Write", "tool_input": {"file_path": str(me / rel), "content": PLAN.format(unit="U-2")}}
    other = guard(me, {**new, "session_id": "another-session"})          # a session that closed nothing is not asked
    assert rule.encode() not in other and b'"ask"' not in other
    spec = json.loads(guard(me, new))["hookSpecificOutput"]
    assert spec["permissionDecision"] == "ask"
    assert (f"{rule} this session closed U-1-plan.md with the commit of {closed_at}, and {rel} would be a new plan"
            in spec["permissionDecisionReason"])
    assert not (me / rel).exists()

    assert a_plan(me, "U-2") == rel                                      # the person allowed it: the file is written
    again = guard(me, {**base, "tool_name": "Edit", "tool_input": {"file_path": str(me / rel), "old_string": "A change",
                                                                   "new_string": "Another change"}})
    assert rule.encode() not in again                                    # the file is there: not asked about again
    said = commit_all(me, "H-2: Plan the next unit")
    assert CLOSES not in said and f"recorded in {LEDGER}, staged into this commit" in said
    lines = [json.loads(x) for x in git(me, "show", f"HEAD:{LEDGER}").stdout.splitlines()]
    mine = [x for x in lines if x.get("boundary")]
    assert [x["boundary"] for x in mine] == [{"asked": 1, "written": 1}] and mine[0] in lines[-2:]
    assert rel not in json.dumps(lines) and "U-2" not in json.dumps(lines)   # two counts, and no plan's name
    shown = rig(me, "sessions")
    assert shown.returncode == 0, shown.stdout + shown.stderr
    assert "asked 1 time(s) at a new plan after closing a unit (1 written)" in shown.stdout
    assert rig(me, "sessions", "--check").returncode == 0


def test_h29_a14_in_personal_mode_a_closing_commit_passes_and_nothing_is_said_or_marked(tmp_path):
    """D-H-29-5: a personal setup commits no log, so its staged log and its committed one are the same file."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    a_session_works(me)
    cite(me, "Phase 1.0", a_plan(me, "U-1"))
    assert rig(me, "regen").returncode == 0
    (me / "app.py").write_text("print(2)\n")
    git(me, "add", "app.py")
    c = git(me, "commit", "-m", "Fix the greeting")
    assert c.returncode == 0, c.stdout + c.stderr
    said = c.stdout + c.stderr
    assert f"recorded in {LEDGER}" in said and CLOSES not in said
    assert "closed" not in the_marker(me) and "closed_at" not in the_marker(me)
