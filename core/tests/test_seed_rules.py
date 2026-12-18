# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-12 section B: a seed rule and the project's overlay of it are read as one rule, and the seed is never the
place a project's strikes, promotions or retirements go (decisions 4, 5 and 8; A4)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from intellirig import causal_lint, compiler, config, memory, rules, status

ROOT = Path(__file__).resolve().parents[2]
SEED = """---
name: {slug}
description: "A seed rule about {slug}"
transfer: practice
origin: adopted
evidence: "seen across projects"
enforcement:
  kind: prose
  ref: "prose: judgment"
trigger:
  - "doing {slug}"
relates: []
occurrences: []
---

**The rule.** Do {slug} with care.
"""


def seeded(repo, *slugs, version="0.12.0"):
    """A project that imported the intellirig seeds at `version`, holding the given practice rules."""
    repo.configure(seeds=[{"source": "intellirig", "version": version}])
    d = repo / "rig" / "seeds" / "intellirig" / "rules" / "practice"
    d.mkdir(parents=True)
    for s in slugs:
        (d / f"{s}.md").write_text(SEED.format(slug=s), encoding="utf-8")
    return d


def overlay(repo, slug, front, body="", name=None):
    p = repo / "rig" / "rules" / f"{name or slug}.md"
    p.write_text(f"---\nextends: intellirig/{slug}@0.12.0\n{front}---\n{body}", encoding="utf-8")
    return p


def folders(repo):
    return config.rule_folders(repo, config.load(repo, check_requires=False)[1])


def test_a_seed_rule_without_an_overlay_is_the_seed_marked_as_one(repo):
    seeded(repo, "plan-first")
    got = rules.load_all(folders(repo))
    assert got["plan-first"]["source"] == "seed" and got["plan-first"]["seed"] == "intellirig@0.12.0"


def test_a_strike_a_promotion_and_a_retirement_go_to_the_overlay_and_the_seed_is_untouched(repo):
    """A4: the project's data is in its own file; the seed's bytes are what was imported."""
    d = seeded(repo, "plan-first")
    before = (d / "plan-first.md").read_bytes()
    overlay(repo, "plan-first", 'occurrences:\n  - "2026-12-01"\n  - "2026-12-02"\n'
                                'enforcement:\n  kind: gate\n  ref: "python -m intellirig.plan_gate"\n'
                                '  decided: "kept as a gate, 2026-12-02"\n'
                                'trigger:\n  - "committing code"\nretired: false\n',
            body="We broke this twice in the first week.\n")
    rule = rules.load(folders(repo))["plan-first"]
    m = rule["meta"]
    assert (d / "plan-first.md").read_bytes() == before
    assert m["source"] == "overlay" and m["overlay"].endswith("rig/rules/plan-first.md")
    assert m["occurrences"] == ["2026-12-01", "2026-12-02"]
    assert m["enforcement"] == {"kind": "gate", "ref": "python -m intellirig.plan_gate", "decided": "kept as a gate, 2026-12-02"}
    assert m["trigger"] == ["doing plan-first", "committing code"]               # the project's are added
    assert m["description"] == "A seed rule about plan-first" and m["origin"] == "adopted"
    assert "Do plan-first with care." in rule["body"]
    assert rule["body"].index("Do plan-first") < rule["body"].index("## In this project") < rule["body"].index("We broke")
    assert compiler.Compiler(config.load(repo, check_requires=False)[1]).strikes(m) == ["2026-12-01", "2026-12-02"]


@pytest.mark.parametrize("front, name, says", [
    ('description: "my own words"\n', None, "sets only the project's own fields"),
    ("", "other-name", "an overlay is named for the seed rule it extends"),
])
def test_an_overlay_holds_only_the_projects_data_and_is_named_for_its_seed(repo, front, name, says):
    seeded(repo, "plan-first")
    overlay(repo, "plan-first", front or 'occurrences: ["2026-12-01"]\n', name=name)
    problems = rules.lint(folders(repo))
    assert any(says in p for p in problems), problems
    with pytest.raises(rules.RuleError):
        rules.load_all(folders(repo))


def test_an_overlay_of_a_seed_that_is_not_imported_is_refused(repo):
    seeded(repo, "plan-first")
    (repo / "rig" / "rules" / "gone.md").write_text("---\nextends: intellirig/gone@0.11.0\noccurrences: []\n---\n")
    assert any("not an imported seed rule" in p for p in rules.lint(folders(repo)))


def test_a_project_rule_may_not_take_a_seed_rules_name(repo):
    """Decision 8: the same name is a clash until the owner adopts the seed or renames the project's rule."""
    seeded(repo, "plan-first")
    (repo / "rig" / "rules" / "local").mkdir()
    (repo / "rig" / "rules" / "local" / "plan-first.md").write_text(
        SEED.format(slug="plan-first").replace("origin: adopted", "origin: induced"), encoding="utf-8")
    problems = rules.lint(folders(repo))
    assert any("may not share the name of the seed rule" in p for p in problems)
    failures, _ = compiler.check(repo, config.load(repo, check_requires=False)[1])
    assert any("may not share the name" in f for f in failures)


def test_a_seed_that_holds_a_projects_strikes_fails_the_compiler(repo):
    """A8 in any project: strikes on a seed are written to an overlay, so the seed stays what was published."""
    d = seeded(repo, "plan-first")
    p = d / "plan-first.md"
    p.write_text(p.read_text().replace("occurrences: []", 'occurrences: ["2026-12-01"]'), encoding="utf-8")
    failures, _ = compiler.check(repo, config.load(repo, check_requires=False)[1])
    assert any("a seed holds no project's occurrences" in f and "extends: intellirig/plan-first@0.12.0" in f
               for f in failures)


def test_the_manifest_versions_a_seed_rule_with_its_overlay_and_says_which(repo):
    """Decision 5: one row per version, naming the seed and the overlay."""
    seeded(repo, "plan-first")
    cfg = config.load(repo, check_requires=False)[1]
    rows, added = memory.update([], memory.corpus_now(repo, cfg), now="2026-12-04T00:00:00Z")
    assert added[0]["seed"] == "intellirig@0.12.0" and added[0]["overlay"] is None
    overlay(repo, "plan-first", 'occurrences: ["2026-12-01"]\n')
    rows, added = memory.update(rows, memory.corpus_now(repo, cfg), now="2026-12-04T00:00:01Z")
    assert added[0]["version"] == 2 and added[0]["overlay"].endswith("rig/rules/plan-first.md")
    assert memory.manifest_problems(rows, memory.corpus_now(repo, cfg)) == []


def test_history_reads_the_seed_and_its_overlay_as_committed(repo):
    seeded(repo, "plan-first")
    overlay(repo, "plan-first", 'occurrences: ["2026-12-01"]\n')
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "x")
    cfg = config.load(repo, check_requires=False)[1]
    then = memory.corpus_at(repo, cfg, "HEAD")
    assert then["plan-first"]["meta"]["occurrences"] == ["2026-12-01"]
    assert then["plan-first"]["text"] == memory.corpus_now(repo, cfg)["plan-first"]["text"]


def test_a_strike_on_a_seed_rule_is_sent_to_an_overlay(repo):
    seeded(repo, "plan-first")
    (repo / "docs" / "history").mkdir(parents=True)
    (repo / "docs" / "history" / "change-log.md").write_text(
        "# Change log\n\n## 2026-12-03: it happened\n\n"
        "**Trigger:** [cause:incident pattern:plan-first] we skipped the plan\n", encoding="utf-8")
    repo.configure(seeds=[{"source": "intellirig", "version": "0.12.0"}], grammar={"adopted": "2026-01-01"})
    failures, _ = causal_lint.lint(*config.load(repo, check_requires=False))
    assert any("in an overlay of the seed rule, rig/rules/plan-first.md with `extends: intellirig/plan-first@0.12.0`"
               in f for f in failures), failures


def test_the_status_page_says_whose_text_a_struck_rule_is(repo):
    seeded(repo, "plan-first")
    overlay(repo, "plan-first", 'occurrences: ["2026-12-01"]\n')
    cfg = config.load(repo, check_requires=False)[1]
    sec = status.s_rules(repo, cfg, {"graph": {"nodes": {}, "edges": []}})
    row = sec["struck"][0]
    assert (row["rule"], row["source"], row["seed"]) == ("plan-first", "overlay", "intellirig@0.12.0")
    assert sec["by_source"] == {"seed, with the project's overlay": 1}


def test_the_guard_lint_reads_the_enforcement_an_overlay_sets(tmp_path):
    sys.path.insert(0, str(ROOT / "adapters" / "claude-code"))
    import guard_lint
    seed = tmp_path / "seeds" / "rules"
    seed.mkdir(parents=True)
    (seed / "plan-first.md").write_text(SEED.format(slug="plan-first"), encoding="utf-8")
    own = tmp_path / "rules"
    own.mkdir()
    (own / "plan-first.md").write_text("---\nextends: intellirig/plan-first@0.12.0\nenforcement:\n  kind: hook\n"
                                       "  ref: \"guard:plan\"\n---\n", encoding="utf-8")
    assert guard_lint.rule_claims([own, seed])["plan-first"] == ("hook", "plan")
    assert guard_lint.rule_claims([seed])["plan-first"] == ("prose", None)


def test_this_repository_reads_its_seeds_in_place_and_keeps_its_overlays_apart():
    """A8, decision 12 and O2: `seeds/` read in place; this repository's own judgment lives under rules/local/."""
    cfg = config.load(ROOT, check_requires=False)[1]
    got = rules.load(config.rule_folders(ROOT, cfg))
    seeds = {s for s, r in got.items() if r["source"] != "own"}
    assert len(seeds) == 111 and all(r["seed"].startswith("intellirig@") for s, r in got.items() if s in seeds)
    assert all(r["files"][-1].startswith("rules/local/overlays/") and r["paths"][-1].is_file()
               for r in got.values() if r["source"] == "overlay")
    assert all(r["files"][0].startswith("seeds/rules/") for r in got.values() if r["source"] != "own")
    assert rules.lint(config.rule_folders(ROOT, cfg)) == []


# ------------------------------------------------------- H-28, decision 30: a strike the rule's check refused

def test_h28_a14_a_refused_strike_is_one_of_the_rules_strikes(repo):
    meta = rules.parse(SEED.format(slug="plan-first"), "plan-first.md")[0]
    ok = {**meta, "occurrences": ["2026-12-01", "2026-12-05", "2026-12-05"], "refused": ["2026-12-05"]}
    assert rules.check("plan-first", ok) == []
    assert rules.check("plan-first", {**ok, "refused": ["2026-12-05", "2026-12-05"]}) == []    # both of that day
    (found,) = rules.check("plan-first", {**ok, "refused": ["2026-12-09"]})
    assert "refused names 2026-12-09, which is not among the rule's occurrences" in found
    (found,) = rules.check("plan-first", {**ok, "refused": ["2026-12-01", "2026-12-01"]})     # once more than it struck
    assert "refused names 2026-12-01" in found
    assert "refused must be a list of dates" in rules.check("plan-first", {**ok, "refused": "2026-12-05"})[0]
    assert rules.check("plan-first", meta) == []                                               # the field is optional


def test_h28_a14_an_overlay_may_say_which_of_its_strikes_were_refused(repo):
    seeded(repo, "plan-first")
    overlay(repo, "plan-first", 'occurrences:\n  - "2026-12-01"\n  - "2026-12-05"\nrefused:\n  - "2026-12-05"\n')
    m = rules.load(folders(repo))["plan-first"]["meta"]
    assert m["occurrences"] == ["2026-12-01", "2026-12-05"] and m["refused"] == ["2026-12-05"]
    assert rules.lint(folders(repo)) == [] and rules.check("plan-first", m) == []
    overlay(repo, "plan-first", 'occurrences:\n  - "2026-12-01"\nrefused:\n  - "2026-12-05"\n')
    m = rules.load(folders(repo))["plan-first"]["meta"]                 # the joined rule is what the compiler gate checks
    assert any("refused names 2026-12-05" in p for p in rules.check("plan-first", m))


def test_h28_a22_the_heredoc_rule_here_records_the_attempt_its_check_refused():
    cfg = config.load(ROOT, check_requires=False)[1]
    slug = "write-escapes-with-the-file-tool-not-a-heredoc"
    m = rules.load(config.rule_folders(ROOT, cfg))[slug]["meta"]
    refused = [str(d)[:10] for d in m["refused"]]
    strikes = [str(d)[:10] for d in m["occurrences"]]
    assert "2026-12-16" in refused                                          # the attempt the guard refused that day
    # H-28, Amendment 2: a later refused strike joins the list, so the test holds what stays true of it. Each
    # refused date is still a strike, as the owner ruled it, and a day refused twice is a strike twice.
    assert all(refused.count(d) <= strikes.count(d) for d in refused)
    assert rules.check(slug, m) == [] and m["enforcement"]["kind"] == "hook"
