# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json
from datetime import date

from intellirig import config, settlement

LOG = """# Change log

- **2026-04-20** Acme shipped the endpoint
  **Trigger:** [cause:vendor] Acme released bulk export

- **2026-04-10** It happened again
  **Trigger:** [cause:incident pattern:fallback files:src/a.py] second time

- **2026-03-01** First change
  **Trigger:** [cause:planned files:src/a.py] start
  **Deferred:** [D-1-1 blocked_by:soak=7d cat:ops] revisit thresholds;
  [D-1-2 blocked_by:soak=400d cat:ops] revisit much later;
  [D-1-3 blocked_by:flag=NEW_FLOW cat:ops] remove the old flow;
  [D-1-4 blocked_by:traffic=signups cat:ops] tune once there is traffic;
  [D-1-5 blocked_by:consent=R-7 cat:decision] needs the ruling;
  [D-1-6 blocked_by:recurrence=fallback cat:ops] compile if it recurs;
  [D-1-7 blocked_by:vendor=acme cat:ops] waits on their export;
  [D-1-8 blocked_by:cost cat:ops] too expensive today;
  [D-1-9 blocked_by:owner cat:decision] the owner decides;
  [D-1-10 blocked_by:model cat:ops] needs a stronger model;
  [D-1-11 blocked_by:recurrence=other cat:ops] a different shape
"""
RULE = "---\nname: {n}\ndescription: d\ntransfer: craft\norigin: induced\nenforcement: {{kind: prose, ref: r}}\noccurrences: [{o}]\n---\nb\n"
TODAY = date(2026, 5, 1)


def prepare(repo, probes=(), rulings=None):
    repo.configure(grammar={"adopted": "2027-01-01"})
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x\n")
    (repo / "rig" / "rules" / "fallback.md").write_text(RULE.format(n="fallback", o='"2026-04-10"'))
    (repo / "rig" / "rules" / "other.md").write_text(RULE.format(n="other", o=""))
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text(LOG)
    (repo / "rig" / "probes").mkdir()
    for name, data in probes:
        (repo / "rig" / "probes" / name).write_text(data if isinstance(data, str) else json.dumps(data))
    if rulings is not None:
        (repo / "rig" / "records").mkdir(exist_ok=True)
        (repo / "rig" / "records" / "rulings.json").write_text(json.dumps({"rulings": rulings}))
    root, cfg = config.load(repo)
    return {r["id"]: r for r in settlement.due(root, cfg, TODAY)}, (root, cfg)


def test_each_constraint_kind_without_evidence(repo):
    rows, _ = prepare(repo)
    assert (rows["D-1-1"]["status"], rows["D-1-1"]["since"]) == ("called", "2026-03-08")
    assert rows["D-1-2"]["status"] == "waiting" and "days left" in rows["D-1-2"]["evidence"]
    assert rows["D-1-3"]["status"] == "waiting" and "no flag snapshots" in rows["D-1-3"]["evidence"]
    assert rows["D-1-4"]["status"] == "waiting" and "no snapshots named signups" in rows["D-1-4"]["evidence"]
    assert rows["D-1-5"]["status"] == "waiting"
    assert rows["D-1-6"]["status"] == "called" and "second strike: 2026-04-10" in rows["D-1-6"]["evidence"]
    assert rows["D-1-7"]["status"] == "called" and rows["D-1-7"]["since"] == "2026-04-20"
    assert rows["D-1-8"]["status"] == "listed" and "scan the world" in rows["D-1-8"]["evidence"]
    assert rows["D-1-9"]["status"] == "listed" and "open 61 day(s)" in rows["D-1-9"]["evidence"]
    assert rows["D-1-10"]["status"] == "waiting" and "no model named" in rows["D-1-10"]["evidence"]
    assert rows["D-1-11"]["status"] == "waiting" and "1 later change(s) touched the same files" in rows["D-1-11"]["evidence"]


def test_probe_snapshots_and_rulings_call_their_deferrals(repo):
    rows, _ = prepare(repo, probes=[
        ("flags-2026-02-20.json", {"NEW_FLOW": False}), ("flags-2026-04-01-api.json", {"NEW_FLOW": True}),
        ("signups-2026-03-20.json", {"value": 0}), ("signups-2026-04-02.json", {"value": 37}),
        ("broken-2026-04-02.json", "{nope")],
        rulings=[{"id": "R-7-consent", "date": "2026-03-15", "ruling": "permitted with notice"},
                 {"id": "R-7-early", "date": "2026-01-01", "ruling": "before the declaration"}])
    assert rows["D-1-3"]["status"] == "called" and "NEW_FLOW=True in flags-2026-04-01-api.json (baseline False)" in rows["D-1-3"]["evidence"]
    assert (rows["D-1-4"]["status"], rows["D-1-4"]["since"]) == ("called", "2026-04-02")
    assert rows["D-1-5"]["status"] == "called" and "R-7-consent" in rows["D-1-5"]["evidence"]


def test_a_model_change_in_commit_trailers_calls_the_deferral(repo):
    prepare(repo)
    env = {"GIT_COMMITTER_DATE": "2026-02-01T00:00:00Z", "GIT_AUTHOR_DATE": "2026-02-01T00:00:00Z"}
    import os
    import subprocess

    def commit(when, model):
        e = {**os.environ, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_DATE": when}
        subprocess.run(["git", "commit", "-q", "--allow-empty", "-m", f"work\n\nCo-Authored-By: {model} <x@example.com>"],
                       cwd=repo, env=e, check=True, capture_output=True)
    commit("2026-02-01T00:00:00Z", "Model A")
    root, cfg = config.load(repo)
    row = {r["id"]: r for r in settlement.due(root, cfg, TODAY)}["D-1-10"]
    assert row["status"] == "waiting" and "unchanged (Model A)" in row["evidence"]
    commit("2026-04-05T00:00:00Z", "Model B")
    row = {r["id"]: r for r in settlement.due(root, cfg, TODAY)}["D-1-10"]
    assert (row["status"], row["since"]) == ("called", "2026-04-05") and "Model A at declaration, Model B now" in row["evidence"]


def test_order_scope_and_rendering(repo, monkeypatch, capsys):
    _, (root, cfg) = prepare(repo, probes=[("bad-2026-04-02.json", "{nope")])
    rows = settlement.due(root, cfg, TODAY)
    statuses = [r["status"] for r in rows]
    assert statuses == sorted(statuses, key=["called", "waiting", "listed", "unconstrained"].index)
    assert {r["id"] for r in settlement.due(root, cfg, TODAY, scope="external")} == {"D-1-5", "D-1-7", "D-1-8", "D-1-10"}
    text = settlement.render(rows)
    assert text.startswith("11 open IOU(s): called 3, waiting 6, listed 2")
    assert "== EXTERNAL" in text and "== INTERNAL" in text
    assert settlement.render([]) == "no open IOUs"
    monkeypatch.chdir(repo)
    assert settlement.main(["--scope", "internal"]) == 0
    assert "probe file bad-2026-04-02.json is not valid JSON and was not read" in capsys.readouterr().out
