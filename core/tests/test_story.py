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


def test_h40_a6_the_story_reads_a_rules_strikes_as_days_and_leaves_out_what_is_no_date(project):  # noqa: F811
    """H-40 A6. The story reads the working tree, where a rule the check has not seen can sit: an outside report's
    case, a rule whose strikes are mappings, was drawn with strikes that read `{'date': '`. A YAML date, a quoted
    date and a timestamp are one day each, in `occurrences` and in `refused`."""
    build(project)
    path = project / "rig" / "rules" / "local" / "a-local-rule.md"
    assert RULE.count('occurrences: ["2026-03-02", "2026-03-10"]') == 1
    path.write_text(RULE.replace(
        'occurrences: ["2026-03-02", "2026-03-10"]',
        'occurrences: [2026-03-02, "2026-03-10", 2026-03-12T09:00:00Z, {date: "2026-03-14", note: "a mapping"}]\n'
        'refused: [2026-03-12T09:00:00Z, {date: "2026-03-14"}]'))
    d = story.collect(*config.load(project), now="2026-03-20")
    (rule,) = [r for r in d["rules"] if r["name"] == "a-local-rule"]
    assert rule["strikes"] == ["2026-03-02", "2026-03-10", "2026-03-12"] and rule["refused"] == ["2026-03-12"]
    assert "{'date'" not in story.render(d) and "2026-03-14" not in json.dumps(d["rules"])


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


def _checked(repo):
    """Three rules written on 2026-03-05 and turned into a check on 2026-03-10. After the check: `quiet-rule` has
    no strike; `refused-rule` has one, which its check refused; `through-rule` has one that got through."""
    _seeded(repo)
    local = repo / "rig" / "rules" / "local"
    strikes = {"quiet-rule": "", "refused-rule": 'occurrences: ["2026-03-04", "2026-03-16"]\nrefused: ["2026-03-16"]\n',
               "through-rule": 'occurrences: ["2026-03-04", "2026-03-16"]\n'}
    for slug in strikes:
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "prose"))
    _commit(repo, "2026-03-05", "three rules")
    for slug in strikes:
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "hook"))
    _commit(repo, "2026-03-10", "each becomes a check")
    for slug, more in strikes.items():
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "hook").replace("relates: []\n", "relates: []\n" + more))
    return local


def test_h28_a15_a_rules_last_step_tells_a_refused_attempt_from_a_mistake_that_got_through(project):  # noqa: F811
    _checked(project)
    _commit(project, "2026-03-16", "one refused, one got through")
    d = story.collect(*config.load(project), now="2026-03-20")
    by = {r["name"]: r for r in d["rules"]}
    assert {n: story.since_text(r, d["generated"]) for n, r in by.items()} == {
        "quiet-rule": "10 days without a repeat",
        "refused-rule": "Tried 1 time since: refused each time",
        "through-rule": "Happened again after the check"}
    assert by["refused-rule"]["refused"] == ["2026-03-16"] and by["through-rule"]["refused"] == []
    assert story.refused_marks(by["refused-rule"]["strikes"], by["refused-rule"]["refused"]) == [False, True]
    assert [s["kind"] for s in by["refused-rule"]["since"]] == ["quiet", "refused"]
    assert story.since_text(by["refused-rule"], "2026-03-15") == "5 days without a repeat"     # the day before it
    text = story.summary(d)                                             # the text summary says the same
    assert "quiet-rule: a check since 2026-03-10. Since then: 10 days without a repeat" in text
    assert "refused-rule: a check since 2026-03-10. Since then: Tried 1 time since: refused each time" in text
    assert "through-rule: a check since 2026-03-10. Since then: Happened again after the check" in text
    page = story.render(d)                                              # the page words nothing of its own
    assert "D.words.refused_strike" in page and "Happened again after the check\"" in page
    assert "without a repeat\"):step" not in page and json.dumps(story.WORDS["refused_strike"]) in page
    # A refused attempt is not counted when the next real occurrence is numbered ("Third time it happened").
    assert "nth[happened]+\" time it happened\"" in page and "[i]+\" time it happened\"" not in page


def test_h28_a15_a_second_refusal_is_counted_and_one_that_gets_through_ends_the_count():
    assert story.since_check(["2026-03-04"], [], None) == []                                   # no check: no last step
    steps = story.since_check(["2026-03-04", "2026-03-12", "2026-03-14", "2026-03-18", "2026-03-19"],
                              ["2026-03-12", "2026-03-14", "2026-03-19"], "2026-03-10")
    assert [(s["from"], s["kind"]) for s in steps] == [("2026-03-10", "quiet"), ("2026-03-12", "refused"),
                                                       ("2026-03-14", "refused"), ("2026-03-18", "again")]
    assert steps[2]["text"] == "Tried 2 times since: refused each time"
    assert story.since_check(["2026-03-10"], [], "2026-03-10")[-1]["kind"] == "quiet"          # the day of the check


def test_h28_a16_a_rules_row_carries_the_refusals_the_sessions_ledger_counts_since_its_check(project):  # noqa: F811
    _checked(project)
    line = {"from": "2026-03-01T00:00:00Z", "to": "2026-03-08T00:00:00Z", "parent": "x", "agent": "a",
            "agent_version": "1", "models": {}, "model_source": "transcript", "calls": 3, "asks": 0, "gate_failures": 0,
            "refusals": {"refused-rule": 5}}                             # a session that ended before the check
    later = {**line, "from": "2026-03-11T00:00:00Z", "to": "2026-03-16T09:00:00Z",
             "refusals": {"refused-rule": 4, "(none)": 2}}
    last = {**later, "to": "2026-03-17T09:00:00Z", "refusals": {"refused-rule": 2, "another-rule": 9}}
    ledger = project / config.load(project)[1]["paths"]["sessions"]
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text("".join(json.dumps(x) + "\n" for x in (line, later, last)))
    _commit(project, "2026-03-17", "the ledger")
    d = story.collect(*config.load(project), now="2026-03-20")
    by = {r["name"]: r for r in d["rules"]}
    assert by["refused-rule"]["ledger_refusals"] == 6 and by["quiet-rule"]["ledger_refusals"] == 0
    assert "The session guard refused under this rule 6 times in the sessions recorded since its check" in story.summary(d)


# ------------------------------------------- a rule's refused attempts are one step (H-29, section A)

def test_h29_a1_the_attempts_a_check_refused_are_listed_by_day_and_only_after_the_check():
    after = story.attempts_after_check
    assert after(["2026-03-04", "2026-03-12"], ["2026-03-12"], None) == []                     # no check
    assert after(["2026-03-04", "2026-03-08"], ["2026-03-08"], "2026-03-10") == []             # before the check only
    assert after(["2026-03-04", "2026-03-10"], ["2026-03-10"], "2026-03-10") == []             # the day of the check
    three = ["2026-03-12", "2026-03-14", "2026-03-19"]
    assert after(["2026-03-04", *three], three, "2026-03-10") == three
    # Two refused, one that got through, then one more refused: the one after it is among them.
    assert after(["2026-03-04", "2026-03-12", "2026-03-14", "2026-03-18", "2026-03-19"], three, "2026-03-10") == three
    # A day with two strikes of which the check refused one is one attempt, not two.
    assert after(["2026-03-12", "2026-03-12"], ["2026-03-12"], "2026-03-10") == ["2026-03-12"]


def _folded(repo):
    """Four rules written on 2026-03-05 and turned into a check on 2026-03-10. After the check: `quiet-rule` has no
    strike; `once-rule` one attempt, refused; `thrice-rule` three, each refused; `through-rule` two refused and one
    that got through between them."""
    _seeded(repo)
    local = repo / "rig" / "rules" / "local"
    strikes = {"quiet-rule": "",
               "once-rule": 'occurrences: ["2026-03-04", "2026-03-16"]\nrefused: ["2026-03-16"]\n',
               "thrice-rule": 'occurrences: ["2026-03-04", "2026-03-12", "2026-03-14", "2026-03-19"]\n'
                              'refused: ["2026-03-12", "2026-03-14", "2026-03-19"]\n',
               "through-rule": 'occurrences: ["2026-03-04", "2026-03-12", "2026-03-15", "2026-03-18"]\n'
                               'refused: ["2026-03-12", "2026-03-18"]\n'}
    for slug in strikes:
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "prose"))
    _commit(repo, "2026-03-05", "four rules")
    for slug in strikes:
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "hook"))
    _commit(repo, "2026-03-10", "each becomes a check")
    for slug, more in strikes.items():
        (local / f"{slug}.md").write_text(_rule(slug, "induced", "hook").replace("relates: []\n", "relates: []\n" + more))
    _commit(repo, "2026-03-19", "what happened since")
    return story.collect(*config.load(repo), now="2026-03-20")


def test_h29_a2_a_rules_row_carries_its_attempts_and_the_summary_gives_their_dates(project):  # noqa: F811
    d = _folded(project)
    by = {r["name"]: r for r in d["rules"]}
    assert {n: r["attempts"] for n, r in by.items()} == {
        "quiet-rule": [], "once-rule": ["2026-03-16"], "thrice-rule": ["2026-03-12", "2026-03-14", "2026-03-19"],
        "through-rule": ["2026-03-12", "2026-03-18"]}
    lines = {ln.strip().split(":")[0]: ln for ln in story.summary(d).splitlines() if "a check since" in ln}
    assert lines["quiet-rule"].endswith("Since then: 10 days without a repeat")                # as before
    assert lines["once-rule"].endswith("Tried 1 time since: refused each time (2026-03-16)")
    assert lines["thrice-rule"].endswith("Tried 3 times since: refused each time (2026-03-12 to 2026-03-19)")
    assert lines["through-rule"].endswith(
        "Happened again after the check; the check refused 2 attempts (2026-03-12 to 2026-03-18)")
    # As of a day between the attempts, only the ones made by then are told.
    assert story.attempts_text(by["thrice-rule"], "2026-03-13") == " (2026-03-12)"
    assert story.attempts_text(by["through-rule"], "2026-03-16") == "; the check refused 1 attempt (2026-03-12)"
    assert story.attempts_text(by["quiet-rule"], "2026-03-20") == ""
    assert all(r["attempts"] == [] for r in story.example()["rules"])          # the example refuses nothing


def test_h29_a3_the_page_draws_the_attempts_as_one_step_in_words_decided_in_story_py(project):  # noqa: F811
    page = story.render(_folded(project))
    assert "D.words.attempts" in page and "D.words.every_date" in page
    for word in ("attempts", "every_date"):                             # the page words nothing of its own
        assert json.dumps(story.WORDS[word]) in page
    assert page.count("The check refused") == 1 and page.count("Every date") == 1            # once each: in the data
    # A strike that is among the row's attempts gets no step: it is taken off the list and nothing is drawn.
    assert "const j=fold.indexOf(x);if(j>=0){fold.splice(j,1);return}" in page
    assert "fold=(r.attempts||[]).slice()" in page and "att=(r.attempts||[]).filter(on)" in page
    # One step for them where a mistake also got through, at the first attempt's date; else the last step tells them.
    assert 'if(sn&&sn.kind==="again"&&att.length)ev.push({d:att[0],o:3,' in page
    assert 'sn.kind==="refused"?step("check","Since then",E(sn.text)+' in page
    assert "a.length>2?`<details>" in page                              # the disclosure only past two attempts
    # A strike its check refused on the check's day is still the one step it was.
    assert 'ev.push({d:x,o:0,h:step("check",nice(x),E(D.words.refused_strike))})' in page


def test_h39_a5_a_bar_and_a_mark_of_the_model_chart_stay_between_the_plots_two_edges(project):  # noqa: F811
    """H-39 A5, decision 9: a day's bar is as wide as a day and centred on its day, so the last day's bar reached
    half a day past the plot and over the model's name, which starts there. The script cuts each bar and each mark
    at the plot's edges. This holds the script's sentences, as the page's other tests do; nothing here draws it."""
    page = story.render(_folded(project))
    assert "const cut=(a,b)=>{const l=Math.max(L,a),r=Math.min(L+pw,b);return [l,Math.max(0,r-l)]};" in page
    assert "const [bx,bwd]=cut(x(i)-bw/2,x(i)+bw/2);" in page                 # a bar: still centred on its day
    assert '<rect class="band" x="${bx}" y="${y+2}" width="${bwd}"' in page
    assert "const [mx,mw]=cut(x(i)-1,x(i)+1);" in page                         # a release's or a rule change's mark
    assert '<rect x="${mx}" y="${y+2}" width="${mw}"' in page
    assert 'x="${x(i)-bw/2}"' not in page and 'x="${x(i)-1}"' not in page      # none drawn from an uncut edge
    assert '<text x="${L+pw+10}"' in page                                      # the label column is where it was


# ------------------------------------------- the prompt at a new plan, as the ledger counts it (H-29, decision 23)

def test_h29_a16_the_prompts_at_a_new_plan_are_counted_by_day_and_told_in_one_sentence(project):  # noqa: F811
    _checked(project)
    line = {"from": "2026-03-01T00:00:00Z", "to": "2026-03-08T00:00:00Z", "parent": "x", "agent": "a",
            "agent_version": "1", "models": {}, "model_source": "transcript", "calls": 3, "asks": 0, "gate_failures": 0,
            "refusals": {}}                                              # a line with no prompt
    ledger = project / config.load(project)[1]["paths"]["sessions"]
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(json.dumps(line) + "\n")
    _commit(project, "2026-03-08", "a ledger with no prompt")
    d = story.collect(*config.load(project), now="2026-03-20")
    assert d["boundary"] == [] and story.boundary_text(d) == ""
    assert "went to write the next plan" not in story.summary(d)        # no sentence when the count is zero

    asked = {**line, "from": "2026-03-11T00:00:00Z", "to": "2026-03-16T09:00:00Z", "asks": 2,
             "boundary": {"asked": 2, "written": 1}}
    later = {**asked, "to": "2026-03-17T09:00:00Z", "asks": 1, "boundary": {"asked": 1, "written": 0}}
    broken = {**asked, "to": "2026-03-17T10:00:00Z", "boundary": {"asked": "many", "written": 1}}    # not two counts
    ledger.write_text("".join(json.dumps(x) + "\n" for x in (line, asked, later, broken)))
    _commit(project, "2026-03-17", "the ledger")
    d = story.collect(*config.load(project), now="2026-03-20")
    assert d["boundary"] == [{"date": "2026-03-16", "asked": 2, "written": 1},
                             {"date": "2026-03-17", "asked": 1, "written": 0}]
    sentence = ("A session that had already closed a unit went to write the next plan 3 times, and the person was "
                "asked each time; 1 written in that session")
    assert story.boundary_text(d) == sentence == story.WORDS["boundary"].format(n="3 times", m=1)
    assert f"  sessions    {sentence}" in story.summary(d).splitlines()
    assert story.WORDS["boundary"].format(n="1 time", m=0) == story.boundary_text({"boundary": d["boundary"][1:]})
    page = story.render(d)
    assert json.dumps(story.WORDS["boundary"]) in page and page.count("went to write the next plan") == 1
    # The page words nothing of its own: it fills `D.words.boundary` with the counts up to the day shown, and says
    # nothing when that count is zero.
    assert 'const asked=(D.boundary||[]).filter(b=>on(b.date));' in page
    assert 'if(askedN)say.push(E(D.words.boundary.replace("{n}",pl(askedN,"time"))' in page
    assert story.example()["boundary"] == [] and "boundary" in story.example()["words"]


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
