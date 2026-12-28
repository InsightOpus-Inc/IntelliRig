"""Removal (H-20, decision 13): `rig remove` in both modes, the removal gate, and the hooks and the guard where
IntelliRig is not set up or not installed.

Each test builds its project in a temporary folder and runs the package from this clone's source, the way it runs
installed (tests/test_personal.py does the same)."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
if CORE not in sys.path:
    sys.path.insert(0, CORE)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from update_answers import IN_PLACE, answered                                   # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.com",
       "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}


def run(*args, cwd=None, env=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True,
                          env=env or ENV, stdin=subprocess.DEVNULL)


def git(repo, *args, env=None):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env or ENV,
                          stdin=subprocess.DEVNULL)


def rig(cwd, *args):
    return run("-m", "intellirig", *args, cwd=cwd)


def install(target, answers):
    path = target.parent / "answers.json"
    path.write_text(json.dumps(answers))
    return run("-m", "intellirig", "init", "--target", target, "--answers", path)


def tracked_bytes(repo) -> dict:
    return {rel: (repo / rel).read_bytes() for rel in git(repo, "ls-files").stdout.split()}


def team(tmp_path):
    """A team's repository with its own instructions, settings and ignore lines, and this member's clone."""
    bare, me = tmp_path / "team.git", tmp_path / "me"
    tmp_path.mkdir(parents=True, exist_ok=True)
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(me))
    (me / "CLAUDE.md").write_text("# The team's instructions\n")
    (me / ".claude").mkdir()
    (me / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]}}) + "\n")
    (me / ".gitignore").write_text("dist/\n")
    (me / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0"\n')
    (me / "app.py").write_text("print(1)\n")
    git(me, "add", "-A")
    git(me, "commit", "-qm", "team start")
    git(me, "push", "-q", "origin", "HEAD")
    return me


@pytest.fixture
def adopted(tmp_path):
    """A project-mode project with its install committed."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    git(me, "add", "-A")
    c = git(me, "commit", "-m", "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    return me


# ------------------------------------------------------------------ personal mode

@pytest.fixture
def personal(tmp_path):
    me = team(tmp_path / "t")
    before = tracked_bytes(me)
    exclude = me / ".git/info/exclude"
    exclude.write_text(exclude.read_text() + "my-notes/\n")             # a line of the person's own
    local = me / ".claude/settings.local.json"
    local.write_text(json.dumps({"permissions": {"allow": ["Bash(pwd)"]}}) + "\n")
    status = git(me, "status", "--porcelain", "--ignored=no").stdout     # the clone as the person had it
    r = install(me, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    return me, (before, status)


def test_remove_in_personal_mode_asks_what_to_do_with_the_records_and_leaves_a_clean_clone(personal, tmp_path):
    """A26."""
    me, before = personal
    r = rig(me, "remove")
    assert r.returncode == 1 and "--keep-records" in r.stdout and "Nothing was removed" in r.stdout
    assert (me / "rig.config.json").is_file()
    copy = tmp_path / "copy"
    shutil.copytree(me, copy)                                          # a second clone state, for --discard-records

    kept = tmp_path / "kept"
    r = rig(me, "remove", "--keep-records", kept)
    assert r.returncode == 0, r.stdout + r.stderr
    assert (kept / "rig.config.json").is_file() and (kept / "rig" / "constitution.md").is_file()
    for clone in (me,):
        _clean(clone, before)

    r = rig(copy, "remove", "--discard-records")
    assert r.returncode == 0, r.stdout + r.stderr
    _clean(copy, before)


def _clean(me, before):
    """The clone is as the person had it before the install (H-22, decision 1): their own untracked settings
    file shows in `git status` again, as it did before IntelliRig hid it."""
    before, status = before
    assert git(me, "status", "--porcelain", "--ignored=no").stdout == status
    assert tracked_bytes(me) == before
    assert not (me / "rig").exists() and not (me / "rig.config.json").exists()
    local = json.loads((me / ".claude/settings.local.json").read_text())
    assert local == {"permissions": {"allow": ["Bash(pwd)"]}}             # the person's own keys kept
    exclude = (me / ".git/info/exclude").read_text()
    assert "my-notes/" in exclude and "intellirig" not in exclude
    assert not (me / "CLAUDE.local.md").exists()
    hooks = me / ".git/hooks"
    assert not any("intellirig-hook" in p.read_text(errors="replace") for p in hooks.iterdir() if p.is_file())


# ------------------------------------------------------------------ project mode

def test_remove_in_project_mode_takes_the_machinery_out_on_a_branch_and_keeps_the_record(adopted, tmp_path):
    """A27."""
    me = adopted
    copy = tmp_path / "copy"
    shutil.copytree(me, copy)
    head = git(me, "rev-parse", "HEAD").stdout.strip()
    r = rig(me, "remove", "--branch", "drop-intellirig")
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert git(me, "rev-parse", "HEAD").stdout.strip() == head          # nothing committed
    assert git(me, "branch", "--show-current").stdout.strip() == "drop-intellirig"
    settings = json.loads((me / ".claude/settings.json").read_text())
    assert settings == {"permissions": {"allow": ["Bash(ls)"]}}
    assert (me / "CLAUDE.md").read_text() == "# The team's instructions\n"
    assert "intellirig" not in (me / "pyproject.toml").read_text()
    assert "rig/reports/" not in (me / ".gitignore").read_text() and "dist/" in (me / ".gitignore").read_text()
    assert "fast-gates" not in ((me / ".gitattributes").read_text() if (me / ".gitattributes").exists() else "")
    assert not (me / ".github/workflows/intellirig.yml").exists() and not (me / "rig.config.json").exists()
    assert (me / "docs/history/harness-log.md").is_file() and (me / "docs/history/change-log.md").is_file()
    assert (me / "rig/constitution.md").is_file() and (me / "rig/rules").is_dir()
    assert not (me / "rig/surface.json").exists() and not (me / "rig/seeds").exists()
    assert "Harness removed with rig remove" in (me / "docs/history/harness-log.md").read_text()

    git(me, "add", "-A")
    c = git(me, "commit", "-m", "H-2: Remove IntelliRig")
    assert c.returncode == 0, c.stdout + c.stderr
    (me / "app.py").write_text("print(9)\n")
    git(me, "add", "app.py")
    c = git(me, "commit", "-m", "no unit, no plan")                    # afterwards no gate runs
    assert c.returncode == 0, c.stdout + c.stderr
    assert "not set up here" in c.stderr

    r = rig(copy, "remove", "--branch", "drop-all", "--all")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not (copy / "rig").exists() and not (copy / "docs/history/change-log.md").exists()
    assert "Harness removed with rig remove" in (copy / "docs/history/harness-log.md").read_text()


def test_h39_a4_a_removal_commit_made_with_a_session_row_pending_passes_its_replay(adopted):
    """H-39 A4, decision 6: the removal commit is the other commit a gate limits, so it is made through its hook
    with a session row pending, as the starting-point commit is. The hook judges a removal by the removal check
    alone and writes no ledger line into it, and the replay passes; with the ledger in the commit, as the hook of
    any other commit would have put it, the replay passes too."""
    me = adopted
    base = git(me, "rev-parse", "HEAD").stdout.strip()
    session = {"session_id": "the-session-id", "cwd": str(me)}
    for payload in ({**session, "hook_event_name": "SessionStart", "source": "startup", "model": "model-a"},
                    {**session, "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "ls"}}):
        r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], cwd=me, capture_output=True,
                           input=json.dumps(payload).encode("utf-8"), env={**ENV, "CLAUDE_PROJECT_DIR": str(me)})
        assert r.returncode == 0, r.stderr                               # a session worked: a row is pending
    r = rig(me, "remove", "--branch", "drop")
    assert r.returncode == 0, r.stdout + r.stderr
    git(me, "add", "-A")
    c = git(me, "commit", "-m", "H-2: Remove IntelliRig")
    out = c.stdout + c.stderr
    assert c.returncode == 0, out
    assert "it is judged by the removal check" in out, out
    replay = rig(me, "gates", "--ci", f"{base}..HEAD")
    assert replay.returncode == 0, replay.stdout + replay.stderr
    assert "passes" in replay.stdout and "REFUSED" not in replay.stdout, replay.stdout
    ledger = "rig/records/sessions.jsonl"
    if ledger not in git(me, "show", "--name-only", "--format=", "HEAD").stdout.split():
        (me / ledger).parent.mkdir(parents=True, exist_ok=True)
        (me / ledger).write_text('{"agent": "claude-code"}\n', encoding="utf-8")
        git(me, "add", "-f", ledger)
        amended = git(me, "-c", "core.hooksPath=/nonexistent-h39", "commit", "-q", "--amend", "--no-edit")
        assert amended.returncode == 0, amended.stdout + amended.stderr
    assert ledger in git(me, "show", "--name-only", "--format=", "HEAD").stdout.split()
    replay = rig(me, "gates", "--ci", f"{base}..HEAD")
    assert replay.returncode == 0, replay.stdout + replay.stderr
    assert "passes" in replay.stdout and "REFUSED" not in replay.stdout, replay.stdout


def test_a_member_clone_after_the_removal_commits_with_the_note_and_leave_works_without_a_config(adopted, tmp_path):
    """A28."""
    me = adopted
    git(me, "push", "-q", "origin", "HEAD")
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(tmp_path / "team.git"), str(other))
    assert rig(other, "join").returncode == 0
    assert rig(me, "remove", "--branch", "drop").returncode == 0
    git(me, "add", "-A")
    assert git(me, "commit", "-m", "H-2: Remove IntelliRig").returncode == 0
    git(me, "push", "-q", "origin", "drop:" + git(other, "branch", "--show-current").stdout.strip())
    assert git(other, "pull", "-q").returncode == 0
    assert not (other / "rig.config.json").exists()
    (other / "app.py").write_text("print(5)\n")
    git(other, "add", "app.py")
    c = git(other, "commit", "-m", "after the removal")
    assert c.returncode == 0 and "rig leave" in c.stderr, c.stdout + c.stderr
    r = rig(other, "leave")
    assert r.returncode == 0, r.stdout + r.stderr
    assert not any("intellirig-hook" in p.read_text(errors="replace")
                   for p in (other / ".git/hooks").iterdir() if p.is_file())


def test_a_committed_config_deleted_in_the_working_tree_keeps_the_harness_in_force(adopted):
    """A30."""
    me = adopted
    (me / "rig.config.json").unlink()
    (me / "app.py").write_text("print(4)\n")
    git(me, "add", "app.py")
    c = git(me, "commit", "-m", "no unit")
    assert c.returncode != 0, c.stdout + c.stderr
    payload = {"session_id": "s", "cwd": str(me), "tool_name": "Bash",
               "tool_input": {"command": "git commit -m x"}}
    g = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                       capture_output=True, text=True, env={**ENV, "CLAUDE_PROJECT_DIR": str(me)}, cwd=me)
    assert "not set up here" not in g.stderr
    decision = (json.loads(g.stdout).get("hookSpecificOutput") or {}).get("permissionDecision") if g.stdout.strip() else None
    assert decision in ("ask", "deny"), g.stdout + g.stderr


def test_a_removal_made_by_hand_is_refused_and_rig_removes_passes(adopted, tmp_path):
    """A32, judged locally."""
    me = adopted
    partial = tmp_path / "partial"
    shutil.copytree(me, partial)
    (partial / "rig.config.json").unlink()
    shutil.rmtree(partial / "rig", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    git(partial, "add", "-A")
    c = git(partial, "commit", "-m", "H-2: Remove IntelliRig by hand")
    out = c.stdout + c.stderr
    assert c.returncode != 0 and "session guard's entries in .claude/settings.json" in out and "rig remove" in out

    unrecorded = tmp_path / "unrecorded"
    shutil.copytree(me, unrecorded)
    assert rig(unrecorded, "remove", "--branch", "drop").returncode == 0
    log = unrecorded / "docs/history/harness-log.md"
    git(unrecorded, "checkout", "HEAD", "--", "docs/history/harness-log.md")   # the entry taken back out
    git(unrecorded, "add", "-A")
    c = git(unrecorded, "commit", "-m", "H-2: Remove IntelliRig")
    out = c.stdout + c.stderr
    assert c.returncode != 0 and "without the removal entry" in out, out
    assert log.is_file()


# ------------------------------------------------------------------ not installed

def _bare_path() -> str:
    """A PATH with git and a shell on it, and no rig."""
    dirs = {str(Path(shutil.which("git")).parent)}
    sh = shutil.which("sh")
    if sh:
        dirs.add(str(Path(sh).parent))
    return os.pathsep.join(sorted(dirs))


@pytest.mark.parametrize("state", ["project", "removed", "personal"])
def test_the_hook_and_the_guard_without_the_package(tmp_path, state):
    """A29: the hook and the guard's fallback command, with no IntelliRig to run."""
    sh = shutil.which("sh")
    if not sh:
        pytest.skip("no POSIX shell to run a git hook with")
    me = team(tmp_path)
    if state == "personal":
        assert install(me, {"agents": ["claude-code"], "mode": "personal"}).returncode == 0
    else:
        assert install(me, {"agents": ["claude-code"]}).returncode == 0
        git(me, "add", "-A")
        assert git(me, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
        if state == "removed":
            assert rig(me, "remove", "--branch", "drop").returncode == 0
            git(me, "add", "-A")
            assert git(me, "commit", "-m", "H-2: Remove IntelliRig").returncode == 0
    from intellirig import githooks
    hook = me / ".git/hooks/pre-commit"
    hook.write_text(githooks.render("pre-commit", python=str(tmp_path / "no-python-here")), newline="\n")
    env = {**ENV, "PATH": _bare_path()}
    env.pop("PYTHONPATH", None)
    h = subprocess.run([sh, str(hook)], cwd=me, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    settings = json.loads((SOURCE / "adapters/claude-code/settings.example.json").read_text())
    command = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    g = subprocess.run([sh, "-c", command], cwd=me, capture_output=True, text=True,
                       env={**env, "CLAUDE_PROJECT_DIR": str(me)}, input="{}")
    if state == "project":
        assert h.returncode == 1 and "rig join" in h.stderr and "pull" in h.stderr, h.stderr
        assert g.returncode == 2 and "rig join" in g.stderr and "pull" in g.stderr, g.stderr
    elif state == "removed":
        assert h.returncode == 0 and "not set up here" in h.stderr and "rig leave" in h.stderr, h.stderr
        assert g.returncode == 0 and "let through" in g.stderr, g.stderr
    else:
        assert h.returncode == 1 and "rig remove" in h.stderr and "reinstall" in h.stderr.lower(), h.stderr
        assert g.returncode == 2 and "rig remove" in g.stderr, g.stderr


# ------------------------------------------- H-26: the guard's fallback, with the shell alone

ADAPTER = SOURCE / "adapters" / "claude-code"
# A program a hook command would start: one of these words where a command begins (H-23 A7's check).
EXTERNAL = __import__("re").compile(r"(?:^|[;|&(!{]|\b(?:if|while|until|then|do|else|elif)\b|\$\()\s*"
                                    r"(grep|sed|awk|cat|cut|tr|head|tail|find|xargs|sort|wc)\b")
# The reading of 0.19.0 and before, which starts grep.
OLD_READING = "if grep -q '\"mode\": *\"personal\"' \"$d/rig.config.json\" 2>/dev/null; then"
NEW_READING = ("p=\"\"; if [ -f \"$d/rig.config.json\" ]; then while IFS= read -r l || [ -n \"$l\" ]; do case \"$l\" in "
               "*'\"mode\":\"personal\"'*|*'\"mode\": \"personal\"'*) p=1 ;; esac; done < \"$d/rig.config.json\"; fi; "
               "if [ -n \"$p\" ]; then")


# H-35 E: the Stop event's own command. With rig missing it lets the session end (exit 0): exit 2 on Stop keeps
# Claude Code from stopping, and a session was sent back until Claude Code's own cap ended it (tier 3, a05).
STOP_COMMAND = "rig guard claude-code || exit 0"


def template_commands() -> list[str]:
    settings = json.loads((ADAPTER / "settings.example.json").read_text(encoding="utf-8"))
    return sorted({h["command"] for groups in settings["hooks"].values() for g in groups for h in g["hooks"]})


def guard_command() -> str:
    """The command every event but Stop runs: the guard, and its fallback when rig is missing."""
    return next(c for c in template_commands() if c != STOP_COMMAND)


def event_commands() -> list[tuple[str, str]]:
    """(event, command) for every hook the template registers."""
    settings = json.loads((ADAPTER / "settings.example.json").read_text(encoding="utf-8"))
    return [(event, h["command"]) for event, groups in settings["hooks"].items() for g in groups for h in g["hooks"]]


def test_a_hook_command_starts_no_program_but_git_and_rig():
    """H-26 A1, H-35 A13: the template's commands and what both surfaces allow. The tool-call guard is one command
    on every event but Stop, which has its own."""
    commands = template_commands()
    assert STOP_COMMAND in commands and len(commands) == 2, commands
    guard = next(c for c in commands if c != STOP_COMMAND)
    assert NEW_READING in guard and OLD_READING not in guard
    assert {c for e, c in event_commands() if e == "Stop"} == {STOP_COMMAND}
    assert {c for e, c in event_commands() if e != "Stop"} == {guard}
    assert EXTERNAL.search(OLD_READING)                                     # the check sees what 0.19.0 started
    for name, rel in (("surface.fragment.json", ".claude/settings.json"),
                      ("surface.personal.json", ".claude/settings.local.json")):
        allowed = json.loads((ADAPTER / name).read_text(encoding="utf-8"))["settings_files"][rel]
        assert allowed["allowed_commands"] == commands, name                # every template command, and no other
        # H-29 A24 (Amendment 1): a compaction is recorded when it has completed, so nothing registers PreCompact.
        assert {"PreToolUse", "Stop", "SessionStart", "PostCompact"} == set(allowed["allowed_events"]), name
        for command in allowed["allowed_commands"]:
            assert not EXTERNAL.search(command), (name, EXTERNAL.search(command).group(0))
    settings = json.loads((ADAPTER / "settings.example.json").read_text(encoding="utf-8"))
    assert {"PreToolUse", "Stop", "SessionStart", "PostCompact"} == set(settings["hooks"])


@pytest.mark.parametrize("config, says, code", [
    ('{\n  "mode": "personal"\n}\n', "your personal setup is here", 2),
    ('{"mode":"personal"}', "your personal setup is here", 2),
    ('{\n  "mode": "project"\n}\n', "then run rig join", 2),
    ("only in HEAD", "then run rig join", 2),
    (None, "let through", 0),
])
def test_the_fallback_reads_the_setup_with_the_shell_alone(tmp_path, config, says, code):
    """H-26 A2: `PATH` holds git and sh and nothing else, as on a machine with no IntelliRig."""
    import re
    sh = shutil.which("sh")
    if not sh:
        pytest.skip("no POSIX shell to run a hook command with")
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    (repo / "app.py").write_text("x = 1\n")
    if config is not None:
        (repo / "rig.config.json").write_text('{\n  "mode": "project"\n}\n' if config == "only in HEAD" else config,
                                              encoding="utf-8", newline="\n")
    git(repo, "add", "-A")
    assert git(repo, "commit", "-qm", "start").returncode == 0
    if config == "only in HEAD":
        (repo / "rig.config.json").unlink()
    env = {**ENV, "PATH": _bare_path(), "CLAUDE_PROJECT_DIR": str(repo)}
    env.pop("PYTHONPATH", None)
    for event, command in event_commands():
        g = subprocess.run([sh, "-c", command], cwd=repo, capture_output=True, text=True, env=env, input="{}")
        if event == "Stop":                          # H-35 A13: the session ends, whatever the setup, and says nothing
            assert g.returncode == 0, (event, g.returncode, g.stderr)
        else:
            assert g.returncode == code and says in g.stderr, (event, g.returncode, g.stderr)
        # Nothing else on stderr but the shell saying it found no rig: no program was looked for and missed.
        other = [ln for ln in g.stderr.splitlines() if ln.strip() and not ln.startswith("rig guard")
                 and not re.search(r"\brig: (?:command )?not found", ln)]
        assert other == [], other


def _to_0_19_0(me: Path, settings_rel: str) -> None:
    """Give a setup the hooks and the surface 0.19.0 wrote: the grep reading, and no session or compaction event."""
    settings = me / settings_rel
    doc = json.loads(settings.read_text(encoding="utf-8"))
    for event in ("SessionStart", "PostCompact"):
        doc["hooks"].pop(event)
    text = json.dumps(doc, indent=2).replace(json.dumps(NEW_READING)[1:-1], json.dumps(OLD_READING)[1:-1])
    assert json.dumps(OLD_READING)[1:-1] in text
    settings.write_text(text + "\n", encoding="utf-8", newline="\n")
    surface = me / "rig" / "surface.json"
    doc = json.loads(surface.read_text(encoding="utf-8"))
    allowed = doc["settings_files"][settings_rel]
    allowed["allowed_events"] = [e for e in allowed["allowed_events"] if e not in ("SessionStart", "PostCompact")]
    allowed["allowed_commands"] = [c.replace(NEW_READING, OLD_READING) for c in allowed["allowed_commands"]]
    surface.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")


@pytest.mark.parametrize("mode, settings_rel", [("project", ".claude/settings.json"),
                                                ("personal", ".claude/settings.local.json")])
def test_an_update_moves_a_setup_from_the_0_19_0_hooks(tmp_path, mode, settings_rel):
    """H-26 A4: no migration; `rig update` replaces the guard's hooks and adds to the surface."""
    me = team(tmp_path)
    answers = {"agents": ["claude-code"]} if mode == "project" else {"agents": ["claude-code"], "mode": "personal"}
    assert install(me, answers).returncode == 0
    if mode == "project":
        git(me, "add", "-A")
        assert git(me, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    _to_0_19_0(me, settings_rel)
    assert rig(me, "surface").returncode == 0                               # a consistent 0.19.0 setup
    out = answered(me, IN_PLACE, ENV, "--refresh")      # H-30: the old setup kept in place; rewritten at this version
    assert out.returncode == 0, out.stdout + out.stderr
    hooks = json.loads((me / settings_rel).read_text(encoding="utf-8"))["hooks"]
    assert {"PreToolUse", "Stop", "SessionStart", "PostCompact"} == set(hooks)
    commands = {h["command"] for groups in hooks.values() for g in groups for h in g["hooks"]}
    assert commands == set(template_commands())                             # the new command in every hook
    allowed = json.loads((me / "rig" / "surface.json").read_text(encoding="utf-8"))["settings_files"][settings_rel]
    assert {"SessionStart", "PostCompact"} <= set(allowed["allowed_events"])
    assert set(template_commands()) <= set(allowed["allowed_commands"])
    check = rig(me, "surface")
    assert check.returncode == 0, check.stdout + check.stderr


def _to_0_22_0(me: Path, settings_rel: str) -> None:
    """Give a setup the hooks and the surface 0.20.0 to 0.22.0 wrote: the guard under PreCompact, where it now
    registers PostCompact."""
    settings = me / settings_rel
    doc = json.loads(settings.read_text(encoding="utf-8"))
    doc["hooks"]["PreCompact"] = doc["hooks"].pop("PostCompact")
    settings.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
    surface = me / "rig" / "surface.json"
    doc = json.loads(surface.read_text(encoding="utf-8"))
    allowed = doc["settings_files"][settings_rel]
    allowed["allowed_events"] = ["PreCompact" if e == "PostCompact" else e for e in allowed["allowed_events"]]
    surface.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")


@pytest.mark.parametrize("mode, settings_rel", [("project", ".claude/settings.json"),
                                                ("personal", ".claude/settings.local.json")])
def test_h29_a24_an_update_moves_the_guard_from_precompact_to_postcompact(tmp_path, mode, settings_rel):
    """H-29 A24 (Amendments 1 and 2): no migration; `rig update` registers the guard where a compaction has
    completed and takes it out of PreCompact, where a guard that could not start refused the compaction. The
    surface allows PostCompact in both modes. H-39 Amendment 1: from 0.25.6 an update only adds to a project's
    surface, so in project mode PreCompact stays allowed with nothing registered there; in personal mode the
    surface is written whole and no longer holds it."""
    me = team(tmp_path)
    answers = {"agents": ["claude-code"]} if mode == "project" else {"agents": ["claude-code"], "mode": "personal"}
    assert install(me, answers).returncode == 0
    if mode == "project":
        git(me, "add", "-A")
        assert git(me, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    _to_0_22_0(me, settings_rel)
    assert rig(me, "surface").returncode == 0                               # a consistent 0.22.0 setup
    out = answered(me, IN_PLACE, ENV, "--refresh")      # H-30: the old setup kept in place; rewritten at this version
    assert out.returncode == 0, out.stdout + out.stderr
    hooks = json.loads((me / settings_rel).read_text(encoding="utf-8"))["hooks"]
    assert {"PreToolUse", "Stop", "SessionStart", "PostCompact"} == set(hooks)      # the guard is gone from PreCompact
    assert [h["command"] for g in hooks["PostCompact"] for h in g["hooks"]] == [guard_command()]
    allowed = json.loads((me / "rig" / "surface.json").read_text(encoding="utf-8"))["settings_files"][settings_rel]
    assert "PostCompact" in allowed["allowed_events"]
    assert ("PreCompact" in allowed["allowed_events"]) == (mode == "project")       # H-39 Amendment 1
    check = rig(me, "surface")
    assert check.returncode == 0, check.stdout + check.stderr


def _to_0_25_2(me: Path, settings_rel: str) -> None:
    """Give a setup the hooks and the surface 0.25.2 wrote: the tool-call guard's command under Stop too, and only
    that command on the surface."""
    settings = me / settings_rel
    doc = json.loads(settings.read_text(encoding="utf-8"))
    for g in doc["hooks"]["Stop"]:
        for h in g["hooks"]:
            if h.get("command") == STOP_COMMAND:
                h["command"] = guard_command()
    settings.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")
    surface = me / "rig" / "surface.json"
    doc = json.loads(surface.read_text(encoding="utf-8"))
    allowed = doc["settings_files"][settings_rel]
    allowed["allowed_commands"] = [c for c in allowed["allowed_commands"] if c != STOP_COMMAND]
    surface.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8", newline="\n")


@pytest.mark.parametrize("mode, settings_rel", [("project", ".claude/settings.json"),
                                                ("personal", ".claude/settings.local.json")])
def test_h35_a13_an_update_gives_stop_its_own_command(tmp_path, mode, settings_rel):
    """H-35 A13: no migration; `rig update` puts the Stop event's own command in the settings and on the surface,
    in both modes, and the other events keep the guard's."""
    me = team(tmp_path)
    answers = {"agents": ["claude-code"]} if mode == "project" else {"agents": ["claude-code"], "mode": "personal"}
    assert install(me, answers).returncode == 0
    if mode == "project":
        git(me, "add", "-A")
        assert git(me, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    _to_0_25_2(me, settings_rel)
    hooks = json.loads((me / settings_rel).read_text(encoding="utf-8"))["hooks"]
    assert STOP_COMMAND not in json.dumps(hooks)
    assert rig(me, "surface").returncode == 0                               # a consistent 0.25.2 setup
    out = answered(me, IN_PLACE, ENV, "--refresh")
    assert out.returncode == 0, out.stdout + out.stderr
    hooks = json.loads((me / settings_rel).read_text(encoding="utf-8"))["hooks"]
    assert [h["command"] for g in hooks["Stop"] for h in g["hooks"]] == [STOP_COMMAND]
    for event in ("PreToolUse", "SessionStart", "PostCompact"):
        assert {h["command"] for g in hooks[event] for h in g["hooks"]} == {guard_command()}, event
    allowed = json.loads((me / "rig" / "surface.json").read_text(encoding="utf-8"))["settings_files"][settings_rel]
    assert {STOP_COMMAND, guard_command()} <= set(allowed["allowed_commands"])
    check = rig(me, "surface")
    assert check.returncode == 0, check.stdout + check.stderr


def test_h29_a24_the_merge_both_modes_share_keeps_a_hook_that_is_not_the_guards():
    """H-29 A24 (Amendments 1 and 2): `personal.merge_guard_hooks`, which the team's settings and a personal
    setup's both go through. Under an event the template no longer names, the guard's hook leaves a group and the
    group's other hook stays; a hook written without a group stays; an event left empty goes. What the project
    added to its surface for such a hook is not kept by an update (D-H-29-6)."""
    from intellirig import personal
    template = json.loads((ADAPTER / "settings.example.json").read_text(encoding="utf-8"))
    guard = {"type": "command", "command": guard_command(), "timeout": 10}
    older = {"type": "command", "command": 'python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/rig_guard.py"'}
    theirs = {"type": "command", "command": "echo theirs"}
    settings = {"permissions": {"allow": ["Read"]}, "hooks": {
        "PreCompact": [{"hooks": [guard, theirs]}, {"hooks": [older]}, theirs],
        "Notification": [{"hooks": [guard]}],
        "SessionEnd": [{"matcher": "clear", "hooks": [theirs]}],
        "Stop": [{"hooks": [older]}, {"hooks": [theirs]}]}}
    personal.merge_guard_hooks(settings, template)
    hooks = settings["hooks"]
    assert hooks["PreCompact"] == [{"hooks": [theirs]}, theirs]
    assert "Notification" not in hooks and hooks["SessionEnd"] == [{"matcher": "clear", "hooks": [theirs]}]
    assert hooks["Stop"] == [{"hooks": [theirs]}] + template["hooks"]["Stop"]
    assert set(template["hooks"]) <= set(hooks) and settings["permissions"] == {"allow": ["Read"]}
    again = json.loads(json.dumps(settings))
    personal.merge_guard_hooks(again, template)
    assert again == settings                                                # a second update changes nothing
