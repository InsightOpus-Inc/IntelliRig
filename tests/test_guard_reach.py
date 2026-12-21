"""Every guard entry can fire (H-13 Amendment 4, row A13). Tier 3 found that Claude Code never sent Read or Grep to
the guard, so the entry that keeps secret files out of the transcript never fired. The hook now sends them, `rig guard
lint` refuses an entry an installed agent's hooks never send to the guard (Cursor's reads are reported, D-H-13-2), and
`rig update` brings an older project's hooks up to date while keeping the project's own."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from update_answers import IN_PLACE, answered                                   # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": CORE}
for k in ("CLAUDE_PROJECT_DIR", "RIG_PROJECT_DIR", "RIG_GUARD_OWN", "RIG_GUARD_CHOICES", "RIG_GUARD_REGISTRY"):
    ENV.pop(k, None)

OLD_MATCHER = "Bash|PowerShell|Write|Edit|MultiEdit|NotebookEdit"            # 0.12.0's
NEW_MATCHER = "Bash|PowerShell|Read|Grep|Write|Edit|MultiEdit|NotebookEdit"


def rig(cwd, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *map(str, args)], cwd=cwd, capture_output=True,
                          text=True, env=ENV)


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=ENV)


def set_up(where: Path, agents: list[str]) -> Path:
    target = where / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = where / "answers.json"
    answers.write_text(json.dumps({"requirement": "none", "agents": agents, "stack": ["python"]}))
    r = rig(where, "init", "--target", target, "--answers", answers)
    assert r.returncode == 0, r.stdout + r.stderr
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: Bootstrap the harness").returncode == 0
    return target


@pytest.fixture(scope="module")
def claude_project(tmp_path_factory):
    return set_up(tmp_path_factory.mktemp("cc"), ["claude-code"])


def guard(root: Path, tool: str, **ti) -> tuple[str, str]:
    payload = {"session_id": "s", "cwd": str(root), "tool_name": tool, "tool_input": ti}
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                       capture_output=True, text=True, cwd=root, env={**ENV, "CLAUDE_PROJECT_DIR": str(root)})
    spec = (json.loads(r.stdout) if r.stdout.strip() else {}).get("hookSpecificOutput") or {}
    return spec.get("permissionDecision", "allow"), spec.get("permissionDecisionReason", "")


def matchers(root: Path) -> list[str]:
    doc = json.loads((root / ".claude/settings.json").read_text())
    return [g.get("matcher") for g in doc["hooks"]["PreToolUse"]]


def test_claude_code_sends_reads_to_the_guard_and_a_secret_file_is_refused(claude_project):
    assert NEW_MATCHER in matchers(claude_project)
    (claude_project / ".env").write_text("TOKEN=not-a-real-one\n")
    for tool, ti in (("Read", {"file_path": str(claude_project / ".env")}),
                     ("Grep", {"pattern": "TOKEN", "path": str(claude_project / ".env")})):
        decision, why = guard(claude_project, tool, **ti)
        assert decision == "deny" and "no-secret-values-in-the-transcript" in why, (tool, why)
    # An ordinary read goes through, and so does a read while the guard has nothing to say.
    assert guard(claude_project, "Read", file_path=str(claude_project / "src/app.py"))[0] == "allow"


def test_the_lint_refuses_an_entry_the_hooks_never_send_and_names_it(claude_project, tmp_path):
    settings = claude_project / ".claude/settings.json"
    before = settings.read_text()
    try:
        settings.write_text(before.replace(NEW_MATCHER, OLD_MATCHER))
        out = rig(claude_project, "guard", "lint")
        assert out.returncode == 1
        assert ("guard entry secret_file_read_by_tool checks Read, Grep, which claude-code's hooks in "
                ".claude/settings.json never send to the guard") in out.stdout and "rig update" in out.stdout
    finally:
        settings.write_text(before)
    assert rig(claude_project, "guard", "lint").returncode == 0


def test_for_cursor_an_entry_on_reads_is_reported_not_refused(tmp_path):
    p = set_up(tmp_path, ["claude-code", "cursor"])
    out = rig(p, "guard", "lint")
    assert out.returncode == 0, out.stdout + out.stderr
    assert ("note: guard entry secret_file_read_by_tool checks Read, Grep, which Cursor does not send to the guard: "
            "it cannot fire in Cursor (D-H-13-2)") in out.stdout


def test_an_update_brings_the_hooks_up_to_date_and_keeps_the_projects_own(tmp_path):
    p = set_up(tmp_path, ["claude-code"])
    settings = p / ".claude/settings.json"
    doc = json.loads(settings.read_text().replace(NEW_MATCHER, OLD_MATCHER))
    own = {"matcher": "WebFetch", "hooks": [{"type": "command", "command": "echo ours"}]}
    doc["hooks"]["PreToolUse"].append(own)
    settings.write_text(json.dumps(doc, indent=2))
    # Not committed: with this package the gates refuse the old hooks (the lint above), which is the point.
    lint = rig(p, "guard", "lint")
    assert lint.returncode == 1 and "rig update" in lint.stdout
    out = answered(p, IN_PLACE, ENV, "--refresh")      # H-30: the old hooks kept in place; rewritten at this version
    assert out.returncode == 0, out.stdout + out.stderr
    got = json.loads(settings.read_text())["hooks"]["PreToolUse"]
    assert NEW_MATCHER in [g.get("matcher") for g in got] and OLD_MATCHER not in [g.get("matcher") for g in got]
    assert own in got
    assert rig(p, "guard", "lint").returncode == 0


# ---------------------------------------------------------------- A15: silence is the guard's allow (Amendment 5)

def raw_guard(root: Path, tool: str, **ti):
    payload = {"session_id": "s", "cwd": str(root), "tool_name": tool, "tool_input": ti}
    return subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                          capture_output=True, text=True, cwd=root, env={**ENV, "CLAUDE_PROJECT_DIR": str(root)})


def test_an_allowed_call_gets_no_decision_so_the_persons_own_permissions_apply(claude_project):
    """Claude Code takes a hook's `allow` as permission given and skips the person's own rules and prompts; tier 3
    found a command outside the session's allowed list run for that reason. Nothing is printed for an allow."""
    for tool, ti in (("Bash", {"command": "git status"}), ("Read", {"file_path": str(claude_project / "src/app.py")})):
        r = raw_guard(claude_project, tool, **ti)
        assert r.returncode == 0 and r.stdout.strip() == "", (tool, r.stdout)
    warned = raw_guard(claude_project, "Bash", command="rig gates 2>&1 | tail -5")
    spec = json.loads(warned.stdout)["hookSpecificOutput"]
    assert "permissionDecision" not in spec and "never-truncate-a-gate" in spec["additionalContext"]
    denied = raw_guard(claude_project, "Bash", command='git commit --no-verify -m "x"')
    spec = json.loads(denied.stdout)["hookSpecificOutput"]
    assert spec["permissionDecision"] == "deny" and "never-bypass-a-gate" in spec["permissionDecisionReason"]
