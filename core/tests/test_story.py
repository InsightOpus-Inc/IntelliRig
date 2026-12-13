# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The story page: the record over time, read from what is committed."""
import json
import os
import subprocess
from pathlib import Path

from intellirig import config, rules, story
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


# ----------------------------------------------------------- a rule's life across its move (H-24)

def _rule(slug, origin, kind, extra="", body="**The rule.** Check it.\n"):
    return (f'---\nname: {slug}\ndescription: "{slug}"\ntransfer: craft\norigin: {origin}\n'
            f'enforcement: {{kind: {kind}, ref: "{"python -m x" if kind != "prose" else "prose for now"}"{extra}}}\n'
            f'trigger: ["x"]\nrelates: []\n---\n{body}')


def _commit(repo, day, message):
    """Commit everything as made on `day`, so each version of a rule has its own date."""
    stamp = f"{day}T12:00:00+00:00"
    env = {**os.environ, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
    subprocess.run(["git", "commit", "-qm", message], cwd=repo, check=True, capture_output=True, env=env)


def _seeded(repo):
    """A project whose own rules folder is rig/rules and which reads seeds in place from lab-seeds/."""
    repo.configure(plan={"enforce": True}, grammar={"adopted": "2026-03-01"},
                   seeds=[{"source": "lab", "dev": "lab-seeds"}])
    (repo / "lab-seeds" / "rules" / "craft").mkdir(parents=True)
    (repo / "lab-seeds" / "seed.json").write_text(json.dumps({"version": "1.0"}))
    (repo / "rig" / "rules" / "local" / "overlays").mkdir(parents=True)


def _learned(repo):
    d = story.collect(*config.load(repo), now="2026-04-30")
    return {r["name"]: r for r in d["rules"]}, story.summary(d)


def test_a1_a_rule_moved_to_the_seeds_keeps_its_past(project):  # noqa: F811
    _seeded(project)
    own = project / "rig" / "rules" / "local" / "moved-rule.md"
    own.write_text(_rule("moved-rule", "induced", "prose"))
    _commit(project, "2026-03-05", "learn it")
    own.unlink()                                      # moved, and rewritten past git's rename detection
    (project / "lab-seeds" / "rules" / "craft" / "moved-rule.md").write_text(
        _rule("moved-rule", "adopted", "prose", body="A different body. " * 40 + "\n"))
    (project / "rig" / "rules" / "local" / "overlays" / "moved-rule.md").write_text(
        "---\nextends: lab/moved-rule@1.0\noccurrences:\n- '2026-03-04'\n---\n\nWhy this project holds it.\n")
    _commit(project, "2026-03-20", "ship it as a seed")
    rename = subprocess.run(["git", "log", "-1", "--name-status", "-M", "--format="], cwd=project,
                            capture_output=True, text=True).stdout
    assert "R" not in [ln[:1] for ln in rename.splitlines()], rename     # git sees a delete and an add
    rules, text = _learned(project)
    r = rules["moved-rule"]
    assert r["learned"] and r["origin"] == "induced" and r["written"] == "2026-03-05", r
    assert r["promoted"] is None
    assert "1 rule(s) written here, 0 turned into a check" in text, text


def test_a2_a_check_counts_from_the_first_day_a_rule_is_held_by_one(project):  # noqa: F811
    _seeded(project)
    local = project / "rig" / "rules" / "local"
    (local / "born-a-check.md").write_text(_rule("born-a-check", "induced", "gate"))
    (local / "planned-rule.md").write_text(_rule("planned-rule", "induced", "prose", ", planned: D-1.0-9"))
    (local / "decided-rule.md").write_text(_rule("decided-rule", "induced", "prose", ', decided: "owner, 2026-03-02"'))
    (project / "lab-seeds" / "rules" / "craft" / "promoted-in-overlay.md").write_text(
        _rule("promoted-in-overlay", "induced", "prose"))
    (project / "lab-seeds" / "rules" / "craft" / "adopted-rule.md").write_text(_rule("adopted-rule", "adopted", "prose"))
    (local / "overlays" / "adopted-rule.md").write_text(
        "---\nextends: lab/adopted-rule@1.0\noccurrences:\n- '2026-03-03'\n---\n\nStruck here.\n")
    _commit(project, "2026-03-06", "rules")
    (local / "overlays" / "promoted-in-overlay.md").write_text(
        "---\nextends: lab/promoted-in-overlay@1.0\nenforcement:\n  kind: test\n  ref: tests/test_x.py\n---\n\nHeld here.\n")
    _commit(project, "2026-03-12", "promote in the overlay")
    rules, _ = _learned(project)
    assert rules["born-a-check"]["promoted"] == rules["born-a-check"]["written"] == "2026-03-06"
    assert rules["promoted-in-overlay"]["promoted"] == "2026-03-12"
    assert rules["planned-rule"]["learned"] and rules["planned-rule"]["promoted"] is None
    assert rules["decided-rule"]["learned"] and rules["decided-rule"]["promoted"] is None
    assert not rules["adopted-rule"]["learned"] and rules["adopted-rule"]["strikes"] == ["2026-03-03"]


def test_a3_the_story_here_counts_what_the_history_holds():
    """This repository: the summary equals a count of the same history done here, independently of `collect`."""
    root, cfg = config.load(Path(__file__).resolve().parents[2])
    d = story.collect(root, cfg)

    def git(*a):
        return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", stdin=subprocess.DEVNULL).stdout

    written = checked = 0
    for r in d["rules"]:
        # Any file of this name anywhere under a rules folder: the project's own, the seeds', an overlay.
        spec = [f":(glob){cfg['paths']['rules']}/**/{r['name']}.md", f":(glob)**/rules/**/{r['name']}.md"]
        versions = []
        sha = stamp = None
        for line in git("log", "--format=@%H %ct", "--name-only", "--", *spec).splitlines():
            if line.startswith("@"):
                sha, stamp = line[1:].split()
            elif line.strip():
                try:
                    versions.append((int(stamp), rules.parse(git("show", f"{sha}:{line.strip()}"), line)[0]))
                except rules.RuleError:
                    pass
        versions.sort(key=lambda v: v[0])
        first_origin = next((str(m["origin"]) for _, m in versions if m.get("origin")), r["origin"])
        if first_origin == "adopted":
            continue
        written += 1
        checked += any(str((m.get("enforcement") or {}).get("kind") or "prose") != "prose" for _, m in versions)
    assert f"{written} rule(s) written here, {checked} turned into a check" in story.summary(d), (written, checked)
