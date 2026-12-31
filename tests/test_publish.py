# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""How a change reaches main and how a version reaches PyPI (H-31): the files GitHub reads, read as data.

The workflows are parsed with PyYAML, which reads the key `on` as the boolean True; `workflow()` brings it back to
the name GitHub gives it before anything is compared.
"""
import importlib.util
import json
import re
import shlex
import subprocess
from pathlib import Path

import pytest
import yaml

SOURCE = Path(__file__).resolve().parents[1]
GITHUB = SOURCE / ".github"
RULESETS = GITHUB / "rulesets"

# The fields the REST page "Create a repository ruleset" documents for the request body, read 2026-12-21.
RULESET_FIELDS = {"name", "target", "enforcement", "bypass_actors", "conditions", "rules"}
BYPASS_FIELDS = {"actor_id", "actor_type", "bypass_mode"}
RULE_PARAMETERS = {
    "creation": set(),
    "deletion": set(),
    "non_fast_forward": set(),
    "update": {"update_allows_fetch_and_merge"},
    "pull_request": {"allowed_merge_methods", "dismiss_stale_reviews_on_push", "dismissal_restriction",
                     "require_code_owner_review", "require_extra_approval_for_unattributed_changes",
                     "require_last_push_approval", "required_approving_review_count",
                     "required_review_thread_resolution", "required_reviewers"},
    "required_status_checks": {"do_not_enforce_on_create", "required_status_checks",
                               "strict_required_status_checks_policy"},
}
REQUIRED_PARAMETERS = {
    "update": {"update_allows_fetch_and_merge"},
    "pull_request": {"dismiss_stale_reviews_on_push", "require_code_owner_review", "require_last_push_approval",
                     "required_approving_review_count", "required_review_thread_resolution"},
    "required_status_checks": {"required_status_checks", "strict_required_status_checks_policy"},
}
# Decision 7: the paths whose change alters what judges a change, what the wheel is built from, and the records.
OWNED_PATHS = ["/core/", "/adapters/", "/seeds/", "/packs/", "/skills/", "/rules/", "/rig/", "/.claude/",
               "/.github/", "/rig.config.json", "/product.json", "/pyproject.toml", "/setup.py"]


def workflow(name: str) -> dict:
    doc = yaml.safe_load((GITHUB / "workflows" / name).read_text(encoding="utf-8"))
    if True in doc:                                  # YAML 1.1 reads `on` as a boolean
        doc["on"] = doc.pop(True)
    return doc


def ruleset(name: str) -> dict:
    return json.loads((RULESETS / name).read_text(encoding="utf-8"))


def rules(doc: dict) -> dict:
    return {r["type"]: r.get("parameters", {}) for r in doc["rules"]}


def tracked() -> list:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=SOURCE, capture_output=True, text=True,
                         stdin=subprocess.DEVNULL, check=True).stdout
    return [p for p in out.split("\0") if p]


def tier_1_job() -> dict:
    jobs = workflow("tests.yml")["jobs"]
    named = [job for job in jobs.values() if job.get("name") == "tier 1"]
    assert len(named) == 1, [job.get("name") for job in jobs.values()]
    return named[0]


# A6: one check stands for tier 1, and tier 1 runs once per change.

def test_a6_the_job_tier_1_passes_only_when_every_shard_passed():
    job = tier_1_job()
    # H-35 Amendment 3: Windows is a job of its own. H-38 Amendment 2: so is macOS.
    assert job["needs"] == ["suite", "suite-macos", "suite-windows"]
    assert "always()" in job["if"]
    (step,) = job["steps"]
    private_push = "github.event_name == 'push' && github.event.repository.private"
    assert step["env"] == {"SUITE": "${{ needs.suite.result }}",
                           "SUITE_MACOS": "${{ needs.suite-macos.result }}",
                           "SUITE_MACOS_WANTED": "${{ " + private_push + " && 'skipped' || 'success' }}",
                           "SUITE_WINDOWS": "${{ needs.suite-windows.result }}"}
    assert re.search(r'^test "\$SUITE" = "success"$', step["run"], re.M), step["run"]
    assert re.search(r'^test "\$SUITE_MACOS" = "\$SUITE_MACOS_WANTED"$', step["run"], re.M), step["run"]
    assert re.search(r'^test "\$SUITE_WINDOWS" = "success"$', step["run"], re.M), step["run"]
    # macOS is skipped for the one event `tier 1` then wants it skipped for, and for no other.
    assert workflow("tests.yml")["jobs"]["suite-macos"]["if"] == "${{ !(" + private_push + ") }}"


def test_h35_a19_each_suite_job_runs_every_test_once_within_its_limit():
    jobs = workflow("tests.yml")["jobs"]
    suites = {key: job for key, job in jobs.items() if key.startswith("suite")}
    assert set(suites) == {"suite", "suite-macos", "suite-windows"}
    for key, job in suites.items():
        shards = job["strategy"]["matrix"]["shard"]
        n = len(shards)
        assert shards == list(range(1, n + 1)), (key, shards)
        assert job["env"]["RIG_SHARD"] == f"${{{{ matrix.shard }}}}/{n}", (key, job["env"]["RIG_SHARD"])
        assert job["name"].endswith(f"shard ${{{{ matrix.shard }}}}/{n}"), (key, job["name"])
        assert job["timeout-minutes"] == 30, key
        assert job["strategy"]["fail-fast"] is False, key
    assert len(suites["suite-windows"]["strategy"]["matrix"]["shard"]) == 16     # H-38: sixteen, by its measure
    assert len(suites["suite"]["strategy"]["matrix"]["shard"]) == 8             # H-38 Amendment 2: Linux in eight
    assert len(suites["suite-macos"]["strategy"]["matrix"]["shard"]) == 5       # H-40 Amendment 3: all five at once
    assert suites["suite-windows"]["runs-on"] == "windows-latest"
    assert suites["suite-macos"]["runs-on"] == "macos-latest"
    for system in ("windows", "macos"):                            # each of the two runs only in its own job
        assert system not in suites["suite"]["strategy"]["matrix"]["config"], system
    steps = [[{k: v for k, v in s.items() if k != "with"} for s in job["steps"]] for job in suites.values()]
    assert steps[0] == steps[1] == steps[2]                        # the same steps, so the three jobs test alike


def test_a6_no_other_workflow_has_a_job_named_tier_1():
    for path in sorted((GITHUB / "workflows").glob("*.yml")):
        if path.name == "tests.yml":
            continue
        names = [job.get("name") for job in workflow(path.name)["jobs"].values()]
        assert "tier 1" not in names, path.name


def test_a6_a_push_runs_only_for_main_and_a_run_on_main_is_never_cancelled():
    doc = workflow("tests.yml")
    assert doc["on"]["push"] == {"branches": ["main"]}
    assert doc["on"]["pull_request"] == {"branches": ["main"]}
    assert doc["concurrency"]["cancel-in-progress"] == "${{ github.ref != 'refs/heads/main' }}"


def test_a6_the_short_matrix_is_only_for_a_push_to_a_private_repository():
    config = workflow("tests.yml")["jobs"]["suite"]["strategy"]["matrix"]["config"]
    condition, short, full = re.fullmatch(r"\$\{\{ fromJSON\((.+?)\s+&& '(\[.+?\])'\s+\|\| '(\[.+?\])'\) \}\}",
                                          " ".join(config.split())).groups()
    assert condition == "github.event_name == 'push' && github.event.repository.private"
    short, full = json.loads(short), json.loads(full)
    assert short and all(entry in full for entry in short) and len(full) > len(short)


# A7: the three rulesets, in the form GitHub imports.

def test_a7_each_ruleset_holds_only_documented_fields():
    files = sorted(p.name for p in RULESETS.glob("*.json"))
    assert files == ["main-review.json", "main.json", "release-tags.json"]
    for name in files:
        doc = ruleset(name)
        assert set(doc) <= RULESET_FIELDS and {"name", "enforcement"} <= set(doc), name
        assert doc["enforcement"] == "active", name
        for actor in doc.get("bypass_actors", []):
            assert set(actor) <= BYPASS_FIELDS and "actor_type" in actor, name
        assert set(doc["conditions"]) == {"ref_name"}, name
        for rule in doc["rules"]:
            assert rule["type"] in RULE_PARAMETERS, (name, rule["type"])
            params = set(rule.get("parameters", {}))
            assert params <= RULE_PARAMETERS[rule["type"]], (name, rule["type"], params)
            assert REQUIRED_PARAMETERS.get(rule["type"], set()) <= params, (name, rule["type"])


def test_a7_main_requires_tier_1_and_a_merge_commit_with_no_bypass_for_anyone():
    doc = ruleset("main.json")
    assert doc["target"] == "branch" and doc["bypass_actors"] == []
    assert doc["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]
    found = rules(doc)
    assert set(found) == {"deletion", "non_fast_forward", "pull_request", "required_status_checks"}
    pr = found["pull_request"]
    assert pr["required_approving_review_count"] == 0 and pr["allowed_merge_methods"] == ["merge"]
    checks = found["required_status_checks"]
    assert checks["strict_required_status_checks_policy"] is True
    assert [c["context"] for c in checks["required_status_checks"]] == [tier_1_job()["name"]]


def test_a7_main_review_requires_a_code_owner_and_only_the_organization_admin_bypasses_it_by_pull_request():
    doc = ruleset("main-review.json")
    assert doc["target"] == "branch"
    assert doc["conditions"]["ref_name"]["include"] == ["~DEFAULT_BRANCH"]
    assert doc["bypass_actors"] == [{"actor_id": None, "actor_type": "OrganizationAdmin",
                                     "bypass_mode": "pull_request"}]
    found = rules(doc)
    assert set(found) == {"pull_request"}
    pr = found["pull_request"]
    assert pr["required_approving_review_count"] == 1 and pr["require_code_owner_review"] is True
    assert pr["dismiss_stale_reviews_on_push"] is True and pr["require_last_push_approval"] is True
    assert pr["allowed_merge_methods"] == ["merge"]


def test_a7_release_tags_are_created_moved_and_deleted_only_by_the_bypass_list():
    doc = ruleset("release-tags.json")
    assert doc["target"] == "tag"
    assert doc["conditions"]["ref_name"]["include"] == ["refs/tags/v*"]
    assert [a["actor_type"] for a in doc["bypass_actors"]] == ["OrganizationAdmin"]
    assert set(rules(doc)) == {"creation", "update", "deletion"}


# A8: the code owners.

def codeowners() -> list:
    lines = (GITHUB / "CODEOWNERS").read_text(encoding="utf-8").splitlines()
    return [ln.split() for ln in lines if ln.strip() and not ln.lstrip().startswith("#")]


def matches(pattern: str, path: str) -> bool:
    """The CODEOWNERS patterns this file uses: a rooted folder `/x/` or a rooted file `/x`."""
    if pattern.endswith("/"):
        return path.startswith(pattern[1:])
    return path == pattern[1:]


def test_a8_the_first_line_owns_every_path_and_every_owner_is_one_user_login():
    entries = codeowners()
    assert entries[0][0] == "*"
    for pattern, *owners in entries:
        assert len(owners) == 1, pattern
        assert re.fullmatch(r"@[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", owners[0]), owners   # a user, never a team
        assert "!" not in pattern and "[" not in pattern and "]" not in pattern, pattern


def test_a8_each_path_of_decision_7_is_owned_and_every_later_pattern_matches_a_tracked_file():
    entries = codeowners()
    patterns = [pattern for pattern, *_ in entries[1:]]
    assert patterns == OWNED_PATHS
    files = tracked()
    for pattern in patterns:
        assert pattern.startswith("/"), pattern
        assert any(matches(pattern, path) for path in files), pattern


def test_a8_the_matcher_reads_a_folder_and_a_file_as_codeowners_does():
    assert matches("/core/", "core/intellirig/gates.py") and not matches("/core/", "score/x.py")
    assert matches("/setup.py", "setup.py") and not matches("/setup.py", "tests/setup.py")


# A2: the publication's workflow.

def publish_jobs() -> dict:
    return workflow("publish.yml")["jobs"]


def steps_use(job: dict) -> list:
    return [step["uses"].split("@")[0] for step in job.get("steps", []) if "uses" in step]


def test_a2_two_triggers_and_read_only_at_the_top():
    doc = workflow("publish.yml")
    assert doc["on"] == {"push": {"tags": ["v*"]}, "workflow_dispatch": None}
    assert doc["permissions"] == {"contents": "read"}


def test_a2_only_attest_and_the_two_publish_jobs_hold_an_identity_and_none_of_them_runs_the_repository():
    jobs = publish_jobs()
    assert set(jobs) == {"verify", "build", "attest", "publish-pypi", "publish-testpypi", "release"}
    identity = {name for name, job in jobs.items() if job.get("permissions", {}).get("id-token") == "write"}
    assert identity == {"attest", "publish-pypi", "publish-testpypi"}
    for name in identity | {"release"}:
        assert "actions/checkout" not in steps_use(jobs[name]), name
        assert not any("python" in step.get("run", "") for step in jobs[name]["steps"]), name
    for name in identity - {"attest"}:
        assert [step for step in jobs[name]["steps"] if "run" in step] == [], name
    assert "environment" not in jobs["build"] and "id-token" not in jobs["build"]["permissions"]
    assert jobs["attest"]["permissions"] == {"id-token": "write", "attestations": "write"}
    assert jobs["attest"]["if"] == "${{ !github.event.repository.private }}"


def test_a2_pypi_only_for_a_tag_and_testpypi_only_by_hand_each_in_its_environment():
    jobs = publish_jobs()
    pypi, test = jobs["publish-pypi"], jobs["publish-testpypi"]
    assert pypi["if"] == "github.event_name == 'push'" and pypi["environment"]["name"] == "pypi"
    assert test["if"] == "github.event_name == 'workflow_dispatch'" and test["environment"]["name"] == "testpypi"
    assert pypi["needs"] == test["needs"] == "attest" and jobs["release"]["needs"] == "publish-pypi"
    for job in (pypi, test):
        assert steps_use(job).count("pypa/gh-action-pypi-publish") == 1
    (publish,) = [s for s in test["steps"] if s.get("uses", "").startswith("pypa/")]
    assert publish["with"] == {"repository-url": "https://test.pypi.org/legacy/"}
    (publish,) = [s for s in pypi["steps"] if s.get("uses", "").startswith("pypa/")]
    assert "with" not in publish                                     # PyPI itself, the action's default


def test_a2_no_job_names_a_secret_a_container_or_a_runner_that_is_not_linux():
    text = (GITHUB / "workflows" / "publish.yml").read_text(encoding="utf-8")
    assert "secrets." not in text and "pull_request_target" not in text and "issue_comment" not in text
    for name, job in publish_jobs().items():
        assert job["runs-on"] == "ubuntu-latest", name
        assert "container" not in job and "services" not in job, name
    jobs = publish_jobs()
    assert "needs" not in jobs["verify"] and jobs["build"]["needs"] == "verify" and jobs["attest"]["needs"] == "build"


# A10: the wheel uploaded is built as tier 1 built the one it tested.

def test_a10_the_build_command_has_the_arguments_test_package_builds_with():
    (build,) = [s["run"] for s in publish_jobs()["build"]["steps"] if "pip wheel" in s.get("run", "")]
    words = shlex.split(build)
    assert words[:3] == ["python", "-m", "pip"] and words[-1] == "."
    test_package = (SOURCE / "tests" / "test_package.py").read_text(encoding="utf-8")
    tested = re.search(r'\[sys\.executable, "-m", "pip", ((?:"[^"]+", )+)str\(out\), str\(src\)\]', test_package)
    assert tested, "the build in tests/test_package.py has moved; A10 reads it"
    expected = re.findall(r'"([^"]+)"', tested.group(1)) + ["dist"]
    assert words[3:-1] == expected


# A3 to A5: the check that refuses before anything is built, on fixture repositories and a fake gh.

def load_check():
    spec = importlib.util.spec_from_file_location("publish_check", GITHUB / "publish" / "check.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHECK = load_check()


def run(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          check=True).stdout.strip()


def fixture(root: Path, version: str = "0.21.0", seed: str = None, example: str = None, logged: str = None,
            entries: list = None) -> Path:
    """`entries`: the change log's title lines after the date, newest first; the default is two releases."""
    titles = entries if entries is not None else [f"H-99: the newest release ({logged or version})",
                                                  "H-98: the one before (0.20.0)"]
    log = "".join(f"- **2026-12-{21 - n:02d}** {title}\n  **Trigger:** [cause:owner] the change.\n\n"
                  for n, title in enumerate(titles))
    files = {
        "core/intellirig/__init__.py": f'"""intellirig."""\n\n__version__ = "{version}"\n',
        "seeds/seed.json": json.dumps({"source": "intellirig", "version": seed or version}),
        "rig.config.example.json": json.dumps({"requires": [f"intellirig=={example or version}"]}),
        "docs/history/change-log.md": "# Change log\n\nNewest first.\n\n" + log,
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8", newline="\n")
    return root


def repository(root: Path) -> str:
    """A git repository on `main` holding the fixture; returns the commit."""
    run(root, "init", "-q", "-b", "main")
    run(root, "config", "user.name", "publish-check")
    run(root, "config", "user.email", "publish-check@example.invalid")
    run(root, "config", "commit.gpgsign", "false")
    run(root, "add", "-A")
    run(root, "commit", "-qm", "the release")
    return run(root, "rev-parse", "HEAD")


def passed(sha: str, **extra) -> dict:
    return {"id": 7, "event": "push", "head_sha": sha, "status": "completed", "conclusion": "success",
            "created_at": "2026-12-21T07:00:00Z", **extra}


def test_a3_a_tag_equal_to_every_version_file_passes(tmp_path):
    root = fixture(tmp_path)
    sha = repository(root)
    problems = CHECK.check(root, "push", "refs/tags/v0.21.0", sha, "owner/repo",
                           runs_for=lambda *_: [passed(sha)], main="main")
    assert problems == []


@pytest.mark.parametrize("field, path", [("version", "core/intellirig/__init__.py"), ("seed", "seeds/seed.json"),
                                         ("example", "rig.config.example.json")])
def test_a3_a_version_file_that_differs_is_refused_naming_both_values_and_the_file(tmp_path, field, path):
    root = fixture(tmp_path, **{field: "0.21.1"}) if field != "version" else fixture(tmp_path, version="0.21.1",
                                                                                     seed="0.21.0", example="0.21.0",
                                                                                     logged="0.21.0")
    problems = CHECK.version_problems(root, "0.21.0")
    assert len(problems) == 1 and path in problems[0] and "'0.21.1'" in problems[0] and "'0.21.0'" in problems[0]


@pytest.mark.parametrize("tag", ["0.21.0", "v0.21", "v0.21.0rc1", "v0.21.0-x", "v0.21.01", "v00.21.0", "vv0.21.0"])
def test_a3_a_malformed_tag_is_refused_as_malformed_never_read_as_its_prefix(tmp_path, tag):
    with pytest.raises(CHECK.Refused, match="is not v and three numbers"):
        CHECK.tag_version(f"refs/tags/{tag}")
    root = fixture(tmp_path)
    sha = repository(root)
    problems = CHECK.check(root, "push", f"refs/tags/{tag}", sha, "owner/repo",
                           runs_for=lambda *_: [passed(sha)], main="main")
    assert len(problems) == 1 and "is not v and three numbers" in problems[0]


def test_a3_the_whole_form_is_read(tmp_path):
    assert CHECK.tag_version("refs/tags/v0.21.0") == "0.21.0"
    assert CHECK.tag_version("refs/tags/v10.0.12") == "10.0.12"


def test_a4_a_tagged_commit_on_a_side_branch_is_refused(tmp_path):
    root = fixture(tmp_path)
    repository(root)
    run(root, "checkout", "-q", "-b", "side")
    (root / "side.txt").write_text("not merged\n", encoding="utf-8")
    run(root, "add", "-A")
    run(root, "commit", "-qm", "on a side branch")
    side = run(root, "rev-parse", "HEAD")
    problems = CHECK.check(root, "push", "refs/tags/v0.21.0", side, "owner/repo",
                           runs_for=lambda *_: [passed(side)], main="main")
    assert len(problems) == 1 and "is not on main" in problems[0] and side[:12] in problems[0]


def test_a4_a_change_log_whose_newest_entry_names_another_version_is_refused(tmp_path):
    root = fixture(tmp_path, logged="0.20.9")
    sha = repository(root)
    problems = CHECK.check(root, "push", "refs/tags/v0.21.0", sha, "owner/repo",
                           runs_for=lambda *_: [passed(sha)], main="main")
    assert len(problems) == 1 and "newest entry" in problems[0] and "(0.20.9)" in problems[0]
    assert "0.21.0" in problems[0]


# H-37 A3: the title line is read whole, and an entry with no version above the release's is passed over.

def tagged(root: Path) -> list:
    sha = repository(root)
    return CHECK.check(root, "push", "refs/tags/v0.21.0", sha, "owner/repo", runs_for=lambda *_: [passed(sha)],
                       main="main")


def test_h37_a3_a_release_whose_title_line_is_longer_than_the_readers_title_passes(tmp_path):
    """H-35's entry, as recorded 2026-12-24: 243 characters, and the reader's `title` stops at 160."""
    title = "H-99: " + "a release with a long title, " * 8
    title = title[:243 - len(" (0.21.0)")].rstrip() + " (0.21.0)"
    assert len(title) > 200
    root = fixture(tmp_path, entries=[title, "H-98: the one before (0.20.0)"])
    newest = CHECK.changelog.read(root / "docs/history/change-log.md")[0]
    assert not newest["title"].endswith("(0.21.0)"), "the reader no longer cuts the title; this test proves nothing"
    assert tagged(root) == []


def test_h37_a3_an_entry_with_no_version_above_the_releases_entry_is_passed_over(tmp_path):
    """H-36's entry, as recorded 2026-12-24: a change that shipped nothing new and named no version."""
    root = fixture(tmp_path, entries=["H-100: tests only, nothing shipped", "H-99: the newest release (0.21.0)",
                                      "H-98: the one before (0.20.0)"])
    assert tagged(root) == []


def test_h37_a3_the_newest_entry_that_names_a_version_decides_not_an_older_one(tmp_path):
    root = fixture(tmp_path, entries=["H-101: tests only, nothing shipped", "H-100: a later release (0.21.1)",
                                      "H-99: the release tagged (0.21.0)"])
    problems = tagged(root)
    assert len(problems) == 1 and "newest entry that names a version" in problems[0], problems
    assert "(0.21.1)" in problems[0] and "0.21.0" in problems[0]


def test_h37_a3_a_version_in_the_middle_of_a_title_line_is_not_the_one_it_names(tmp_path):
    root = fixture(tmp_path, entries=["H-99: after (0.21.0) came more words", "H-98: the one before (0.20.0)"])
    problems = tagged(root)
    assert len(problems) == 1 and "(0.20.0)" in problems[0], problems


def test_h37_a3_a_change_log_in_which_no_entry_names_a_version_is_refused(tmp_path):
    root = fixture(tmp_path, entries=["H-99: tests only", "H-98: records only"])
    problems = tagged(root)
    assert len(problems) == 1 and "no entry of docs/history/change-log.md names a version" in problems[0], problems


def test_h37_a3_this_repositorys_own_version_files_and_change_log_pass_the_check():
    """What the check would say of the tree under test, before anyone starts a publication from it (H-36's
    merge was refused here: its entry names no version, and H-35's title line is cut by the reader)."""
    version = CHECK.versions(SOURCE)["core/intellirig/__init__.py"]
    assert CHECK.version_problems(SOURCE, version) == []
    assert CHECK.changelog_problem(SOURCE, version) is None


def test_a4_a_run_by_hand_checks_the_rest_against_its_commit_with_the_source_version(tmp_path):
    root = fixture(tmp_path)
    sha = repository(root)
    assert CHECK.check(root, "workflow_dispatch", "refs/heads/main", sha, "owner/repo",
                       runs_for=lambda *_: [passed(sha)], main="main") == []
    root2 = fixture(tmp_path / "other", seed="0.20.0")
    sha2 = repository(root2)
    problems = CHECK.check(root2, "workflow_dispatch", "refs/heads/main", sha2, "owner/repo",
                           runs_for=lambda *_: [passed(sha2)], main="main")
    assert len(problems) == 1 and "seeds/seed.json" in problems[0]


SHA = "a" * 40


@pytest.mark.parametrize("runs, says", [
    ([], "no tests.yml run started by the push"),
    ([passed(SHA, status="in_progress", conclusion=None)], "has not finished"),
    ([passed(SHA, conclusion="failure")], "concluded failure"),
    ([passed(SHA, conclusion="cancelled")], "concluded cancelled"),
    ([passed(SHA, event="pull_request")], "no tests.yml run started by the push"),
    ([passed(SHA, head_sha="b" * 40)], "no tests.yml run started by the push"),
])
def test_a5_every_run_that_is_not_a_finished_success_is_its_own_refusal(runs, says):
    problem = CHECK.tier_1_problem(runs, SHA)
    assert problem and says in problem, problem
    for other in ("has not finished", "concluded failure", "concluded cancelled", "no tests.yml run started by the push"):
        if other != says:
            assert other not in problem


def test_a5_a_finished_success_passes_and_the_newest_run_decides():
    assert CHECK.tier_1_problem([passed(SHA)], SHA) is None
    older = passed(SHA, id=6, conclusion="failure", created_at="2026-12-21T06:00:00Z")
    assert CHECK.tier_1_problem([older, passed(SHA)], SHA) is None
    newer = passed(SHA, id=8, conclusion="failure", created_at="2026-12-21T08:00:00Z")
    assert "concluded failure" in CHECK.tier_1_problem([passed(SHA), newer], SHA)


def test_a5_a_gh_call_that_failed_is_refused_as_unreadable_never_as_a_pass(tmp_path):
    root = fixture(tmp_path)
    sha = repository(root)

    def failing(*_):
        raise LookupError("could not read tests.yml's runs through gh: HTTP 403")

    problems = CHECK.check(root, "push", "refs/tags/v0.21.0", sha, "owner/repo", runs_for=failing, main="main")
    assert len(problems) == 1 and "could not read" in problems[0] and "nothing was read as a pass" in problems[0]


# H-38, decision 16: the first publication cannot be undone, so neither can a document go back to speaking of the
# time before it ("owed before the first public release", which CONTRIBUTING.md's tier table said until then).
NOT_ON_AN_INDEX = re.compile(r"not on PyPI|not yet published|not yet on (?:PyPI|an index|a public index)|"
                             r"Until (?:IntelliRig|it) is published|not published to|"
                             r"Publishing to a public index is\s+not done|"
                             r"owed\s+before\s+the\s+first\s+public\s+release", re.I)
INSTALL_DOCUMENTS = ["README.md", "BOOTSTRAP.md", "CONTRIBUTING.md", "SECURITY.md", "spec/distribution.md",
                     "spec/README.md", "skills/intellirig-bootstrap/SKILL.md"]


def read(rel: str) -> str:
    return (SOURCE / rel).read_text(encoding="utf-8")


# A9: the documents say how it is installed once this ships.

def test_a9_no_document_says_intellirig_is_not_on_an_index():
    for rel in INSTALL_DOCUMENTS:
        found = NOT_ON_AN_INDEX.findall(read(rel))
        assert not found, (rel, found)
    assert "uv tool install intellirig" in read("README.md")


def test_a9_the_matcher_finds_each_form_the_documents_used_before():
    for before in ("**IntelliRig is not on PyPI yet.**", "not yet published to an index",
                   "IntelliRig is not yet published to a public index", "Until IntelliRig is published, step 1",
                   "Publishing to a public index is\nnot done yet (D-H-11-1)", "is not yet on PyPI",
                   "| nightly and on demand; owed before the first public release |",
                   "on demand; owed before the first\npublic release"):
        assert NOT_ON_AN_INDEX.search(before), before
    assert not NOT_ON_AN_INDEX.search("shows it as asked for and not yet on\nuntil it is done")   # a setting
    assert not NOT_ON_AN_INDEX.search("nightly and on demand, and before each publication")


def test_a9_security_says_how_to_verify_a_release_and_where_to_report_without_github():
    text = read("SECURITY.md")
    assert "## Verifying a release" in text and "gh attestation verify" in text and "gh release verify" in text
    assert "security@intellirig.dev" in text and "public issue" in text
    assert "D-H-9-2" not in text


def test_a9_the_code_of_conduct_names_its_contact_and_contributing_no_longer_claims_protection_it_lacks():
    conduct = read("CODE_OF_CONDUCT.md")
    assert "for enforcement at conduct@intellirig.dev. All complaints" in conduct and "D-H-9-1" not in conduct
    contributing = read("CONTRIBUTING.md")
    assert "requires tier 1 to pass and a review,\nadministrators included" not in contributing
    assert ".github/rulesets/" in contributing and "Publishing a version" in contributing
    assert "a draft plan that is\nnot committed yet" not in contributing


def test_a9_the_license_badge_says_what_pyproject_says():
    license_ = re.search(r'^license = "([^"]+)"$', read("pyproject.toml"), re.M).group(1)
    badge = re.search(r"\[!\[License: ([^\]]+)\]\(https://img\.shields\.io/badge/license-([^)]+)-blue\)\]",
                      read("README.md"))
    assert badge and badge.group(1) == license_
    assert badge.group(2).replace("--", "\0").replace("%20", " ").replace("\0", "-") == license_


# A11 (Amendment 1): a branch's Windows jobs run on its pull request.

def test_a11_the_route_without_docker_or_a_sandbox_is_the_branchs_pull_request():
    rule = read("rules/local/a-destructive-fixture-runs-first-where-nothing-can-be-lost.md")
    contributing = read("CONTRIBUTING.md")
    runner = read("tests/isolated/run.py")
    for name, text in (("rule", rule), ("CONTRIBUTING.md", contributing), ("run.py", runner)):
        flat = " ".join(text.split())
        assert "push to any branch" not in flat and "pushed branch stand" not in flat, name
        assert "pull request" in flat, name
    assert "gh workflow run tests.yml --ref <branch>" in rule
    assert "gh workflow run tests.yml --ref <branch>" in contributing
    assert runner.count("pull request stand in") == 2


def test_a5_the_runs_are_asked_for_this_commit_and_its_push_only(monkeypatch, tmp_path):
    seen = {}

    class Done:
        returncode, stdout, stderr = 0, json.dumps({"workflow_runs": [passed(SHA)]}), ""

    def fake(argv, **kwargs):
        seen["argv"], seen["stdin"] = argv, kwargs.get("stdin")
        return Done()

    monkeypatch.setattr(CHECK.subprocess, "run", fake)
    assert CHECK.gh_runs(tmp_path, "owner/repo", SHA) == [passed(SHA)]
    assert seen["argv"][:2] == ["gh", "api"] and seen["stdin"] is subprocess.DEVNULL
    assert seen["argv"][2] == f"repos/owner/repo/actions/workflows/tests.yml/runs?head_sha={SHA}&event=push&per_page=20"
