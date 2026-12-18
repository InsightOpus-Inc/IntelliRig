# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The templates teach formats the tools accept."""
from pathlib import Path

import pytest

from intellirig import config as rig_config, rules as rig_rules
from intellirig.causal_grammar import ANNOT_BLOCK, Grammar

TEMPLATES = Path(__file__).resolve().parents[2] / "seeds" / "templates"
G = rig_config.DEFAULTS["grammar"]


def test_every_template_is_listed_in_the_guide():
    guide = (TEMPLATES / "README.md").read_text(encoding="utf-8")
    for p in TEMPLATES.glob("*.md"):
        assert p.name == "README.md" or f"]({p.name})" in guide, f"{p.name} is not in templates/README.md"


def test_the_log_entry_examples_are_ones_the_grammar_accepts():
    text, grammar = (TEMPLATES / "log-entry.md").read_text(encoding="utf-8"), Grammar(G)
    worked = [m.group(0) for m in ANNOT_BLOCK.finditer(text) if "<" not in m.group(0)]
    assert len(worked) >= 2
    for raw in worked:
        assert grammar.parse_annotation(raw)["cause"] in G["cause_classes"], raw
    declared = [d for d in grammar.parse_deferrals(text) if "<" not in d["id"]]
    assert [d["id"] for d in declared] == ["D-export-2"]
    assert declared[0]["kind"] in G["blocked_internal"] and declared[0]["cat"] in G["defer_cats"]


def test_the_rule_template_becomes_a_well_formed_rule_once_filled():
    """H-28, row A13: the template offers exactly the values the parser takes for `transfer`, and a rule written
    from it with each of them is well formed."""
    import re
    text = (TEMPLATES / "rule.md").read_text(encoding="utf-8")
    offered = re.search(r"^transfer: <([^>]+)>$", text, re.M)
    assert offered and tuple(v.strip() for v in offered.group(1).split("|")) == rig_rules.TRANSFER
    for value in rig_rules.TRANSFER:
        filled = (text.replace(offered.group(0), f"transfer: {value}")
                  .replace("[<the date of the failure this rule was compiled from>]", "[2026-03-15]")
                  .replace("<the-rule-as-a-short-phrase>", "a-rule"))
        meta, _ = rig_rules.parse(filled)
        assert rig_rules.check("a-rule", meta) == [], value
    assert "`contained` (a failure found by deliberately probing the gates)" in text


@pytest.mark.parametrize("kind", ["auto", "local", "probe", "manual", "manual-post-release", "prod"])
def test_the_test_case_guide_covers_every_kind_the_table_accepts(kind):
    from intellirig import acceptance_table
    assert kind in acceptance_table.KINDS
    assert f"`{kind}`" in (TEMPLATES / "test-cases.md").read_text(encoding="utf-8")


def test_the_runbook_carries_the_parts_a_release_needs():
    text = (TEMPLATES / "runbook.md").read_text(encoding="utf-8")
    for part in ("## What ships", "## Before you start", "## Order of steps", "**Stop conditions.**",
                 "## Checks after release", "## Rollback", "What rollback does not undo"):
        assert part in text


def test_no_template_has_a_placeholder_a_markdown_preview_would_read_as_html():
    """`<title in a phrase>` is an HTML title tag to a renderer: it swallowed the rest of the plan template.
    Outside code, a placeholder's bracket is escaped."""
    import re
    span = re.compile(r"(`+)(?:(?!\1).)+?\1", re.S)
    for p in TEMPLATES.glob("*.md"):
        text = p.read_text(encoding="utf-8")
        body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)             # metadata is not rendered as markdown
        body = re.sub(r"^\s*(?:>\s*)*(```|~~~).*?^\s*(?:>\s*)*\1", "", body, flags=re.S | re.M)
        body = span.sub("", body)
        bare = re.findall(r"(?<!\\)<[A-Za-z][^>\n]*>?", body)
        assert bare == [], f"{p.name}: {bare[:3]} would be read as HTML; write \\< outside code"
