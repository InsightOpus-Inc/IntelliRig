# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import copy

import pytest

from intellirig import config
from intellirig.causal_grammar import Grammar


def grammar(**over):
    g = copy.deepcopy(config.DEFAULTS["grammar"])
    g.update({"adopted": "2026-01-01", **over})
    return Grammar(g)


def test_annotation_parses_every_token():
    ann = grammar().parse_annotation(
        "**Trigger:** [cause:incident from:D-12-1,D-12-2 resolves:D-11-3 "
        "pattern:fallback-defeats-null files:src/a.py,src/b.py] prose")
    assert ann["cause"] == "incident"
    assert ann["from"] == ["D-12-1", "D-12-2"]
    assert ann["resolves"] == ["D-11-3"]
    assert ann["pattern"] == ["fallback-defeats-null"]
    assert ann["files"] == ["src/a.py", "src/b.py"]


def test_a_markdown_link_is_not_an_annotation():
    assert grammar().parse_annotation("see [the cause](docs/cause.md)") is None


@pytest.mark.parametrize("text,expected", [
    ("[D-12-1]", "D-12-1"),
    ("[D-20260811a-2]", "D-20260811a-2"),
    ("[D-H-3-5 blocked_by:owner]", "D-H-3-5"),          # a hyphen inside the slug
    ("[D-10.57.2-8 blocked_by:soak=7d]", "D-10.57.2-8"),
])
def test_deferral_ids_accept_the_full_slug_grammar(text, expected):
    assert Grammar.parse_deferrals(text)[0]["id"] == expected


def test_deferral_tokens_in_any_order():
    d = Grammar.parse_deferrals("[D-12-1 files:a.py,b.py cat:fix_tested blocked_by:vendor=acme]")[0]
    assert (d["kind"], d["ref"], d["cat"], d["files"]) == ("vendor", "acme", "fix_tested", ["a.py", "b.py"])


def test_a_bracket_quoting_an_id_with_other_keys_stays_prose():
    assert Grammar.parse_deferrals("as [D-12-1 resolves:D-12-1] said") == []


def test_closed_vocabularies():
    g = grammar()
    assert "unknown blocked_by kind" in g.check_deferral({"id": "D-1-1", "kind": "mood", "ref": None})[0]
    assert "needs a reference" in g.check_deferral({"id": "D-1-1", "kind": "flag", "ref": None})[0]
    assert "day count" in g.check_deferral({"id": "D-1-1", "kind": "soak", "ref": "soon"})[0]
    assert "unknown cat" in g.check_deferral({"id": "D-1-1", "kind": "owner", "ref": None, "cat": "x"})[0]
    assert g.check_deferral({"id": "D-1-1", "kind": "soak", "ref": "7d", "cat": "ops"}) == []


def test_vocabulary_comes_from_config():
    g = grammar(blocked_internal=["flag", "soak", "traffic", "recurrence", "maintainer"])
    assert g.check_deferral({"id": "D-1-1", "kind": "maintainer", "ref": None}) == []
    assert g.check_deferral({"id": "D-1-1", "kind": "owner", "ref": None})
    assert g.blocked_scope["vendor"] == "external" and g.blocked_scope["maintainer"] == "internal"


def test_entry_before_adoption_is_legacy():
    assert grammar().check_entry("2025-12-31", "no annotation at all", set(), set()) == []


def test_entry_needs_a_cause_once_adopted():
    g = grammar()
    assert "no [cause:" in g.check_entry("2026-02-01", "plain prose", set(), set())[0]
    assert "unknown cause class" in g.check_entry("2026-02-01", "[cause:vibes] x", set(), set())[0]
    assert g.check_entry("2026-02-01", "[cause:planned] x", set(), set()) == []


def test_not_adopted_means_nothing_is_required():
    g = grammar(adopted=None)
    assert g.check_entry("2026-02-01", "plain prose", set(), set()) == []


def test_deferred_block_must_carry_ids_and_tags(tmp_path):
    g = grammar()
    entry = "[cause:planned] x\n**Deferred:** tidy up later"
    assert "carries no [D-" in " ".join(g.check_entry("2026-02-01", entry, set(), set()))
    entry = "[cause:planned] x\n**Deferred:** [D-3-1] tidy up later"
    problems = " ".join(g.check_entry("2026-02-01", entry, set(), set()))
    assert "no blocked_by:" in problems and "no cat:" in problems
    entry = "[cause:planned] x\n**Deferred:** [D-3-1 blocked_by:owner cat:fix_tested] tidy"
    assert "names no files:" in " ".join(g.check_entry("2026-02-01", entry, set(), set()))
    entry = "[cause:planned] x\n**Deferred:** [D-3-1 blocked_by:owner cat:fix_tested files:gone.py] tidy"
    assert "gone.py does not exist" in " ".join(g.check_entry("2026-02-01", entry, set(), set(), tmp_path))
    (tmp_path / "gone.py").write_text("")
    assert g.check_entry("2026-02-01", entry, set(), set(), tmp_path) == []


def test_references_must_resolve():
    g = grammar()
    entry = "[cause:incident from:D-1-1 resolves:D-1-2 pattern:known,unknown] x"
    problems = g.check_entry("2026-02-01", entry, {"D-1-1"}, {"known"})
    assert problems == ["resolves:D-1-2 does not resolve to any declared deferral ID",
                        "pattern:unknown matches no rule"]


def test_required_token_from_its_own_date(tmp_path):
    g = grammar(required_tokens={"audit": "2026-03-01"})
    assert g.check_entry("2026-02-01", "[cause:planned] x", set(), set()) == []
    assert "no audit: token" in g.check_entry("2026-03-01", "[cause:planned] x", set(), set())[0]
    assert g.check_entry("2026-03-01", "[cause:planned audit:waived] x", set(), set()) == []
    missing = g.check_entry("2026-03-01", "[cause:planned audit:docs/a.md] x", set(), set(), tmp_path)
    assert missing == ["audit:docs/a.md does not exist in the repo"]


# ---------------------------------------------------------- the roadmap ledger

def test_an_idea_is_not_a_debt_and_the_two_ledgers_do_not_mix():
    from intellirig import config
    from intellirig.causal_grammar import Grammar
    g = Grammar({**config.DEFAULTS["grammar"], "adopted": "2026-01-01"})
    entry = ("- **2026-03-01** X\n  **Trigger:** [cause:planned] x\n  **Roadmap:** [R-ui-1] a dark theme; [R-ui-2] keyboard shortcuts\n"
             "  **Deferred:** [D-1-1 blocked_by:owner cat:ops] rotate the key\n")
    assert g.parse_roadmap(entry) == ["R-ui-1", "R-ui-2"] and g.parse_defer_ids(entry) == ["D-1-1"]
    assert g.check_entry("2026-03-01", entry, set(), set()) == []
    mixed = entry.replace("[D-1-1 blocked_by:owner cat:ops] rotate the key", "[D-1-1 blocked_by:owner cat:ops] x; [R-ui-3] an idea")
    assert any("an idea is not a debt" in p for p in g.check_entry("2026-03-01", mixed, set(), set()))
    wrong = "- **2026-03-01** X\n  **Trigger:** [cause:planned] x\n  **Roadmap:** [D-1-1 blocked_by:owner cat:ops] really a debt\n"
    assert any("a debt is scheduled and scored" in p for p in g.check_entry("2026-03-01", wrong, set(), set()))
    assert g.parse_roadmap("no block here [R-x-1]") == []
