# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-25: people's roles. Declaring one (decisions 1 and 2), naming roles on rules and deferrals (3), holding a pull
request's merge to each role's ruling (7, Amendment 1 item 2), the workflow that runs it (8), importing a ruling
given as a GitHub review (9), the status page (10), a project with no roles (11) and the surface that lets the
compiled skills in (Amendment 1 item 1).

GitHub is never reached: every test that needs it injects a fetch, and the commits it judges are real commits in a
scratch repository, compared by real git."""
import json

import pytest

from intellirig import causal_grammar, causal_graph, config, roles, rules, rulings, skills, status, surface, workflow

RULE = """---
name: {name}
description: "what {name} says"
transfer: craft
origin: induced
enforcement: {{kind: prose, ref: "why"}}
relates: []
occurrences: []
{extra}---
body
"""


def commit(repo, msg="X-1: work"):
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", msg)
    return head(repo)


def head(repo):
    import subprocess
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True).stdout.strip()


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def marketing(repo, **more):
    roles_block = {"marketing": {"holders": ["lead"], "paths": ["src/copy/**"], "leads_with": ["claims"],
                                 **more}}
    repo.configure(roles=roles_block)


def load(repo):
    return config.load(repo, check_requires=False)


# ------------------------------------------------------------------ A1, A2: declaring

def test_a1_validate_refuses_each_malformed_role_and_passes_a_good_one(repo):
    write(repo, "src/copy/home.md", "hi\n")
    commit(repo, "X-0: base")
    tracked = config.tracked_files(repo)
    bad = {
        "Marketing": {"holders": [], "paths": [], "leads_with": ["a"]},
        "spaces": {"holders": ["a lead"], "paths": [], "leads_with": ["a"]},
        "twice": {"holders": ["lead", "Lead"], "paths": [], "leads_with": ["a"]},
        "glob": {"holders": [], "paths": ["nowhere/**"], "leads_with": ["a"]},
        "empty": {"holders": [], "paths": [], "leads_with": []},
    }
    problems = config.roles_problems(bad, tracked)
    assert any(p.startswith("roles.Marketing:") and "lower-case" in p for p in problems)
    assert any(p.startswith("roles.spaces.holders:") and "'a lead'" in p for p in problems)
    assert any(p.startswith("roles.twice.holders:") and "listed twice" in p for p in problems)
    assert any(p.startswith("roles.glob.paths:") and "'nowhere/**'" in p for p in problems)
    assert any(p.startswith("roles.empty.leads_with:") for p in problems)
    good = {"marketing": {"holders": ["lead"], "paths": ["src/copy/**"], "leads_with": ["claims"], "checks": ["x"],
                          "channel": "#marketing"}}
    assert config.roles_problems(good, tracked) == []


def test_a1_a_glob_matching_nothing_is_refused_when_the_config_is_loaded(repo):
    write(repo, "src/copy/home.md", "hi\n")
    commit(repo, "X-0: base")
    repo.configure(roles={"marketing": {"holders": ["lead"], "paths": ["copy/**"], "leads_with": ["claims"]}})
    with pytest.raises(config.ConfigError, match=r"roles\.marketing\.paths: 'copy/\*\*' matches no tracked file"):
        load(repo)


def test_a2_add_writes_the_defaults_and_refuses_a_second_add(repo):
    assert roles.add(repo, "marketing")["leads_with"] == roles.TEMPLATES["marketing"]["leads_with"]
    roles.add(repo, "design")
    roles.add(repo, "sales", ["what is live", "what must not be promised"],
              ["a promise about an unshipped feature is flagged"])
    raw = json.loads((repo / "rig.config.json").read_text(encoding="utf-8"))["roles"]
    assert raw["marketing"] == {"holders": [], "paths": [], **roles.TEMPLATES["marketing"]}
    assert raw["design"]["checks"] == roles.TEMPLATES["design"]["checks"]
    assert raw["sales"] == {"holders": [], "paths": [], "leads_with": ["what is live", "what must not be promised"],
                            "checks": ["a promise about an unshipped feature is flagged"]}
    with pytest.raises(roles.RoleError, match="'marketing' is already declared"):
        roles.add(repo, "marketing")
    assert load(repo)[1]["roles"]["sales"]["leads_with"][0] == "what is live"


def test_a2_the_defaults_are_the_plans_tables():
    assert roles.TEMPLATES["product"]["leads_with"][0] == "a one-line summary and overall status"
    assert roles.TEMPLATES["marketing"]["leads_with"][0] == "which claims can be made, and what backs each one"
    assert "findings are rated high, medium or low" in roles.TEMPLATES["marketing"]["checks"]
    assert roles.TEMPLATES["design"]["leads_with"][2] == "which tokens and components are settled, provisional or deprecated"


# ------------------------------------------------------------------ A3: roles on rules and deferrals

def test_a3_rules_and_overlays_carry_roles_and_an_undeclared_role_is_refused(repo):
    repo.configure(roles={"marketing": {"holders": [], "paths": [], "leads_with": ["a"]},
                          "design": {"holders": [], "paths": [], "leads_with": ["a"]}},
                   seeds=[{"source": "intellirig", "version": "0.12.0"}])
    d = repo / "rig" / "seeds" / "intellirig" / "rules" / "practice"
    d.mkdir(parents=True)
    (d / "plan-first.md").write_text(RULE.format(name="plan-first", extra=""), encoding="utf-8")
    write(repo, "rig/rules/plan-first.md", "---\nextends: intellirig/plan-first@0.12.0\nroles: [design]\n---\n")
    write(repo, "rig/rules/claims.md", RULE.format(name="claims", extra="roles: [marketing]\n"))
    write(repo, "rig/rules/stray.md", RULE.format(name="stray", extra="roles: [sales]\n"))
    cfg = load(repo)[1]
    got = rules.load_all(config.rule_folders(repo, cfg))
    declared = set(cfg["roles"])
    assert got["claims"]["roles"] == ["marketing"] and rules.check("claims", got["claims"], declared) == []
    assert got["plan-first"]["roles"] == ["design"] and rules.check("plan-first", got["plan-first"], declared) == []
    assert rules.check("stray", got["stray"], declared) == ["stray: names the role 'sales', which rig.config.json "
                                                             "does not declare (roles)"]


def test_a3_a_deferral_names_its_roles_and_the_graph_keeps_them(repo):
    repo.configure(grammar={"adopted": "2026-03-01"})
    write(repo, "src/copy/home.md", "hi\n")
    write(repo, "docs/history/change-log.md", "# Change log\n\n- **2026-03-05** Copy\n"
          "  **Trigger:** [cause:planned files:src/copy/home.md] new copy\n"
          "  **Deferred:** [D-X-1-1 blocked_by:owner cat:decision role:marketing,design files:src/copy/home.md] "
          "the headline\n")
    commit(repo, "X-1: copy")
    got = causal_grammar.Grammar.parse_deferrals("[D-X-1-1 blocked_by:owner role:marketing,design]")
    assert got[0]["roles"] == ["marketing", "design"] and got[0]["kind"] == "owner"
    graph = causal_graph.build(repo, load(repo)[1])
    assert graph["nodes"]["D-X-1-1"]["roles"] == ["design", "marketing"]


# ------------------------------------------------------------------ A7, A14: the merge held to each role's ruling

def review(rid, who, state, commit_id, at, body=""):
    return {"id": rid, "user": {"login": who}, "state": state, "commit_id": commit_id, "submitted_at": at,
            "body": body, "html_url": f"https://github.com/o/r/pull/7#pullrequestreview-{rid}"}


@pytest.fixture
def pr(repo):
    """A base, a commit touching marketing's copy, a commit touching only code, and a commit touching copy again."""
    marketing(repo)
    write(repo, "src/app.py", "print(1)\n")
    write(repo, "src/copy/home.md", "hi\n")
    base = commit(repo, "X-0: base")
    write(repo, "src/copy/home.md", "hello\n")
    c1 = commit(repo)
    write(repo, "src/app.py", "print(2)\n")
    c2 = commit(repo)
    write(repo, "src/copy/home.md", "hello there\n")
    c3 = commit(repo)
    return repo, {"base": base, "c1": c1, "c2": c2, "c3": c3}


def judged(repo, base, tip, reviews):
    ok, lines, _ = roles.judge(repo, load(repo)[1], base, tip, reviews)
    return ok, "\n".join(lines)


def test_a7_a_pull_request_touching_no_role_path_passes(pr):
    repo, c = pr
    ok, text = judged(repo, c["c1"], c["c2"], [])
    assert ok and "changes no role's files" in text


def test_a7_no_review_by_a_holder_is_refused(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c1"], [])
    assert not ok and "no approval from a holder (lead)" in text and "src/copy/home.md" in text


def test_a7_an_approval_by_someone_else_is_named_and_not_counted(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c1"], [review(1, "stranger", "APPROVED", c["c1"], "2026-01-01T00:00:00Z")])
    assert not ok and "not a marketing holder, so not counted: stranger" in text


def test_a7_a_holders_approval_on_the_head_passes(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c1"], [review(1, "Lead", "APPROVED", c["c1"], "2026-01-01T00:00:00Z")])
    assert ok and "satisfied: Lead approved" in text


def test_a7_a_later_change_to_the_roles_paths_makes_the_approval_stale(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c3"], [review(1, "lead", "APPROVED", c["c1"], "2026-01-01T00:00:00Z")])
    assert not ok and f"lead approved {c['c1'][:12]}, and src/copy/home.md changed after it" in text


def test_a7_a_later_change_to_other_paths_keeps_the_approval(pr):
    repo, c = pr
    ok, _ = judged(repo, c["base"], c["c2"], [review(1, "lead", "APPROVED", c["c1"], "2026-01-01T00:00:00Z")])
    assert ok


def test_a7_a_later_request_for_changes_refuses(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c1"], [review(1, "lead", "APPROVED", c["c1"], "2026-01-01T00:00:00Z"),
                                                 review(2, "lead", "CHANGES_REQUESTED", c["c1"], "2026-01-02T00:00:00Z")])
    assert not ok and "lead asked for changes" in text


def test_a7_a_dismissed_approval_does_not_count(pr):
    repo, c = pr
    ok, text = judged(repo, c["base"], c["c1"], [review(1, "lead", "DISMISSED", c["c1"], "2026-01-01T00:00:00Z")])
    assert not ok and "no approval from a holder" in text


def test_a14_a_comment_after_an_approval_leaves_it_standing(pr):
    repo, c = pr
    ok, _ = judged(repo, c["base"], c["c1"], [review(1, "lead", "APPROVED", c["c1"], "2026-01-01T00:00:00Z"),
                                              review(2, "lead", "COMMENTED", c["c1"], "2026-01-02T00:00:00Z", "thanks")])
    assert ok


# ------------------------------------------------------------------ A8: the workflow

def test_a8_the_workflow_runs_on_reviews_and_holds_the_merge_to_the_roles():
    for how in ("pyproject", "requirements-dev", "pip"):
        text = workflow.text(how, "main", "0" * 64)
        assert "  pull_request_review:\n    types: [submitted, edited, dismissed]\n" in text
        assert "  merge_group:\n  push:\n    branches: [main]\n" in text
        assert "permissions:\n  contents: read\n  pull-requests: read\n" in text
        assert 'pull_request|pull_request_review) range="$PR_BASE..$PR_HEAD"; landing="" ;;' in text
        step = text.split("- name: Hold the merge to each role's ruling", 1)[1]
        assert "if: github.event_name == 'pull_request' || github.event_name == 'pull_request_review'" in step
        assert "GITHUB_TOKEN: ${{ github.token }}" in step
        assert 'run: rig roles --ci "$PR_BASE" "$PR_HEAD" "$PR_NUMBER"' in step
        assert "pull_request_target" not in text.split("name: intellirig", 1)[1]


# ------------------------------------------------------------------ A9: a ruling imported from GitHub

def fake(base, tip, reviews, pulls=None, files=None):
    def fetch(path):
        if path.startswith("/repos/o/r/pulls/7/reviews"):
            return reviews if "page=1" in path else []
        if path == "/repos/o/r/pulls/7":
            return {"base": {"sha": base}, "head": {"sha": tip}}
        if path.startswith("/repos/o/r/pulls?"):
            return pulls or []
        if "/files" in path:
            n = int(path.split("/pulls/")[1].split("/")[0])
            return (files or {}).get(n, []) if "page=1" in path else []
        raise AssertionError(path)
    return fetch


def test_a9_record_writes_one_ruling_refuses_a_non_holder_and_is_idempotent(pr):
    repo, c = pr
    revs = [review(11, "lead", "APPROVED", c["c1"], "2026-01-01T09:00:00Z", "copy is fine"),
            review(12, "stranger", "APPROVED", c["c1"], "2026-01-01T10:00:00Z")]
    cfg = load(repo)[1]
    written, lines = roles.record(repo, cfg, 7, fake(c["base"], c["c1"], revs), "o/r")
    assert [w["id"] for w in written] == [roles.ruling_id("marketing", 7, 11)] == ["marketing-pr7-11"]
    row = rulings.load(repo, cfg)["rulings"][0]
    assert {k: row[k] for k in ("by", "words", "at", "role", "pull_request", "commit", "proof")} == {
        "by": "lead", "words": "copy is fine", "at": "2026-01-01T09:00:00Z", "role": "marketing",
        "pull_request": 7, "commit": c["c1"], "proof": "github-review"}
    assert len(row["paths_sha256"]) == 64 and row["paths"] == ["src/copy/home.md"]
    assert any("refused: stranger approved #7 and holds no role" in ln for ln in lines)
    again, lines = roles.record(repo, cfg, 7, fake(c["base"], c["c1"], revs), "o/r")
    assert again == [] and any("marketing-pr7-11 is already recorded" in ln for ln in lines)
    assert "(a GitHub review by lead)" in rulings.line(row)


# ------------------------------------------------------------------ A10, A11: no roles, and the status page

def test_a10_a_project_with_no_roles_writes_nothing_and_passes(repo, capsys, monkeypatch):
    monkeypatch.chdir(repo)
    cfg = load(repo)[1]
    assert skills.write(repo, cfg) == [] and skills.check(repo, cfg) == []
    assert not (repo / ".claude").exists()
    assert roles.main(["--ci", "a", "b", "1"]) == 0 and "no roles are declared" in capsys.readouterr().out
    assert status.s_roles(repo, cfg, {}) == {"rows": [], "note": "No roles are declared (rig roles --add <role>)."}


def test_a11_status_shows_a_stale_skill_the_rulings_and_what_is_owed(pr, monkeypatch):
    repo, c = pr
    cfg = load(repo)[1]
    roles.record(repo, cfg, 7, fake(c["base"], c["c1"], [review(11, "lead", "APPROVED", c["c1"], "2026-01-01T09:00:00Z")]),
                 "o/r")
    skills.write(repo, cfg)
    write(repo, "rig/rules/claims.md", RULE.format(name="claims", extra="roles: [marketing]\n"))   # now stale
    pulls = [{"number": 8, "merged_at": "2099-01-01T00:00:00Z"}, {"number": 9, "merged_at": "2099-01-01T00:00:00Z"},
             {"number": 7, "merged_at": "2099-01-01T00:00:00Z"}, {"number": 5, "merged_at": None}]
    files = {7: [{"filename": "src/copy/home.md"}], 8: [{"filename": "src/copy/about.md"}],
             9: [{"filename": "src/app.py"}]}
    monkeypatch.setattr(roles, "token", lambda root: "t")
    monkeypatch.setattr(roles, "repo_slug", lambda root: "o/r")
    monkeypatch.setattr(roles, "http_fetch", lambda tok: fake(c["base"], c["c1"], [], pulls, files))
    sec = status.s_roles(repo, cfg, {})
    row = sec["rows"][0]
    assert row["skill"] == status.FAIL and row["owed"] == [8] and row["rulings"][0]["id"] == "marketing-pr7-11"
    attn, fail, _ = status.findings({**{k: {} for k in ("setup", "gates", "switches", "rules", "ledgers", "oracles",
                                                        "memory", "surface", "servers")}, "roles": sec})
    assert "role marketing: its skill is stale (rig regen)" in fail
    assert any("merged with no ruling recorded: #8" in a for a in attn)
    monkeypatch.setattr(roles, "token", lambda root: None)
    assert status.s_roles(repo, cfg, {})["rows"][0]["owed_note"] == "not checked: no GitHub token"


# ------------------------------------------------------------------ A13: the surface lets the role skills in

CLAUDE = {"directories": {".claude": ["settings.json", "settings.local.json"]}}


def claude_problems(repo):
    cfg = load(repo)[1]
    return sorted(p for p in surface.surface_problems(repo, cfg, CLAUDE, hooks_path="") if p.startswith(".claude"))


def test_a13_only_the_declared_roles_skills_are_on_the_surface(repo):
    write(repo, "src/copy/home.md", "hi\n")
    commit(repo, "X-0: base")
    marketing(repo)
    write(repo, ".claude/skills/intellirig-marketing/SKILL.md", "x\n")
    assert claude_problems(repo) == []
    write(repo, ".claude/skills/intellirig-sales/SKILL.md", "x\n")
    write(repo, ".claude/skills/other-skill/SKILL.md", "x\n")
    assert claude_problems(repo) == [
        ".claude/skills/intellirig-sales: not on the surface (only intellirig-<role> for a declared role)",
        ".claude/skills/other-skill: not on the surface (only intellirig-<role> for a declared role)"]


def test_a13_with_no_roles_a_skills_folder_is_refused_as_before(repo):
    write(repo, ".claude/skills/intellirig-marketing/SKILL.md", "x\n")
    assert claude_problems(repo) == [".claude/skills: not on the surface"]
