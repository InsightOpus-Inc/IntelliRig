"""Tier 2's machinery, offline (H-13 section C): the fence (A5), the sweep's sorting and the two-ended check (A11),
the scenario file, and the pins of every action the workflows use. No network: the API is a fake transport."""
import datetime as dt
import json
import re
from pathlib import Path

import pytest

import github_api
import live
import runner
from github_api import Client, Fence, OutsideTheOrganization
from github_backend import DEMO_WORKFLOW, GitHubBackend

ROOT = Path(__file__).resolve().parents[2]
CFG = github_api.settings()
ORG = CFG["organization"]


class Fake:
    """A transport answering GETs from `repos` and recording every request."""

    def __init__(self, repos: dict):
        self.repos, self.calls = repos, []

    def __call__(self, method, url, headers, body):
        path = url.replace(github_api.API, "")
        self.calls.append((method, path))
        if method == "GET":
            m = re.match(r"^/repos/([^/]+/[^/?]+)$", path)
            if m and m.group(1) in self.repos:
                return 200, {}, json.dumps(self.repos[m.group(1)]).encode()
            return 404, {}, b'{"message": "Not Found"}'
        return 201, {}, b"{}"


def repo(owner, name, fork=False, parent=None):
    doc = {"full_name": f"{owner}/{name}", "name": name, "owner": {"login": owner}, "fork": fork}
    if parent:
        doc["parent"] = {"owner": {"login": parent}}
    return doc


def writes(fake):
    return [c for c in fake.calls if c[0] != "GET"]


# ------------------------------------------------------------------ A5: the fence

@pytest.mark.parametrize("method, path, repos, needle", [
    ("DELETE", "/repos/InsightOpus-Inc/IntelliRig", {}, "InsightOpus-Inc/IntelliRig is not a repository of"),
    ("PUT", "/repos/someone/project/branches/main/protection", {}, "someone/project is not a repository of"),
    ("POST", "/orgs/InsightOpus-Inc/repos", {}, "InsightOpus-Inc is not " + ORG),
    ("DELETE", f"/repos/{ORG}/moved", {f"{ORG}/moved": repo("elsewhere", "moved")}, f"{ORG}/moved is not a repository"),
    ("DELETE", "/repos/forker/x", {"forker/x": repo("forker", "x", fork=True, parent="someone")}, "forker/x is not"),
    ("DELETE", "/repos/forker/y", {"forker/y": repo("forker", "y")}, "forker/y is not"),
    ("POST", "/user/repos", {}, "does not know what this writes to"),
    ("PATCH", "/user", {}, "does not know what this writes to"),
])
def test_the_fence_refuses_a_write_outside_the_organization_before_sending_it(method, path, repos, needle):
    fake = Fake(repos)
    fence = Fence(Client("t", fake), ORG, "forker")
    with pytest.raises(OutsideTheOrganization) as e:
        fence.write(method, path, {})
    assert needle in str(e.value) and writes(fake) == []


@pytest.mark.parametrize("method, path, repos", [
    ("POST", f"/orgs/{ORG}/repos", {}),
    ("DELETE", f"/repos/{ORG}/e2e-1-g01", {f"{ORG}/e2e-1-g01": repo(ORG, "e2e-1-g01")}),
    ("PUT", f"/repos/{ORG}/e2e-1-g01/branches/main/protection", {f"{ORG}/e2e-1-g01": repo(ORG, "e2e-1-g01")}),
    ("DELETE", "/repos/forker/e2e-1-g05", {"forker/e2e-1-g05": repo("forker", "e2e-1-g05", fork=True, parent=ORG)}),
    ("PATCH", "/user/repository_invitations/7", {}),
])
def test_the_fence_lets_a_write_to_the_organization_through(method, path, repos):
    fake = Fake(repos)
    Fence(Client("t", fake), ORG, "forker").write(method, path, {})
    assert writes(fake) == [(method, path)]


def test_an_error_names_the_request_and_never_the_token():
    def transport(method, url, headers, body):
        return 422, {}, b'{"message": "Validation Failed"}'
    with pytest.raises(github_api.ApiError) as e:
        Client("ghp_secretvalue", transport).request("POST", f"/orgs/{ORG}/repos", {})
    assert str(e.value) == f"POST /orgs/{ORG}/repos: 422 Validation Failed" and "secret" not in str(e.value)


def test_git_gets_the_token_in_its_environment_never_in_an_argument():
    from github_backend import with_token
    env = with_token({}, "abc")
    assert env["GIT_CONFIG_KEY_0"] == "http.https://github.com/.extraheader"
    assert "abc" not in env["GIT_CONFIG_VALUE_0"] and env["GIT_CONFIG_VALUE_0"].startswith("AUTHORIZATION: basic ")


# ------------------------------------------------------- A11: the sweep's sorting and the two-ended check

ON = dt.date(2026, 12, 7)


def org_repo(name, kept=None):
    r = {"name": name, "full_name": f"{ORG}/{name}", "topics": [], "description": "IntelliRig e2e run 1"}
    if kept:
        r["topics"] = [CFG["kept_topic"]]
        r["description"] = f"IntelliRig e2e run 1: failed, kept until {kept}"
    return r


def test_the_sweep_keeps_a_failed_runs_repository_until_its_limit_and_never_touches_anything_else():
    repos = [org_repo("e2e-1-g01"), org_repo("e2e-2-g02", kept="2026-12-10"), org_repo("e2e-3-g03", kept="2026-12-06"),
             org_repo("e2e-4-g04", kept="not a date"), org_repo("notes")]
    got = live.classify(repos, CFG, ON)
    assert got == {"keep": [f"{ORG}/e2e-2-g02"], "foreign": [f"{ORG}/notes"],
                   "delete": [f"{ORG}/e2e-1-g01", f"{ORG}/e2e-3-g03", f"{ORG}/e2e-4-g04"]}
    # A successful run deletes every kept repository too.
    assert live.classify(repos, CFG, ON, succeeded=True)["keep"] == []


def test_the_check_names_everything_that_should_not_be_there():
    org = live.Org(CFG, None, None)
    inv = {"repositories": [f"{ORG}/e2e-1-g01", f"{ORG}/e2e-2-g02", f"{ORG}/e2e-3-g03"],
           "kept": {f"{ORG}/e2e-2-g02": "2026-12-10", f"{ORG}/e2e-3-g03": "2026-12-01"},
           "forks": ["forker/e2e-1-g05"], "rulesets": ["e2e-r"], "outside_collaborators": ["forker"]}
    assert org.unexpected(inv, ON) == [f"repository {ORG}/e2e-1-g01", f"repository {ORG}/e2e-3-g03, kept past 2026-12-01",
                                       "fork forker/e2e-1-g05", "organization ruleset e2e-r", "outside collaborator forker"]
    assert org.unexpected({"repositories": [f"{ORG}/e2e-2-g02"], "kept": {f"{ORG}/e2e-2-g02": "2026-12-10"},
                           "forks": [], "rulesets": [], "outside_collaborators": []}, ON) == []


def test_a_kept_repository_is_marked_private_with_its_date():
    fake = Fake({f"{ORG}/e2e-1-g01": repo(ORG, "e2e-1-g01")})
    org = live.Org({**CFG, "fork_account": None}, Fence(Client("t", fake), ORG), None)
    org.keep(f"{ORG}/e2e-1-g01", "1", ON)
    assert writes(fake) == [("PATCH", f"/repos/{ORG}/e2e-1-g01"), ("PUT", f"/repos/{ORG}/e2e-1-g01/topics")]


# ------------------------------------------------------------------ the scenarios and the workflows

SCENARIOS = json.loads((Path(live.HERE) / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]


def test_every_live_step_is_one_the_backend_plays_and_every_wait_is_named():
    assert len({s["id"] for s in SCENARIOS}) == len(SCENARIOS)
    for s in SCENARIOS:
        for step in s["steps"]:
            assert hasattr(GitHubBackend, "do_" + step["do"]), (s["id"], step["do"])
    waiting = {s["id"] for s in SCENARIOS if any(st.get("waits") for st in s["steps"])}
    assert waiting == {"g11-merge-queue", "g12-promoted-branch-pr", "g13-removal-pr", "g14-second-clone-pulls-then-leaves",
                       "g15-workflow-edit-needs-a-code-owner"}             # H-20: g09 and g10 play now


def test_the_app_merges_every_pull_request_and_every_merge_is_followed_by_the_identity_check():
    for s in SCENARIOS:
        steps = [st["do"] for st in s["steps"]]
        assert all("by" not in st for st in s["steps"] if st["do"] == "merge"), s["id"]
        if "merge" in steps:
            assert "identity" in steps[steps.index("merge"):], s["id"]


def test_a_waiting_step_is_reported_as_waiting_never_as_passed(tmp_path):
    backend = GitHubBackend.__new__(GitHubBackend)          # a waiting step is refused before anything is set up
    backend.name = "github"
    rep = runner.play(next(s for s in SCENARIOS if s["id"] == "g11-merge-queue"), backend)
    assert rep.status == "waiting" and [r.status for r in rep.results] == ["waiting"]


def test_h33_every_subject_the_backend_commits_under_the_hooks_names_a_unit():
    """H-33 A2: the commit-msg gate refuses a subject with no unit; the demo plan's unit is `Phase 1.0`."""
    import ast
    import copy
    from intellirig import commit_msg, config
    cfg = copy.deepcopy(config.DEFAULTS)
    cfg["commit_msg"]["unit"] = True
    assert commit_msg.unit_problem("A change", cfg)                          # the check would refuse the old ones
    tree = ast.parse((Path(live.HERE) / "github_backend.py").read_text(encoding="utf-8"))
    subjects = [n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute) and n.func.attr == "commit"
                and n.args and isinstance(n.args[0], ast.Constant)]
    # H-34 A2: a commit GitHub makes for the backend (the App's, through the contents API) takes its subject from
    # a request body's "message"
    subjects += [v.value for n in ast.walk(tree) if isinstance(n, ast.Dict)
                 for k, v in zip(n.keys, n.values)
                 if isinstance(k, ast.Constant) and k.value == "message" and isinstance(v, ast.Constant)]
    assert len(subjects) == 5, subjects
    assert [s for s in subjects if commit_msg.unit_problem(s, cfg)] == []


def test_h34_the_identity_step_accepts_the_fork_account_and_names_anyone_else():
    """H-34 A2: GitHub credits the squash of a fork's pull request to the fork account (decision 5)."""
    import types

    def commit(sha, name, email, login):
        who = {"name": name, "email": email}
        return {"sha": sha, "commit": {"author": who, "committer": {"name": "GitHub", "email": "noreply@github.com"}},
                "author": {"login": login} if login else None, "committer": {"login": "web-flow"}}
    bot = CFG["bot"]
    on_main = [commit("a" * 40, bot["name"], bot["email"], None),
               commit("b" * 40, "Someone", "someone@example.com", "The-Forker")]
    backend = GitHubBackend.__new__(GitHubBackend)
    backend.repo = f"{ORG}/e2e-x"
    backend.s = types.SimpleNamespace(settings={**CFG, "fork_account": "the-forker"},
                                      admin=types.SimpleNamespace(pages=lambda path: on_main))
    assert backend.do_identity({}).verdict == "pass"
    on_main.append(commit("c" * 40, "Stranger", "stranger@example.com", "stranger"))
    got = backend.do_identity({})
    assert got.verdict == "refused" and got.text == "cccccccccc author Stranger"


def test_h34_the_direct_push_skips_the_local_hooks():
    """H-34 A2: g07 plays the push a person makes past their hooks, which only branch protection stops."""
    import types
    from runner import Outcome
    backend = GitHubBackend.__new__(GitHubBackend)
    pushed = []
    backend.git_as = lambda who, *args, cwd=None: (pushed.append(args) if args[0] == "push" else None) or \
        types.SimpleNamespace(returncode=0, stdout="", stderr="")
    backend.git = lambda *args, cwd=None: types.SimpleNamespace(returncode=0, stdout="", stderr="")
    backend.do_change = lambda step: None
    backend.commit = lambda subject, verify=False: Outcome("pass", "")
    backend.outcome = lambda r: Outcome("pass" if r.returncode == 0 else "refused", "")
    backend.do_direct_push({"kind": "docs"})
    assert pushed == [("push", "-q", "--no-verify", "origin", "main")]


def test_h34_every_step_of_the_demo_check_that_reads_a_variable_runs_in_bash():
    """H-34 A2: a Windows runner runs a step in PowerShell unless it says otherwise, and `$PR_BASE` is empty there."""
    import yaml
    doc = yaml.safe_load(DEMO_WORKFLOW.format(pyyaml="6.0.1"))
    steps = [s for job in doc["jobs"].values() for s in job["steps"]]
    reading = [s for s in steps if re.search(r"\$(?!\{\{)\w", s.get("run", ""))]
    assert reading and all(s.get("shell") == "bash" for s in reading), reading


def test_h33_the_backend_gives_a_demo_repository_the_bots_git_identity(tmp_path):
    import subprocess
    import types
    from github_backend import bot_env
    backend = GitHubBackend.__new__(GitHubBackend)
    backend.s, backend.env, backend.project = types.SimpleNamespace(settings=CFG), bot_env(CFG), tmp_path
    assert backend.git("init", "-q").returncode == 0
    backend.identify()
    got = [subprocess.run(["git", "config", k], cwd=tmp_path, capture_output=True, text=True).stdout.strip()
           for k in ("user.name", "user.email")]
    assert got == [CFG["bot"]["name"], CFG["bot"]["email"]]


class Actions:
    """A fake GitHub for the check: a pull request, its workflow runs as the polls see them, and their jobs."""

    def __init__(self, polls: list, jobs: list):
        self.polls, self.jobs, self.calls = polls, jobs, []

    def __call__(self, method, url, headers, body):
        path = url.replace(github_api.API, "")
        self.calls.append((method, path))
        if path == f"/repos/{ORG}/e2e-x":
            return 200, {}, json.dumps(repo(ORG, "e2e-x")).encode()
        if path.endswith("/pulls/7"):
            return 200, {}, json.dumps({"head": {"sha": "abc"}}).encode()
        if "/actions/runs?head_sha=abc" in path:
            runs = self.polls.pop(0) if len(self.polls) > 1 else self.polls[0]
            return 200, {}, json.dumps({"workflow_runs": runs}).encode()
        if path.endswith("/jobs"):
            return 200, {}, json.dumps({"jobs": self.jobs}).encode()
        if method == "POST" and path.endswith("/approve"):
            return 201, {}, b"{}"
        return 404, {}, b'{"message": "Not Found"}'


def checked(monkeypatch, fake, log="FAIL: docs/records/plans/x.md: there is no open plan"):
    import types
    import github_backend
    monkeypatch.setattr(github_backend, "job_log", lambda token, full, job: log)
    backend = GitHubBackend.__new__(GitHubBackend)
    backend.s = types.SimpleNamespace(settings={**CFG, "poll_seconds": 0, "check_timeout_seconds": 5},
                                      admin=Fence(Client("t", transport=fake), ORG), tokens={"admin": "t"})
    backend.repo, backend.prs = f"{ORG}/e2e-x", {"work": 7}
    return backend.do_wait_check({"pr": "work"})


def run_of(check, status, conclusion, rid=1):
    return {"id": rid, "name": check, "status": status, "conclusion": conclusion, "html_url": f"https://x/{rid}"}


def test_h33_the_check_is_read_from_the_workflow_run_never_from_check_runs(monkeypatch):
    check = CFG["check"]
    waiting = [run_of(check, "completed", "action_required", 1)]
    fake = Actions([waiting, [run_of(check, "completed", "success", 2), run_of("other", "completed", "failure", 3)]],
                   jobs=[])
    got = checked(monkeypatch, fake)
    assert got.verdict == "pass" and "https://x/2" in got.text
    assert ("POST", f"/repos/{ORG}/e2e-x/actions/runs/1/approve") in fake.calls
    assert not [c for c in fake.calls if "check-runs" in c[1]]


def test_h33_a_failed_check_is_refused_with_its_log(monkeypatch):
    check = CFG["check"]
    fake = Actions([[run_of(check, "completed", "failure", 4)]],
                   jobs=[{"id": 9, "conclusion": "failure"}, {"id": 10, "conclusion": "success"}])
    got = checked(monkeypatch, fake)
    assert got.verdict == "refused" and "there is no open plan" in got.text and "failure: https://x/4" in got.text


def test_identity_and_visibility_settings_say_nothing_of_the_owner():
    assert CFG["visibility"] == "private" and CFG["bot"]["email"].endswith(".invalid")


WORKFLOWS = sorted((ROOT / ".github" / "workflows").glob("*.yml"))


def unpinned(text: str) -> list:
    """Every `uses:` of a workflow that does not name its action by a full 40-character commit hash."""
    uses = re.findall(r"uses:\s*(\S+)", text)
    return [u for u in uses if not re.fullmatch(r"[\w.-]+/[\w.-]+(?:/[\w./-]+)?@[0-9a-f]{40}", u)]


@pytest.mark.parametrize("text", [p.read_text(encoding="utf-8") for p in WORKFLOWS] + [DEMO_WORKFLOW],
                         ids=[p.name for p in WORKFLOWS] + ["demo"])
def test_every_action_is_pinned_by_its_full_hash(text):
    """H-31 A1: every workflow under .github/workflows/, found by a glob, so one added later cannot escape."""
    assert re.findall(r"uses:\s*(\S+)", text) and not unpinned(text), unpinned(text)


def test_the_pin_check_finds_every_workflow_and_refuses_an_action_named_by_a_tag():
    """H-31 A1: the glob finds the workflows this repository holds, and an action named by a tag or a branch fails."""
    assert {"tests.yml", "live.yml", "diagnose-windows.yml"} <= {p.name for p in WORKFLOWS}
    fixture = ("steps:\n"
               "  - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1\n"
               "  - uses: actions/setup-python@v7.1.0\n"
               "  - uses: pypa/gh-action-pypi-publish@release/v1\n")
    assert unpinned(fixture) == ["actions/setup-python@v7.1.0", "pypa/gh-action-pypi-publish@release/v1"]


def test_the_demo_workflow_installs_the_wheel_by_hash_and_runs_on_the_runner_a_scenario_names():
    text = DEMO_WORKFLOW.format(pyyaml="6.0.1")
    assert "--require-hashes -r ci/requirements.txt" in text and "--no-index" in text
    assert "${{ vars.RIG_RUNNER || 'ubuntu-latest' }}" in text
    assert [l.strip() for l in text.splitlines() if l.strip().startswith("- run: rig")] == [
        "- run: rig join", "- run: rig verify"]
    assert 'run: rig gates --ci "$PR_BASE..$PR_HEAD"' in text                       # H-20, decision 12
    assert "PR_BASE: ${{ github.event.pull_request.base.sha }}" in text
