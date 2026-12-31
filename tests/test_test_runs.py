"""The test-run log, each commit's verdict by its hash, and flaky and quarantined tests (H-20, decisions 17 to 19:
rows A45 to A54).

Each test builds a project in project mode in a temporary folder and runs the package from this clone's source, the
way it runs installed (tests/test_ci.py does the same)."""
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
LIVE = str(SOURCE / "tests" / "live")
if LIVE not in sys.path:
    sys.path.insert(0, LIVE)

from intellirig import ci, commit_msg, config, constitution, status, test_runs, update  # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "a", "GIT_AUTHOR_EMAIL": "a@example.com",
       "GIT_COMMITTER_NAME": "a", "GIT_COMMITTER_EMAIL": "a@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}
ENV.pop("RIG_FULL", None)
ENV.pop("RIG_CI", None)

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
| M1 | manual | OPEN | owner | look at it | it looks right | |

## Post-implementation audit
## Release runbook: NONE
## Deferred: NONE
"""

WORDS = "M1 done: the banner shows the new greeting"
AT = "2026-12-11T02:00:00Z"


def run(*args, cwd=None, env=None, stdin=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True,
                          env=env or ENV, stdin=subprocess.DEVNULL if stdin is None else stdin)


def git(repo, *args, env=None):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=env or ENV,
                          stdin=subprocess.DEVNULL)


def rig(cwd, *args, env=None):
    return run("-m", "intellirig", *args, cwd=cwd, env=env)


def head(repo) -> str:
    return git(repo, "rev-parse", "HEAD").stdout.strip()


def commit(repo, subject, env=None):
    rig(repo, "regen")
    git(repo, "add", "-A")
    r = git(repo, "commit", "-m", subject, env=env)
    assert r.returncode == 0, r.stdout + r.stderr
    return head(repo)


def cfg_of(repo) -> dict:
    return config.merged(json.loads((repo / "rig.config.json").read_text(encoding="utf-8")))


def set_level2(repo, runs):
    """Replace the release runs in the committed config (a commit judged by the config before it)."""
    raw = json.loads((repo / "rig.config.json").read_text(encoding="utf-8"))
    raw.setdefault("release", {})["level2"] = runs
    (repo / "rig.config.json").write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
    commit(repo, "H-2: Set the release runs")


def py(code: str) -> list[str]:
    return [sys.executable, "-c", code]


@pytest.fixture
def project(tmp_path):
    """A project in project mode, its install committed, its hooks taken out so the test drives each step."""
    me = tmp_path / "me"
    me.mkdir()
    git(me, "init", "-q", "-b", "main")
    git(me, "config", "user.name", "a")
    git(me, "config", "user.email", "a@example.com")
    (me / "app.py").write_text("print(1)\n")
    commit_plain(me, "team start")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "plan_enforce": True}))
    r = run("-m", "intellirig", "init", "--target", me, "--answers", answers)
    assert r.returncode == 0, r.stdout + r.stderr
    commit(me, "H-1: Bootstrap the harness")
    assert rig(me, "leave").returncode == 0
    return me


def commit_plain(repo, subject):
    git(repo, "add", "-A")
    assert git(repo, "commit", "-q", "-m", subject).returncode == 0


def release(repo, env=None):
    """A release run over what is staged, as the pre-commit hook starts it on a release commit."""
    return rig(repo, "gates", env={**(env or ENV), "RIG_FULL": "1"})


def lines(repo):
    return test_runs.read(repo, cfg_of(repo))


def test_a_release_run_is_one_line_and_a_line_is_never_recorded_twice(project):
    """A45."""
    me = project
    set_level2(me, [{"label": "unit tests", "cmd": py("print('2 passed')")}])
    (me / "docs").mkdir(exist_ok=True)
    (me / "docs/notes.md").write_text("notes\n")
    git(me, "add", "docs/notes.md")
    out = release(me)
    assert "recorded in rig/records/test-runs.jsonl" in out.stdout, out.stdout + out.stderr
    line = [r for r in lines(me) if r["tier"] == "release"][-1]
    assert line["change"] == test_runs.staged_change(me, cfg_of(me))[1] and line["parent"] == head(me)
    assert line["clean"] is True and line["commit"] is None
    unit = line["checks"]["unit tests"]
    assert unit["status"] == "pass" and unit["seconds"] >= 0
    assert unit["output_sha256"] == test_runs.sha256_text("2 passed")
    assert all({"status", "seconds", "output_sha256"} <= set(v) for v in line["checks"].values())
    before = (me / "rig/records/test-runs.jsonl").read_bytes()
    with pytest.raises(ValueError, match="already in rig/records/test-runs.jsonl"):
        test_runs.append(me, cfg_of(me), line)
    assert (me / "rig/records/test-runs.jsonl").read_bytes() == before


def test_a_ci_run_is_read_back_from_github(project, tmp_path):
    """A46."""
    me = project
    sha = head(me)
    response = tmp_path / "run.json"
    response.write_text(json.dumps({
        "run": {"id": 77, "head_sha": sha, "conclusion": "success", "run_started_at": "2026-12-11T01:00:00Z",
                "html_url": "https://github.invalid/o/r/actions/runs/77"},
        "jobs": [{"name": "intellirig", "conclusion": "success"}]}))
    out = rig(me, "test-runs", "read", "77", "--response", response)
    assert out.returncode == 0, out.stdout + out.stderr
    [line] = [r for r in lines(me) if r["tier"] == "ci"]
    assert line["run"] == "ci-77" and line["commit"] == sha and line["status"] == "passed"
    assert line["scenarios"] == {"intellirig": "success"} and line["url"].endswith("/runs/77")
    assert test_runs.verdict(me, cfg_of(me), sha) == line


def test_a_projects_own_live_tests_are_a_release_run_and_logged(project):
    """A47."""
    me = project
    set_level2(me, [{"label": "live end-to-end", "cmd": py("print('live: 3 scenarios passed')")}])
    git(me, "add", "-A")
    release(me)
    line = [r for r in lines(me) if r["tier"] == "release"][-1]
    assert line["checks"]["live end-to-end"]["status"] == "pass"


@pytest.fixture
def planned(project, tmp_path, monkeypatch):
    me = project
    rel = "docs/records/plans/phase-1.1-plan.md"
    (me / rel).parent.mkdir(parents=True, exist_ok=True)
    (me / rel).write_text(PLAN.format(title="Phase 1.1: Fix the greeting"), encoding="utf-8")
    folder = tmp_path / "transcripts"
    folder.mkdir()
    env = {**ENV, "INTELLIRIG_TRANSCRIPTS": str(folder)}
    return me, rel, folder, env


def turn(folder, rec):
    with (folder / "s.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


def test_a_manual_row_is_settled_by_the_persons_proven_words(planned):
    """A48."""
    me, rel, folder, env = planned
    turn(folder, {"type": "user", "timestamp": "2026-12-11T02:00:00.123Z",
                  "message": {"content": [{"type": "text", "text": WORDS}]}})
    turn(folder, {"type": "attachment", "timestamp": "2026-12-11T02:05:00.000Z",
                  "attachment": {"type": "queued_command", "prompt": [{"type": "text", "text": "M1 also fine on mobile"}]}})
    # Words in no turn at that time: refused.
    out = rig(me, "acceptance_table", rel, "--settle", "M1", "--message", "M1 done", "--at", "2026-12-11T03:00:00Z",
              env=env)
    assert out.returncode == 2 and "refused" in out.stdout, out.stdout + out.stderr
    # A queued message: refused, saying why.
    out = rig(me, "acceptance_table", rel, "--settle", "M1", "--message", "M1 also fine on mobile",
              "--at", "2026-12-11T02:05:00Z", env=env)
    assert out.returncode == 2 and "queued" in out.stdout and "ordinary message" in out.stdout, out.stdout
    assert not [r for r in lines(me) if r["tier"] == "manual"]
    # The person's turn: recorded, and the row cites the line.
    out = rig(me, "acceptance_table", rel, "--settle", "M1", "--message", WORDS, "--at", AT, env=env)
    assert out.returncode == 0, out.stdout + out.stderr
    [line] = [r for r in lines(me) if r["tier"] == "manual"]
    assert line["by"] == {"name": "a", "email": "a@example.com"} and line["words"] == WORDS
    assert line["started"] == AT and line["commit"] == head(me) and line["proof"].startswith("user turn at")
    row = [ln for ln in (me / rel).read_text(encoding="utf-8").splitlines() if ln.startswith("| M1 |")][0]
    assert "| PASS |" in row and f"(test-runs: {line['run']})" in row and WORDS in row


def test_this_repositorys_run_log_writes_through_the_product(tmp_path, monkeypatch):
    """A49."""
    import run_log
    seen = []
    real = test_runs.append_file
    monkeypatch.setattr(test_runs, "append_file", lambda *a, **k: seen.append(a[1]) or real(*a, **k))
    (tmp_path / "rig/records").mkdir(parents=True)
    jobs = [{"name": "tests (ubuntu, 1/4)", "conclusion": "success"}]
    line = run_log.append(run_log.from_tier1({"id": 5, "head_sha": "e" * 40, "conclusion": "success",
                                               "html_url": "https://github.invalid/runs/5"}, jobs), tmp_path)
    assert seen == [line] and run_log.read(tmp_path) == [line]
    committed = git(SOURCE, "show", "HEAD:rig/records/test-runs.jsonl").stdout.splitlines()
    assert len(committed) >= 11
    assert (SOURCE / "rig/records/test-runs.jsonl").read_text(encoding="utf-8").splitlines()[:11] == committed[:11]


def test_a_commit_without_the_release_run_is_a_checkpoint_and_a_tested_one_is_found_by_its_hash(project, tmp_path):
    """A50."""
    me = project
    cfg = cfg_of(me)
    (me / "docs").mkdir(exist_ok=True)
    (me / "docs/a.md").write_text("a\n")
    git(me, "add", "-A")
    message = tmp_path / "MSG"
    message.write_text("Phase 1.1: Notes\n", encoding="utf-8")
    assert commit_msg.mark_checkpoint(me, cfg, message, say=lambda *_: None)
    assert message.read_text(encoding="utf-8").rstrip().endswith(test_runs.CHECKPOINT)
    # Through the hook: the commit made without a release run carries the trailer.
    assert rig(me, "join").returncode == 0
    r = git(me, "commit", "-q", "-m", "Phase 1.1: Notes")
    first = head(me)
    assert test_runs.CHECKPOINT in git(me, "log", "-1", "--format=%B").stdout, r.stdout + r.stderr
    assert test_runs.verdict(me, cfg, first) is None
    # A commit whose change a release run passed over carries no trailer, and its verdict is found by its hash.
    (me / "docs/b.md").write_text("b\n")
    git(me, "add", "-A")
    test_runs.append(me, cfg, test_runs.release_line(me, cfg, [{"check": "t", "status": "pass", "seconds": 1.0,
                                                           "output": "ok"}], "2026-12-11T03:00:00Z", 1.0))
    message.write_text("Phase 1.1: More notes\n", encoding="utf-8")
    assert not commit_msg.mark_checkpoint(me, cfg, message, say=lambda *_: None)
    assert test_runs.CHECKPOINT not in message.read_text(encoding="utf-8")
    assert git(me, "commit", "-q", "-F", str(message), "--no-verify").returncode == 0    # the hook's part is above
    second = head(me)
    found = test_runs.verdict(me, cfg, second)
    assert found and found["status"] == "passed" and found["parent"] == first


def test_ci_landing_refuses_an_unsquashed_checkpoint(project):
    """A51."""
    me = project
    base = head(me)
    (me / "docs").mkdir(exist_ok=True)
    (me / "docs/a.md").write_text("a\n")
    git(me, "add", "-A")
    assert git(me, "commit", "-q", "-m", f"Phase 1.1: Notes\n\n{test_runs.CHECKPOINT}").returncode == 0
    out = rig(me, "gates", "--ci", "--landing", f"{base}..{head(me)}")
    assert out.returncode == 1 and "checkpoint" in out.stdout and head(me)[:12] in out.stdout, out.stdout
    assert ci.checkpoint(me, head(me))
    # On a pull request the same commit is not landing: it is judged as its hook would have judged it.
    git(me, "reset", "-q", "--hard", base)
    (me / "docs/a.md").write_text("a\n")
    git(me, "add", "-A")
    assert git(me, "commit", "-q", "-m", "Phase 1.1: Notes, squashed and tested").returncode == 0
    out = rig(me, "gates", "--ci", "--landing", f"{base}..{head(me)}")
    assert "checkpoint" not in out.stdout, out.stdout
    assert out.returncode == 0, out.stdout + out.stderr


def test_update_offers_the_tested_commit_article_and_never_writes_into_a_ratified_constitution(project):
    """A52."""
    me = project
    cfg = cfg_of(me)
    template = (SOURCE / "seeds/templates/constitution.md").read_text(encoding="utf-8")
    assert update.TESTED_TITLE in template
    path = constitution.path_of(me, cfg)
    if not path.is_file():
        assert constitution.init(me, cfg, constitution.template_for(me, cfg), say=lambda *_: None) == 0
    # A draft without the article: offered, and written into the draft when taken.
    text = path.read_text(encoding="utf-8")
    cut = text.index(f": {update.TESTED_TITLE}")
    start = text.rindex("## Article", 0, cut)
    path.write_text(text[:start] + text[text.index("## ", cut):], encoding="utf-8")
    offer = update.tested_article_offer(me, cfg)
    assert offer and offer["ratified"] is False
    update.apply_tested_article(me, cfg, say=lambda *_: None)
    st = constitution.state(me, cfg)
    assert any(update.TESTED_TITLE in a["title"] for a in st["articles"])
    assert update.tested_article_offer(me, cfg) is None
    # Ratified without it: offered, shown, never written.
    text = path.read_text(encoding="utf-8")
    cut = text.index(f": {update.TESTED_TITLE}")
    start = text.rindex("## Article", 0, cut)
    nxt = text.find("\n## ", cut)
    path.write_text(text[:start] + (text[nxt + 1:] if nxt != -1 else ""), encoding="utf-8")
    assert constitution.ratify(me, cfg, "test", say=lambda *_: None) == 0
    offer = update.tested_article_offer(me, cfg)
    assert offer and offer["ratified"] is True
    before = path.read_bytes()
    shown = []
    update.apply_tested_article(me, cfg, say=shown.append)
    assert path.read_bytes() == before and update.TESTED_TITLE in shown[0]


def test_a_pass_on_the_retry_is_flaky_and_a_failure_without_retry_fails(project):
    """A53."""
    me = project
    marker = me / ".once"
    set_level2(me, [
        {"label": "wobbly", "retry": 1,
         "cmd": py(f"import pathlib,sys; p=pathlib.Path({str(marker)!r}); "
                   "sys.exit(0) if p.exists() else (p.write_text('x'), print('timed out'), sys.exit(1))")},
    ])
    git(me, "add", "-A")
    out = release(me)
    assert "FLAKY wobbly" in out.stdout and out.returncode == 0, out.stdout + out.stderr
    line = [r for r in lines(me) if r["tier"] == "release"][-1]
    assert line["checks"]["wobbly"]["status"] == "flaky" and line["status"] == "passed"
    sec = status.s_gates(me, cfg_of(me), {"runs": status.last_runs(me, cfg_of(me))})
    [row] = [g for g in sec["level2"] if g["name"] == "wobbly"]
    assert row["state"] == status.ATTN and row["detail"].startswith("flaky") and "timed out" in row["detail"]
    # Without retry, a failure fails.
    set_level2(me, [{"label": "broken", "cmd": py("import sys; sys.exit(1)")}])
    git(me, "add", "-A")
    out = release(me)
    assert out.returncode == 1 and "FAIL broken" in out.stdout


def test_a_quarantined_test_is_shown_under_its_quarantine(project):
    """A54."""
    me = project
    set_level2(me, [{"label": "live", "cmd": py("print('ok')")}])
    git(me, "add", "-A")
    release(me)
    cfg = cfg_of(me)
    store = me / cfg["paths"]["rulings"]
    doc = json.loads(store.read_text(encoding="utf-8")) if store.is_file() else {"rulings": []}
    doc.setdefault("rulings", []).append({"id": "quarantine-live", "date": "2026-12-11", "ruling": "quarantine it"})
    store.parent.mkdir(parents=True, exist_ok=True)
    store.write_text(json.dumps(doc), encoding="utf-8")
    (me / cfg["paths"]["quarantine"]).write_text(json.dumps({"tests": [
        {"test": "live", "reason": "the vendor sandbox is down", "by": "a", "ruling": "quarantine-live"},
        {"test": "tests/test_x.py::test_y", "reason": "races", "by": "b"}]}), encoding="utf-8")
    sec = status.s_gates(me, cfg, {"runs": status.last_runs(me, cfg)})
    [row] = [g for g in sec["level2"] if g["name"] == "live"]
    assert row["state"] == status.ATTN and row["state"] != status.OK
    assert "quarantined (the vendor sandbox is down; decided by a)" in row["detail"]
    other = [q for q in sec["quarantine"] if q["test"] == "tests/test_x.py::test_y"][0]
    assert other["decided"] is False
    joined = "\n".join(status.collect(me, cfg)["attention"])
    assert "quarantined: tests/test_x.py::test_y (races; decided by b, and no ruling holds their words)" in joined


def test_h40_a12_a_commit_made_again_with_amend_finds_its_release_run_by_its_content(project):
    """H-40, A12 (Amendment 2, D-H-24-1). A release run started by `git commit --amend` starts on the commit being
    replaced, so the parent and change its line names are not those of the commit that is made, and the commit
    found no run. The line names the content it tested, whatever commit that ends in, and a commit's verdict is
    found by it. Through the installed hook, as a person's commit runs it."""
    me = project
    set_level2(me, [{"label": "unit tests", "cmd": py("print('2 passed')")}])
    assert rig(me, "join").returncode == 0
    cfg = cfg_of(me)
    full = {**ENV, "RIG_FULL": "1"}

    def made(*args, env=full):
        rig(me, "regen")
        git(me, "add", "-A")
        r = git(me, "commit", "-q", *args, env=env)
        assert r.returncode == 0, r.stdout + r.stderr
        return head(me)

    def parent(commit):
        return git(me, "rev-parse", f"{commit}^").stdout.strip()

    (me / "docs").mkdir(exist_ok=True)
    (me / "docs/a.md").write_text("a\n")
    first = made("-m", "Phase 1.1: Notes")
    ran = test_runs.verdict(me, cfg, first)
    assert ran and ran["status"] == "passed" and ran["parent"] == parent(first)
    # Made again with a file added: the run started on `first`, and the commit made stands where `first` stood.
    (me / "docs/b.md").write_text("b\n")
    second = made("--amend", "-m", "Phase 1.1: Notes, and more")
    assert parent(second) == parent(first) and second != first
    found = test_runs.verdict(me, cfg, second)
    assert found and found["status"] == "passed" and found["run"] != ran["run"]
    assert found["parent"] == first                                             # what the run saw: the commit replaced
    assert ran["content"] == test_runs.commit_content(me, cfg, first)
    assert found["change"] != test_runs.commit_change(me, cfg, second)[1]       # so not found by its change
    assert found["content"] == test_runs.commit_content(me, cfg, second) != ran["content"]
    out = rig(me, "test-runs", "verdict", second)
    assert out.returncode == 0 and found["run"] in out.stdout, out.stdout + out.stderr
    assert f"content {found['content'][:12]}" in out.stdout
    # Made again with the message alone.
    third = made("--amend", "-m", "Phase 1.1: Notes, in other words")
    again = test_runs.verdict(me, cfg, third)
    assert again and again["status"] == "passed" and again["parent"] == second
    assert again["content"] == test_runs.commit_content(me, cfg, third)
    # A commit no release run passed over has no verdict: content is no way around the run.
    (me / "docs/c.md").write_text("c\n")
    fourth = made("-m", "Phase 1.1: A checkpoint", env=ENV)
    assert test_runs.CHECKPOINT in git(me, "log", "-1", "--format=%B").stdout
    assert test_runs.verdict(me, cfg, fourth) is None
    assert rig(me, "test-runs", "verdict", fourth).returncode == 1
    # A line written before 0.25.7 names no content. It is found by its change and parent, as it was.
    (me / "docs/d.md").write_text("d\n")
    git(me, "add", "-A")
    old = test_runs.release_line(me, cfg, [{"check": "t", "status": "pass", "seconds": 1.0, "output": "ok"}],
                                 "2026-12-11T03:00:00Z", 1.0)
    old.pop("content")
    test_runs.append(me, cfg, old)
    assert git(me, "commit", "-q", "-m", "Phase 1.1: An older line", "--no-verify").returncode == 0
    fifth = head(me)
    kept = test_runs.verdict(me, cfg, fifth)
    assert kept and kept["run"] == old["run"] and "content" not in kept and kept["parent"] == fourth
    assert "content" not in test_runs.describe(kept)
