# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The story page: the record over time, read from what is committed."""
import json

from intellirig import config, story
from test_plan_gate import plan_text, project  # noqa: F401

LOG = """# Change log

- **2026-03-10** Phase 1.1: second change
  **Trigger:** [cause:incident pattern:a-local-rule resolves:D-1.0-1 files:src/app.py] it happened again

- **2026-03-02** Phase 1.0: first change
  **Trigger:** [cause:planned files:src/app.py] the first unit
  **Deferred:** [D-1.0-1 blocked_by:owner cat:fix_visual files:src/app.py] tidy the parser
  **Deferred:** [D-1.0-2 blocked_by:owner cat:fix_visual files:src/app.py] split the module
"""
RULE = """---
name: a-local-rule
description: "Check the thing"
transfer: craft
origin: induced
enforcement: {kind: prose, ref: "prose until a check exists"}
trigger: ["x"]
relates: []
occurrences: ["2026-03-02", "2026-03-10"]
---
**The rule.** Check it.
"""


def build(project):  # noqa: F811
    (project / "docs" / "history").mkdir(parents=True, exist_ok=True)
    (project / "docs" / "history" / "change-log.md").write_text(LOG)
    (project / "rig" / "rules" / "local").mkdir(parents=True)
    (project / "rig" / "rules" / "local" / "a-local-rule.md").write_text(RULE)
    project.write_plan(plan_text())
    project.configure(plan={"enforce": True}, grammar={"adopted": "2026-03-01"})
    project.git("add", "-A")
    project.git("commit", "-qm", "work")
    return story.collect(*config.load(project), now="2026-03-20")


def test_the_record_is_read_into_dated_facts(project):  # noqa: F811
    d = build(project)
    assert (d["first"], d["last"], d["example"]) == ("2026-03-02", "2026-03-20", False)
    assert [e["title"] for e in d["entries"]] == ["Phase 1.0: first change", "Phase 1.1: second change"]
    by = {x["id"]: x for x in d["deferrals"]}
    assert (by["D-1.0-1"]["settled"], by["D-1.0-1"]["cat"], by["D-1.0-1"]["what"]) == ("2026-03-10", "fix_visual", "tidy the parser")
    assert by["D-1.0-2"]["settled"] is None                                   # still owed
    (rule,) = [r for r in d["rules"] if r["learned"]]
    assert rule["strikes"] == ["2026-03-02", "2026-03-10"] and rule["kind"] == "prose" and rule["promoted"] is None
    assert rule["written"] and "src/app.py" in d["files"]
    assert d["units"] == []                                                    # nothing scored: an empty list, not zeros
    assert any(r["kind"] == "approved" for r in d["rulings"])


def test_a_rule_that_stopped_being_prose_has_the_day_it_was_promoted(project):  # noqa: F811
    build(project)
    path = project / "rig" / "rules" / "local" / "a-local-rule.md"
    path.write_text(RULE.replace('kind: prose, ref: "prose until a check exists"', 'kind: gate, ref: "python -m x"'))
    project.git("add", "-A")
    project.git("commit", "-qm", "promote")
    (rule,) = [r for r in story.collect(*config.load(project))["rules"] if r["learned"]]
    assert rule["kind"] == "gate" and rule["promoted"] == rule["written"] is not None


def test_the_page_carries_its_data_and_the_summary_names_the_debt_by_category(project):  # noqa: F811
    d = build(project)
    page = story.render(d)
    assert page.startswith("<!doctype html>") and "__DATA__" not in page and "What is owed" in page
    assert json.dumps("tidy the parser") in page and "</script>" in page
    text = story.summary(d)
    assert "1 rule(s) written here, 0 turned into a check" in text and "1 open of 2 deferral(s): fix_visual 1" in text
    assert "(none scored yet)" in text


def test_the_example_is_labelled_invented_and_is_the_same_every_time():
    a, b = story.example(), story.example()
    assert a == b and a["example"] is True and a["project"] == "an invented example"
    assert "This is an invented example, not a real project" in story.render(a)
    assert any(r["promoted"] for r in a["rules"]) and any(x["settled"] is None for x in a["deferrals"])
