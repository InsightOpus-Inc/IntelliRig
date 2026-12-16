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


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)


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
