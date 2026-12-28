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


# ------------------------------------------------------------- H-35: what a commit holds, and history before a push

NO_HOOKS = ("-c", "core.hooksPath=/nonexistent-h35")     # a commit made as a member without the hooks makes it


def adopt(tmp_path, answers=None, before=1, push=True):
    """A project with `before` commits made before IntelliRig, then its bootstrap commit; pushed when `push`. Its
    hooks are taken out, as in `project`."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    bare, me = tmp_path / "team.git", tmp_path / "me"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(bare))
    git(tmp_path, "clone", "-q", str(bare), str(me))
    git(me, "checkout", "-q", "-b", "main")
    (me / "app.py").write_text("print(1)\n")
    (me / "requirements.txt").write_text("requests==2.0\n")
    commit(me, "team start")
    for i in range(1, before):
        (me / f"before-{i}.txt").write_text(f"{i}\n")
        commit(me, f"team work {i}")
    path = tmp_path / "answers.json"
    path.write_text(json.dumps({"agents": ["claude-code"], "plan_enforce": True, **(answers or {})}))
    r = run("-m", "intellirig", "init", "--target", me, "--answers", path)
    assert r.returncode == 0, r.stdout + r.stderr
    commit(me, "H-1: Bootstrap the harness")
    if push:
        assert git(me, "push", "-q", "origin", "main").returncode == 0
    assert rig(me, "leave").returncode == 0
    return me


def hooked(repo, subject, *paths):
    """A commit made with the hooks `rig join` wrote: the verdict is the hook's."""
    if paths:
        git(repo, "add", *paths)
    return git(repo, "commit", "-m", subject)


def unhooked(repo, subject, *paths, body=None):
    if paths:
        git(repo, "add", *paths)
    r = git(repo, *NO_HOOKS, "commit", "-q", "-m", subject, *(["-m", body] if body else []))
    assert r.returncode == 0, r.stdout + r.stderr
    return head(repo)


def no_vulnerabilities(url, body=None):
    """The dependency sweep's lookup, answered here: nothing found for any package."""
    return {"results": [{"vulns": []} for _ in body["queries"]]} if body is not None else {}


def test_h35_a1_the_hook_refuses_a_commit_that_does_not_hold_the_sweep_record(tmp_path):
    """H-35 A1: the record is on disk and not staged. The hook judges what the commit holds, as the replay does."""
    from intellirig.packs.supply_chain import settings as sc_settings, sweep
    me = adopt(tmp_path, {"dependency_scan": "osv-api"})
    assert "python -m intellirig.packs.supply_chain.sweep --check" in (me / ".githooks/fast-gates.txt").read_text()
    assert rig(me, "join").returncode == 0
    base = head(me)
    record, _ = sweep.sweep(me, sc_settings.load(me)[1], fetch=no_vulnerabilities)
    assert record.is_file()                                     # on disk, not staged
    (me / "docs/note.md").write_text("# A note\n")
    refused = hooked(me, "Phase 1.1: A note", "docs/note.md")
    assert refused.returncode != 0, refused.stdout + refused.stderr
    assert "no dependency sweep is on record" in refused.stdout + refused.stderr
    unhooked(me, "Phase 1.1: A note")                           # the same commit, made without the hooks
    replay = ci(me, base)
    assert replay.returncode == 1 and "no dependency sweep is on record" in replay.stdout, replay.stdout
    git(me, "reset", "-q", "--soft", base)                       # the record staged too: both pass
    passed = hooked(me, "Phase 1.1: A note", record.relative_to(me).as_posix())
    assert passed.returncode == 0, passed.stdout + passed.stderr
    assert ci(me, base).returncode == 0


def harness_entry(repo, subject, text):
    """A harness-log entry, newest first, in the form the bootstrap entry has."""
    log = repo / "docs/history/harness-log.md"
    head_, sep, rest = log.read_text(encoding="utf-8").partition("\n- **")
    log.write_text(f"{head_}\n- **2026-12-23** {subject}\n  **Trigger:** [cause:planned] {text}\n{sep}{rest}",
                   encoding="utf-8")
    return log.relative_to(repo).as_posix()


def test_h35_a2_the_hook_refuses_a_commit_that_leaves_the_rebuilt_graph_unstaged(project):
    """H-35 A2: the causal graph `rig regen` rebuilt is on disk; the commit stages only the harness-log entry."""
    me = project
    assert rig(me, "join").returncode == 0
    base = head(me)
    log = harness_entry(me, "H-2: A note on the harness", "a note")
    assert rig(me, "regen").returncode == 0                      # the graph is rebuilt on disk
    refused = hooked(me, "H-2: A note on the harness", log)
    out = refused.stdout + refused.stderr
    assert refused.returncode != 0 and "causal graph is stale" in out, out
    unhooked(me, "H-2: A note on the harness")
    replay = ci(me, base)
    assert replay.returncode == 1 and "causal graph is stale" in replay.stdout, replay.stdout
    git(me, "reset", "-q", "--soft", base)
    passed = hooked(me, "H-2: A note on the harness", "rig/records/causal-graph.json")
    assert passed.returncode == 0, passed.stdout + passed.stderr


def level1_lines(repo):
    """The level-1 gates of the project's committed manifest."""
    from intellirig import gates as rig_gates
    return rig_gates.parse_manifest(git(repo, "show", "HEAD:.githooks/fast-gates.txt").stdout)


def stray_files(repo):
    """What lies in the checkout beside a commit, in the places the level-1 gates read from disk: a rule that does
    not parse, a document with no frontmatter, a plan never approved, a constitution article with nothing holding
    it, a scorecard record in no series."""
    (repo / "rig/rules/local").mkdir(parents=True, exist_ok=True)
    (repo / "rig/rules/local/stray.md").write_text("---\nthis: [is not\n---\nnot a rule\n")
    (repo / "docs/stray.md").write_text("no frontmatter and no title\n")
    (repo / "docs/records/plans/stray-plan.md").write_text("# Stray: never approved\n")
    const = repo / "rig/constitution.md"
    const.write_text(const.read_text(encoding="utf-8") + "\n## Article 99: Stray\n\nNothing holds it.\n",
                     encoding="utf-8")
    (repo / "docs/records/scorecards").mkdir(parents=True, exist_ok=True)
    (repo / "docs/records/scorecards/stray.md").write_text("# A scorecard in no series\n")
    return ["rig/rules/local/stray.md", "docs/stray.md", "docs/records/plans/stray-plan.md", "rig/constitution.md",
            "docs/records/scorecards/stray.md"]


def test_h35_a3_every_level1_gate_judges_the_staged_copy_and_the_hook_agrees_with_the_replay(project):
    """H-35 A3: with stray files in the checkout, each level-1 gate run where it ran before refuses on some of them;
    the hook, which runs them in the staged snapshot, passes the commit the replay passes, and refuses the commit
    that stages them, as the replay does."""
    me = project
    assert rig(me, "join").returncode == 0
    base = head(me)
    strays = stray_files(me)
    env = {**ENV, "RIG_JUDGE_COMMITTED": "1"}
    read_from_disk = [label for label, cmd in level1_lines(me)
                      if subprocess.run(cmd, cwd=me, capture_output=True, text=True, env=env,
                                        stdin=subprocess.DEVNULL).returncode != 0]
    assert len(read_from_disk) >= 3, read_from_disk                # the strays are seen where the gates ran before
    (me / "docs/note.md").write_text("# A note\n")
    passed = hooked(me, "Phase 1.1: A note", "docs/note.md")
    assert passed.returncode == 0, passed.stdout + passed.stderr
    for label in read_from_disk:
        assert f"ok   {label}  " in passed.stdout + passed.stderr, (label, passed.stderr)
    assert ci(me, base).returncode == 0
    staged = head(me)
    refused = hooked(me, "Phase 1.1: The strays", *strays)
    assert refused.returncode != 0, refused.stdout
    unhooked(me, "Phase 1.1: The strays")
    assert ci(me, staged).returncode == 1


PROBE = ("import json, os, pathlib, sys; here = pathlib.Path.cwd(); print(json.dumps({'cwd': str(here), "
         "'staged': (here / 'docs/staged.md').is_file(), 'temp_index': (here / 'docs/temp.md').is_file(), "
         "'app': (here / 'app.py').read_text(), 'untracked': (here / 'untracked.txt').is_file(), "
         "'index': os.environ.get('GIT_INDEX_FILE'), 'project': os.environ.get('CLAUDE_PROJECT_DIR'), "
         "'rig_project': os.environ.get('RIG_PROJECT_DIR')})); sys.exit(int(sys.argv[1]))")


def probe_level1(repo, cfg, code=0):
    from intellirig import gates as rig_gates
    runner = rig_gates.Runner(repo, cfg)
    passed = runner.level1([("probe", [sys.executable, "-c", PROBE, str(code)])])
    seen = json.loads(runner.results[0]["output"].splitlines()[0]) if runner.results else None
    return passed, seen


def test_h35_a4_the_hooks_worktree_holds_the_index_and_is_removed_on_every_way_out(project, tmp_path, monkeypatch,
                                                                                capsys):
    """H-35 A4: the hook's own index (GIT_INDEX_FILE, as `git commit <paths>` sets it), none of the checkout's
    unstaged or untracked files, and the guard's project folder pointed at the worktree; the worktree gone after a
    pass and a fail; and a worktree that cannot be made fails closed, naming what to do."""
    from intellirig import ci as rig_ci, config as rig_config
    me = project
    (me / "docs/staged.md").write_text("# staged\n")
    git(me, "add", "docs/staged.md")
    index = tmp_path / "commit-index"
    index.write_bytes((me / ".git/index").read_bytes())
    (me / "docs/temp.md").write_text("# only in the commit's own index\n")
    assert git(me, "update-index", "--add", "docs/temp.md", env={**ENV, "GIT_INDEX_FILE": str(index)}).returncode == 0
    (me / "app.py").write_text("print('unstaged')\n")
    (me / "untracked.txt").write_text("untracked\n")
    monkeypatch.setenv("GIT_INDEX_FILE", str(index))
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(me))
    cfg = rig_config.load(me)[1]
    for code in (0, 1):
        passed, seen = probe_level1(me, cfg, code)
        assert passed == [("probe", code == 0)]
        assert Path(seen["cwd"]).resolve() != me.resolve() and seen["staged"] and seen["temp_index"], seen
        assert seen["app"] == "print(1)\n" and not seen["untracked"] and seen["index"] is None, seen
        assert {Path(seen[k]).resolve() for k in ("project", "rig_project", "cwd")} == {Path(seen["cwd"]).resolve()}
        assert not Path(seen["cwd"]).exists()                               # removed
    assert len(git(me, "worktree", "list").stdout.splitlines()) == 1
    blocked = tmp_path / "blocked"
    (blocked / "w").mkdir(parents=True)
    (blocked / "w" / "in-the-way.txt").write_text("x")
    monkeypatch.setattr(rig_ci.tempfile, "mkdtemp", lambda prefix="": str(blocked))
    capsys.readouterr()
    passed, seen = probe_level1(me, cfg)
    out = capsys.readouterr().out
    assert passed is None and seen is None, out
    assert "FAIL commit snapshot" in out and "could not make a worktree at HEAD" in out and "worktree prune" in out


def test_h35_a5_a_gate_that_checks_the_machine_also_runs_in_the_checkout(project):
    """H-35 A5: a live git hook no surface declares is in the checkout's `.git/hooks`, which a worktree does not
    have; `surface` run in the checkout refuses the commit."""
    me = project
    assert rig(me, "join").returncode == 0
    stray = me / ".git" / "hooks" / "post-checkout"
    stray.write_text("#!/bin/sh\nexit 0\n")
    (me / "docs/note.md").write_text("# A note\n")
    refused = hooked(me, "Phase 1.1: A note", "docs/note.md")
    out = refused.stdout + refused.stderr
    assert refused.returncode != 0, out
    assert "FAIL python -m intellirig.surface (in the checkout)" in out, out
    assert "ok   python -m intellirig.surface  " in out, out                               # in the worktree
    stray.unlink()
    assert hooked(me, "Phase 1.1: A note").returncode == 0


def test_h35_a6_in_personal_mode_the_hook_judges_the_checkout(project):
    """H-35 A6, decision 7: a personal harness's files are never committed, so there is no snapshot to judge them
    in; the gates run in the checkout, as before."""
    from intellirig import config as rig_config
    me = project
    (me / "app.py").write_text("print('on disk')\n")
    cfg = {**rig_config.load(me)[1], "mode": "personal"}
    passed, seen = probe_level1(me, cfg)
    assert passed == [("probe", True)] and Path(seen["cwd"]).resolve() == me.resolve() and seen["app"] == "print('on disk')\n", seen


def test_h35_a7_a_commit_before_adoption_is_reported_not_judged(tmp_path):
    """H-35 A7: two commits before rig.config.json, the commit that adds it, one after; then a personal setup."""
    me = adopt(tmp_path / "project", before=2, push=False)
    first, second = git(me, "rev-list", "--reverse", "HEAD").stdout.split()[:2]
    bootstrap = head(me)
    plan_and_approve(me)
    after = commit(me, "Phase 1.1: Plan the greeting fix")
    out = rig(me, "gates", "--ci", f"..{after}")
    assert out.returncode == 0, out.stdout
    assert f"commit {first[:12]} team start\n  the repository's first commit" in out.stdout, out.stdout
    assert f"commit {second[:12]} team work 1\n  made before IntelliRig was adopted" in out.stdout, out.stdout
    assert f"commit {bootstrap[:12]} H-1: Bootstrap the harness: passes" in out.stdout, out.stdout
    assert f"commit {after[:12]} Phase 1.1: Plan the greeting fix: passes" in out.stdout, out.stdout
    mine = tmp_path / "personal"
    mine.mkdir()
    git(mine, "init", "-q", "-b", "main")
    (mine / "app.py").write_text("print(1)\n")
    commit(mine, "team start")
    (mine / "more.py").write_text("print(2)\n")
    commit(mine, "team work 1")
    answers = tmp_path / "personal-answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "mode": "personal"}))
    assert run("-m", "intellirig", "init", "--target", mine, "--answers", answers).returncode == 0
    (mine / "app.py").write_text("print(3)\n")
    git(mine, "add", "app.py")
    git(mine, *NO_HOOKS, "commit", "-q", "-m", "Phase 1.1: A change")
    personal = rig(mine, "gates", "--ci", f"..{head(mine)}")
    assert "made before IntelliRig was adopted" not in personal.stdout, personal.stdout


def site_history(tmp_path):
    """The site's shape (its handoff, 2026-12-23): two commits before IntelliRig, the bootstrap, then checkpoints
    made under the defect, the middle one refused on replay; never pushed. Returns the repository and the commits."""
    from intellirig.test_runs import CHECKPOINT
    me = adopt(tmp_path, before=2, push=False)
    first = git(me, "rev-list", "--max-parents=0", "HEAD").stdout.strip()
    (me / "docs/a.md").write_text("# A\n")
    k1 = unhooked(me, "Phase 1.0: A note", "docs/a.md", body=CHECKPOINT)
    (me / "app.py").write_text("print('no plan')\n")
    k2 = unhooked(me, "Phase 1.0: Code with no plan", "app.py", body=CHECKPOINT)
    (me / "docs/b.md").write_text("# B\n")
    k3 = unhooked(me, "Phase 1.0: Another note", "docs/b.md", body=CHECKPOINT)
    return me, first, k1, k2, k3


RULING = "judging-starts-after-the-bootstrap-history"


def record_ruling(repo):
    from intellirig import config as rig_config, rulings
    root, cfg = rig_config.load(repo)
    rulings.append_plain(root, cfg, RULING, "judging starts after the history made before the first push",
                         "owner", "2026-12-23")


def set_start(repo, commit_sha, ruled=RULING, entry=True, rebuilt=True):
    """Stage `ci.judged_after` and, when `entry`, the harness-log entry naming it, with the stores `rig regen`
    rebuilds from it when `rebuilt` (Amendment 1)."""
    cfg = json.loads((repo / "rig.config.json").read_text(encoding="utf-8"))
    cfg.setdefault("ci", {})["judged_after"] = {"commit": commit_sha, "ruled": ruled}
    (repo / "rig.config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    paths = ["rig.config.json"]
    if entry:
        paths.append(harness_entry(repo, "H-2: Judging starts after the history before the first push",
                                   f"`ci.judged_after` in `rig.config.json` names {commit_sha[:12]}, by ruling {ruled}"))
    if entry and rebuilt:
        assert rig(repo, "regen").returncode == 0
        paths += [p for p in ("rig/records/causal-graph.json", "rig/records/doc-catalog.json") if (repo / p).is_file()]
    git(repo, "add", *paths)


def test_h35_a8_a9_a_ruled_starting_point_settles_history_before_the_first_push(tmp_path):
    """H-35 A8, A9: every commit up to the starting point is listed as not judged, naming the ruling; the commits
    after it, the setting commit among them, are judged and pass; a later commit that fails a gate is refused."""
    from intellirig.test_runs import CHECKPOINT
    me, first, k1, k2, k3 = site_history(tmp_path)
    assert ci(me, first, k3).returncode == 1                       # as it stands: k2 is refused
    record_ruling(me)
    planned = plan_and_approve(me, unit="H-2")                    # rig.config.json is code: its change is planned
    ruled = unhooked(me, "H-2: Record the ruling on the starting point", "rig/records/rulings.json", planned,
                     body=CHECKPOINT)
    set_start(me, k2)
    setting = unhooked(me, "H-2: Judging starts after the history before the first push", body=CHECKPOINT)
    out = ci(me, first)
    assert out.returncode == 0, out.stdout
    listed = re.findall(r"commit ([0-9a-f]{12}) [^\n]*: not judged: before the starting point set by ruling "
                        + re.escape(RULING), out.stdout)
    before = git(me, "rev-list", "--reverse", f"{first}..{k2}").stdout.split()
    assert listed == [c[:12] for c in before], out.stdout
    for c in (k3, ruled, setting):
        assert re.search(rf"commit {c[:12]} [^\n]*: passes", out.stdout), (c, out.stdout)
    log = harness_entry(me, "H-2: A note with no graph", "a note")      # the graph it changes is not staged
    unhooked(me, "H-2: A note with no graph", log, body=CHECKPOINT)
    later = ci(me, first)
    assert later.returncode == 1 and re.search(rf"commit {head(me)[:12]} [^\n]*: REFUSED", later.stdout), later.stdout


def ignore_scratch(repo):
    """A folder git ignores that holds a requirements file the project never installs (the report of 2026-12-24)."""
    with (repo / ".git/info/exclude").open("a", encoding="utf-8", newline="\n") as f:
        f.write("\nscratch/\n")
    (repo / "scratch").mkdir()
    (repo / "scratch/requirements.txt").write_text("requests==2.31.0\n", encoding="utf-8")
    assert git(repo, "check-ignore", "-q", "scratch/requirements.txt").returncode == 0


def test_h37_a2_a_lockfile_in_a_folder_git_ignores_does_not_block_the_commit_of_the_sweeps_record(tmp_path):
    """H-37 A2, the reproduction: before, the sweep pinned the ignored file, the hook's snapshot did not hold it,
    and every commit of the record was refused, as its replay was. The record now pins what the commit holds."""
    from intellirig.packs.supply_chain import settings as sc_settings, sweep
    me = adopt(tmp_path, {"dependency_scan": "osv-api"})
    assert rig(me, "join").returncode == 0
    base = head(me)
    ignore_scratch(me)
    record, doc = sweep.sweep(me, sc_settings.load(me)[1], fetch=no_vulnerabilities)
    assert sorted(doc["lockfiles"]) == ["requirements-dev.txt", "requirements.txt"], doc["lockfiles"]
    assert doc["not_tracked"] == ["scratch/requirements.txt"]
    assert rig(me, "sweep", "--check").returncode == 0
    (me / "docs/note.md").write_text("# A note\n")
    made = hooked(me, "Phase 1.1: A note", "docs/note.md", record.relative_to(me).as_posix())
    assert made.returncode == 0, made.stdout + made.stderr
    replay = ci(me, base)
    assert replay.returncode == 0, replay.stdout


def test_h37_a2_a_ruled_starting_point_covers_a_commit_the_sweep_check_refuses(tmp_path):
    """H-37 A2, decision 8: a commit that holds a record of the shape the sweep wrote before is refused on replay
    at the sweep check. A ruled starting point after it lists it as not judged; the commits after the starting
    point, which hold the record one new sweep wrote, are judged and pass."""
    from intellirig.packs.supply_chain import settings as sc_settings, sweep
    from intellirig.test_runs import CHECKPOINT
    me = adopt(tmp_path, {"dependency_scan": "osv-api"}, before=2, push=False)
    first = git(me, "rev-list", "--max-parents=0", "HEAD").stdout.strip()
    ignore_scratch(me)
    cfg = sc_settings.load(me)[1]
    record, doc = sweep.sweep(me, cfg, fetch=no_vulnerabilities)
    rel = record.relative_to(me).as_posix()
    before = {k: v for k, v in doc.items() if k != "not_tracked"}
    before["lockfiles"] = {**doc["lockfiles"], **sweep.digests(me, ["scratch/requirements.txt"])}
    record.write_text(json.dumps(before, indent=1) + "\n", encoding="utf-8", newline="\n")
    (me / "docs/a.md").write_text("# A\n")
    k1 = unhooked(me, "Phase 1.0: A note, with the sweep's record of before", "docs/a.md", rel, body=CHECKPOINT)
    refused = ci(me, first, k1)
    assert refused.returncode == 1, refused.stdout
    assert "git does not track (scratch/requirements.txt)" in refused.stdout, refused.stdout
    sweep.sweep(me, cfg, fetch=no_vulnerabilities)                     # one sweep repairs the record
    record_ruling(me)
    planned = plan_and_approve(me, unit="H-2")
    ruled = unhooked(me, "H-2: Record the ruling on the starting point", "rig/records/rulings.json", planned, rel,
                     body=CHECKPOINT)
    set_start(me, k1)
    setting = unhooked(me, "H-2: Judging starts after the history before the first push", body=CHECKPOINT)
    out = ci(me, first)
    assert out.returncode == 0, out.stdout
    assert re.search(rf"commit {k1[:12]} [^\n]*: not judged: before the starting point set by ruling "
                     + re.escape(RULING), out.stdout), out.stdout
    for c in (ruled, setting):
        assert re.search(rf"commit {c[:12]} [^\n]*: passes", out.stdout), (c, out.stdout)


def ruled_history(tmp_path):
    """`site_history`, with the ruling and the plan for the config change committed: the setting commit is next."""
    from intellirig.test_runs import CHECKPOINT
    me, first, k1, k2, k3 = site_history(tmp_path)
    record_ruling(me)
    planned = plan_and_approve(me, unit="H-2")
    unhooked(me, "H-2: Record the ruling on the starting point", "rig/records/rulings.json", planned, body=CHECKPOINT)
    return me, first, k2


def start_check(repo):
    """What `personal --check`, the level-1 gate that judges a setting commit, says of what is staged."""
    r = rig(repo, "personal", "--check")
    return r.returncode, r.stdout + r.stderr


def test_h35_a10_a_setting_commit_missing_a_condition_is_refused_naming_it(tmp_path):
    """H-35 A10: no harness-log entry; a ruling the store does not hold; another file; a commit a remote-tracking
    branch holds; a commit that is not an ancestor. Each refused, naming what is wrong."""
    me, first, k2 = ruled_history(tmp_path)
    git(me, "checkout", "-q", "-b", "elsewhere", first)
    (me / "elsewhere.txt").write_text("x\n")
    stray = unhooked(me, "Phase 1.0: Elsewhere", "elsewhere.txt")
    git(me, "checkout", "-q", "main")
    cases = [
        (lambda: set_start(me, k2, entry=False), "no harness-log entry this commit stages names ci.judged_after"),
        (lambda: set_start(me, k2, ruled="no-such-ruling"), "does not hold in force"),
        (lambda: (set_start(me, k2), (me / "app.py").write_text("print('more')\n"), git(me, "add", "app.py")),
         "also changes app.py"),
        (lambda: set_start(me, stray), "which is not an ancestor of this commit"),
    ]
    for stage, named in cases:
        code, out = start_check(me)
        assert code == 0, out                                          # nothing staged yet: nothing to refuse
        stage()
        code, out = start_check(me)
        assert code != 0 and named in out, (named, out)
        git(me, "reset", "-q", "--hard", "HEAD")
    git(me, "update-ref", "refs/remotes/origin/main", k2)              # as if the remote had the starting point
    set_start(me, k2)
    code, out = start_check(me)
    assert code != 0 and "which a remote-tracking branch holds" in out, out


def test_h35_a11_a_ruled_start_opens_a_persons_branch_and_never_the_shared_one(tmp_path):
    """H-35 A11, decision 9 (O5: own branch only): with the starting point set, the pre-push hook lets the history
    onto a branch of the person's own on a remote with no branches, and refuses it on the shared branch, whose
    checkpoints are still refused."""
    from intellirig.test_runs import CHECKPOINT
    me, first, k2 = ruled_history(tmp_path)
    set_start(me, k2)
    unhooked(me, "H-2: Judging starts after the history before the first push", body=CHECKPOINT)
    assert git(me, "ls-remote", "origin").stdout.strip() == ""        # the remote has no branch
    assert rig(me, "join").returncode == 0
    shared = git(me, "push", "origin", "main")
    out = shared.stdout + shared.stderr
    assert shared.returncode != 0 and "checkpoint" in out and "push blocked" in out, out
    own = git(me, "push", "origin", "main:bootstrap")
    out = own.stdout + own.stderr
    assert own.returncode == 0, out
    assert "not judged: before the starting point set by ruling " + RULING in out, out
    assert git(me, "ls-remote", "origin", "main").stdout.strip() == ""


def test_h35_a12_verify_warns_of_a_workflow_on_another_branch_and_of_two_install_sources(project):
    """H-35 A12, decisions 13 and 14 (O6, O7): advisories, never MISSING."""
    me = project
    clean = rig(me, "verify")
    assert "the workflow runs on the default branch" not in clean.stdout, clean.stdout
    assert "the workflow installs IntelliRig from where the setup does" not in clean.stdout, clean.stdout
    git(me, "update-ref", "refs/remotes/origin/trunk", head(me))
    git(me, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    readme = me / "README.md"
    readme.write_text((readme.read_text(encoding="utf-8") if readme.is_file() else "")
                      + "\n    uv tool install intellirig==0.25.3 --find-links ./wheels\n", encoding="utf-8")
    warned = rig(me, "verify")
    assert re.search(r"^advisory\s+the workflow runs on the default branch\s+\(origin/HEAD names trunk", warned.stdout,
                     re.M), warned.stdout
    assert re.search(r"^advisory\s+the workflow installs IntelliRig from where the setup does\s+\(README\.md "
                     r"installs IntelliRig from the wheel folder \./wheels", warned.stdout, re.M), warned.stdout
    assert "MISSING   the workflow" not in warned.stdout


def test_h35_a17_the_setting_commit_holds_the_stores_rebuilt_from_its_entry(tmp_path):
    """H-35 A17, Amendment 1: the causal graph and document catalogue `rig regen` rebuilt from the entry are allowed
    beside it; another file is still refused, named."""
    me, first, k2 = ruled_history(tmp_path)
    set_start(me, k2)
    staged = git(me, "diff", "--cached", "--name-only").stdout.split()
    assert "rig/records/causal-graph.json" in staged, staged
    code, out = start_check(me)
    assert code == 0, out
    (me / "docs/stray.md").write_text("# Stray\n")
    git(me, "add", "docs/stray.md")
    code, out = start_check(me)
    assert code != 0 and "also changes docs/stray.md" in out, out


# ------------------------------------------------------------- H-39: what a downstream project's handoffs reported

LACKED = {"name": "a program this machine lacks", "check": "no-such-program-h39 --version",
          "install": "install it from where the project says"}
LACKED_ROW = (r"\s+this machine has what the project requires: a program this machine lacks\s+"
              r"\(`no-such-program-h39` could not be started \([^)]*\) install it from where the project says\)")


def test_h39_a1_a_requirement_whose_program_cannot_be_started_is_a_requirement_not_met(tmp_path):
    """H-39 A1, decision 1 (the report of 2026-12-26): `rig verify` ended in a traceback where the row and its
    install hint should be, so every commit that staged the harness log was refused on the server. The row is the
    one a failed check gets: MISSING, or an advisory at the harness level."""
    from intellirig.test_runs import CHECKPOINT
    me = adopt(tmp_path)
    assert rig(me, "join").returncode == 0                             # a member's clone, with its hooks in place
    before, before_harness = rig(me, "verify"), rig(me, "verify", "--harness")
    planned = plan_and_approve(me, unit="H-2")
    cfg = json.loads((me / "rig.config.json").read_text(encoding="utf-8"))
    cfg["requires"] = (cfg["requires"] if isinstance(cfg["requires"], list) else [cfg["requires"]]) + [LACKED]
    (me / "rig.config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    unhooked(me, "H-2: Require a program this machine lacks", "rig.config.json", planned, body=CHECKPOINT)
    base = head(me)

    plain = rig(me, "verify")
    said = plain.stdout + plain.stderr
    assert "Traceback" not in said and plain.returncode == 1, said
    assert re.search("^MISSING" + LACKED_ROW, plain.stdout, re.M), plain.stdout
    count = lambda r: int(re.search(r"^(\d+) missing, ", r.stdout, re.M).group(1))     # noqa: E731
    assert count(plain) == count(before) + 1, plain.stdout

    harness = rig(me, "verify", "--harness")
    said = harness.stdout + harness.stderr
    assert "Traceback" not in said and harness.returncode == 0 == before_harness.returncode, said
    assert re.search("^advisory" + LACKED_ROW, harness.stdout, re.M), harness.stdout
    assert count(harness) == count(before_harness), harness.stdout

    # A commit that stages the harness log runs the harness level, `rig verify --harness` in it, and so does its replay.
    log = harness_entry(me, "H-2: A note on the harness", "a note")
    assert rig(me, "regen").returncode == 0
    unhooked(me, "H-2: A note on the harness", log, "rig/records/causal-graph.json", body=CHECKPOINT)
    replay = ci(me, base)
    assert replay.returncode == 0 and "Traceback" not in replay.stdout, replay.stdout


LEDGER = "rig/records/sessions.jsonl"
SETTING = "H-2: Judging starts after the history before the first push"


def guard(me, payload):
    """One hook call of the session guard, as the installed settings run it."""
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], cwd=me, capture_output=True,
                       input=json.dumps(payload).encode("utf-8"), env={**ENV, "CLAUDE_PROJECT_DIR": str(me)})
    assert r.returncode == 0, r.stderr
    return r.stdout


def a_session_works(me):
    """A session starts and runs one command: a row in the local sessions log, which the hook of the next commit
    that passes turns into a line of the ledger and stages into that commit."""
    base = {"session_id": "the-session-id", "cwd": str(me)}
    guard(me, {**base, "hook_event_name": "SessionStart", "source": "startup", "model": "model-a"})
    guard(me, {**base, "hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": "ls"}})


def test_h39_a4_the_setting_commit_made_through_its_hook_holds_the_ledger_and_passes_its_replay(tmp_path):
    """H-39 A4, decision 4 (the report of 2026-12-25): the hook passed the commit a person staged, then staged the
    sessions ledger into it, and the replay refused the commit for holding the ledger."""
    me, first, k2 = ruled_history(tmp_path)
    assert rig(me, "join").returncode == 0
    a_session_works(me)
    set_start(me, k2)
    staged = git(me, "diff", "--cached", "--name-only").stdout.split()
    assert LEDGER not in staged and "rig.config.json" in staged, staged
    made = hooked(me, SETTING)
    out = made.stdout + made.stderr
    assert made.returncode == 0, out
    assert f"recorded in {LEDGER}, staged into this commit" in out, out
    held =git(me, "show", "--name-only", "--format=", "HEAD").stdout.split()
    assert sorted(held) == sorted([*staged, LEDGER]), held                # what was staged, and what the hook added
    replay = ci(me, first)
    assert replay.returncode == 0, replay.stdout
    assert re.search(rf"commit {head(me)[:12]} [^\n]*: passes", replay.stdout), replay.stdout


def test_h39_a4_the_setting_commit_with_an_unrelated_file_is_refused_at_its_hook_and_on_replay(tmp_path):
    """H-39 A4: what the hook writes is allowed, and nothing else is. The refusal names the other file, not the
    ledger, and says what the commit may hold."""
    from intellirig.test_runs import CHECKPOINT
    me, first, k2 = ruled_history(tmp_path)
    assert rig(me, "join").returncode == 0
    a_session_works(me)
    set_start(me, k2)
    (me / "docs/stray.md").write_text("# Stray\n")
    git(me, "add", "docs/stray.md")
    refused = hooked(me, SETTING)
    out = refused.stdout + refused.stderr
    assert refused.returncode != 0, out
    assert "the sessions ledger and test-run log its hook writes, and nothing else; it also changes docs/stray.md" in out, out
    # The same commit made without the hooks, with the ledger in it as a hook would have put it: refused on replay
    # for the other file alone.
    (me / LEDGER).parent.mkdir(parents=True, exist_ok=True)
    (me / LEDGER).write_text('{"agent": "claude-code"}\n', encoding="utf-8")
    unhooked(me, SETTING, LEDGER, body=CHECKPOINT)
    replay = ci(me, first)
    assert replay.returncode == 1, replay.stdout
    assert re.search(r"nothing else; it also changes docs/stray\.md\s*$", replay.stdout, re.M), replay.stdout


def test_h39_a4_the_test_run_log_and_the_ledger_beside_the_staged_files_are_no_problem(tmp_path):
    """H-39 A4: `start_problems` on what a release run's hook leaves staged, and what `personal --check` says of a
    starting point that passed and of none."""
    me, first, k2 = ruled_history(tmp_path)
    code, out = start_check(me)
    assert code == 0 and "no starting point set" in out and "as it may" not in out, out
    set_start(me, k2)
    for rel in (LEDGER, "rig/records/test-runs.jsonl"):
        (me / rel).parent.mkdir(parents=True, exist_ok=True)
        (me / rel).write_text('{"a": "line"}\n', encoding="utf-8")
        git(me, "add", "-f", rel)
    code, out = start_check(me)
    assert code == 0, out
    assert "starting point: the commit sets ci.judged_after as it may" in out, out
    assert "no starting point set" not in out, out


def test_h39_a4_a_replay_from_a_local_base_names_the_base_and_says_where_a_range_starts(tmp_path):
    """H-39 A4, decision 5: the replay's check is against the range's base, which for a range given by hand may be a
    commit no remote has. The refusal says which commit that is, and that the base is the remote's tip."""
    from intellirig.test_runs import CHECKPOINT
    me = adopt(tmp_path)                                           # pushed: the remote's tip is the bootstrap commit
    tip = head(me)
    record_ruling(me)
    planned = plan_and_approve(me, unit="H-2")
    c1 = unhooked(me, "H-2: Record the ruling on the starting point", "rig/records/rulings.json", planned,
                  body=CHECKPOINT)
    (me / "docs/a.md").write_text("# A\n")
    c2 = unhooked(me, "H-2: A note", "docs/a.md", body=CHECKPOINT)
    set_start(me, c1)
    setting = unhooked(me, SETTING, body=CHECKPOINT)
    by_hand = ci(me, c2)                                           # a base that is a local commit, and holds c1
    assert by_hand.returncode == 1, by_hand.stdout
    assert (f"ci.judged_after names {c1[:12]}, which {c2[:12]}, the base of the range judged, already holds: a "
            "starting point over pushed history is never needed. For a range given by hand, the base is the "
            "remote's tip") in " ".join(by_hand.stdout.split()), by_hand.stdout
    from_the_tip = ci(me, tip)
    assert from_the_tip.returncode == 0, from_the_tip.stdout
    assert re.search(rf"commit {setting[:12]} [^\n]*: passes", from_the_tip.stdout), from_the_tip.stdout
