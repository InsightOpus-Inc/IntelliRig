# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-18, decision 1: the do-not-repeat lookup is written by a tool, and the change-log lint reads it."""
from intellirig import causal_lint, config, lookup

RULE = """---
name: {name}
description: "what {name} says"
transfer: craft
origin: induced
enforcement: {{kind: prose, ref: "why"}}
relates: []
occurrences: [{occ}]
---
body
"""

BASE_LOG = """# Change log

- **2026-03-05** Earlier change
  **Trigger:** [cause:planned pattern:fallback files:src/a.py] it broke
"""

AUDIT = """# X-1: audit

## Pass 0: freshness and lookups

### Do-not-repeat lookup: every file this unit changed

{block}

## Parallel paths
"""


def _base(repo):
    repo.configure(grammar={"adopted": "2026-03-01"})
    src = repo / "src"
    src.mkdir()
    for name in ("a.py", "b.py", "old.py", "m.py"):
        (src / name).write_text(f"# {name}\n")
    (repo / "rig" / "rules" / "fallback.md").write_text(RULE.format(name="fallback", occ='"2026-03-05"'))
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text(BASE_LOG)
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "X-0: base")


def _unit(repo):
    """A changed file with history, a changed file with none, a created, a deleted, a moved, an untracked."""
    src = repo / "src"
    (src / "a.py").write_text("# a, changed\n")
    (src / "new.py").write_text("# new\n")
    repo.git("add", "src/new.py", "src/a.py")
    repo.git("commit", "-q", "-m", "X-1: work")
    (src / "b.py").write_text("# b, changed in the tree\n")
    repo.git("rm", "-q", "src/old.py")
    repo.git("mv", "src/m.py", "src/n.py")
    (src / "u.py").write_text("# untracked\n")
    audit = repo / "docs" / "records" / "audits" / "X-1-audit.md"
    audit.parent.mkdir(parents=True)
    audit.write_text(AUDIT.format(block="(the lookup goes here)"), encoding="utf-8")
    return audit


def _fence(text):
    return text.split(lookup.START, 1)[1].split("```")[1]


def test_write_lists_every_changed_path_tagged_and_keeps_a_written_answer(repo):
    _base(repo)
    audit = _unit(repo)
    cfg = config.load(repo)[1]
    lookup.write(repo, cfg, audit, now="2026-03-11T00:00:00Z")
    text = audit.read_text(encoding="utf-8")
    lines = _fence(text).splitlines()
    assert "src/a.py:" in lines
    assert any(ln.startswith("  [RULE ] fallback ") for ln in lines)
    assert any(ln.startswith("src/b.py: none") for ln in lines)
    assert any(ln.startswith("src/new.py (created): none") for ln in lines)
    assert any(ln.startswith("src/old.py (deleted): none") for ln in lines)
    assert any(ln.startswith("src/n.py (moved from src/m.py): none") for ln in lines)
    assert any(ln.startswith("src/u.py (untracked): none") for ln in lines)
    assert text.count(lookup.START) == 1 and text.index("### Do-not-repeat") < text.index(lookup.START)
    assert "| `fallback` |  |" in text
    paths = [p for p, _ in lookup.changed_paths(repo, cfg)]
    assert lookup.problems(text, paths) == [
        "rule fallback is not answered in the rules read: say how it was applied, or why it does not apply"]

    audit.write_text(text.replace("| `fallback` |  |", "| `fallback` | the fallback is removed, not guarded |"),
                     encoding="utf-8")
    lookup.write(repo, cfg, audit, now="2026-03-11T01:00:00Z")
    again = audit.read_text(encoding="utf-8")
    assert again.count(lookup.START) == 1 and "2026-03-11T01:00:00Z" in again
    assert "| `fallback` | the fallback is removed, not guarded |" in again
    assert lookup.problems(again, paths) == []


def test_a_marker_quoted_in_prose_is_not_a_block(repo):
    _base(repo)
    audit = _unit(repo)
    audit.write_text(AUDIT.format(block=f"The tool writes between `{lookup.START}` and `{lookup.END}`."),
                     encoding="utf-8")
    assert lookup.problems(audit.read_text(encoding="utf-8"), ["src/a.py"])[0].startswith(
        "has no do-not-repeat lookup block")
    lookup.write(repo, config.load(repo)[1], audit, now="2026-03-11T00:00:00Z")
    text = audit.read_text(encoding="utf-8")
    assert f"`{lookup.START}`" in text and "src/a.py:" in _fence(text)


BLOCK = """<!-- lookup:auto:start -->
```
src/a.py:
  [RULE ] fallback (1 strikes, prose): what fallback says
```

| rule | applied how |
|---|---|
| `fallback` | {answer} |
<!-- lookup:auto:end -->"""

LINT_LOG = """# Change log

- **{date}** The unit
  **Trigger:** [cause:planned files:src/a.py,src/b.py audit:{audit}] the work
"""


def _lint(repo, date, answer="applied", audit="docs/records/audits/X-1-audit.md"):
    repo.configure(grammar={"adopted": "2026-03-01", "lookup_from": "2026-03-10"})
    for name in ("a.py", "b.py"):
        (repo / "src").mkdir(exist_ok=True)
        (repo / "src" / name).write_text("x = 1\n")
    (repo / "rig" / "rules" / "fallback.md").write_text(RULE.format(name="fallback", occ=""))
    record = repo / "docs" / "records" / "audits" / "X-1-audit.md"
    record.parent.mkdir(parents=True, exist_ok=True)
    record.write_text(AUDIT.format(block=BLOCK.format(answer=answer)), encoding="utf-8")
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(LINT_LOG.format(date=date, audit=audit))
    root, cfg = config.load(repo)
    return causal_lint.lint(root, cfg)[0]


def test_the_lint_fails_a_path_the_block_does_not_cover(repo):
    failures = _lint(repo, "2026-03-10")
    assert [f for f in failures if "lookup" in f] == [
        "2026-03-10 (line 3): audit:docs/records/audits/X-1-audit.md: the lookup does not cover src/b.py: "
        "run `rig lookup --write <audit>` again"]


def test_the_lint_fails_a_rule_left_unanswered(repo):
    failures = _lint(repo, "2026-03-11", answer="")
    assert any("rule fallback is not answered" in f for f in failures)


def test_the_lint_passes_an_entry_before_lookup_from_and_a_waived_audit(repo):
    assert not [f for f in _lint(repo, "2026-03-09", answer="") if "lookup" in f or "audit:" in f]
    assert not [f for f in _lint(repo, "2026-03-11", answer="", audit="waived") if "lookup" in f or "audit:" in f]


def test_the_lint_fails_an_entry_with_no_audit_record(repo):
    failures = _lint(repo, "2026-03-11", audit="docs/records/audits/missing.md")
    assert any("audit:docs/records/audits/missing.md does not exist" in f for f in failures)


def test_a_harness_log_entry_is_not_checked(repo):
    """`rig init` and `rig update` write the harness log; no lookup precedes them."""
    _lint(repo, "2026-03-09")
    (repo / "docs" / "history" / "harness-log.md").write_text(
        "# Harness log\n\n- **2026-03-11** X-2: Harness updated\n  **Trigger:** [cause:planned] brought up to date\n")
    root, cfg = config.load(repo)
    assert not [f for f in causal_lint.lint(root, cfg)[0] if "audit" in f]
