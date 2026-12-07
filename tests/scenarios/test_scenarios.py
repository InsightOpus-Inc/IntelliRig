"""The scenario matrix, played by the local backend (H-13 section B: A2, A3, A4).

One test per scenario, so the shards spread them. The matrix file must be what
pairwise.py gives for dimensions.json, and name no value it does not declare."""
import itertools

import pytest

import pairwise
import runner
from local_backend import LocalBackend

SCENARIOS = runner.scenarios()


def test_the_matrix_is_what_the_dimensions_give():
    assert pairwise.main(["--check"]) == 0, "run: python tests/scenarios/pairwise.py --write"


def test_every_scenario_names_only_declared_values_and_no_forbidden_combination():
    spec = pairwise.load()
    matrix = [s for s in SCENARIOS if s["id"].startswith("m")]
    assert pairwise.undeclared(matrix, spec) == []
    assert all(pairwise.allowed(s["dims"], spec["forbidden"]) for s in SCENARIOS)
    assert len({s["id"] for s in SCENARIOS}) == len(SCENARIOS)


def test_the_matrix_covers_every_allowed_pair():
    spec = pairwise.load()
    names = list(spec["dimensions"])
    covered = set().union(*(pairwise.pairs_of(s["dims"], names) for s in SCENARIOS if s["id"].startswith("m")))
    assert pairwise.all_pairs(spec) <= covered


def test_a_forbidden_combination_is_never_generated(tmp_path):
    spec = pairwise.load()
    spec["forbidden"] = spec["forbidden"] + [{"stack": "go", "plan": "approved"}]
    rows = pairwise.choose(spec)
    assert rows and not any(r["stack"] == "go" and r["plan"] == "approved" for r in rows)
    assert all(pairwise.allowed(r, spec["forbidden"]) for r in rows)


def test_an_undeclared_value_is_reported():
    spec = pairwise.load()
    assert pairwise.undeclared([{"id": "x", "dims": {"stack": "rust"}}], spec) == ["x: stack='rust'"]


def test_a_step_the_backend_cannot_play_is_skipped_never_passed(tmp_path):
    report = runner.play({"id": "t", "steps": [{"do": "merge_pull_request", "expect": {"verdict": "pass"}}]},
                         LocalBackend(tmp_path))
    assert [r.status for r in report.results] == ["skipped"] and report.as_dict()["status"] == "skipped"


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[s["id"] for s in SCENARIOS])
def test_scenario(scenario, tmp_path):
    report = runner.play(scenario, LocalBackend(tmp_path))
    assert not report.failed, report.explain()
    assert not report.skipped, report.explain()
