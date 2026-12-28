"""Personal mode (H-20): one member's harness in their own clone of a team's repository, nothing of it committed.

Each test builds a team's repository (a bare remote) and one member's clone of it, and runs the package from this
clone's source, the way it runs installed (tests/test_bootstrap.py does the same)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
if CORE not in sys.path:
    sys.path.insert(0, CORE)
ENV = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.com",
       "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}

PLAN = """---
approved:
  by: null
---
# {title}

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


def run(*args, cwd=None, env=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True,
                          env=env or ENV, stdin=subprocess.DEVNULL)


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)


def rig(cwd, *args):
    return run("-m", "intellirig", *args, cwd=cwd)


def install(target, answers, *flags):
    path = target.parent / "answers.json"
    path.write_text(json.dumps(answers))
    return run("-m", "intellirig", "init", "--target", target, "--answers", path, *flags)


def tracked_bytes(repo) -> dict:
    return {rel: (repo / rel).read_bytes() for rel in git(repo, "ls-files").stdout.split()}


def guard(root, tool, **ti) -> str:
    payload = {"session_id": "s", "cwd": str(root), "tool_name": tool, "tool_input": ti}
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                       capture_output=True, text=True, env={**ENV, "CLAUDE_PROJECT_DIR": str(root)}, cwd=root)
    spec = (json.loads(r.stdout) if r.stdout.strip() else {}).get("hookSpecificOutput") or {}
    return spec.get("permissionDecision", "allow") + " " + spec.get("permissionDecisionReason", "")


def team(tmp_path, mcp: bool = False, agents_md: bool = False):
    """A team's repository with two committers, and this member's clone of it."""
    bare, me = tmp_path / "team.git", tmp_path / "me"
    tmp_path.mkdir(parents=True, exist_ok=True)
    git(tmp_path, "init", "-q", "--bare", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(me))
    if agents_md:
        (me / "AGENTS.md").write_text("# The team's instructions\n")
    else:
        (me / "CLAUDE.md").write_text("# The team's instructions\n")
    (me / ".claude").mkdir()
    (me / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]}}) + "\n")
    (me / ".gitignore").write_text("dist/\n")
    (me / "pyproject.toml").write_text('[project]\nname = "x"\nversion = "0"\n')
    (me / "app.py").write_text("print(1)\n")
    if mcp:
        (me / ".mcp.json").write_text(json.dumps({"mcpServers": {"team-server": {"command": "node", "args": ["s.js"]}}}) + "\n")
    git(me, "add", "-A")
    git(me, "commit", "-qm", "team start")
    git(me, "-c", "user.email=b@example.com", "-c", "user.name=b", "commit", "-q", "--allow-empty", "-m", "by b")
    git(me, "push", "-q", "origin", "HEAD")
    return me


BEFORE: dict = {}                       # each personal project's tracked files before its install


@pytest.fixture
def personal(tmp_path):
    """A9's project: a member's clone, set up in personal mode with Claude Code and plans required."""
    me = team(tmp_path)
    before = tracked_bytes(me)
    r = install(me, {"agents": ["claude-code"], "mode": "personal", "plan_enforce": True})
    assert r.returncode == 0, r.stdout + r.stderr
    BEFORE[me] = before
    return me


def test_a_personal_install_changes_nothing_the_team_shares(personal):
    """A9."""
    me = personal
    assert git(me, "status", "--porcelain").stdout.strip() == ""
    assert tracked_bytes(me) == BEFORE[me]                               # every tracked file byte-identical
    exclude = (me / ".git/info/exclude").read_text()
    assert "# intellirig personal setup" in exclude and "/rig/" in exclude and "/rig.config.json" in exclude
    local = json.loads((me / ".claude/settings.local.json").read_text())
    assert "PreToolUse" in local["hooks"] and "Stop" in local["hooks"]
    assert "rig guard claude-code" in json.dumps(local["hooks"])
    assert "rig guard" not in (me / ".claude/settings.json").read_text()
    text = (me / "CLAUDE.local.md").read_text()
    assert "@rig/memory.md" in text.split() and "personal harness" in text
    assert (me / "rig/fast-gates.txt").is_file() and (me / "rig/history/harness-log.md").is_file()
    assert not (me / "docs").exists() and not (me / ".githooks").exists()
    v = rig(me, "verify")
    assert v.returncode == 0, v.stdout
    assert "the harness's files are excluded in this clone and none is tracked" in v.stdout


def test_a_member_commits_under_an_approved_plan_with_the_teams_subject(personal):
    """A10."""
    me = personal
    (me / "app.py").write_text("print(2)\n")
    git(me, "add", "app.py")
    held = git(me, "commit", "-m", "Fix the greeting")
    assert held.returncode != 0 and "no open plan" in held.stdout + held.stderr
    plan = me / "rig/plans/phase-1.1-plan.md"
    plan.write_text(PLAN.format(title="Phase 1.1: Fix the greeting"))
    a = rig(me, "approve", "rig/plans/phase-1.1-plan.md", "--message", "approved", "--at", "2026-12-11T00:00:00Z")
    assert a.returncode == 0, a.stdout + a.stderr
    from intellirig import __version__
    # A strike: an occurrence recorded in the rule's overlay, as a project records one on a seed rule.
    (me / "rig/rules/local-state-is-not-evidence.md").write_text(
        f"---\nextends: intellirig/local-state-is-not-evidence@{__version__}\noccurrences:\n- '2026-12-11'\n---\n")
    assert rig(me, "regen").returncode == 0
    c = git(me, "commit", "-m", "Fix the greeting")                     # the team's subject, no unit label
    assert c.returncode == 0, c.stdout + c.stderr
    assert git(me, "show", "--name-only", "--format=", "HEAD").stdout.split() == ["app.py"]
    assert git(me, "status", "--porcelain").stdout.strip() == ""
    s = rig(me, "status", "--no-open")
    assert "mode        personal" in s.stdout and "history tools" in s.stdout, s.stdout
    for args in (("receipts",), ("story",), ("settlement",), ("scorecard", "--trend"), ("memory", "--replay")):
        r = rig(me, *args)
        assert r.returncode == 0 and "personal setup" in r.stdout and "committed" in r.stdout, (args, r.stdout)


@pytest.mark.parametrize("rel", ["rig.config.json", "rig/constitution.md", "CLAUDE.local.md", ".claude/settings.local.json"])
def test_a_commit_that_stages_a_harness_file_is_refused(personal, rel):
    """A11."""
    me = personal
    assert git(me, "add", "-f", rel).returncode == 0
    c = git(me, "commit", "-m", "Sneak")
    out = c.stdout + c.stderr
    assert c.returncode != 0 and f"personal: {rel} is a file of your personal harness" in out and "rig promote" in out


def test_the_plan_gate_reads_closures_from_the_working_logs(personal):
    """A12."""
    me = personal
    for n in (2, 3):
        (me / f"rig/plans/phase-1.{n}-plan.md").write_text(PLAN.format(title=f"Phase 1.{n}: work"))
    assert rig(me, "approve", "rig/plans/phase-1.2-plan.md", "--message", "approved",
               "--at", "2026-12-11T00:00:00Z").returncode == 0
    log = me / "rig/history/change-log.md"
    log.write_text(log.read_text() + "\n- **2026-12-11** Phase 1.2: work\n"
                   "  **Trigger:** [cause:planned plan:rig/plans/phase-1.2-plan.md audit:waived] the work\n")
    assert rig(me, "approve", "rig/plans/phase-1.3-plan.md", "--message", "approved",
               "--at", "2026-12-11T00:01:00Z").returncode == 0
    status = rig(me, "plan_gate", "--status").stdout
    assert "phase-1.2-plan.md" not in status and "phase-1.3-plan.md: approved" in status, status
    (me / "app.py").write_text("print(3)\n")
    git(me, "add", "app.py")
    assert rig(me, "regen").returncode == 0
    c = git(me, "commit", "-m", "Third change")
    assert c.returncode == 0, c.stdout + c.stderr


def test_join_registers_the_servers_only_where_the_project_does_not(tmp_path):
    """A13."""
    me = team(tmp_path / "a", mcp=True)
    before = (me / ".mcp.json").read_bytes()
    r = install(me, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert (me / ".mcp.json").read_bytes() == before
    assert "claude mcp add --scope local rig-graph" in r.stdout
    assert "/.mcp.json" not in (me / ".git/info/exclude").read_text()
    other = team(tmp_path / "b")
    r = install(other, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "rig-graph" in json.loads((other / ".mcp.json").read_text())["mcpServers"]
    assert "/.mcp.json" in (other / ".git/info/exclude").read_text()
    assert git(other, "status", "--porcelain").stdout.strip() == ""


def test_agents_md_alone_is_named_and_a_teams_hooks_path_is_refused(tmp_path):
    """A14."""
    me = team(tmp_path / "a", agents_md=True)
    r = install(me, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "AGENTS.md" in r.stdout and "Project instructions" in r.stdout
    other = team(tmp_path / "b")
    git(other, "config", "core.hooksPath", ".husky")
    r = install(other, {"agents": ["claude-code"], "mode": "personal"})
    assert r.returncode == 2 and "core.hooksPath is set to .husky" in r.stdout
    assert not (other / "rig.config.json").exists()


def test_update_in_personal_mode_says_git_cannot_undo_it(personal):
    """A15."""
    me = personal
    r = rig(me, "update", "--refresh")                                  # at the version running (H-30, decision 4)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "git cannot undo" in r.stdout
    assert git(me, "status", "--porcelain").stdout.strip() == ""
    assert git(me, "diff", "--cached", "--name-only").stdout.strip() == ""


def test_the_teams_shared_settings_are_not_on_the_personal_surface(personal, tmp_path):
    """A17: a pull that changes the team's .claude/settings.json does not stop the member's agent."""
    me = personal
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", str(tmp_path / "team.git"), str(other))
    (other / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash(ls)"]},
                                                             "env": {"X": "1"}, "model": "a-model"}) + "\n")
    git(other, "commit", "-qam", "team settings")
    git(other, "push", "-q", "origin", "HEAD")
    assert git(me, "pull", "-q").returncode == 0
    assert guard(me, "Read", file_path=str(me / "app.py")).startswith("allow")
    assert rig(me, "surface").returncode == 0


@pytest.mark.parametrize("mode", ["project", "personal"])
@pytest.mark.parametrize("rel", [".claude/settings.local.json", ".claude/settings.json"])
def test_disable_all_hooks_is_refused_in_either_settings_file(tmp_path, mode, rel):
    """A23."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"], "mode": mode})
    assert r.returncode == 0, r.stdout + r.stderr
    path = me / rel
    doc = json.loads(path.read_text()) if path.is_file() else {}
    doc["disableAllHooks"] = True
    path.write_text(json.dumps(doc) + "\n")
    s = rig(me, "surface")
    assert s.returncode == 1 and "disableAllHooks" in s.stdout, s.stdout


def test_personal_mode_is_refused_where_the_project_adopted_intellirig(tmp_path):
    """A24."""
    me = team(tmp_path)
    r = install(me, {"agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    git(me, "add", "-A")
    c = git(me, "commit", "-qm", "H-1: Bootstrap the harness")                      # the project adopts it
    assert c.returncode == 0, c.stdout + c.stderr
    path = me.parent / "answers.json"
    path.write_text(json.dumps({"agents": ["claude-code"]}))
    r = run("-m", "intellirig", "init", "--target", me, "--answers", path, "--mode", "personal")
    assert r.returncode == 1 and "adopted IntelliRig" in r.stdout and "rig join" in r.stdout, r.stdout


def test_the_retention_is_asked_and_written_where_the_mode_keeps_settings(tmp_path):
    """A35."""
    probe = team(tmp_path / "probe")
    facts = json.loads(run("-m", "intellirig", "init", "--target", probe, "--inspect").stdout)
    q = next(x for x in facts["questions"] if x["key"] == "retention_days")
    assert q["default"] == 3650 and all(w in q["ask"] for w in ("images", "own machine", "prove", "older than"))
    mode = next(x for x in facts["questions"] if x["key"] == "mode")
    assert mode["default"] == "personal" and {o["value"] for o in mode["options"]} == {"project", "personal"}
    for name, answers, settings, days in (
            ("p400", {"retention_days": 400}, ".claude/settings.json", 400),
            ("pnone", {}, ".claude/settings.json", 3650),
            ("me400", {"retention_days": 400, "mode": "personal"}, ".claude/settings.local.json", 400)):
        me = team(tmp_path / name)
        r = install(me, {"agents": ["claude-code"], **answers})
        assert r.returncode == 0, r.stdout + r.stderr
        assert json.loads((me / settings).read_text())["cleanupPeriodDays"] == days
        assert json.loads((me / "rig.config.json").read_text())["memory"]["retention_days"] == days
        health = rig(me, "memory", "--health")
        assert "[PASS] 6 outside the repository" in health.stdout, (name, health.stdout)


def test_a_personal_install_names_no_install_commit(personal):
    """A8, personal mode: there is no install commit to make."""
    out = (personal / "rig/BOOTSTRAP-RECORD.md").read_text()
    assert "git add -A" not in out
    from intellirig import init
    steps = " ".join(init.personal_steps({"agents": ["claude-code"], "mode": "personal"}))
    assert "Nothing to commit" in steps and "H-1: Bootstrap the harness" not in steps and "git add" not in steps


def test_promote_proposes_the_personal_harness_on_a_branch_and_commits_nothing(personal):
    """A16, and A34 for promote."""
    me = personal
    plan = me / "rig/plans/phase-1.1-plan.md"
    plan.write_text(PLAN.format(title="Phase 1.1: Fix the greeting"))
    assert rig(me, "approve", "rig/plans/phase-1.1-plan.md", "--message", "approved",
               "--at", "2026-12-11T00:00:00Z").returncode == 0
    from intellirig import __version__
    (me / "rig/rules/local-state-is-not-evidence.md").write_text(
        f"---\nextends: intellirig/local-state-is-not-evidence@{__version__}\noccurrences:\n- '2026-12-11'\n---\n")
    assert rig(me, "regen").returncode == 0
    head = git(me, "rev-parse", "HEAD").stdout.strip()

    r = rig(me, "promote", "--branch", "adopt-intellirig")
    out = r.stdout + r.stderr
    assert r.returncode == 0, out
    assert git(me, "rev-parse", "HEAD").stdout.strip() == head                  # nothing committed
    assert git(me, "branch", "--show-current").stdout.strip() == "adopt-intellirig"
    assert "# intellirig personal setup" not in (me / ".git/info/exclude").read_text()
    shared = json.loads((me / ".claude/settings.json").read_text())
    assert shared["permissions"] == {"allow": ["Bash(ls)"]}                     # the team's keys kept
    assert "rig guard claude-code" in json.dumps(shared["hooks"]) and "Stop" in shared["hooks"]
    assert not (me / ".claude/settings.local.json").exists()
    claude = (me / "CLAUDE.md").read_text()
    assert claude.startswith("# The team's instructions") and "@rig/memory.md" in claude.split()
    assert not (me / "CLAUDE.local.md").exists()
    pyproject = (me / "pyproject.toml").read_text()
    assert "harness" in pyproject and "intellirig" in pyproject and "find-links" not in pyproject
    cfg = json.loads((me / "rig.config.json").read_text())
    assert cfg["mode"] == "project" and cfg["commit_msg"]["unit"] is True
    wf = (me / ".github/workflows/intellirig.yml").read_text()
    assert "rig gates --ci" in wf and "pull_request:" in wf and "merge_group:" in wf and "push:" in wf
    assert "pull_request_target" not in wf.split("#")[-1] and "uv sync --group harness" in wf
    surface = json.loads((me / "rig/surface.json").read_text())
    assert ".github/workflows/intellirig.yml" in surface["record_required_for"]
    harness_log = (me / "rig/history/harness-log.md").read_text()
    assert "promoted from personal mode" in harness_log and "`CLAUDE.md`" in harness_log
    # A34: the CODEOWNERS block is printed, not written.
    assert "/.github/workflows/intellirig.yml" in out and "/rig.config.json" in out and "/rig/" in out
    assert "/rig/fast-gates.txt" in out and "/.claude/settings.json" in out and "@your-org/harness-maintainers" in out
    assert not (me / "CODEOWNERS").exists() and not (me / ".github/CODEOWNERS").exists()
    v = rig(me, "verify")
    assert v.returncode == 0, v.stdout

    # The commit the person then makes passes every gate and holds what was built up.
    unit = harness_log.split("** ", 1)[1].split(":", 1)[0]
    assert git(me, "add", "-A").returncode == 0
    c = git(me, "commit", "-m", f"{unit}: Propose the harness to the team")
    assert c.returncode == 0, c.stdout + c.stderr
    committed = git(me, "show", "--name-only", "--format=", "HEAD").stdout.split()
    for rel in ("rig/plans/phase-1.1-plan.md", "rig/rules/local-state-is-not-evidence.md", "rig.config.json",
                ".github/workflows/intellirig.yml", "CLAUDE.md", ".claude/settings.json"):
        assert rel in committed, (rel, committed)


def test_promote_refuses_where_there_is_nothing_to_promote_or_the_branch_exists(personal, tmp_path):
    me = personal
    git(me, "branch", "taken")
    r = rig(me, "promote", "--branch", "taken")
    assert r.returncode == 1 and "already exists" in r.stdout
    assert "# intellirig personal setup" in (me / ".git/info/exclude").read_text()   # nothing written
    project = team(tmp_path / "p")
    assert install(project, {"agents": ["claude-code"]}).returncode == 0
    r = rig(project, "promote", "--branch", "x")
    assert r.returncode == 1 and "already in project mode" in r.stdout


def test_h39_a4_the_check_says_a_staged_starting_point_passed_and_says_none_is_set_only_when_none_is(tmp_path):
    """H-39 A4: in project mode `rig personal --check` judges a commit that sets `ci.judged_after`. With one staged
    that changes the key as it may, it said "no starting point set"."""
    from intellirig import config as rig_config, rulings
    me = team(tmp_path)
    assert install(me, {"agents": ["claude-code"]}).returncode == 0
    no_hooks = ("-c", "core.hooksPath=/nonexistent-h39")
    git(me, "add", "-A")
    assert git(me, *no_hooks, "commit", "-qm", "H-1: Bootstrap the harness").returncode == 0
    start = git(me, "rev-parse", "HEAD").stdout.strip()                # local: no remote has the bootstrap commit
    root, cfg = rig_config.load(me)
    rulings.append_plain(root, cfg, "judging-starts-after-the-bootstrap", "judging starts after the bootstrap",
                         "owner", "2026-12-28")
    git(me, "add", "rig/records/rulings.json")
    assert git(me, *no_hooks, "commit", "-qm", "H-2: Record the ruling").returncode == 0

    none = rig(me, "personal", "--check")
    assert none.returncode == 0 and "and no starting point set" in none.stdout, none.stdout
    assert "starting point:" not in none.stdout, none.stdout

    doc = json.loads((me / "rig.config.json").read_text(encoding="utf-8"))
    doc.setdefault("ci", {})["judged_after"] = {"commit": start, "ruled": "judging-starts-after-the-bootstrap"}
    (me / "rig.config.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    log = me / "docs/history/harness-log.md"
    top, sep, rest = log.read_text(encoding="utf-8").partition("\n- **")
    log.write_text(f"{top}\n- **2026-12-28** H-2: Judging starts after the bootstrap\n  **Trigger:** [cause:planned] "
                   f"`ci.judged_after` in `rig.config.json` names {start[:12]}\n{sep}{rest}", encoding="utf-8")
    assert rig(me, "regen").returncode == 0
    git(me, "add", "rig.config.json", "docs/history/harness-log.md", "rig/records/causal-graph.json")
    passed = rig(me, "personal", "--check")
    assert passed.returncode == 0, passed.stdout + passed.stderr
    assert passed.stdout.strip() == "starting point: the commit sets ci.judged_after as it may", passed.stdout

    doc["ci"]["judged_after"]["ruled"] = "no-such-ruling"              # one that does not pass says only what is wrong
    (me / "rig.config.json").write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    git(me, "add", "rig.config.json")
    refused = rig(me, "personal", "--check")
    assert refused.returncode == 1 and "does not hold in force" in refused.stdout, refused.stdout
    assert "as it may" not in refused.stdout and "no starting point set" not in refused.stdout, refused.stdout
