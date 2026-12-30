# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-25, decisions 4 to 6: one skill per role, compiled from the committed record; a stale one refused; the channel
instruction printed; and `rig regen` writing the skills last (A12)."""
import json
import subprocess
from pathlib import Path

from intellirig import causal_graph, config, join, skills

RULE = """---
name: {name}
description: "what {name} says"
transfer: craft
origin: induced
enforcement: {{kind: prose, ref: "why"}}
relates: []
occurrences: [{occ}]
roles: [{role}]
---
body
"""

LOG = """# Change log

- **2026-03-20** Pricing copy
  **Trigger:** [cause:planned files:site/copy/pricing.md] new headline
  **Deferred:** [D-X-2-1 blocked_by:owner cat:decision role:marketing files:site/copy/pricing.md] the headline's claim

- **2026-03-18** Chart colour
  **Trigger:** [cause:planned files:tokens/color.json] two values
  **Deferred:** [D-X-1-1 blocked_by:owner cat:decision files:tokens/color.json] which accent

- **2026-01-01** Old copy
  **Trigger:** [cause:planned files:site/copy/home.md] first copy
"""


def write(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def project(repo):
    """Roles marketing and design, a rule, a deferral, a ruling and changes for each, all committed."""
    write(repo, "site/copy/pricing.md", "fast\n")
    write(repo, "site/copy/home.md", "hi\n")
    write(repo, "tokens/color.json", "{}\n")
    write(repo, "rig/rules/claims-are-backed.md", RULE.format(name="claims-are-backed", occ='"2026-03-20"',
                                                             role="marketing"))
    write(repo, "rig/rules/tokens-are-final.md", RULE.format(name="tokens-are-final", occ="", role="design"))
    write(repo, "docs/history/change-log.md", LOG)
    write(repo, "rig/records/rulings.json", json.dumps({"rulings": [
        {"id": "marketing-pr7-11", "date": "2026-03-21", "ruling": "fine", "words": "fine", "by": "lead",
         "at": "2026-03-21T09:00:00Z", "role": "marketing", "pull_request": 7, "commit": "abc",
         "paths": ["site/copy/pricing.md"], "proof": "github-review"},
        {"id": "design-pr8-12", "date": "2026-03-22", "ruling": "ok", "words": "ok", "by": "designer",
         "at": "2026-03-22T09:00:00Z", "role": "design", "pull_request": 8, "commit": "def",
         "paths": ["tokens/color.json"], "proof": "github-review"}], "questions": []}))
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "X-0: base")
    repo.configure(grammar={"adopted": "2026-01-01"}, roles={
        "marketing": {"holders": ["lead"], "paths": ["site/copy/**"], "leads_with": ["claims", "waiting"],
                      "checks": ["superlatives are flagged"]},
        "design": {"holders": ["designer"], "paths": ["tokens/**"], "leads_with": ["tokens"], "checks": []}})
    cfg = config.load(repo, check_requires=False)[1]
    graph = causal_graph.build(repo, cfg)
    write(repo, cfg["paths"]["causal_graph"], causal_graph.to_text(graph))
    return cfg


def record(repo, role):
    return json.loads((repo / f".claude/skills/intellirig-{role}/record.json").read_text(encoding="utf-8"))


def test_a4_one_skill_per_role_holding_that_roles_record_only(repo):
    cfg = project(repo)
    written = skills.write(repo, cfg)
    assert sorted(written) == [".claude/skills/intellirig-design/SKILL.md", ".claude/skills/intellirig-design/record.json",
                               ".claude/skills/intellirig-marketing/SKILL.md",
                               ".claude/skills/intellirig-marketing/record.json"]
    m, d = record(repo, "marketing"), record(repo, "design")
    assert [r["name"] for r in m["rules"]] == ["claims-are-backed"] and m["rules"][0]["strikes"] == ["2026-03-20"]
    assert [x["id"] for x in m["deferrals"]] == ["D-X-2-1"] and m["deferrals"][0]["roles"] == ["marketing"]
    assert [x["id"] for x in m["rulings"]] == ["marketing-pr7-11"]
    assert [x["files"] for x in m["changes"]] == [["site/copy/pricing.md"]]      # 2026-01-01 is over 30 days back
    assert m["path_index"] == {"site/copy/**": {"rules": ["claims-are-backed"], "deferrals": ["D-X-2-1"]}}
    assert [r["name"] for r in d["rules"]] == ["tokens-are-final"]
    assert [x["id"] for x in d["deferrals"]] == ["D-X-1-1"] and [x["id"] for x in d["rulings"]] == ["design-pr8-12"]
    assert "claims-are-backed" not in json.dumps(d) and "D-X-2-1" not in json.dumps(d)
    text = (repo / ".claude/skills/intellirig-marketing/SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\nname: intellirig-marketing\ndescription: ")
    assert "## Lead with, in this order\n\n1. claims\n2. waiting\n" in text
    assert "- superlatives are flagged" in text and "Never say whether a claim is lawful." in text
    assert "never run a script" in text and "Read `record.json`" in text
    assert skills.write(repo, cfg) == []                                         # deterministic: nothing changes


def test_h40_a6_a_roles_record_gives_each_strike_as_its_day_and_leaves_out_what_is_no_date(repo):
    """H-40 A6. Up to 0.25.6 the record took the text of whatever an item was: a timestamp whole, and a mapping as
    a strike. It now gives the day, as every other reader of a rule's strikes does."""
    project(repo)
    write(repo, "rig/rules/claims-are-backed.md", RULE.format(
        name="claims-are-backed", role="marketing",
        occ='2026-03-20, "2026-03-21", 2026-03-22T09:30:00Z, {date: "2026-03-23", note: "a mapping"}'))
    cfg = config.load(repo, check_requires=False)[1]
    write(repo, cfg["paths"]["causal_graph"], causal_graph.to_text(causal_graph.build(repo, cfg)))
    skills.write(repo, cfg)
    assert record(repo, "marketing")["rules"][0]["strikes"] == ["2026-03-20", "2026-03-21", "2026-03-22"]


def test_a5_a_stale_skill_is_refused_and_a_removed_role_loses_its_folder(repo):
    cfg = project(repo)
    skills.write(repo, cfg)
    assert skills.check(repo, cfg) == []
    write(repo, "rig/rules/claims-are-backed.md", RULE.format(name="claims-are-backed", occ='"2026-03-20", "2026-03-21"',
                                                             role="marketing"))
    assert skills.check(repo, cfg) == ["marketing: .claude/skills/intellirig-marketing/record.json is not what the "
                                       "record compiles to",
                                       "marketing: .claude/skills/intellirig-marketing/SKILL.md is not what the record "
                                       "compiles to"]
    skills.write(repo, cfg)
    assert skills.check(repo, cfg) == []
    raw = json.loads((repo / "rig.config.json").read_text(encoding="utf-8"))
    del raw["roles"]["design"]
    (repo / "rig.config.json").write_text(json.dumps(raw), encoding="utf-8")
    cfg = config.load(repo, check_requires=False)[1]
    assert skills.check(repo, cfg) == [".claude/skills/intellirig-design: the skill of a role rig.config.json no "
                                       "longer declares"]
    skills.write(repo, cfg)
    assert not (repo / ".claude/skills/intellirig-design").exists()
    assert (repo / ".claude/skills/intellirig-marketing/SKILL.md").is_file()


def test_a5_a_skill_folder_that_is_not_ours_is_never_removed(repo):
    cfg = project(repo)
    write(repo, ".claude/skills/intellirig-old/SKILL.md", "a person's own skill\n")
    skills.write(repo, cfg)
    assert (repo / ".claude/skills/intellirig-old/SKILL.md").is_file()


def test_a6_the_channel_instruction_names_the_skill_and_the_repository(repo):
    repo.git("remote", "add", "origin", "https://github.com/acme/site.git")
    text = skills.channel_text(repo, "marketing")
    assert text == ("In this channel, answer as the marketing role, using the intellirig-marketing skill. "
                    "Register acme/site before answering any question about it.")


def test_a12_regen_rewrites_a_skill_after_the_graph(repo):
    cfg = project(repo)
    shipped = Path(__file__).resolve().parents[1] / "hooks" / "fast-gates.txt"      # as rig init writes it
    write(repo, cfg["paths"]["gates_manifest"], shipped.read_text(encoding="utf-8"))
    skills.write(repo, cfg)
    write(repo, "rig/rules/claims-are-backed.md", RULE.format(name="claims-are-backed", occ='"2026-03-20", "2026-03-21"',
                                                             role="marketing"))
    said = []
    assert join.regen(repo, cfg, said.append) == 0
    assert any(s.startswith("role skills: changed .claude/skills/intellirig-marketing/") for s in said)
    assert record(repo, "marketing")["rules"][0]["strikes"] == ["2026-03-20", "2026-03-21"]
    assert skills.check(repo, cfg) == []
    out = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True).stdout
    assert ".claude/" in out


def test_h28_a20_the_catalogue_holds_the_agent_file_as_regen_left_it(repo):
    """H-28, decision 37. Regen writes the memory index into an instruction file that carries the markers, and the
    role skills after it; the catalogue is built after both, or it would hold the file as it was before."""
    import hashlib
    from intellirig import librarian, memory
    project(repo)
    shipped = Path(__file__).resolve().parents[1] / "hooks" / "fast-gates.txt"
    write(repo, ".githooks/fast-gates.txt", shipped.read_text(encoding="utf-8"))
    write(repo, "AGENTS.md", f"# Agents\n\n{memory.INLINE_START}\nold\n{memory.INLINE_END}\n")
    raw = json.loads((repo / "rig.config.json").read_text(encoding="utf-8"))
    repo.configure(**raw, librarian={"enforce": True})
    cfg = config.load(repo, check_requires=False)[1]
    librarian.write(repo, cfg)
    before = (repo / "AGENTS.md").read_text(encoding="utf-8")
    said = []
    assert join.regen(repo, cfg, said.append) == 0, said
    after = (repo / "AGENTS.md").read_text(encoding="utf-8")
    assert after != before and "# Memory index" in after                 # regen rewrote the file's section
    assert [s.split(":")[0] for s in said][-2:] == ["role skills", "document catalogue"]
    cards = json.loads((repo / cfg["paths"]["doc_catalog"]).read_text(encoding="utf-8"))["cards"]
    card = cards["AGENTS.md"] if isinstance(cards, dict) else next(c for c in cards if c["path"] == "AGENTS.md")
    assert card["digest"] == hashlib.sha256(after.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:12]
    assert librarian.stored(repo, cfg) == librarian.to_text(librarian.build(repo, cfg))       # a fresh build, still


def test_update_offers_the_skills_gate_and_never_adds_it_silently():
    from intellirig import update
    shipped = (Path(__file__).resolve().parents[1] / "hooks" / "fast-gates.txt").read_text(encoding="utf-8")
    old = update.without_gate(shipped, update.SKILLS_GATE)
    assert not update.has_gate(old, update.SKILLS_GATE) and update.has_gate(shipped, update.SKILLS_GATE)
    assert "role's skill" not in old and "python -m intellirig.plan_gate" in old
    merged, added = update.merge_manifest(old, update.without_gate(shipped, update.SKILLS_GATE))
    assert update.SKILLS_GATE not in added
    cfg = config.merged({})
    asked = [o["id"] for o in update.offers(cfg, None, None, old)]
    assert "skills_gate" in asked
    assert "skills_gate" not in [o["id"] for o in update.offers(cfg, None, None, shipped)]
    merged, added = update.merge_manifest(old, shipped)
    assert added == [update.SKILLS_GATE]
