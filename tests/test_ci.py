"""Binding once adopted (H-20, decisions 12 and 15): `rig gates --ci` judges each commit of a range as its commit hook
would have, the workflow that runs it, the pre-push hook, and the reports of a local layer not in force.

Each test builds a project in project mode with a bare repository as its remote, in a temporary folder, and runs the
package from this clone's source, the way it runs installed (tests/test_personal.py does the same)."""
import json
import os
import re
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


def git(repo, *args, env=None):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env or ENV,
                          stdin=subprocess.DEVNULL)


def rig(cwd, *args, env=None):
    return run("-m", "intellirig", *args, cwd=cwd, env=env)


def head(repo) -> str:
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def commit(repo, subject, *paths, env=None):
    if (repo / "rig.config.json").is_file():
        rig(repo, "regen")                                         # as a person does before a commit
    git(repo, "add", *(paths or ("-A",)))
    r = git(repo, "commit", "-m", subject, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    return head(repo)


@pytest.fixture
def project(tmp_path):
    """A project in project mode, plans required, its install committed and pushed; then its hooks taken out, so the
    commits a test makes are made without them, as a member who skipped `rig join` would."""
    bare, me = tmp_path / "team.git", tmp_path / "me"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(me))
    git(me, "checkout", "-q", "-b", "main")
    (me / "app.py").write_text("print(1)\n")
    (me / "requirements.txt").write_text("requests==2.0\n")
    commit(me, "team start")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "plan_enforce": True}))
    r = run("-m", "intellirig", "init", "--target", me, "--answers", answers)
    assert r.returncode == 0, r.stdout + r.stderr
    commit(me, "H-1: Bootstrap the harness")
    assert git(me, "push", "-q", "origin", "main").returncode == 0
    assert rig(me, "leave").returncode == 0
    return me


def ci(repo, base, tip=None):
    return rig(repo, "gates", "--ci", f"{base}..{tip or head(repo)}")


def plan_and_approve(repo, unit="Phase 1.1", at="2026-12-11T00:00:00Z"):
    name = unit.lower().replace(" ", "-") + "-plan.md"
    rel = f"docs/records/plans/{name}"
    (repo / rel).write_text(PLAN.format(title=f"{unit}: Fix the greeting"))
    a = rig(repo, "approve", rel, "--message", "approved", "--at", at)
    assert a.returncode == 0, a.stdout + a.stderr
    return rel


def test_ci_refuses_what_the_hooks_would_have_refused(project):
    """A19."""
    me = project
    base = head(me)
    # Code with no approved plan.
    (me / "app.py").write_text("print(2)\n")
    commit(me, "Phase 1.1: Fix the greeting")
    out = ci(me, base)
    assert out.returncode == 1 and "REFUSED" in out.stdout and "plan" in out.stdout.lower(), out.stdout
    assert head(me)[:12] in out.stdout
    git(me, "reset", "-q", "--hard", base)
    # A change to the surface with no harness-log entry.
    s = json.loads((me / "rig/surface.json").read_text())
    s["record_required_for"] = s["record_required_for"] + ["rig/extra.json"]
    (me / "rig/surface.json").write_text(json.dumps(s, indent=2) + "\n")
    commit(me, "H-2: Widen the surface")
    out = ci(me, base)
    assert out.returncode == 1 and "rig/surface.json" in out.stdout, out.stdout
    git(me, "reset", "-q", "--hard", base)
    # The harness and the product in one commit.
    (me / "rig/guard-rules.json").write_text((me / "rig/guard-rules.json").read_text().rstrip() + "\n\n")
    (me / "app.py").write_text("print(3)\n")
    commit(me, "H-2: Both at once")
    out = ci(me, base)
    assert out.returncode == 1 and "separately" in out.stdout, out.stdout
    git(me, "reset", "-q", "--hard", base)
    # Commits that meet every gate: the plan approved, then the code.
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "app.py").write_text("print(4)\n")
    commit(me, "Phase 1.1: Fix the greeting")
    out = ci(me, base)
    assert out.returncode == 0, out.stdout
    # The same code with the hooks: the same verdict.
    git(me, "reset", "-q", "--hard", base)
    assert rig(me, "join").returncode == 0
    (me / "app.py").write_text("print(5)\n")
    git(me, "add", "app.py")
    assert git(me, "commit", "-m", "Phase 1.1: Fix the greeting").returncode != 0


def test_ci_judges_a_commit_by_the_approval_committed_before_it(project):
    """A20."""
    me = project
    base = head(me)
    (me / "app.py").write_text("print(2)\n")
    commit(me, "Phase 1.1: Fix the greeting", "app.py")
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    assert ci(me, base).returncode == 1
    git(me, "reset", "-q", "--hard", base)
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "app.py").write_text("print(2)\n")
    commit(me, "Phase 1.1: Fix the greeting", "app.py")
    out = ci(me, base)
    assert out.returncode == 0, out.stdout


def test_h33_ci_judges_an_approved_plan_on_a_machine_with_no_git_identity(project, tmp_path):
    """H-33 A1: a GitHub runner has no `user.name`. The plan approved at the owner's terminal still lets its code
    through `rig gates --ci` there, as it did through the owner's commit hook."""
    me = project
    base = head(me)
    git(me, "config", "user.name", "Owner")
    git(me, "config", "user.email", "owner@example.com")
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "app.py").write_text("print(2)\n")
    commit(me, "Phase 1.1: Fix the greeting", "app.py")
    git(me, "config", "--unset", "user.name")
    git(me, "config", "--unset", "user.email")
    (tmp_path / "empty-global").write_text("")
    runner = {**ENV, "GIT_CONFIG_GLOBAL": str(tmp_path / "empty-global"), "GIT_CONFIG_NOSYSTEM": "1"}
    assert git(me, "config", "user.name", env=runner).stdout.strip() == ""
    out = rig(me, "gates", "--ci", f"{base}..{head(me)}", env=runner)
    assert out.returncode == 0, out.stdout + out.stderr


def test_init_writes_the_workflow_on_the_surface(project):
    """A21 for init, and A39."""
    me = project
    wf = (me / ".github/workflows/intellirig.yml").read_text()
    for event in ("pull_request:", "merge_group:", "push:"):
        assert event in wf
    assert "pull_request_target" not in wf.split("name: intellirig", 1)[1]
    assert "fetch-depth: 0" in wf and "paths" not in wf and "[skip" not in wf
    uses = re.findall(r"uses: ([\w./-]+)@(\S+)", wf)
    assert uses and all(re.fullmatch(r"[0-9a-f]{40}", ref) for _, ref in uses), uses
    from intellirig import __version__
    assert f"intellirig=={__version__}" in wf and "rig gates --ci" in wf
    surface = json.loads((me / "rig/surface.json").read_text())
    assert ".github/workflows/intellirig.yml" in surface["record_required_for"]
    base = head(me)
    (me / ".github/workflows/intellirig.yml").write_text(wf.replace("rig gates --ci", "echo skipped"))
    commit(me, "H-2: Quieter check")
    out = ci(me, base)
    assert out.returncode == 1 and ".github/workflows/intellirig.yml" in out.stdout, out.stdout


def test_h34_the_workflow_parses_as_yaml_for_every_install_method():
    """H-34 A1: GitHub rejects a workflow that is not valid YAML, and then the check never runs. The written text is
    parsed for every way a project declares IntelliRig, with a hash and without one (an install from an index)."""
    import yaml
    from intellirig import init, workflow
    hows = [h for h in init.REQUIREMENT_HOW if h != "auto"]
    assert hows
    for how in hows:
        for sha in (None, "ab" * 32):
            doc = yaml.safe_load(workflow.text(how, "main", sha))
            assert isinstance(doc, dict), (how, sha)
            for job in doc["jobs"].values():
                assert job["steps"] and all(isinstance(s, dict) for s in job["steps"]), (how, sha)


def test_ci_judges_a_removal_by_its_entry(project, tmp_path):
    """A22."""
    me = project
    base = head(me)
    assert rig(me, "remove", "--branch", "drop").returncode == 0
    commit(me, "H-2: Remove IntelliRig")
    out = ci(me, base)
    assert out.returncode == 0, out.stdout
    git(me, "checkout", "-q", "main")
    assert rig(me, "remove", "--branch", "drop-unrecorded").returncode == 0
    git(me, "checkout", "-q", "HEAD", "--", "docs/history/harness-log.md")
    commit(me, "H-2: Remove IntelliRig")
    out = ci(me, base)
    assert out.returncode == 1 and "without the removal entry" in out.stdout, out.stdout


def test_a_pull_request_is_judged_and_its_squash_by_github_is_accepted(project):
    """A37."""
    me = project
    base = head(me)
    git(me, "checkout", "-q", "-b", "feature")
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "rig/guard-rules.json").write_text((me / "rig/guard-rules.json").read_text().rstrip() + "\n\n")
    log = me / "docs/history/harness-log.md"
    log.write_text(log.read_text().replace("# Harness log\n", "# Harness log\n\n- **2026-12-11** H-2: Space the "
                                           "guard entries\n  **Trigger:** [cause:planned] `rig/guard-rules.json` "
                                           "spaced\n", 1))
    commit(me, "H-2: Space the guard entries")
    (me / "app.py").write_text("print(2)\n")
    commit(me, "Phase 1.1: Fix the greeting", "app.py")
    out = ci(me, base)
    assert out.returncode == 0, out.stdout
    tip = head(me)
    git(me, "checkout", "-q", "main")
    git(me, "merge", "-q", "--squash", tip)
    github = {**ENV, "GIT_COMMITTER_NAME": "GitHub", "GIT_COMMITTER_EMAIL": "noreply@github.com"}
    squashed = commit(me, "Fix the greeting (#1)", env=github)
    out = ci(me, base, squashed)
    assert out.returncode == 0 and "made by GitHub from a pull request" in out.stdout, out.stdout
    git(me, "reset", "-q", "--hard", base)
    git(me, "merge", "-q", "--squash", tip)
    commit(me, "Fix the greeting (#1)")                                # the same, pushed by a person
    out = ci(me, base)
    assert out.returncode == 1 and "separately" in out.stdout, out.stdout


def test_merges_web_edits_and_reverts(project):
    """A38."""
    me = project
    base = head(me)
    git(me, "checkout", "-q", "-b", "feature")
    git(me, "checkout", "-q", "main")
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    git(me, "checkout", "-q", "feature")
    git(me, "merge", "-q", "--no-ff", "-m", "Merge main", "main")
    feature = head(me)
    git(me, "checkout", "-q", "main")
    main_tip = head(me)
    out = ci(me, main_tip, feature)
    assert out.returncode == 0 and "nothing of its own to judge" in out.stdout, out.stdout
    git(me, "checkout", "-q", "feature")
    git(me, "reset", "-q", "--hard", base)
    (me / "app.py").write_text("print(9)\n")
    github = {**ENV, "GIT_COMMITTER_NAME": "GitHub", "GIT_COMMITTER_EMAIL": "noreply@github.com"}
    commit(me, "Update app.py", "app.py", env=github)                    # a web edit: no (#N)
    out = ci(me, base)
    assert out.returncode == 1 and "plan" in out.stdout.lower(), out.stdout
    git(me, "reset", "-q", "--hard", base)
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "rig/guard-rules.json").write_text((me / "rig/guard-rules.json").read_text().rstrip() + "\n\n")
    log = me / "docs/history/harness-log.md"
    entry = lambda n, what: (f"# Harness log\n\n- **2026-12-11** H-{n}: {what}\n  **Trigger:** [cause:planned] "   # noqa: E731
                             f"`rig/guard-rules.json` {what.lower()}\n")
    log.write_text(log.read_text().replace("# Harness log\n", entry(2, "Space the guard entries"), 1))
    spaced = commit(me, "H-2: Space the guard entries")
    git(me, "revert", "--no-edit", "-n", spaced)
    git(me, "checkout", "-q", spaced, "--", "docs/history/harness-log.md")   # the log keeps H-2: no new entry
    commit(me, f"Revert \"H-2: Space the guard entries\"")
    out = ci(me, spaced)
    assert out.returncode == 1, out.stdout
    git(me, "reset", "-q", "--hard", spaced)
    git(me, "revert", "--no-edit", "-n", spaced)
    git(me, "checkout", "-q", spaced, "--", "docs/history/harness-log.md")
    log.write_text(log.read_text().replace("# Harness log\n", entry(3, "Unspace the guard entries"), 1))
    commit(me, f"Revert \"H-2: Space the guard entries\"")
    out = ci(me, spaced)
    assert out.returncode == 0, out.stdout


def test_a_dependency_bots_change_to_manifests_needs_no_plan(project):
    """A40."""
    me = project
    base = head(me)
    bot = {**ENV, "GIT_AUTHOR_NAME": "dependabot[bot]", "GIT_AUTHOR_EMAIL": "49699333+dependabot[bot]@users.noreply.github.com"}
    (me / "requirements.txt").write_text("requests==2.1\n")
    commit(me, "Bump requests from 2.0 to 2.1", "requirements.txt", env=bot)
    out = ci(me, base)
    assert out.returncode == 0, out.stdout
    (me / "requirements.txt").write_text("requests==2.2\n")
    (me / "app.py").write_text("print(7)\n")
    commit(me, "Bump requests from 2.1 to 2.2", env=bot)
    out = ci(me, base)
    assert out.returncode == 1 and "plan" in out.stdout.lower(), out.stdout


def test_a6_the_pre_push_check_refuses_a_checkpoint_bound_for_the_default_branch(project):
    """H-24, decision 5: a push to the default branch is landing there, so a checkpoint in it is refused as the server
    refuses it; a push to another branch is judged as before; a tested commit to the default branch passes."""
    from intellirig.test_runs import CHECKPOINT
    me = project
    base = head(me)
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "app.py").write_text("print(6)\n")
    git(me, "add", "app.py")
    r = git(me, "commit", "-m", "Phase 1.1: Fix the greeting", "-m", CHECKPOINT)
    assert r.returncode == 0, r.stdout + r.stderr
    tip = head(me)

    def pre_push(ref, local):
        return subprocess.run([sys.executable, "-m", "intellirig", "gates", "--pre-push"], cwd=me, env=ENV,
                              input=f"{ref} {local} {ref} {base}\n", capture_output=True, text=True)

    landing = pre_push("refs/heads/main", tip)
    assert landing.returncode == 1, landing.stdout + landing.stderr
    assert f"commit {tip[:12]}" in landing.stdout and "REFUSED" in landing.stdout and "checkpoint" in landing.stdout
    side = pre_push("refs/heads/side", tip)
    assert side.returncode == 0 and "REFUSED" not in side.stdout, side.stdout + side.stderr
    git(me, "commit", "--amend", "-q", "-m", "Phase 1.1: Fix the greeting")         # the same change, tested
    tested = pre_push("refs/heads/main", head(me))
    assert tested.returncode == 0, tested.stdout + tested.stderr


def test_the_pre_push_hook_refuses_what_the_server_would(project):
    """A42."""
    me = project
    assert rig(me, "join").returncode == 0
    assert (me / ".git/hooks/pre-push").is_file()
    base = head(me)
    git(me, "checkout", "-q", "-b", "side")
    (me / "app.py").write_text("print(8)\n")
    git(me, "add", "app.py")
    git(me, "-c", "core.hooksPath=/nonexistent", "commit", "-q", "-m", "Phase 1.1: Fix the greeting")
    side = head(me)
    git(me, "checkout", "-q", "main")
    assert git(me, "cherry-pick", side).returncode == 0                   # cherry-pick runs no pre-commit
    p = git(me, "push", "origin", "main")
    assert p.returncode != 0 and "push blocked" in p.stdout + p.stderr, p.stdout + p.stderr
    assert git(me, "ls-remote", "origin", "main").stdout.split()[0] == base


def test_verify_reports_a_local_layer_not_in_force(project, tmp_path):
    """A43."""
    me = project
    assert rig(me, "join").returncode == 0
    glob = tmp_path / "global.gitconfig"
    glob.write_text("[core]\n\thooksPath = /somewhere/else\n")
    managed = tmp_path / "managed-settings.json"
    managed.write_text(json.dumps({"allowManagedHooksOnly": True}))
    env = {**ENV, "GIT_CONFIG_GLOBAL": str(glob), "RIG_MANAGED_SETTINGS": str(managed)}
    v = rig(me, "verify", env=env)
    assert "core.hooksPath" in v.stdout and str(glob.name) in v.stdout, v.stdout
    assert "allowManagedHooksOnly" in v.stdout and str(managed.name) in v.stdout, v.stdout


def test_a_projects_own_gate_runs_locally_only_once_it_is_on_the_default_branch(project, tmp_path):
    """A44."""
    me = project
    assert rig(me, "join").returncode == 0
    line = 'python -c "import sys; sys.exit(3)"'
    manifest = me / ".githooks/fast-gates.txt"
    git(me, "checkout", "-q", "-b", "add-gate")
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    manifest.write_text(manifest.read_text().rstrip("\n") + "\n" + line + "\n")
    log = me / "docs/history/harness-log.md"
    log.write_text(log.read_text().replace("# Harness log\n", "# Harness log\n\n- **2026-12-11** H-2: A project gate\n"
                                           "  **Trigger:** [cause:planned] `.githooks/fast-gates.txt` gains a line\n", 1))
    commit(me, "H-2: A project gate")
    (me / "notes.txt").write_text("a note\n")
    git(me, "add", "notes.txt")
    c = git(me, "commit", "-m", "H-3: A note")
    out = c.stdout + c.stderr
    assert c.returncode == 0 and "skip" in out and "not yet on the default branch" in out, out
    # The line merged to the default branch (pushed here past this clone's hooks, as a merge on the server would be).
    empty = tmp_path / "no-hooks"
    empty.mkdir()
    assert git(me, "-c", f"core.hooksPath={empty}", "push", "-q", "origin", "add-gate:main").returncode == 0
    git(me, "fetch", "-q", "origin")
    (me / "notes.txt").write_text("another\n")
    git(me, "add", "notes.txt")
    c = git(me, "commit", "-m", "H-4: Another note")
    assert c.returncode != 0, c.stdout + c.stderr


def test_a2_a_release_judged_by_ci_runs_its_suite_without_the_mode_variables(project):
    """H-21, A2 (D-H-20-12): `rig gates --ci` judges a release commit whose level-2 runs are a suite that fails when
    RIG_CI reaches it and an IntelliRig tool that fails when it does not; the commit passes."""
    me = project
    marker = (me.parent / "suite-ran.txt").as_posix()                 # outside the worktree the judgment removes
    probe = (f"import os, sys; seen = os.environ.get('RIG_CI') or os.environ.get('RIG_FULL'); "
             f"open('{marker}', 'a').write('seen' if seen else 'clean'); sys.exit(1 if seen else 0)")
    cfg = json.loads((me / "rig.config.json").read_text(encoding="utf-8"))
    cfg.setdefault("release", {})["level2"] = [{"label": "suite", "cmd": ["python", "-c", probe]},
                                               {"label": "mcp health", "cmd": "python -m intellirig.mcp_health"}]
    cfg.setdefault("mcp_servers", {})["broken-one"] = {"command": "no-such-binary-for-h21"}
    (me / "rig.config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    git(me, "add", "-A")
    assert git(me, "commit", "-m", "H-2: Release runs").returncode == 0       # no hooks: the setup, not under test
    # Each run fails in the other mode, so a pass below means each saw what it should.
    assert run("-c", probe, env={**ENV, "RIG_CI": "1"}).returncode == 1
    assert rig(me, "mcp_health").returncode != 0
    Path(marker).unlink()
    base = head(me)
    plan_and_approve(me)
    commit(me, "Phase 1.1: Plan the greeting fix")
    (me / "app.py").write_text("print(6)\n")
    commit(me, "Phase 1.1: Fix the greeting")
    out = rig(me, "gates", "--ci", f"{base}..{head(me)}", env={**ENV, "RIG_FULL": "1"})
    assert out.returncode == 0, out.stdout + out.stderr
    assert Path(marker).read_text() == "clean" * 2, out.stdout       # the release level ran for both commits, clean
