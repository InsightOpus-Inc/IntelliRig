# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json

import pytest

from intellirig import config


def test_defaults_are_valid():
    assert config.validate(config.DEFAULTS) == []


def test_load_merges_over_defaults(repo):
    repo.configure(owner_role="maintainer", paths={"rules": "judgment/rules"})
    root, cfg = config.load(repo)
    assert root == repo.resolve()
    assert cfg["owner_role"] == "maintainer"
    assert cfg["paths"]["rules"] == "judgment/rules"
    assert cfg["paths"]["gates_manifest"] == ".githooks/fast-gates.txt"   # untouched default


def test_found_from_a_subdirectory(repo):
    sub = repo / "a" / "b"
    sub.mkdir(parents=True)
    assert config.load(sub)[0] == repo.resolve()


def test_unknown_key_is_refused_not_ignored(repo):
    repo.configure(owner_rol="x")
    with pytest.raises(config.ConfigError, match="unknown config key 'owner_rol'"):
        config.load(repo)
    repo.configure(paths={"rulez": "x"})
    with pytest.raises(config.ConfigError, match="paths.rulez"):
        config.load(repo)


def test_underscore_keys_are_comments(repo):
    repo.configure(_about="why this file exists")
    config.load(repo)


def test_invalid_json_names_the_file(repo):
    (repo / "rig.config.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(config.ConfigError, match="not valid JSON"):
        config.load(repo)


def test_a_container_run_must_say_what_it_ran_on(repo):
    run = {"label": "suite", "cmd": "docker run img pytest", "environment": "container"}
    repo.configure(release={"level2": [run]})
    with pytest.raises(config.ConfigError, match="runtime_cmd"):
        config.load(repo)
    run["runtime_cmd"] = "docker image inspect img --format {{.Id}}"
    repo.configure(release={"level2": [run]})
    config.load(repo)


def test_vocabulary_consistency(repo):
    repo.configure(grammar={"defer_eligible": ["nope"]})
    with pytest.raises(config.ConfigError, match="not in defer_cats"):
        config.load(repo)


def test_example_config_loads(repo):
    example = config.Path(__file__).resolve().parents[2] / "rig.config.example.json"
    (repo / "rig.config.json").write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
    _, cfg = config.load(repo)
    assert json.dumps(cfg)          # serialisable, fully merged


def test_a_commit_that_moves_files_moves_the_keys_that_locate_them(repo, monkeypatch):
    """D-H-9-3: judged by the committed config, except where it says files are."""
    repo.configure(plan={"enforce": True}, registry={"scope": ["old/*.py"]})
    repo.git("add", "-A")
    repo.git("commit", "-qm", "base")
    repo.configure(plan={"enforce": False}, registry={"scope": ["new/*.py"]})
    monkeypatch.setenv(config.JUDGE_ENV, "1")
    _, cfg = config.load(repo)
    assert cfg["registry"]["scope"] == ["new/*.py"]                      # a location key moves with the commit
    assert cfg["plan"]["enforce"] is True                                # a policy key is the committed one
    _, _, changed = config.judged(repo)
    assert changed == ['registry.scope: ["old/*.py"] -> ["new/*.py"]']


def test_the_location_keys_are_only_where_files_are():
    # Adding a key here lets a commit change it for its own judging. No key that decides what is checked
    # belongs: not paths.* (the gates manifest, the rules folder), and no enforce switch.
    assert config.LOCATION_KEYS == (("registry", "scope"), ("registry", "tools_dir"), ("registry", "guard_rules"),
                                    ("mcp_servers",), ("seeds",))


@pytest.mark.parametrize("value, ok", [
    (None, True),
    ({"commit": "a" * 40, "ruled": "a-ruling"}, True),
    ({"commit": "a" * 12, "ruled": "a-ruling"}, False),          # a short sha moves when the history grows
    ({"commit": "A" * 40, "ruled": "a-ruling"}, False),
    ({"commit": "a" * 40, "ruled": ""}, False),
    ({"commit": "a" * 40}, False),
    ({"commit": "a" * 40, "ruled": "a-ruling", "until": "x"}, False),
    ("a" * 40, False),
])
def test_h35_ci_judged_after_is_null_or_a_full_commit_and_a_ruling(value, ok):
    """H-35, decision 9: `ci.judged_after` is null, or exactly a full commit id and the ruling that set it."""
    cfg = {**config.DEFAULTS, "ci": {"judged_after": value}}
    problems = [p for p in config.validate(cfg) if "judged_after" in p]
    assert (problems == []) == ok, problems
