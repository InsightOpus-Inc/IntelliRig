# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-16 A1, A2: a ruling is recorded in the owner's words with its proof, and closes its question."""
import json

import pytest

from intellirig import config, rulings, settlement

AT = "2026-12-08T19:03:24Z"
WORDS = "keep the memory-folder block"


def transcript(folder, text, ts="2026-12-08T19:03:24.512Z", kind="user", meta=False):
    folder.mkdir(parents=True, exist_ok=True)
    rec = {"type": kind, "timestamp": ts, "message": {"content": [{"type": "text", "text": text}]}}
    if meta:
        rec["isMeta"] = True
    with (folder / "s.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


@pytest.fixture
def rig(repo, tmp_path_factory, monkeypatch):
    folder = tmp_path_factory.mktemp("transcripts")
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(folder))
    root, cfg = config.load(repo)
    return root, cfg, folder


def test_a_ruling_in_a_user_turn_is_recorded_with_its_proof(rig):
    root, cfg, folder = rig
    transcript(folder, f"ok. {WORDS}, thanks")
    rulings.ask(root, cfg, "memory-block", "keep the memory-folder block?", now="2026-12-07")
    assert [q["id"] for q in rulings.open_questions(rulings.load(root, cfg))] == ["memory-block"]
    row = rulings.record(root, cfg, "2026-12-08-memory-block", "keep the block?", WORDS, AT,
                         closes="memory-block", is_standing=True)
    assert (row["proof"], row["words"], row["date"], row["standing"]) == ("transcript", WORDS, "2026-12-08", True)
    doc = rulings.load(root, cfg)
    assert rulings.open_questions(doc) == [] and "memory-block" in rulings.closed(doc)
    assert "_about" in json.loads(rulings.store_path(root, cfg).read_text(encoding="utf-8"))
    assert "Open questions: none" in rulings.render_list(doc) and WORDS in rulings.render_list(doc)


@pytest.mark.parametrize("text,ts,kind,meta", [
    ("something else entirely", "2026-12-08T19:03:24Z", "user", False),     # not the words
    (WORDS, "2026-12-08T19:04:00Z", "user", False),                         # not that turn
    (WORDS, "2026-12-08T19:03:24Z", "assistant", False),                    # the agent wrote them
    (WORDS, "2026-12-08T19:03:24Z", "user", True),                          # an injected record
])
def test_words_the_owner_did_not_type_then_are_refused(rig, text, ts, kind, meta):
    root, cfg, folder = rig
    transcript(folder, text, ts=ts, kind=kind, meta=meta)
    with pytest.raises(rulings.RulingError):
        rulings.record(root, cfg, "r1", "q?", WORDS, AT)
    assert rulings.load(root, cfg)["rulings"] == []


def queued_record(folder, text, form):
    """A message the person sent while the agent worked, as Claude Code keeps one: an attachment, its prompt a
    string or a list of parts, or a queue operation. Never a user turn (D-H-16-1)."""
    folder.mkdir(parents=True, exist_ok=True)
    rec = {"attachment": {"type": "attachment", "timestamp": "2026-12-08T19:03:24.512Z",
                          "attachment": {"type": "queued_command", "prompt": text}},
           "attachment-in-parts": {"type": "attachment", "timestamp": "2026-12-08T19:03:24.512Z",
                                   "attachment": {"type": "queued_command", "prompt": [{"type": "text", "text": text}]}},
           "queue-operation": {"type": "queue-operation", "operation": "enqueue",
                               "timestamp": "2026-12-08T19:03:24.512Z", "content": text}}[form]
    with (folder / "s.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec) + "\n")


@pytest.mark.parametrize("form", ["attachment", "attachment-in-parts", "queue-operation"])
def test_h39_a6_rig_rule_names_a_message_queued_while_the_agent_worked(rig, monkeypatch, capsys, form):
    """H-39 A6, decision 10: `rig rule` on words the person sent while the agent worked said only that they were
    not in a user turn. The reader names the queued message, and says to send the words again."""
    root, cfg, folder = rig
    transcript(folder, "an unrelated turn", ts="2026-12-08T18:00:00Z")
    queued_record(folder, f"ok. {WORDS},   thanks", form)
    with pytest.raises(rulings.RulingError) as refused:
        rulings.record(root, cfg, "r1", "q?", WORDS, AT)
    why = str(refused.value)
    assert why.startswith("a message queued while the agent was working holds the ruling's words, and the "
                          "transcript does not keep such a message as the person's turn"), why
    assert why.endswith("Send the words again as an ordinary message, and give that message's time"), why
    monkeypatch.chdir(root)
    assert rulings.main(["r1", "--question", "which way?", "--words", WORDS, "--at", AT]) == 1
    out = capsys.readouterr().out
    assert "rig rule:" in out and "queued while the agent was working holds the ruling's words" in out, out
    assert rulings.load(root, cfg)["rulings"] == []
    transcript(folder, WORDS)                                           # sent again as a turn of their own: proven
    assert rulings.record(root, cfg, "r1", "q?", WORDS, AT)["proof"] == "transcript"


def test_h39_a6_the_general_sentences_name_the_rulings_words_as_their_object(rig):
    """H-39 A6: "the ruling's words appears in the transcripts" came of putting one name in another's sentence."""
    root, cfg, folder = rig
    transcript(folder, "an unrelated turn", ts="2026-12-08T18:00:00Z")
    with pytest.raises(rulings.RulingError) as refused:
        rulings.record(root, cfg, "r1", "q?", WORDS, AT)
    assert str(refused.value).startswith("no user turn of this project's transcripts holds the ruling's words. "), \
        str(refused.value)
    transcript(folder, WORDS, ts="2026-12-08T19:04:00Z")                # the person's turn, at another time
    queued_record(folder, WORDS, "attachment")                          # and queued too: the time is what to correct
    with pytest.raises(rulings.RulingError) as refused:
        rulings.record(root, cfg, "r1", "q?", WORDS, AT)
    assert str(refused.value) == f"the transcripts hold the ruling's words, but not in a user turn timestamped {AT}"


def test_malformed_and_duplicate_rulings_are_refused_and_unproven_is_marked(rig, monkeypatch, tmp_path):
    root, cfg, _ = rig
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(tmp_path / "none"))
    for rid, q, w, at in [("Bad Id", "q", "w", AT), ("r", "", "w", AT), ("r", "q", " ", AT), ("r", "q", "w", "2026-12-08")]:
        with pytest.raises(rulings.RulingError):
            rulings.record(root, cfg, rid, q, w, at)
    row = rulings.record(root, cfg, "r", "q?", "yes", AT)
    assert row["proof"] == "unproven" and "(unproven)" in rulings.line(row)
    with pytest.raises(rulings.RulingError, match="supersedes"):
        rulings.record(root, cfg, "r", "q?", "yes", AT)
    with pytest.raises(rulings.RulingError, match="no ruling"):
        rulings.record(root, cfg, "r2", "q?", "no", AT, supersedes="nope")
    rulings.record(root, cfg, "r2", "q?", "no", AT, supersedes="r")
    doc = rulings.load(root, cfg)
    assert [r["id"] for r in rulings.in_force(doc)] == ["r2"] and "(superseded)" in rulings.show(doc, "r")


def test_a_ruling_that_closes_a_consent_question_calls_its_deferral(repo, monkeypatch, tmp_path):
    monkeypatch.setenv("INTELLIRIG_TRANSCRIPTS", str(tmp_path / "none"))
    repo.configure(grammar={"adopted": "2027-01-01"})
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n- **2026-03-01** First\n  **Trigger:** [cause:planned] start\n"
                   "  **Deferred:** [D-1-5 blocked_by:consent=publish cat:decision] needs the ruling\n")
    root, cfg = config.load(repo)
    rulings.ask(root, cfg, "publish", "publish the repository?", now="2026-03-02")
    row = lambda: {r["id"]: r for r in settlement.due(root, cfg, settlement.date(2026, 5, 1))}["D-1-5"]
    assert row()["status"] == "waiting"
    rulings.record(root, cfg, "2026-04-01-go", "publish?", "yes, publish it", "2026-04-01T10:00:00Z", closes="publish")
    assert row()["status"] == "called" and "2026-04-01-go" in row()["evidence"]
    rulings.record(root, cfg, "2026-04-02-stop", "publish?", "no, not yet", "2026-04-02T10:00:00Z",
                   supersedes="2026-04-01-go")
    assert row()["status"] == "waiting"


def test_a_seed_retired_by_adoption_goes_through_the_one_writer(rig):
    root, cfg, _ = rig
    rulings.append_plain(root, cfg, "seed-x", "retired", "t", "2026-12-08")
    rulings.append_plain(root, cfg, "seed-y", "retired", "t", "2026-12-08")
    assert [r["id"] for r in rulings.load(root, cfg)["rulings"]] == ["seed-x", "seed-y"]


def test_a_decision_note_names_rulings_the_store_holds(rig):
    from intellirig import memory
    root, cfg, _ = rig
    notes = root / "docs" / "records" / "decisions"
    notes.mkdir(parents=True)
    (notes / "n.md").write_text("---\nrulings: [r-missing]\n---\n# n\n", encoding="utf-8")
    assert any("n.md explains ruling r-missing" in p for p in memory.decision_problems(root, cfg))
    rulings.append_plain(root, cfg, "r-missing", "yes", "t", "2026-12-08")
    assert memory.decision_problems(root, cfg) == []


def test_the_command_lists_and_refuses_in_words(rig, monkeypatch, capsys):
    root, cfg, folder = rig
    monkeypatch.chdir(root)
    assert rulings.main(["--ask", "q1", "which way?"]) == 0
    transcript(folder, "an unrelated turn", ts="2026-12-08T18:00:00Z")
    assert rulings.main(["r1", "--question", "which way?", "--words", WORDS, "--at", AT]) == 1
    assert "rig rule:" in capsys.readouterr().out
    transcript(folder, WORDS)
    assert rulings.main(["r1", "--question", "which way?", "--words", WORDS, "--at", AT, "--closes", "q1"]) == 0
    assert rulings.main(["--list"]) == 0 and "Open questions: none" in capsys.readouterr().out
