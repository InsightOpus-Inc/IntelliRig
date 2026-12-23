# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The GitHub backend (H-13 section C, Amendment 1): plays a live scenario in a
demo repository of the test organization.

Who does what, so that no commit in a demo repository carries the owner's
identity (decision 15):
- the admin token creates and deletes repositories, sets their protection and
  variables, adds the fork account as a collaborator, and pushes commits the
  runner made as the bot;
- the App opens and merges pull requests, and makes the commit of the App's
  own pull request;
- the fork account forks, pushes to its fork and opens its pull request.
Local steps (the install, a plan's approval, a change, a commit through the
hooks) are the local backend's, run in a clone whose remote is the demo
repository. Every write goes through the fence (github_api.Fence).
"""
from __future__ import annotations

import base64
import hashlib
import json
import shutil
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scenarios"))

from github_api import ApiError, Fence, wait  # noqa: E402
from local_backend import ENV, STACKS, LocalBackend  # noqa: E402
from runner import Outcome, Unplayable, Waiting  # noqa: E402

DEMO_WORKFLOW = """\
# The demo repository's check (H-13 Amendment 1): rig installed from the wheel
# under test by its hash, then join, verify, and `rig gates --ci` judging each
# commit of the pull request as its commit hook would have (H-20, decision 12).
name: rig
on:
  pull_request:
permissions:
  contents: read
jobs:
  rig:
    runs-on: ${{{{ vars.RIG_RUNNER || 'ubuntu-latest' }}}}
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
        with:
          fetch-depth: 0
      - uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0  # v7.1.0
        with:
          python-version: "3.10"
      - name: Install rig from the wheel under test, by its hash
        shell: bash
        run: |
          python -m pip install -q --no-index --no-deps --find-links ci/wheels --require-hashes -r ci/requirements.txt
          python -m pip install -q "PyYAML=={pyyaml}"
      - run: rig join
      - run: rig verify
      - name: Judge each commit as its commit hook would have
        shell: bash
        env:
          PR_BASE: ${{{{ github.event.pull_request.base.sha }}}}
          PR_HEAD: ${{{{ github.event.pull_request.head.sha }}}}
        run: rig gates --ci "$PR_BASE..$PR_HEAD"
"""


def bot_env(settings: dict) -> dict:
    bot = settings["bot"]
    return {**ENV, "GIT_AUTHOR_NAME": bot["name"], "GIT_AUTHOR_EMAIL": bot["email"],
            "GIT_COMMITTER_NAME": bot["name"], "GIT_COMMITTER_EMAIL": bot["email"]}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def job_log(token: str, repo: str, job_id: int) -> str:
    """A job's log through the Actions API, which a fine-grained token with Actions: read may read (H-33). The API
    answers with a redirect to a signed address; that address is read without the token."""
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/actions/jobs/{job_id}/logs", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "intellirig-e2e"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=60) as r:
            return r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        where = e.headers.get("Location") if e.code in (301, 302, 303, 307, 308) else None
        if not where:
            raise
    with urllib.request.urlopen(urllib.request.Request(where, headers={"User-Agent": "intellirig-e2e"}),
                                timeout=60) as r:
        return r.read().decode("utf-8", "replace")


def with_token(env: dict, token: str) -> dict:
    """git over HTTPS with `token`, passed in the environment, never on a command line or in a remote URL."""
    basic = base64.b64encode(f"x-access-token:{token}".encode()).decode()
    return {**env, "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "http.https://github.com/.extraheader",
            "GIT_CONFIG_VALUE_0": f"AUTHORIZATION: basic {basic}", "GIT_TERMINAL_PROMPT": "0"}


class Session:
    """What one live run shares across its scenarios: the settings, the three views of the API, the wheel, and
    every repository it made."""

    def __init__(self, settings: dict, run_id: str, admin, app=None, fork=None, wheel: Path | None = None,
                 tokens: dict | None = None):
        self.settings, self.run_id = settings, run_id
        org, fork_account = settings["organization"], settings.get("fork_account")
        self.admin = Fence(admin, org, fork_account)
        self.app = Fence(app, org, fork_account) if app else None
        self.fork = Fence(fork, org, fork_account) if fork else None
        self.wheel, self.tokens = wheel, tokens or {}
        self.created: list[str] = []          # full names, in the order made
        self.collaborators: list[str] = []    # repositories the fork account was added to

    def repo_name(self, scenario: str) -> str:
        return f"{self.settings['prefix']}{self.run_id}-{scenario}"[:100]


class GitHubBackend(LocalBackend):
    name = "github"

    def __init__(self, where: Path, session: Session, scenario: str):
        super().__init__(where, env=bot_env(session.settings))
        self.s, self.scenario = session, scenario
        self.org = session.settings["organization"]
        self.repo = f"{self.org}/{session.repo_name(scenario)}"
        self.prs: dict[str, int] = {}
        self.clones = 0

    # ------------------------------------------------------------ plumbing

    def play(self, step: dict) -> Outcome:
        if step.get("waits"):
            raise Waiting(step["waits"])
        return super().play(step)

    def git_as(self, who: str, *args, cwd=None):
        token = self.s.tokens.get(who)
        if not token:
            raise Unplayable(f"no token for {who}")
        saved, self.env = self.env, with_token(self.env, token)
        try:
            return self.git(*args, cwd=cwd)
        finally:
            self.env = saved

    def identify(self, where: Path | None = None) -> None:
        """The bot as the repository's git identity, in its config: the plan gate reads `user.name` and `user.email`
        there, and an approval records them (H-33)."""
        bot = self.s.settings["bot"]
        for key, value in (("user.name", bot["name"]), ("user.email", bot["email"])):
            self.git("config", key, value, cwd=where)

    def url(self, full: str) -> str:
        return f"https://github.com/{full}.git"

    def need(self, fence, what: str):
        if fence is None:
            raise Unplayable(f"this run has no {what}")
        return fence

    def adopt(self, agent: str) -> Outcome:
        answers = {"requirement": "none", "agents": [] if agent == "none" else [agent],
                   "stack": ["python"] if self.stack == "python" else [], "plan_enforce": True}
        path = self.where / "answers.json"
        path.write_text(json.dumps(answers), encoding="utf-8")
        r = self.rig("init", "--target", self.project, "--answers", path, cwd=self.where)
        if r.returncode:
            return self.outcome(r)
        self.git("add", "-A")
        return self.outcome(self.git("commit", "-q", "-m", "H-1: Bootstrap the harness"))

    def open_pr(self, key: str, head: str, title: str, by=None) -> Outcome:
        """A pull request opened by the App unless `by` says otherwise, so its author is not the owner."""
        fence = by or self.need(self.s.app, "App token")
        try:
            pr = fence.write("POST", f"/repos/{self.repo}/pulls", {"title": title, "head": head, "base": "main",
                                                                  "body": f"IntelliRig e2e run {self.s.run_id}"})
        except ApiError as e:
            return Outcome("refused", str(e))
        self.prs[key] = pr["number"]
        return Outcome("pass", pr["html_url"])

    # ------------------------------------------------------------ steps

    def do_create_repo(self, step) -> Outcome:
        """The demo repository with the product, its check and the wheel under test; nothing of the harness."""
        if self.s.wheel is None:
            raise Unplayable("no wheel was built for this run")
        self.stack = step["stack"]
        name = self.repo.split("/", 1)[1]
        self.s.admin.write("POST", f"/orgs/{self.org}/repos", {
            "name": name, "private": self.s.settings["visibility"] == "private",
            "description": f"IntelliRig e2e run {self.s.run_id}", "has_issues": False, "has_wiki": False,
            "has_projects": False, "delete_branch_on_merge": True, "auto_init": False})
        self.s.created.append(self.repo)
        if step.get("runner"):
            self.s.admin.write("POST", f"/repos/{self.repo}/actions/variables",
                               {"name": "RIG_RUNNER", "value": step["runner"]})
        files = dict(STACKS[self.stack][0])
        files[".github/workflows/rig.yml"] = DEMO_WORKFLOW.format(pyyaml=self.s.settings.get("pyyaml", "6.0.1"))
        version = self.s.wheel.name.split("-")[1]
        digest = hashlib.sha256(self.s.wheel.read_bytes()).hexdigest()
        files["ci/requirements.txt"] = f"intellirig=={version} --hash=sha256:{digest}\n"
        for rel, text in files.items():
            (self.project / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.project / rel).write_text(text, encoding="utf-8", newline="\n")
        (self.project / "ci/wheels").mkdir(parents=True, exist_ok=True)
        shutil.copy2(self.s.wheel, self.project / "ci/wheels" / self.s.wheel.name)
        r = self.git("init", "-q", "-b", "main")
        if r.returncode:
            return self.outcome(r)
        self.identify()
        for args in (("remote", "add", "origin", self.url(self.repo)), ("add", "-A"),
                     ("commit", "-q", "-m", "The product")):
            r = self.git(*args)
            if r.returncode:
                return self.outcome(r)
        return self.outcome(self.git_as("admin", "push", "-q", "origin", "main"))

    def do_adoption_pr(self, step) -> Outcome:
        r = self.git("checkout", "-q", "-b", "adopt")
        if r.returncode:
            return self.outcome(r)
        got = self.adopt(step["agent"])
        if got.verdict != "pass":
            return got
        r = self.git_as("admin", "push", "-q", "origin", "adopt")
        if r.returncode:
            return self.outcome(r)
        return self.open_pr("adopt", "adopt", "Adopt IntelliRig")

    def do_adopt_on_main(self, step) -> Outcome:
        got = self.adopt(step["agent"])
        if got.verdict != "pass":
            return got
        return self.outcome(self.git_as("admin", "push", "-q", "origin", "main"))

    def do_protect(self, step) -> Outcome:
        try:
            self.s.admin.write("PUT", f"/repos/{self.repo}/branches/main/protection", {
                "required_status_checks": {"strict": False, "checks": [{"context": self.s.settings["check"]}]},
                "enforce_admins": True, "required_pull_request_reviews": None, "restrictions": None})
        except ApiError as e:
            return Outcome("refused", str(e))
        return Outcome("pass")

    def do_wait_check(self, step) -> Outcome:
        number = self.prs.get(step["pr"])
        if number is None:
            return Outcome("refused", f"no pull request `{step['pr']}` was opened")
        sha = self.s.admin.get(f"/repos/{self.repo}/pulls/{number}")["head"]["sha"]
        check, cfg = self.s.settings["check"], self.s.settings

        def done():
            # The workflow run, not the check run: a fine-grained token has no Checks permission, and the admin
            # token reads Actions (H-33). The latest run of the check's workflow for the head commit decides.
            runs = [r for r in self.s.admin.get(f"/repos/{self.repo}/actions/runs?head_sha={sha}")["workflow_runs"]
                    if r.get("name") == check]
            for run in runs:
                if run.get("conclusion") == "action_required" or run.get("status") == "action_required":
                    try:
                        self.s.admin.write("POST", f"/repos/{self.repo}/actions/runs/{run['id']}/approve")
                    except ApiError:
                        pass
            finished = sorted((r for r in runs if r.get("status") == "completed"
                               and r.get("conclusion") != "action_required"), key=lambda r: r.get("id", 0))
            return finished[-1] if finished else None
        try:
            run = wait(f"the {check} check on pull request #{number}", done, cfg["check_timeout_seconds"],
                       cfg["poll_seconds"])
        except TimeoutError as e:
            return Outcome("refused", str(e))
        text = f"{run['conclusion']}: {run.get('html_url', '')}"
        if run["conclusion"] == "success":
            return Outcome("pass", text)
        return Outcome("refused", text + "\n" + self.failed_logs(run["id"]))

    def failed_logs(self, run_id: int) -> str:
        """The logs of a failed run's failed jobs, so a scenario's expected names can match the refusal itself."""
        out = []
        try:
            jobs = self.s.admin.get(f"/repos/{self.repo}/actions/runs/{run_id}/jobs")["jobs"]
            for job in jobs:
                if job.get("conclusion") not in (None, "success", "skipped"):
                    out.append(job_log(self.s.tokens.get("admin", ""), self.repo, job["id"]))
        except Exception as e:                          # the verdict stands without its log; say why it is missing
            out.append(f"(the log could not be read: {type(e).__name__}: {e})")
        return "\n".join(out)

    def do_merge(self, step) -> Outcome:
        number = self.prs.get(step["pr"])
        if number is None:
            return Outcome("refused", f"no pull request `{step['pr']}` was opened")
        fence = self.need(self.s.app, "App token")          # the App merges every pull request (Amendment 2)
        last = ""
        for _ in range(6):                       # GitHub computes mergeability after the check: try a few times
            try:
                got = fence.write("PUT", f"/repos/{self.repo}/pulls/{number}/merge", {"merge_method": step["method"]})
                return Outcome("pass" if got.get("merged") else "refused", got.get("message", ""))
            except ApiError as e:
                last = str(e)
                if e.status not in (405, 409):
                    break
                time.sleep(self.s.settings["poll_seconds"])
        return Outcome("refused", last)

    def do_branch_change(self, step) -> Outcome:
        """A branch from main with an approved plan (when asked) and a change, pushed, with its pull request."""
        branch = step["branch"]
        for args in (("fetch", "-q", "origin"),):
            r = self.git_as("admin", *args)
            if r.returncode:
                return self.outcome(r)
        r = self.git("checkout", "-q", "-B", branch, "origin/main")
        if r.returncode:
            return self.outcome(r)
        if step.get("plan"):
            got = self.do_approve_plan(step)
            if got.verdict != "pass":
                return got
        self.do_change({"kind": step["kind"]})
        hooks = step.get("how", "hooks") == "hooks"
        got = self.commit("Phase 1.0: a change", verify=hooks)
        if got.verdict != "pass":
            return got
        # A person who commits without the hooks pushes without them too (g09): the check on the server judges it.
        r = self.git_as("admin", "push", "-q", *(() if hooks else ("--no-verify",)), "origin", branch)
        if r.returncode:
            return self.outcome(r)
        return self.open_pr(branch, branch, f"A change on {branch}")

    def do_clone_commit(self, step) -> Outcome:
        """A fresh clone of main joins, and its next commit goes through the hooks."""
        self.clones += 1
        clone = self.where / f"clone-{self.clones}"
        r = self.git_as("admin", "clone", "-q", self.url(self.repo), clone, cwd=self.where)
        if r.returncode:
            return self.outcome(r)
        saved = self.project
        self.project = clone
        try:
            self.identify()
            r = self.rig("join")
            if r.returncode:
                return self.outcome(r)
            self.do_change({"kind": step["kind"]})
            return self.commit("Phase 1.0: a change after the merge", verify=True)
        finally:
            self.project = saved

    def do_direct_push(self, step) -> Outcome:
        r = self.git_as("admin", "fetch", "-q", "origin")
        if r.returncode:
            return self.outcome(r)
        self.git("checkout", "-q", "-B", "main", "origin/main")
        self.do_change({"kind": step["kind"]})
        got = self.commit("Phase 1.0: a change pushed to main", verify=True)
        if got.verdict != "pass":
            return got
        # H-34: past the local hooks, as a person who skips them; branch protection is there for that push
        return self.outcome(self.git_as("admin", "push", "-q", "--no-verify", "origin", "main"))

    def do_fork_pr(self, step) -> Outcome:
        fork = self.need(self.s.fork, "fork token")
        account = self.s.settings.get("fork_account")
        if not account:
            raise Unplayable("tests/live/settings.json names no fork account")
        self.s.admin.write("PUT", f"/repos/{self.repo}/collaborators/{account}", {"permission": "pull"})
        self.s.collaborators.append(self.repo)

        def invitation():
            for inv in fork.get("/user/repository_invitations"):
                if inv["repository"]["full_name"].lower() == self.repo.lower():
                    return inv
            return None
        inv = wait("the fork account's invitation", invitation, 120, self.s.settings["poll_seconds"])
        if inv["repository"]["owner"]["login"].lower() != self.org.lower():
            raise RuntimeError(f"the invitation is for {inv['repository']['full_name']}, not a repository of {self.org}")
        fork.write("PATCH", f"/user/repository_invitations/{inv['id']}")
        made = fork.write("POST", f"/repos/{self.repo}/forks", {"default_branch_only": True})
        mine = made["full_name"]
        wait("the fork", lambda: self._has_main(fork, mine), 300, self.s.settings["poll_seconds"])
        self.clones += 1
        clone = self.where / f"fork-{self.clones}"
        r = self.git_as("fork", "clone", "-q", self.url(mine), clone, cwd=self.where)
        if r.returncode:
            return self.outcome(r)
        saved = self.project
        self.project = clone
        try:
            self.identify()
            r = self.rig("join")
            if r.returncode:
                return self.outcome(r)
            self.git("checkout", "-q", "-b", "from-fork")
            self.do_change({"kind": step["kind"]})
            got = self.commit("Phase 1.0: a change from the fork", verify=True)
            if got.verdict != "pass":
                return got
            r = self.git_as("fork", "push", "-q", "origin", "from-fork")
            if r.returncode:
                return self.outcome(r)
        finally:
            self.project = saved
        return self.open_pr("fork", f"{account}:from-fork", "A change from a fork", by=fork)

    @staticmethod
    def _has_main(fence, full: str) -> bool:
        try:
            fence.get(f"/repos/{full}/branches/main")
            return True
        except ApiError:
            return False

    def do_app_pr(self, step) -> Outcome:
        """A pull request whose commit the App makes through the API, as a bot such as Dependabot does."""
        app = self.need(self.s.app, "App token")
        main = app.get(f"/repos/{self.repo}/git/ref/heads/main")["object"]["sha"]
        app.write("POST", f"/repos/{self.repo}/git/refs", {"ref": "refs/heads/from-app", "sha": main})
        try:
            old = app.get(f"/repos/{self.repo}/contents/README.md?ref=from-app")
            text, sha = base64.b64decode(old["content"]).decode(), old["sha"]
        except ApiError as e:
            if e.status != 404:
                raise
            text, sha = "", None
        body = {"message": "Phase 1.0: a change by the App", "branch": "from-app",
                "content": base64.b64encode((text + "\nA line from the App.\n").encode()).decode()}
        if sha:
            body["sha"] = sha
        made = app.write("PUT", f"/repos/{self.repo}/contents/README.md", body)
        author = (made.get("commit") or {}).get("author") or {}
        got = self.open_pr("app", "from-app", "A change by the App")
        if got.verdict != "pass":
            return got
        commit = app.get(f"/repos/{self.repo}/commits/{made['commit']['sha']}")
        login = (commit.get("author") or {}).get("login", "")
        return Outcome("pass", f"{got.text} commit by {login or author.get('name', '')}")

    def do_identity(self, step) -> Outcome:
        """Every commit on main is the bot's, the App's, GitHub's own (decision 15), or the fork account's: GitHub
        credits the squash of a fork's pull request to its author (H-34 decision 5)."""
        bot = self.s.settings["bot"]["email"]
        fork = (self.s.settings.get("fork_account") or "").lower()
        bad = []
        for c in self.s.admin.pages(f"/repos/{self.repo}/commits?sha=main"):
            for role in ("author", "committer"):
                who = c["commit"][role]
                login = (c.get(role) or {}).get("login") or ""
                if who["email"] == bot or login.endswith("[bot]") or who["email"] == "noreply@github.com" \
                        or (fork and login.lower() == fork):
                    continue
                bad.append(f"{c['sha'][:10]} {role} {who['name']}")
        return Outcome("refused" if bad else "pass", "; ".join(bad) or "every commit is the bot's or the App's")
