# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-16 A16: the naming gate finds a hashed term in any spelling, names the line and never the term."""
import json
import subprocess

from intellirig import config, privacy

TERM = "Acme Widget Works"            # a stand-in; the gate is the same for any term


def stage(repo, name, text):
    (repo / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "add", name], cwd=repo, check=True, capture_output=True)


def test_each_spelling_fails_naming_the_line_and_not_the_term(repo):
    repo.configure(privacy={"term_hashes": [privacy.term_hash(TERM)]})
    assert privacy.normalise("ACME-widget_works") == "acmewidgetworks"
    stage(repo, "a.md", "line one\nwe built on acmewidgetworks here\n")
    stage(repo, "b.md", "as Acme Widget Works did\n")
    stage(repo, "c.md", "the AcmeWidget works team\n")
    stage(repo, "d.md", "nothing to see\nacme widgets work differently\n")
    code, lines = privacy.check(*config.load(repo))
    assert code == 1
    assert [ln.split()[1] for ln in lines if ln.startswith("FAIL")] == ["a.md:2", "b.md:1", "c.md:1"]
    assert not any("acme" in ln.lower() for ln in lines)


def test_clean_text_passes_and_none_configured_passes(repo):
    stage(repo, "a.md", "acme widget works\n")
    assert privacy.check(*config.load(repo))[0] == 0                    # no hashes configured
    repo.configure(privacy={"term_hashes": [privacy.term_hash("something else")]})
    assert privacy.check(*config.load(repo))[0] == 0


def test_the_config_holds_hashes_only(repo):
    repo.configure(privacy={"term_hashes": ["Acme Widget Works"]})
    try:
        config.load(repo)
    except config.ConfigError as e:
        assert "SHA-256 hex digests" in str(e)
    else:
        raise AssertionError("a plain term in privacy.term_hashes was accepted")
    raw = json.dumps({"privacy": {"term_hashes": [privacy.term_hash(TERM)]}})
    assert "acme" not in raw.lower()
