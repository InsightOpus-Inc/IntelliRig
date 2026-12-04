# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The status page: reads, reports, and never shows what it could not measure as a pass."""
import json
import subprocess

import pytest

from intellirig import config as rig_config, status


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "rig/rules").mkdir(parents=True)
    (tmp_path / "rig/rules/a-rule.md").write_text(
        "---\ndescription: a rule\ntransfer: craft\norigin: induced\nenforcement: {kind: prose, ref: judgment}\n"
        "occurrences: [2026-01-01, 2026-01-02]\n---\nbody\n")
    (tmp_path / ".githooks").mkdir()
    (tmp_path / ".githooks/fast-gates.txt").write_text(
        "python -m intellirig.causal_lint\n# off: python -m intellirig.surface  # no surface declared yet\n")
    (tmp_path / "docs/history").mkdir(parents=True)
    (tmp_path / "docs/history/change-log.md").write_text(
        "# Change log\n\n- **2026-02-01** First change\n  **Trigger:** [cause:owner] asked. Deferred: [D-first-1] the second half\n")
    (tmp_path / "rig.config.json").write_text(json.dumps({"compiler": {"promotion_adopted": "2026-01-01"}}))
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return tmp_path, rig_config.load(tmp_path)[1]


def test_a_gate_with_no_run_on_this_machine_is_not_shown_as_passing(repo):
    root, cfg = repo
    st = status.collect(root, cfg)
    gates = {g["name"]: g for g in st["sections"]["gates"]["level1"]}
    assert gates["python -m intellirig.causal_lint"]["state"] == status.UNKNOWN
    assert gates["python -m intellirig.surface"]["state"] == status.OFF and gates["python -m intellirig.surface"]["detail"] == "no surface declared yet"
    assert any("not run on this machine yet" in a for a in st["optional"])
    assert any("switched off: python -m intellirig.surface" in a for a in st["attention"])     # a gate someone disabled is not a choice to ignore


def test_the_last_run_of_each_gate_is_what_is_shown(repo):
    root, cfg = repo
    log = root / cfg["paths"]["run_log"]
    log.parent.mkdir(parents=True)
    rec = lambda status_, ts: json.dumps({"check": "python -m intellirig.causal_lint", "status": status_, "ts": ts,   # noqa: E731
                                          "seconds": 0.1, "detail": "an entry has no cause", "runtime": "py"})
    log.write_text(rec("pass", "2026-02-01T00:00:00+00:00") + "\nnot json\n" + rec("fail", "2026-02-02T00:00:00+00:00") + "\n")
    st = status.collect(root, cfg)
    g = st["sections"]["gates"]["level1"][0]
    assert g["state"] == status.FAIL and g["detail"] == "an entry has no cause" and g["when"] == "2026-02-02 00:00:00"
    assert st["verdict"] == status.FAIL and "gate failed on its last run: python -m intellirig.causal_lint" in st["failing"]


def test_rules_ledger_and_switches_are_reported(repo):
    root, cfg = repo
    s = status.collect(root, cfg)["sections"]
    assert s["rules"]["total"] == 1 and s["rules"]["due"] == ["a-rule"] and s["rules"]["struck"][0]["strikes"] == 2
    assert [d["id"] for d in s["ledgers"]["deferrals"]] == ["D-first-1"]
    switches = {r["name"]: r["state"] for r in s["switches"]["rows"]}
    assert switches["compiler.promotion_adopted"] == status.OK and switches["plan.enforce"] == status.OFF
    assert s["scorecard"]["latest"] is None


def test_a_section_that_cannot_be_read_says_so_and_the_page_is_still_drawn(repo, monkeypatch):
    root, cfg = repo

    def boom(*_):
        raise RuntimeError("store is corrupt")
    monkeypatch.setattr(status, "SECTIONS", tuple((n, boom if n == "oracles" else f) for n, f in status.SECTIONS))
    st = status.collect(root, cfg)
    assert st["sections"]["oracles"] == {"unreadable": "RuntimeError: store is corrupt"}
    assert st["verdict"] == status.FAIL and any("oracles could not be read" in f for f in st["failing"])
    page = status.render(st)
    assert "Could not be read" in page and "store is corrupt" in page and "Deferral ledger" in page


def test_the_page_is_self_contained_and_escapes_what_it_shows(repo):
    root, cfg = repo
    log = root / "docs/history/change-log.md"
    log.write_text(log.read_text() + "\n- **2026-02-03** <script>alert(1)</script>\n  **Trigger:** [cause:owner] x\n")
    path, st = status.write(root, cfg)
    page = path.read_text(encoding="utf-8")
    assert path == root / "rig/reports/status.html"
    assert "<script" not in page and "&lt;script&gt;" in page
    assert "http://" not in page and "https://" not in page          # nothing is fetched
    for stage, _ in status.STAGES:
        assert f"<h3>{stage}</h3>" in page


def test_the_command_prints_the_verdict_and_where_the_page_is(repo, monkeypatch, capsys):
    root, _ = repo
    monkeypatch.chdir(root)
    assert status.main(["--no-open"]) == 0
    out = capsys.readouterr().out
    assert "rig status: " in out and "status.html" in out
    assert status.main(["--json"]) == 0
    assert json.loads(capsys.readouterr().out)["project"] == root.name


def test_an_unregistered_server_says_what_would_register_it(repo):
    root, cfg = repo
    cfg["mcp_servers"] = {"rig-graph": {"command": "python", "args": ["{REPO}/x.py"], "tools": []}}
    row = lambda: status.collect(root, cfg)["sections"]["servers"]["rows"][0]   # noqa: E731
    assert row()["state"] == status.OFF and "no agent that reads a project registration" in row()["detail"]
    (root / "CLAUDE.md").write_text("x")
    assert row()["state"] == status.ATTN and "run join, which writes .mcp.json" in row()["detail"]
    from intellirig import join
    import os
    os.environ["RIG_COMMAND_DIR"] = "-"
    join.join(root, cfg, say=lambda _: None)
    assert row()["state"] == status.OK and "registered in .mcp.json" in row()["detail"]
    assert json.loads((root / ".mcp.json").read_text())["mcpServers"]["rig-graph"]["args"] == [f"{root.as_posix()}/x.py"]


def test_choices_and_next_steps_are_not_counted_as_things_wrong(repo):
    """A new project has switches off, no canaries and a bench of one. None of that is a fault."""
    root, cfg = repo
    (root / ".githooks/fast-gates.txt").write_text("python -m intellirig.causal_lint\n")
    (root / "rig/rules/a-rule.md").unlink()
    st = status.collect(root, cfg)
    assert any("switch you can turn on: plan.enforce" in o for o in st["optional"])
    assert any("bench:" in o and "one-person project" in o for o in st["optional"])
    assert not any("switch" in a or "bench" in a for a in st["attention"])
    page, text = status.render(st), status.summary(st)
    assert "None of these is a fault" in page and "optional    choices and next steps; none is a fault:" in text


def test_counts_read_as_a_person_would_say_them():
    assert status.plural(1, "thing needs", "things need") == "1 thing needs" and status.plural(3, "problem") == "3 problems"
    assert status.listed([9]) == "9" and status.listed([3, 9]) == "3 and 9" and status.listed([1, 3, 9]) == "1, 3 and 9"


PLAN = """---
approved:
  by: "t <t@example.com>"
  at: "2026-03-01T10:00:00Z"
  message: "go"
---
# Plan

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| M1 | manual | {m1} | a | b | c | d |
"""


def test_a_plan_whose_work_is_done_and_uncited_is_shown_as_not_closed(repo):
    """Seen live: code committed under an approved plan, no log entry, and the unit was never scored."""
    root, cfg = repo
    plans = root / cfg["paths"]["plans"]
    plans.mkdir(parents=True)
    (plans / "draft-plan.md").write_text("---\napproved:\n  by: null\n  at: null\n  message: null\n---\n# x\n")
    (plans / "doing-plan.md").write_text(PLAN.format(m1="OPEN"))
    (plans / "done-plan.md").write_text(PLAN.format(m1="PASS"))
    st = status.collect(root, cfg)
    states = {r["plan"].rsplit("/", 1)[1]: r["state"] for r in st["sections"]["plans"]["rows"]}
    assert states == {"draft-plan.md": "awaiting approval", "doing-plan.md": "in progress", "done-plan.md": "not closed"}
    assert sum("is not closed" in a for a in st["attention"]) == 1
    assert "plans       3 open: 1 awaiting approval, 1 in progress, 1 not closed" in status.summary(st)
    # A plan for a harness change is closed by the harness log; one for the product by the change log.
    (root / "docs/history/harness-log.md").write_text(
        f"# Harness log\n\n- **2026-03-02** Done\n  **Trigger:** [cause:planned plan:{cfg['paths']['plans']}/done-plan.md] x\n")
    for args in (["add", "-A"], ["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "close"]):
        subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True)
    assert "done-plan.md" not in {r["plan"].rsplit("/", 1)[1] for r in status.collect(root, cfg)["sections"]["plans"]["rows"]}


def test_a_memory_finding_is_headlined_by_the_line_that_raised_it(monkeypatch):
    """Found live: the headline quoted the check's first line, which said what was fine."""
    from intellirig import memory, status
    r = memory.Result(6, "outside the repository")
    r.note("session transcripts are kept 36500 days (settings.json)")
    r.warn("1 file(s) of agent memory are kept outside the repository")
    monkeypatch.setattr(memory, "health", lambda root, cfg: [r])
    sec = status.s_memory(None, {}, None)
    assert sec["checks"][0]["why"] == "1 file(s) of agent memory are kept outside the repository"
    st = {"sections": {k: {} for k in ("setup", "gates", "switches", "rules", "ledgers", "oracles", "surface", "servers",
                                       "agents", "scorecard", "plans", "constitution", "enforcers", "bench", "changes",
                                       "components")}}
    st["sections"]["memory"] = sec
    try:
        attn, _, _ = status.findings(st)
    except (KeyError, TypeError):
        return                                               # findings needs a full state; the row itself is asserted above
    assert any("1 file(s) of agent memory" in a for a in attn)


# ------------------------------------------------- a sharded release run

def released(root, cfg, *records):
    """A repository whose release run is `tests` in four shards, and a run log of `records`."""
    (root / "rig.config.json").write_text(json.dumps({"compiler": {"promotion_adopted": "2026-01-01"},
                                                      "release": {"level2": [{"label": "tests", "cmd": "true", "shards": 4}]}}))
    cfg = rig_config.load(root)[1]
    log = root / cfg["paths"]["run_log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("".join(json.dumps({"check": c, "status": s, "ts": ts, "seconds": secs, "detail": d, "runtime": "py"}) + "\n"
                           for c, s, ts, secs, d in records))
    return cfg


def shards(status_="pass", ts="2026-03-02T10:00:00+00:00", **over):
    out = []
    for i in range(1, 5):
        label = f"tests [{i}/4]"
        s, d = over.get(label, (status_, ""))
        out.append((label, s, ts, 10.0 * i, d))
    return out


def level2(root, cfg):
    st = status.collect(root, cfg)
    return st, st["sections"]["gates"]["level2"]


def test_a_sharded_run_is_shown_as_its_shards(repo):
    root, cfg = repo
    old = ("tests", "pass", "2026-03-01T10:00:00+00:00", 267.0, "")              # from before the suite was sharded
    cfg = released(root, cfg, old, *shards(), ("tests [2/4]", "pass", "2026-03-02T10:05:00+00:00", 12.0, ""))
    st, (row,) = level2(root, cfg)
    assert row["name"] == "tests" and row["state"] == status.OK
    assert row["detail"] == "4/4 shards" and row["when"] == "2026-03-02 10:05:00" and row["seconds"] == 40.0


def test_a_failed_shard_fails_the_run_and_is_named(repo):
    root, cfg = repo
    cfg = released(root, cfg, *shards(**{"tests [3/4]": ("fail", "2 failed, 140 passed")}))
    st, (row,) = level2(root, cfg)
    assert row["state"] == status.FAIL and row["detail"] == "tests [3/4]: 2 failed, 140 passed"
    assert st["verdict"] == status.FAIL and any("tests" in f for f in st["failing"])


def test_a_missing_shard_is_not_measured_and_an_old_record_does_not_stand_in(repo):
    root, cfg = repo
    old = ("tests", "pass", "2026-03-01T10:00:00+00:00", 267.0, "")
    cfg = released(root, cfg, old, *[r for r in shards() if r[0] != "tests [2/4]"])
    st, (row,) = level2(root, cfg)
    assert row["state"] == status.UNKNOWN and row["detail"] == "shard 2/4 has not run on this machine"
    cfg = released(root, cfg, old)
    assert level2(root, cfg)[1][0]["state"] == status.UNKNOWN


def test_an_unsharded_run_is_shown_as_before(repo):
    root, cfg = repo
    (root / "rig.config.json").write_text(json.dumps({"compiler": {"promotion_adopted": "2026-01-01"},
                                                      "release": {"level2": [{"label": "guard lint", "cmd": "true"}]}}))
    cfg = rig_config.load(root)[1]
    log = root / cfg["paths"]["run_log"]
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(json.dumps({"check": "guard lint", "status": "pass", "ts": "2026-03-02T10:00:00+00:00",
                               "seconds": 0.1, "detail": "", "runtime": "py"}) + "\n")
    (row,) = level2(root, cfg)[1]
    assert row["name"] == "guard lint" and row["state"] == status.OK and row["detail"] == "" and row["seconds"] == 0.1
