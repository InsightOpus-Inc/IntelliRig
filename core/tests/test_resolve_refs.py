# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-18, decision 2: a rule's enforcement names something that exists."""
from intellirig import compiler, config

RULE = """---
name: {name}
description: "d"
transfer: practice
origin: induced
enforcement: {{kind: {kind}, ref: "{ref}"{extra}}}
occurrences: [{occ}]
---
**The rule.** body

{how}
"""

HOW = "**How to apply.** Do the thing."

LOG = """# Change log

- **2026-07-02** Second
  **Trigger:** [cause:planned resolves:D-X-1-1] done

- **2026-07-01** First
  **Trigger:** [cause:planned] start
  **Deferred:** [D-X-1-1 blocked_by:owner cat:decision] a check, built; [D-X-1-2 blocked_by:owner cat:decision] a check, not yet
"""


def write_rule(repo, name, kind="prose", ref="why", occ='"2026-01-01"', how=HOW, extra=""):
    (repo / "rig" / "rules" / f"{name}.md").write_text(
        RULE.format(name=name, kind=kind, ref=ref, occ=occ, how=how, extra=extra), encoding="utf-8")


def _setup(repo, resolve=True):
    repo.configure(grammar={"adopted": "2026-06-01"},
                   compiler={"promotion_adopted": "2026-06-01", "resolve_refs": resolve})
    (repo / "tests").mkdir()
    (repo / "tests" / "test_x.py").write_text("class Suite:\n    def test_inner(self):\n        pass\n\n\n"
                                              "def test_real():\n    pass\n", encoding="utf-8")
    (repo / ".githooks" / "fast-gates.txt").write_text(
        "python -m intellirig.compiler --check\n# off: python -m intellirig.surface  # not yet\n", encoding="utf-8")
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text(LOG, encoding="utf-8")


def _broken(repo):
    write_rule(repo, "missing-test", kind="test", ref="tests/test_x.py::test_missing")
    write_rule(repo, "missing-test-file", kind="test", ref="tests/test_nowhere.py::test_real")
    write_rule(repo, "unregistered-hook", kind="hook", ref="guard:no_such_entry")
    write_rule(repo, "gate-off", kind="gate", ref="python -m intellirig.surface")
    write_rule(repo, "gate-nowhere", kind="gate", ref="python -m intellirig.nothing")
    write_rule(repo, "unknown-oracle", kind="oracle", ref="no_such_oracle")
    write_rule(repo, "no-how", how="")


def test_each_ref_that_names_nothing_fails_naming_the_rule_and_the_target(repo):
    _setup(repo)
    _broken(repo)
    write_rule(repo, "real-test", kind="test", ref="tests/test_x.py::test_real")
    write_rule(repo, "real-method", kind="test", ref="tests/test_x.py::Suite::test_inner")
    write_rule(repo, "real-gate", kind="gate", ref="python -m intellirig.compiler --check")
    write_rule(repo, "real-oracle", kind="oracle", ref="rule_due_for_promotion")
    failures, notes = compiler.check(*config.load(repo))
    named = {f.split(":", 1)[0]: f for f in failures}
    assert set(named) == {"missing-test", "missing-test-file", "unregistered-hook", "gate-off", "gate-nowhere",
                          "unknown-oracle", "no-how"}, failures
    assert "test_missing" in named["missing-test"]
    assert "tests/test_nowhere.py" in named["missing-test-file"]
    assert "no_such_entry" in named["unregistered-hook"]
    assert "python -m intellirig.surface" in named["gate-off"]
    assert "python -m intellirig.nothing" in named["gate-nowhere"]
    assert "no_such_oracle" in named["unknown-oracle"]
    assert "How to apply" in named["no-how"]


def test_with_the_switch_off_the_refs_pass(repo):
    _setup(repo, resolve=False)
    _broken(repo)
    assert compiler.check(*config.load(repo)) == ([], [])


def test_a_prose_rule_at_the_threshold_is_planned_on_an_open_deferral_or_decided(repo):
    _setup(repo)
    write_rule(repo, "planned-resolved", occ='"2026-07-01", "2026-07-02"', extra=", planned: D-X-1-1")
    write_rule(repo, "planned-nowhere", occ='"2026-07-01", "2026-07-02"', extra=", planned: D-X-9-9")
    write_rule(repo, "planned-open", occ='"2026-07-01", "2026-07-02"', extra=", planned: D-X-1-2")
    write_rule(repo, "neither", occ='"2026-07-01", "2026-07-02"')
    write_rule(repo, "decided", occ='"2026-07-01", "2026-07-02"', extra=', decided: "owner, 2026-07-03"')
    failures, _ = compiler.check(*config.load(repo))
    by_rule: dict[str, list[str]] = {}
    for f in failures:
        by_rule.setdefault(f.split(":", 1)[0], []).append(f)
    assert set(by_rule) == {"planned-resolved", "planned-nowhere", "neither"}, failures
    assert any("D-X-1-1, which is resolved" in f for f in by_rule["planned-resolved"])
    assert any("D-X-9-9, which is declared nowhere" in f for f in by_rule["planned-nowhere"])
    assert any("still prose with no decision" in f for f in by_rule["neither"])


def test_a_seed_rule_that_names_nothing_is_reported_not_failed(repo):
    _setup(repo)
    repo.configure(grammar={"adopted": "2026-06-01"}, seeds=[{"source": "intellirig", "version": "0.15.0"}],
                   compiler={"promotion_adopted": "2026-06-01", "resolve_refs": True})
    seed = repo / "rig" / "seeds" / "intellirig" / "rules"
    seed.mkdir(parents=True)
    (seed / "seeded.md").write_text(RULE.format(name="seeded", kind="gate", ref="python -m nothing", occ="",
                                                how="", extra=""), encoding="utf-8")
    root, cfg = config.load(repo)
    assert any(f.kind == "seed" for f in config.rule_folders(root, cfg))
    failures, notes = compiler.check(root, cfg)
    assert not [f for f in failures if f.startswith("seeded:")]
    assert [n for n in notes if n.startswith("seeded:")]


def test_h40_a8_a_seeds_gate_the_project_does_not_run_is_printed_and_counted_apart(repo, monkeypatch, capsys):
    """H-40 A8. Only a gate a seed rule names and the project does not run moves: the same rule's missing "How to
    apply" is still backlog, a project's own rule that names such a gate still fails, and `check` gives its callers
    the two lists it gave. Up to 0.25.6 the line was printed as `backlog:` and counted there."""
    _setup(repo)
    repo.configure(grammar={"adopted": "2026-06-01"}, seeds=[{"source": "intellirig", "version": "0.15.0"}],
                   compiler={"promotion_adopted": "2026-06-01", "resolve_refs": True})
    seed = repo / "rig" / "seeds" / "intellirig" / "rules"
    seed.mkdir(parents=True)
    (seed / "seeded.md").write_text(RULE.format(name="seeded", kind="gate", ref="python -m intellirig.nothing", occ="",
                                                how="", extra=""), encoding="utf-8")
    (seed / "seeded-and-run.md").write_text(RULE.format(name="seeded-and-run", kind="gate", occ="", how=HOW, extra="",
                                                        ref="python -m intellirig.compiler --check"), encoding="utf-8")
    monkeypatch.chdir(repo)
    root, cfg = config.load(repo)
    gate = ("seeded: enforcement.ref names the gate `python -m intellirig.nothing`, which is no gates-manifest line "
            "that runs and no level-2 or harness-level run")
    how = 'seeded: the rule\'s text has no "How to apply" section: say how a reader applies it'
    assert compiler.judged(root, cfg) == ([], [(how, False), (gate, True)])
    assert compiler.check(root, cfg) == ([], [how, gate])                      # what its callers read is unchanged

    def run():
        capsys.readouterr()
        code = compiler.main(["--check"])
        return code, capsys.readouterr().out.splitlines()

    code, lines = run()
    assert code == 0 and lines == [f"backlog: {how}", f"seed: {gate}. {compiler.SEED_CHECK_ON}",
                                   "intellirig.compiler: 0 failing, 1 in backlog, 1 seed check(s) not run here"]
    assert "`release.level2`" in compiler.SEED_CHECK_ON

    repo.configure(grammar={"adopted": "2026-06-01"}, seeds=[{"source": "intellirig", "version": "0.15.0"}],
                   compiler={"promotion_adopted": "2026-06-01", "resolve_refs": True},
                   release={"level2": [{"label": "nothing", "cmd": "python -m intellirig.nothing"}]})
    code, lines = run()                                                       # the project names the run: nothing is said
    assert code == 0 and lines == [f"backlog: {how}", "intellirig.compiler: 0 failing, 1 in backlog, 0 seed check(s) "
                                   "not run here"]

    write_rule(repo, "own-gate", kind="gate", ref="python -m intellirig.surface")
    code, lines = run()                                                       # a rule of the project's own: as before
    assert code == 1 and [x for x in lines if x.startswith("FAIL: own-gate: enforcement.ref names the gate")]
    assert lines[-1] == "intellirig.compiler: 1 failing, 1 in backlog, 0 seed check(s) not run here"
