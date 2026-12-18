# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The librarian: classification, one authority per topic, the catalogue gate,
the adoption path, and the server over real stdio."""
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import pytest

from intellirig import config, librarian as lb, mcp_health, mcp_stdio

CORE = Path(__file__).resolve().parents[1]

LIVING = """---
librarian:
  class: living
  topics: [deploys]
---
# Deploy guide

## How a deploy runs

Push the tag. See [the log](history/deploy-log.md) and `[not a link](nowhere.md)`.

```
[also not a link](gone.md)
```
"""
RECORD = """---
librarian:
  class: record
  as_of: 2026-02-01
---
# Deploy log

Shipped the first version. See [an old page](../removed.md).
"""


def doc(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


@pytest.fixture
def corpus(repo):
    doc(repo, "docs/deploy.md", LIVING)
    doc(repo, "docs/history/deploy-log.md", RECORD)
    doc(repo, "README.md", "# Project\n\nStart at [deploys](docs/deploy.md).\n")
    doc(repo, "rig/records/topics.json", json.dumps({
        "_about": "topic to authority",
        "deploys": {"aliases": ["how to deploy", "release steps"],
                    "authority": {"kind": "doc", "ref": "docs/deploy.md#how-a-deploy-runs"}},
        "feature-flags": {"aliases": ["flags", "is it on"],
                          "authority": {"kind": "probe", "ref": "flagctl list --json", "snapshot": "flags"}},
        "routes": {"aliases": ["endpoints"], "authority": {"kind": "code", "ref": "README.md"}},
    }))
    repo.configure(librarian={"enforce": True})
    return repo


def load(repo):
    return config.load(repo)


def run(repo):
    return lb.check(*load(repo))


# ------------------------------------------------------------------ catalogue

def test_a_card_carries_class_title_headings_links_and_inbound(corpus):
    cat = lb.build(*load(corpus))
    cards = {c["path"]: c for c in cat["cards"]}
    assert sorted(cards) == ["README.md", "docs/deploy.md", "docs/history/deploy-log.md"]
    d = cards["docs/deploy.md"]
    assert (d["class"], d["declared_by"], d["title"], d["topics"]) == ("living", "frontmatter", "Deploy guide", ["deploys"])
    assert d["headings"] == ["Deploy guide", "How a deploy runs"]
    assert (d["links_total"], d["links_broken"], d["inbound"]) == (1, 0, 1)      # code spans and fences are not links
    assert cards["README.md"]["declared_by"] == "config" and cards["README.md"]["class"] == "living"
    assert cards["docs/history/deploy-log.md"]["as_of"] == "2026-02-01"          # a YAML date reads as text
    assert cat["broken_links"] == [{"in": "docs/history/deploy-log.md", "target": "../removed.md"}]


def test_the_build_is_the_same_under_windows_line_endings(corpus):
    before = lb.to_text(lb.build(*load(corpus)))
    for p in (corpus / "docs").rglob("*.md"):
        # On Windows the fixture already wrote CRLF; converting again would make \r\r\n.
        p.write_bytes(p.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    assert lb.to_text(lb.build(*load(corpus))) == before


def test_the_change_log_and_plans_are_classified_by_the_harness(corpus):
    doc(corpus, "docs/history/change-log.md", "# Change log\n")
    doc(corpus, "docs/history/harness-log.md", "# Harness log\n")
    doc(corpus, "docs/records/plans/p1-plan.md", "---\nname: p1-plan\n---\n# P1\n")
    cards = {c["path"]: c for c in lb.build(*load(corpus))["cards"]}
    assert (cards["docs/history/harness-log.md"]["class"], cards["docs/history/harness-log.md"]["declared_by"]) == ("living", "harness")
    assert (cards["docs/history/change-log.md"]["class"], cards["docs/history/change-log.md"]["declared_by"]) == ("living", "harness")
    assert cards["docs/records/plans/p1-plan.md"]["class"] == "record"
    assert lb.card_problems(corpus, cards["docs/records/plans/p1-plan.md"]) == []


def test_excluded_paths_are_not_in_the_corpus(corpus):
    doc(corpus, "docs/vendor/x.md", "# X\n")
    corpus.configure(librarian={"exclude": ["docs/vendor/**"]})
    assert "docs/vendor/x.md" not in lb.corpus_paths(*load(corpus))


# ----------------------------------------------------------------------- gate

def test_a_clean_corpus_passes_only_with_a_fresh_catalogue(corpus):
    code, lines = run(corpus)
    assert code == 1 and "doc-catalog.json is missing" in lines[0]
    lb.write(*load(corpus))
    code, lines = run(corpus)
    assert code == 0 and "every document classified" in lines[-1]


def test_any_edit_makes_the_catalogue_stale(corpus):
    lb.write(*load(corpus))
    p = corpus / "docs" / "deploy.md"
    p.write_text(p.read_text() + "\nOne more sentence.\n")
    code, lines = run(corpus)
    assert code == 1 and "is stale: a document changed without going through the librarian" in lines[0]


@pytest.mark.parametrize("text, needle", [
    ("# No frontmatter\n", "not classified"),
    ("---\nlibrarian:\n  class: vibes\n---\n# X\n", "class 'vibes' is not one of"),
    ("---\nlibrarian:\n  class: record\n---\n# X\n", "a record states when it was true"),
    ("---\nlibrarian:\n  class: template\n  as_of: last spring\n---\n# X\n", "is not a YYYY-MM-DD date"),
    ("---\nlibrarian:\n  class: living\n  superseded_by: docs/nope.md\n---\n# X\n", "superseded_by names docs/nope.md"),
    ("---\nlibrarian:\n  class: living\n  clas: living\n---\n# X\n", "unknown librarian key 'clas'"),
    ("---\nlibrarian: [living\n---\n# X\n", "frontmatter is not valid YAML"),
    ("---\nlibrarian:\n  class: living\n---\n# X\n\n[gone](missing.md)\n", "broken-living-link"),
    ("---\nlibrarian:\n  class: living\n  authority: [deploys]\n---\n# X\n", "topic deploys has 2 authorities"),
    ("---\nlibrarian:\n  class: living\n  authority: [pricing]\n---\n# X\n", "claims authority for 'pricing', which is not in"),
])
def test_what_the_gate_fails_on(corpus, text, needle):
    doc(corpus, "docs/new.md", text)
    lb.write(*load(corpus))
    code, lines = run(corpus)
    assert code == 1 and any(needle in line for line in lines), lines


def test_a_broken_link_in_a_record_is_history_not_a_failure(corpus):
    lb.write(*load(corpus))
    assert run(corpus)[0] == 0                            # the record links to ../removed.md


def test_an_authority_must_exist_and_must_not_be_a_record(corpus):
    topics = corpus / "rig" / "records" / "topics.json"
    d = json.loads(topics.read_text())
    d["deploys"]["authority"]["ref"] = "docs/history/deploy-log.md"
    d["routes"]["authority"]["ref"] = "src/routes.py"
    topics.write_text(json.dumps(d))
    probs = lb.problems(*load(corpus))
    assert any("authority-is-a-record" in p for p in probs)
    assert any("dangling-authority: topic routes names src/routes.py" in p for p in probs)


def test_a_malformed_topic_is_a_problem_not_a_crash(corpus):
    (corpus / "rig" / "records" / "topics.json").write_text(json.dumps({"x": {"authority": {"kind": "wiki"}}}))
    assert any("topic x: authority must be" in p for p in lb.problems(*load(corpus)))
    (corpus / "rig" / "records" / "topics.json").write_text("{nope")
    assert any("is not valid JSON" in p for p in lb.problems(*load(corpus)))


def test_a_ruling_settles_a_conflict_and_it_stays_on_the_record(corpus):
    doc(corpus, "docs/new.md", "---\nlibrarian:\n  class: living\n---\n# X\n\n[gone](missing.md)\n")
    root, cfg = load(corpus)
    assert [i["id"] for i in lb.conflicts(root, cfg)["open"]] == ["link:docs/new.md:missing.md"]
    doc(corpus, "rig/records/rulings.json", json.dumps({"rulings": [
        {"id": "link:docs/new.md:missing.md", "date": "2026-03-02", "ruling": "target arrives with the next unit"}]}))
    rep = lb.conflicts(root, cfg)
    assert rep["open"] == []
    assert rep["settled"][0]["ruling"] == "target arrives with the next unit" and rep["settled"][0]["date"] == "2026-03-02"


def test_not_enforced_reports_and_passes(corpus):
    corpus.configure()
    doc(corpus, "docs/new.md", "# No frontmatter\n")
    code, lines = run(corpus)
    assert code == 0 and "not enforced" in lines[-1] and "1 problem(s) would fail" in lines[-1]
    assert "would fail: docs/new.md: not classified" in lines[0]


def test_config_refuses_an_unknown_class(repo):
    repo.configure(librarian={"declared": {"README.md": "current"}})
    with pytest.raises(config.ConfigError, match="librarian.declared: 'README.md' maps to 'current'"):
        config.load(repo)


# -------------------------------------------------------------------- queries

def test_topics_resolve_on_word_boundaries_and_by_alias_votes(corpus):
    topics = lb.load_topics(*load(corpus))
    assert "_about" not in topics
    assert lb.resolve_topic(topics, "Feature flags?")[0] == "feature-flags"
    assert lb.resolve_topic(topics, "what are the release steps")[0] == "deploys"
    assert lb.resolve_topic(topics, "red flagstones") is None             # 'flags' inside a longer word
    topics["a"] = {"aliases": ["deploy window"], "authority": {"kind": "code", "ref": "x"}}
    topics["b"] = {"aliases": ["deploy window", "freeze"], "authority": {"kind": "code", "ref": "y"}}
    assert lb.resolve_topic(topics, "deploy window during the freeze")[0] == "b"
    assert lb.resolve_topic(topics, "") is None


def test_ask_answers_a_doc_topic_from_its_anchor(corpus):
    out = lb.ask(*load(corpus), "how to deploy")
    assert out.startswith("topic: deploys  ->  authority: doc docs/deploy.md#how-a-deploy-runs")
    body = out.split("\n", 2)[2]
    assert body.startswith("## How a deploy runs") and "# Deploy guide" not in body
    assert out.endswith("(full document: docs/deploy.md)")


def test_ask_answers_runtime_state_with_a_probe_never_prose(corpus):
    root, cfg = load(corpus)
    out = lb.ask(root, cfg, "is it on")
    assert "Runtime state is PROBED" in out and "probe: flagctl list --json" in out
    assert "NO snapshot named flags" in out and "rig/probes/flags-YYYY-MM-DD.json" in out
    doc(corpus, "rig/probes/flags-2026-03-01.json", json.dumps({"NEW_CHECKOUT": True}))
    doc(corpus, "rig/probes/flags-2026-03-09.json", json.dumps({"NEW_CHECKOUT": False}))
    out = lb.ask(root, cfg, "flags", today=date(2026, 3, 12))
    assert "latest snapshot: flags-2026-03-09.json (2026-03-09, 3d old)" in out and "NEW_CHECKOUT = false" in out
    out = lb.ask(root, cfg, "flags", today=date(2026, 3, 30))
    assert "21d old; STALE, older than 7d: re-probe" in out


def test_ask_names_the_code_and_falls_back_to_the_closest_documents(corpus):
    root, cfg = load(corpus)
    assert "The code is the registry: read README.md." in lb.ask(root, cfg, "endpoints")
    out = lb.ask(root, cfg, "deploy log")
    assert out.startswith("no registered topic matches 'deploy log'")
    assert "[record] docs/history/deploy-log.md  as_of 2026-02-01" in out
    assert "(nothing matched)" in lb.ask(root, cfg, "zebra crossing")


def test_a_question_about_lessons_is_bridged_to_the_rules(corpus):
    doc(corpus, "rig/rules/never-truncate-a-gate.md", "---\ndescription: a truncated gate hides its exit code\n"
        "transfer: practice\norigin: ruled\nenforcement: {kind: prose, ref: judgment}\n---\nbody\n")
    out = lb.ask(*load(corpus), "any gotchas about a truncated gate?")
    assert "lessons are compiled into the rules" in out and "never-truncate-a-gate: a truncated gate" in out
    assert lb.lessons(*load(corpus), "lessons about zebras") is None


def test_locate_ranks_rare_terms_and_puts_records_below_living(corpus):
    doc(corpus, "docs/a.md", "---\nlibrarian:\n  class: living\n---\n# Rollback steps\n")
    doc(corpus, "docs/b.md", "---\nlibrarian:\n  class: record\n  as_of: 2026-01-01\n---\n# Rollback steps\n")
    rows = lb.locate(lb.build(*load(corpus)), "what are the rollback steps").splitlines()
    assert "docs/a.md" in rows[0] and "docs/b.md" in rows[1]
    assert lb.locate(lb.build(*load(corpus)), "the of and") == "no matches"


def test_authority_lists_the_topics_when_asked_for_an_unknown_one(corpus):
    root, cfg = load(corpus)
    assert lb.authority(root, cfg, "deploys").startswith("deploys: doc docs/deploy.md#how-a-deploy-runs")
    assert lb.authority(root, cfg, "pricing") == "no such topic; topics: deploys, feature-flags, routes"


# ------------------------------------------------------------------- adoption

def test_classify_proposes_and_backfill_writes_only_what_was_reviewed(corpus):
    doc(corpus, "docs/guide.md", "# Guide\r\n\r\ntext\r\n".replace("\r\n", "\n"))
    (corpus / "docs" / "guide.md").write_bytes(b"# Guide\r\n\r\ntext\r\n")
    doc(corpus, "docs/records/old.md", "---\ntitle: Old\n---\n# Old\n")
    doc(corpus, "docs/records/undated.md", "# Undated\n")
    corpus.git("add", "docs/records/old.md")
    corpus.git("commit", "-q", "--no-verify", "-m", "old")
    root, cfg = load(corpus)
    path, n = lb.classify(root, cfg)
    proposal = json.loads(path.read_text())["docs"]
    assert n == 3 and proposal["docs/guide.md"] == {"class": "living"}
    assert proposal["docs/records/old.md"]["class"] == "record" and proposal["docs/records/old.md"]["as_of"]
    assert proposal["docs/records/undated.md"] == {"class": "record", "as_of": None}   # never committed
    assert lb.classify(root, cfg)[1] == 0                                # reviewed entries are kept

    dry = lb.backfill(root, cfg, apply=False)
    assert "would write docs/guide.md: living" in dry and (corpus / "docs" / "guide.md").read_bytes().startswith(b"# Guide")
    assert any(r.startswith("skip docs/records/undated.md: the proposal needs a valid class and an as_of") for r in dry)
    lb.backfill(root, cfg, apply=True)
    assert (corpus / "docs" / "guide.md").read_bytes() == b"---\r\nlibrarian:\r\n  class: living\r\n---\r\n# Guide\r\n\r\ntext\r\n"
    old = (corpus / "docs" / "records" / "old.md").read_text()
    assert old.startswith("---\ntitle: Old\nlibrarian:\n  class: record\n  as_of: \"") and old.endswith("---\n# Old\n")
    assert lb.read_front(old)[0]["title"] == "Old"
    assert [r for r in lb.backfill(root, cfg, apply=True) if not r.startswith("skip")] == []   # never rewritten


# --------------------------------------------------------------------- server

@pytest.fixture
def installed(corpus):
    shutil.copytree(CORE / "intellirig", corpus / "rig" / "tools" / "intellirig")
    tools = ["discover", "check_freshness", "rebuild", "ask", "locate", "authority", "read_doc", "conflicts"]
    corpus.configure(librarian={"enforce": True}, mcp_servers={"rig-docs": {
        "command": sys.executable, "args": ["{REPO}/rig/tools/intellirig/docs_server.py"], "tools": tools}})
    return corpus, config.load(corpus)[1]["mcp_servers"]


def session(installed):
    return mcp_stdio.Session("rig-docs", installed[0], installed[1], timeout=30)


def test_the_health_probe_passes_the_docs_server(installed):
    up, line = mcp_health.probe("rig-docs", *installed)
    assert up, line
    assert "up: 8 tools" in line and "canary ok" in line


def test_the_server_refreshes_a_stale_store_and_answers_like_the_command_line(installed):
    repo, _ = installed
    store = repo / "rig" / "records" / "doc-catalog.json"
    with session(installed) as s:
        first = json.loads(s.call("check_freshness"))
        assert first["status"] == "stale" and first["canary"]["ok"] and first["canary"]["probe"] == "docs/history/deploy-log.md"
        assert not store.exists()                         # checking never writes
        reply = s.call("ask", {"question": "how to deploy"})
        assert reply.startswith(f"[rig-docs gen={first['generation']} store=fresh refreshed=true]")
        assert reply.split("\n", 1)[1] == lb.ask(*config.load(repo), "how to deploy")
        assert store.exists() and json.loads(s.call("check_freshness"))["status"] == "fresh"
        assert "docs/deploy.md" in s.call("locate", {"text": "deploy guide"})
        assert "deploys: doc docs/deploy.md" in s.call("authority", {"topic": "release steps"})
        record = s.call("read_doc", {"path": "docs\\history\\deploy-log.md"}).split("\n")
        assert record[1] == "[record, true as of 2026-02-01: history, not current truth]" and "# Deploy log" in record
        assert json.loads(s.call("conflicts").split("\n", 1)[1]) == {"open": [], "settled": [], "rulings": []}


def test_the_server_reads_only_catalogued_documents_and_keeps_serving(installed):
    with session(installed) as s:
        for path in ("../outside.md", "rig.config.json", "rig/records/topics.json"):
            with pytest.raises(mcp_stdio.CallFailed, match="is not in the documentation corpus"):
                s.call("read_doc", {"path": path})
        with pytest.raises(mcp_stdio.CallFailed, match="ask needs a question"):
            s.call("ask", {"question": " "})
        assert "one authority per topic" in s.call("discover").lower()


def test_a_dangling_authority_breaks_the_canary_and_queries_refuse(installed):
    repo, _ = installed
    (repo / "docs" / "deploy.md").rename(repo / "docs" / "moved.md")
    with session(installed) as s:
        report = json.loads(s.call("check_freshness"))
        assert report["status"] == "broken" and report["canary"]["dangling_authorities"] == ["deploys"]
        with pytest.raises(mcp_stdio.CallFailed, match="refused: the canary is broken"):
            s.call("locate", {"text": "deploy"})


def test_a_docs_server_running_outdated_code_refuses(installed):
    repo, _ = installed
    with session(installed) as s:
        s.call("discover")
        module = repo / "rig" / "tools" / "intellirig" / "librarian.py"
        module.write_text(module.read_text() + "\n# edited while the server runs\n")
        with pytest.raises(mcp_stdio.CallFailed, match="refused: SERVER CODE OUTDATED"):
            s.call("ask", {"question": "deploys"})
        assert not (repo / "rig" / "records" / "doc-catalog.json").exists()


# ----------------------------------------------- H-28, decision 37: `rig regen` rebuilds the catalogue, last of all

def _regen(repo):
    from intellirig import join
    said = []
    shutil.copy(CORE / "hooks" / "fast-gates.txt", repo / ".githooks" / "fast-gates.txt")      # as rig init writes it
    root, cfg = load(repo)
    assert join.regen(root, cfg, said.append) == 0, said
    return said


def test_h28_a19_regen_rebuilds_the_catalogue_after_a_document_edit(corpus):
    lb.write(*load(corpus))
    p = corpus / "docs" / "deploy.md"
    p.write_text(p.read_text() + "\nOne more sentence.\n")
    assert run(corpus)[0] == 1
    said = _regen(corpus)
    assert said[-1] == "document catalogue: rebuilt; stage rig/records/doc-catalog.json"       # last of all
    assert run(corpus)[0] == 0
    assert _regen(corpus)[-1] == "document catalogue: current"


def test_h28_a19_regen_creates_no_catalogue_where_none_is_kept(corpus):
    corpus.configure(librarian={"enforce": False})
    said = _regen(corpus)
    assert not any(s.startswith("document catalogue") for s in said)
    assert not (corpus / "rig" / "records" / "doc-catalog.json").exists()
    corpus.configure(librarian={"enforce": True})                       # enforced and none yet: regen writes the first
    assert _regen(corpus)[-1].startswith("document catalogue: rebuilt") and run(corpus)[0] == 0
