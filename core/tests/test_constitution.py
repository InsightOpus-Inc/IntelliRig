# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The constitution: well formed, each article held by something, and changed only by a person's signature."""
import json
import subprocess

import pytest

from intellirig import bench, config as rig_config, constitution as c

TEXT = """# Constitution of demo

## Article 1: Ask when unsure
When nothing on the record covers an action, a person decides.
**Held by:** rule:never-assume-an-approval, gate:rig.plan_gate

## Article 2: People own their data
A person's data is theirs.
**Held by:** judgment: no check sees this yet

## What this project will never do

> notes for the owner, not an article
"""


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def as_person(root, name):
    git(root, "config", "user.name", name)
    git(root, "config", "user.email", f"{name.lower()}@example.com")


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "rig/rules").mkdir(parents=True)
    (tmp_path / "rig/rules/never-assume-an-approval.md").write_text(
        "---\ndescription: d\ntransfer: practice\norigin: adopted\nevidence: e\n"
        "enforcement: {kind: prose, ref: judgment}\noccurrences: []\n---\nbody\n")
    (tmp_path / ".githooks").mkdir()
    (tmp_path / ".githooks/fast-gates.txt").write_text("python -m intellirig.plan_gate\n")
    (tmp_path / "rig.config.json").write_text("{}")
    git(tmp_path, "init", "-q")
    as_person(tmp_path, "Asha")
    return tmp_path


def load(root):
    return rig_config.load(root)[1]


def ratify(root, reason="the founding text"):
    lines = []
    return c.ratify(root, load(root), reason, say=lines.append), "\n".join(lines)


def write(root, text=TEXT):
    (root / "rig/constitution.md").write_text(text)


def test_a_project_without_one_is_told_what_it_is_for_and_is_not_blocked(repo):
    st = c.state(repo, load(repo))
    assert st["state"] == c.NONE and c.problems(repo, load(repo)) == []
    assert "written first, and everything else ranks below it" in c.render(st)
    (repo / "rig.config.json").write_text(json.dumps({"constitution": {"enforce": True}}))
    assert "there is no constitution" in c.problems(repo, load(repo))[0]


def test_articles_are_read_with_what_holds_each(repo):
    write(repo)
    st = c.state(repo, load(repo))
    assert [(a["n"], a["title"], a["held"]) for a in st["articles"]] == [
        (1, "Ask when unsure", ["rule:never-assume-an-approval", "gate:rig.plan_gate"]),
        (2, "People own their data", ["judgment:no check sees this yet"])]
    assert st["judgment_only"] == [2] and st["problems"] == [] and st["state"] == c.DRAFT
    assert c.problems(repo, load(repo)) == []                           # a draft blocks nothing


@pytest.mark.parametrize("change, problem", [
    (("rule:never-assume-an-approval", "rule:no-such-rule"), "Article 1: no rule named no-such-rule"),
    (("gate:rig.plan_gate", "gate:rig.nothing"), "the gates file has no line containing `rig.nothing`"),
    (("**Held by:** judgment: no check sees this yet", ""), "Article 2 has no `**Held by:**` line"),
    (("## Article 2:", "## Article 5:"), "articles are not numbered 1, 2, 3 in order"),
    (("judgment: no check", "vibes: no check"), "held by `vibes:` is not one of"),
    (("rule:never-assume-an-approval, gate:rig.plan_gate", "test:tests/nope.py::case"), "tests/nope.py does not exist"),
])
def test_a_malformed_article_is_named_and_cannot_be_ratified(repo, change, problem):
    write(repo, TEXT.replace(*change))
    assert any(problem in p for p in c.state(repo, load(repo))["problems"])
    code, out = ratify(repo)
    assert code == 1 and "not ratified: the text has problems" in out and problem in out


def test_ratifying_signs_the_text_and_an_unsigned_amendment_blocks_the_commit(repo):
    write(repo)
    assert ratify(repo, " ")[0] == 1                                    # a signature records why
    code, out = ratify(repo)
    assert code == 0 and "ratified by Asha <asha@example.com>: 2 article(s)" in out and "It is in force" in out
    st = c.state(repo, load(repo))
    assert st["state"] == c.RATIFIED and st["signers"] == ["asha@example.com"] and c.problems(repo, load(repo)) == []

    write(repo, TEXT.replace("a person decides", "the agent decides"))   # an amendment nobody signed
    st = c.state(repo, load(repo))
    assert st["state"] == c.CHANGED
    (problem,) = c.problems(repo, load(repo))
    assert "is not the text that was ratified" in problem and "An agent proposes an amendment and never ratifies one" in problem
    write(repo)                                                         # put back: the old signature still stands
    assert c.state(repo, load(repo))["state"] == c.RATIFIED
    write(repo, TEXT.replace("a person decides", "the owner decides"))
    assert ratify(repo, "say who")[0] == 0 and c.state(repo, load(repo))["state"] == c.RATIFIED
    assert len(c.ratifications(repo, load(repo))) == 2                  # both signatures are kept


def test_line_endings_do_not_unsign_it(repo):
    write(repo)
    ratify(repo)
    (repo / "rig/constitution.md").write_bytes(TEXT.replace("\n", "\r\n").encode())
    assert c.state(repo, load(repo))["state"] == c.RATIFIED


def test_a_quorum_of_two_needs_two_different_people(repo):
    (repo / "rig.config.json").write_text(json.dumps({"constitution": {"quorum": 2}}))
    write(repo)
    code, out = ratify(repo)
    assert code == 0 and "1 more signature(s) needed from someone else" in out
    assert c.state(repo, load(repo))["state"] == c.CHANGED and "(1 of 2 signatures on this text)" in c.problems(repo, load(repo))[0]
    assert "has already ratified this text" in ratify(repo)[1]          # the same person twice is one signature
    assert len(c.ratifications(repo, load(repo))) == 1
    as_person(repo, "Ben")
    assert "It is in force" in ratify(repo, "agreed")[1]
    assert c.state(repo, load(repo))["signers"] == ["asha@example.com", "ben@example.com"]


def test_a_committed_signature_cannot_be_removed(repo):
    write(repo)
    ratify(repo)
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "ratified")
    record = repo / "rig/records/constitution-ratifications.json"
    doc = json.loads(record.read_text())
    doc["ratifications"][0]["by"] = "Mallory <m@example.com>"
    record.write_text(json.dumps(doc))
    assert any("the record of signatures only grows" in p for p in c.problems(repo, load(repo)))


def test_init_writes_a_draft_from_the_template_and_never_over_an_existing_one(repo, tmp_path):
    template = tmp_path / "t.md"
    template.write_text("# Constitution of <project>\n\n## Article 1: x\ny\n**Held by:** judgment: z\n")
    lines = []
    assert c.init(repo, load(repo), template, say=lines.append) == 0
    text = (repo / "rig/constitution.md").read_text()
    assert text.startswith(f"# Constitution of {repo.name}") and "not this project's constitution yet" in lines[0]
    (repo / "rig/constitution.md").write_text("mine")
    assert c.init(repo, load(repo), template, say=lines.append) == 0 and (repo / "rig/constitution.md").read_text() == "mine"


def test_a_ratification_is_a_ruling_on_the_bench(repo):
    write(repo)
    ratify(repo)
    r = [x for x in bench.rulings(repo, load(repo))[0] if x["kind"] == "ratified"]
    assert [(x["cls"], x["who"]) for x in r] == [("decision", "asha@example.com")]


def test_the_shipped_template_is_a_well_formed_draft():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[2] / "seeds/templates/constitution.md").read_text(encoding="utf-8")
    arts = c.parse(text)
    assert [a["n"] for a in arts] == list(range(1, 10)) and all(a["held"] and a["body"] for a in arts)
    assert all(kind in c.KINDS and ref for a in arts for kind, ref in a["held"])
    assert not any(all(k == "judgment" for k, _ in a["held"]) for a in arts)      # a new project starts with every article checked
    assert "What this project will never do" in text and "What this project will never do" not in arts[-1]["body"]


def test_ratifying_removes_the_draft_note_and_signs_what_is_left(repo):
    """Signing is what ends the draft. The person is not asked to delete the note that says it is one."""
    note = "> **This is a draft.** It binds nothing until ratified.\n> Delete this note first.\n\n"
    write(repo, TEXT.replace("# Constitution of demo\n\n", "# Constitution of demo\n\n" + note))
    code, out = ratify(repo)
    assert code == 0 and "removed the draft note" in out and "It is in force" in out
    text = (repo / "rig/constitution.md").read_text()
    assert text == TEXT                                                   # the note is gone and nothing else changed
    st = c.state(repo, load(repo))
    assert st["state"] == c.RATIFIED and c.problems(repo, load(repo)) == []
    write(repo, TEXT + "\n> Write this section yourself, as articles numbered on from the last one.\n")
    code, out = ratify(repo, "with the prompt left in")
    assert code == 0 and "still holds the template's prompt and nothing of yours" in out


def test_the_shipped_draft_ratifies_cleanly(repo, tmp_path):
    from pathlib import Path
    template = Path(__file__).resolve().parents[2] / "seeds/templates/constitution.md"
    text = template.read_text(encoding="utf-8")
    assert c.DRAFT_NOTE.search(text) and not c.DRAFT_NOTE.search(c.without_draft_note(text))
    assert c.without_draft_note(text).startswith("# Constitution of")
    assert len(c.parse(c.without_draft_note(text))) == 9


def test_a_judgment_may_be_a_sentence_with_commas(repo):
    write(repo, TEXT.replace("judgment: no check sees this yet", "rule:never-assume-an-approval, judgment: people read it, and nothing checks it"))
    a = c.state(repo, load(repo))["articles"][1]
    assert a["held"] == ["rule:never-assume-an-approval", "judgment:people read it, and nothing checks it"] and not a["judgment_only"]


def test_an_article_says_how_firmly_it_is_held(repo):
    """A rule an agent merely reads is not the same as a check that refuses. The page must not call both checked."""
    (repo / "rig/rules/enforced-one.md").write_text(
        "---\ndescription: d\ntransfer: practice\norigin: adopted\nevidence: e\n"
        "enforcement: {kind: hook, ref: \"guard:x\"}\noccurrences: []\n---\nbody\n")
    write(repo, TEXT.replace("rule:never-assume-an-approval, gate:rig.plan_gate", "rule:never-assume-an-approval")
          + "\n## Article 3: By hook\nx\n**Held by:** rule:enforced-one\n\n## Article 4: By gate\nx\n**Held by:** gate:rig.plan_gate, judgment: and people\n")
    got = [a["strength"] for a in c.state(repo, load(repo))["articles"]]
    assert got == [c.WRITTEN, c.PEOPLE, c.ENFORCED, c.ENFORCED]
    text = c.render(c.state(repo, load(repo)))
    assert "[written rule]" in text and "[kept by people]" in text and "nothing stops a" in text
