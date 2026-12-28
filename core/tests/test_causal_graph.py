# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json

import pytest

from intellirig import causal_graph, causal_lint, changelog, config

RULE = """---
name: {name}
description: "what {name} says"
transfer: craft
origin: induced
enforcement: {{kind: prose, ref: "why"}}
relates: {relates}
occurrences: [{occ}]
---
body
"""

LOG = """# Change log

Preamble that is not an entry.

- **2026-03-10** Third change
  **Trigger:** [cause:incident from:D-1-1 resolves:D-1-2 pattern:fallback files:src/a.py] it broke again

## 2026-03-05T10:00:00Z Second change
**Trigger:** [cause:planned pattern:fallback] touched `src/a.py` and `src/missing.py`
**Deferred:** [D-2-1 blocked_by:owner cat:decision] decide the policy

- **2026-03-01** First change
  **Trigger:** [cause:customer] reported by a user
  **Deferred:** [D-1-1 blocked_by:soak=7d cat:fix_tested files:src/a.py] tidy;
  [D-1-2 blocked_by:vendor=acme cat:ops] wait for them
"""


def prepare(repo, log=LOG, occ='"2026-03-05", "2026-03-10"'):
    repo.configure(grammar={"adopted": "2026-03-01"})
    (repo / "src").mkdir(exist_ok=True)
    (repo / "src" / "a.py").write_text("x = 1\n")
    (repo / "src" / "b.py").write_text("y = 1\n")
    rules = repo / "rig" / "rules"
    (rules / "fallback.md").write_text(RULE.format(name="fallback", occ=occ,
                                                   relates="[{to: other, kind: see-also}]"))
    (rules / "other.md").write_text(RULE.format(name="other", occ="", relates="[]"))
    log_path = repo / "docs" / "history" / "change-log.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text(log)
    return config.load(repo)


# ------------------------------------------------------------------ change log


def test_entries_in_both_forms_and_preamble_ignored():
    got = changelog.entries(LOG)
    assert [(e["date"], e["title"]) for e in got] == [
        ("2026-03-10", "Third change"),
        ("2026-03-05", "Second change"),
        ("2026-03-01", "First change")]
    assert "Preamble" not in got[0]["text"] and got[0]["line"] == 5


def test_entry_ids_survive_an_insertion():
    before = {e["title"]: e["id"] for e in changelog.entries(LOG)}
    after = {e["title"]: e["id"] for e in changelog.entries(
        LOG.replace("## 2026-03-05", "- **2026-03-07** Inserted\n\n## 2026-03-05"))}
    assert all(after[t] == i for t, i in before.items())


def test_identical_title_lines_are_refused():
    with pytest.raises(ValueError, match="share the title line"):
        changelog.entries("- **2026-01-01** Same\n\n- **2026-01-01** Same\n")


# ----------------------------------------------------------------------- graph


def test_graph_nodes_edges_and_file_index(repo):
    graph = causal_graph.build(*prepare(repo))
    n = graph["nodes"]
    assert {k for k, v in n.items() if v["type"] == "deferral"} == {"D-1-1", "D-1-2", "D-2-1"}
    assert n["D-1-1"]["open"] and not n["D-1-2"]["open"] and n["D-2-1"]["open"]
    assert n["D-1-2"] | {} == n["D-1-2"] and n["D-1-2"]["scope"] == "external" and n["D-2-1"]["scope"] == "internal"
    assert n["rule:fallback"]["strikes"] == ["2026-03-05", "2026-03-10"]
    kinds = sorted({e["kind"] for e in graph["edges"]})
    assert kinds == ["declares", "grew_from", "occurrence_of", "relates:see-also", "resolves"]
    assert sum(1 for e in graph["edges"] if e["kind"] == "occurrence_of") == 2
    # src/a.py: named by a files: token, by backticks, and by a deferral
    hits = graph["file_index"]["src/a.py"]
    assert "D-1-1" in hits and "rule:fallback" in hits and sum(h.startswith("entry:") for h in hits) == 2
    assert "src/missing.py" not in graph["file_index"]      # a backticked path that does not exist


IGNORED_LOG = LOG.replace("touched `src/a.py` and `src/missing.py`",
                          "touched `src/a.py`, `src/missing.py` and `out/run.jsonl`")


def test_a_file_git_ignores_is_never_in_the_graph(repo, monkeypatch, capsys):
    """H-14 A1: a record names a file git ignores. The graph built where it exists must equal the graph of a
    clean checkout, where it does not; a file git tracks, even one an ignore pattern matches, still counts."""
    root, cfg = prepare(repo, log=IGNORED_LOG)
    (repo / "out").mkdir()
    (repo / "out" / "run.jsonl").write_text("{}\n")
    (repo / ".gitignore").write_text("out/\nsrc/a.py\n")
    repo.git("add", "-f", "src/a.py")                       # tracked, though a pattern matches it
    graph = causal_graph.build(root, cfg)
    assert "out/run.jsonl" not in graph["file_index"]
    assert "src/a.py" in graph["file_index"]
    assert not any("out/run.jsonl" in n.get("files", []) for n in graph["nodes"].values())
    monkeypatch.chdir(repo)
    assert causal_graph.main(["--write"]) == 0
    assert causal_graph.main(["--check"]) == 0
    (repo / "out" / "run.jsonl").unlink()                  # a clean checkout: the ignored file is not there
    capsys.readouterr()
    assert causal_graph.main(["--check"]) == 0, capsys.readouterr().out


def test_outside_git_nothing_is_ignored(tmp_path):
    """H-14 A1: with no repository to ask, a mentioned file that exists is counted, as before."""
    # Not conftest's Repo: in the full suite another package's conftest is the module of that name.
    class Plain(type(tmp_path)):
        def configure(self, **over):
            (self / "rig.config.json").write_text(json.dumps(over), encoding="utf-8")

    plain = Plain(tmp_path)
    (plain / "rig" / "rules").mkdir(parents=True)
    root, cfg = prepare(plain, log=IGNORED_LOG)
    (plain / "out").mkdir()
    (plain / "out" / "run.jsonl").write_text("{}\n")
    (plain / ".gitignore").write_text("out/\n")
    assert causal_graph.ignored_paths(root, ["out/run.jsonl", "src/a.py"]) == set()
    graph = causal_graph.build(root, cfg)
    assert "out/run.jsonl" in graph["file_index"] and "src/a.py" in graph["file_index"]


def test_build_is_deterministic_and_check_detects_drift(repo, monkeypatch, capsys):
    root, cfg = prepare(repo)
    assert causal_graph.to_text(causal_graph.build(root, cfg)) == causal_graph.to_text(causal_graph.build(root, cfg))
    monkeypatch.chdir(repo)
    assert causal_graph.main(["--check"]) == 1 and "missing" in capsys.readouterr().out
    assert causal_graph.main(["--write"]) == 0
    assert causal_graph.main(["--check"]) == 0
    stored = json.loads((repo / "rig" / "records" / "causal-graph.json").read_text())
    assert stored["_about"].startswith("GENERATED")
    log = repo / "docs" / "history" / "change-log.md"
    log.write_text(log.read_text() + "\n- **2026-02-01** An older change\n  [cause:planned] x\n")
    capsys.readouterr()
    assert causal_graph.main(["--check"]) == 1 and "stale" in capsys.readouterr().out


def test_query_lists_every_path_asked_including_the_empty_ones(repo):
    graph = causal_graph.build(*prepare(repo))
    lines = causal_graph.query_files(graph, ["src/a.py", "./src/b.py", "src\\never.py"])
    text = "\n".join(lines)
    assert "src/a.py:" in lines
    assert "[OPEN ] D-1-1 blocked_by:soak=7d cat:fix_tested" in text
    assert "[RULE ] fallback (2 strikes, prose): what fallback says" in text
    assert "[ENTRY] 2026-03-10 incident: Third change" in text
    assert "src/b.py: none" in text and "src/never.py: none" in text


def test_a_resolved_deferral_leaves_the_lookup(repo):
    graph = causal_graph.build(*prepare(repo, LOG.replace("resolves:D-1-2", "resolves:D-1-1,D-1-2")))
    assert "D-1-1" not in "\n".join(causal_graph.query_files(graph, ["src/a.py"]))


def test_a_commit_message_settles_a_deferral_only_on_its_own_line(repo):
    root, cfg = prepare(repo)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "explain\n\nthe bracket [cause:audit resolves:D-2-1] quoted mid-sentence is prose")
    graph = causal_graph.with_commits(causal_graph.build(root, cfg), root, cfg)
    assert graph["nodes"]["D-2-1"]["open"]
    repo.git("commit", "-q", "--allow-empty", "-m", "decide the policy\n\n[cause:audit resolves:D-2-1]")
    graph = causal_graph.with_commits(causal_graph.build(root, cfg), root, cfg)
    assert not graph["nodes"]["D-2-1"]["open"]
    assert [k for k in graph["nodes"] if k.startswith("commit:")]
    assert [did for did, _ in causal_graph.open_deferrals(graph)] == ["D-1-1"]


# ------------------------------------------------------------------------ lint


def test_a_clean_log_passes(repo):
    assert causal_lint.lint(*prepare(repo)) == ([], [])


def test_a_strike_must_reach_its_rule(repo):
    failures, _ = causal_lint.lint(*prepare(repo, occ='"2026-03-05"'))
    assert len(failures) == 1
    assert 'pattern:fallback is a strike on 2026-03-10' in failures[0] and 'add "2026-03-10"' in failures[0]


def test_grammar_problems_name_their_entry(repo):
    bad = LOG.replace("[cause:customer]", "[cause:vibes]").replace("from:D-1-1", "from:D-9-9")
    failures, _ = causal_lint.lint(*prepare(repo, bad))
    text = "\n".join(failures)
    assert "2026-03-01 (line 12): unknown cause class 'vibes'" in text
    assert "2026-03-10 (line 5): from:D-9-9 does not resolve" in text


def test_naming_a_plan_in_prose_does_not_close_it_and_the_lint_says_so(repo):
    """Seen in a live session: the entry said "Plan: docs/records/plans/x.md" and the plan stayed open."""
    root, cfg = prepare(repo)
    plans = root / cfg["paths"]["plans"]
    plans.mkdir(parents=True, exist_ok=True)
    (plans / "unit-1-plan.md").write_text("# plan\n")
    rel = f"{cfg['paths']['plans']}/unit-1-plan.md"
    log = root / "docs/history/change-log.md"
    log.write_text(log.read_text().replace("[cause:customer]", f"[cause:customer]").rstrip("\n")
                   + f"\n\n- **2026-03-20** Done\n  **Trigger:** [cause:planned] finished. Plan: `{rel}`\n")
    failures, _ = causal_lint.lint(root, cfg)
    assert len(failures) == 1 and f"names {rel} in its text without citing it" in failures[0]
    assert f"plan:{rel}" in failures[0]
    log.write_text(log.read_text().replace("[cause:planned] finished. Plan:", f"[cause:planned plan:{rel}] finished. Plan:"))
    assert causal_lint.lint(root, cfg) == ([], [])


def two_plans(repo, annotation, sentence):
    """A log whose newest entry carries `annotation` and `sentence`, in a project with two plans on file. The
    annotation and the sentence are formatted with `one`, the plan the entry closes, and `two`, another plan."""
    root, cfg = prepare(repo)
    plans = root / cfg["paths"]["plans"]
    plans.mkdir(parents=True, exist_ok=True)
    for name in ("unit-1-plan.md", "unit-2-plan.md"):
        (plans / name).write_text("# plan\n")
    one, two = (f"{cfg['paths']['plans']}/unit-{n}-plan.md" for n in (1, 2))
    log = root / "docs/history/change-log.md"
    log.write_text(log.read_text().rstrip("\n") + "\n\n- **2026-03-20** Done\n  **Trigger:** "
                   + f"{annotation} {sentence}\n".format(one=one, two=two))
    return root, cfg, one, two


def test_h39_a3_an_entry_overturns_a_plan_other_than_the_one_it_cites(repo):
    """H-39 A3, decision 3 (the report of 2026-12-25): `overturns:` took a plan's path and the lint then refused
    the entry for naming that plan without citing it, and an entry cites one plan."""
    root, cfg, _, _ = two_plans(repo, "[cause:audit plan:{one} overturns:{two} because:judgment]",
                                "the earlier plan's decision was wrong on what it had.")
    assert causal_lint.lint(root, cfg) == ([], [])
    # Beside a deferral in the same token, and as the only thing the entry overturns.
    root, cfg, _, _ = two_plans(repo, "[cause:audit plan:{one} overturns:D-1-1,{two} because:world]", "it changed.")
    assert causal_lint.lint(root, cfg) == ([], [])


def test_h39_a3_the_overturned_plan_named_again_in_the_sentence_is_still_refused(repo):
    root, cfg, _, two = two_plans(repo, "[cause:audit plan:{one} overturns:{two} because:judgment]",
                                  "the decision in `{two}` was wrong on what it had.")
    failures, _ = causal_lint.lint(root, cfg)
    assert len(failures) == 1 and f"names {two} in its text without citing it" in failures[0], failures
    assert f"Put plan:{two} inside the annotation's brackets" in failures[0]


def test_h39_a3_another_plan_named_with_no_token_for_it_is_refused_as_before(repo):
    root, cfg, _, two = two_plans(repo, "[cause:audit plan:{one}]", "see also `{two}`.")
    failures, _ = causal_lint.lint(root, cfg)
    assert len(failures) == 1 and f"names {two} in its text without citing it" in failures[0], failures
    # A path after `overturns:` outside the annotation's brackets is prose, not the token.
    root, cfg, _, two = two_plans(repo, "[cause:audit plan:{one}]", "in words, overturns:{two} here.")
    failures, _ = causal_lint.lint(root, cfg)
    assert len(failures) == 1 and f"names {two} in its text without citing it" in failures[0], failures


def test_a_deferral_id_is_never_declared_twice(repo):
    bad = LOG.replace("[D-2-1 blocked_by:owner cat:decision]", "[D-1-1 blocked_by:owner cat:decision]")
    failures, _ = causal_lint.lint(*prepare(repo, bad))
    assert any("D-1-1 is declared again" in f and f.startswith("2026-03-05") for f in failures)


def test_entries_before_adoption_are_reported_not_failed(repo):
    log = LOG + "\n- **2026-01-15** Before the grammar\n  **Trigger:** [cause:planned pattern:nosuchrule] x\n"
    failures, legacy = causal_lint.lint(*prepare(repo, log))
    assert failures == []
    assert legacy == ["2026-01-15 (line 17): pattern:nosuchrule matches no rule"]


def test_the_gate_exit_code(repo, monkeypatch, capsys):
    prepare(repo, occ='"2026-03-05"')
    monkeypatch.chdir(repo)
    assert causal_lint.main([]) == 1
    assert "FAIL: 2026-03-10" in capsys.readouterr().out
    assert causal_lint.main(["--bogus"]) == 2


def test_no_change_log_yet_is_not_a_failure(repo):
    assert causal_lint.lint(*config.load(repo)) == ([], [])
    assert causal_graph.build(*config.load(repo))["edges"] == []


def test_a_leading_dot_in_a_name_survives_normalisation():
    assert causal_graph.norm("./.githooks/pre-commit") == ".githooks/pre-commit"
    assert causal_graph.norm(".\\src\\a.py") == "src/a.py"
    assert causal_graph.norm("././x") == "x"


def test_an_entry_may_name_a_rule_that_a_recorded_ruling_retired(repo):
    """Found live: a local rule was superseded by a shipped one, and deleting it failed the lint on every later commit."""
    import json
    root, cfg = prepare(repo)
    (rule,) = list((root / "rig" / "rules").rglob("fallback.md"))
    rule.unlink()
    failures, _ = causal_lint.lint(root, cfg)
    assert any("fallback" in f for f in failures)                       # deleted with no ruling: still a fault
    path = root / cfg["paths"]["rulings"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"rulings": [{"id": "forgotten:fallback", "date": "2026-03-20",
                                             "ruling": "superseded by a shipped rule"}]}))
    assert causal_lint.lint(root, cfg)[0] == []
    assert causal_graph.build(root, cfg)                                 # the graph still builds over the old strike
