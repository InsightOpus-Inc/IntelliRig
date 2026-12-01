"""Updating an installed harness: the machinery is replaced, what the project decided is kept."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(SOURCE), str(SOURCE / "core")]

import update                                              # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-"}


def run(target, *args):
    return subprocess.run([sys.executable, str(SOURCE / "install.py"), "--target", str(target), *args],
                          capture_output=True, text=True, env=ENV)


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV)


@pytest.fixture
def project(tmp_path):
    """A project bootstrapped earlier, with work of its own done since."""
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    assert run(target, "--answers", str(answers)).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    return target


def age(target):
    """Make the install look like an older one, and add what a project adds of its own."""
    (target / "rig/tools/rig/bench.py").unlink()                                     # a tool the old source lacked
    (target / "rig/rules/practice/a-person-makes-the-ruling.md").unlink()            # a rule it lacked
    manifest = target / ".githooks/fast-gates.txt"
    text = "".join(ln for ln in manifest.read_text().splitlines(keepends=True) if "rig.enforcers" not in ln)
    text = text.replace("python -m rig.librarian --check", "# off: python -m rig.librarian --check  # too slow here")
    manifest.write_text(text + "git diff --cached --check\n")                    # the project's own gate, and one it switched off
    guard = target / ".claude/hooks/guard-rules.json"
    doc = json.loads(guard.read_text())
    doc["rules"].pop("person_only_rulings")
    guard.write_text(json.dumps(doc))
    rule = target / "rig/rules/practice/never-truncate-a-gate.md"
    rule.write_text(rule.read_text().replace("occurrences: []", 'occurrences: ["2026-05-01"]'))   # a strike recorded here
    (target / "rig/tools/rig/status.py").write_text("# an old version\nRIG = {}\n")
    cfg = json.loads((target / "rig.config.json").read_text())
    cfg["owner_role"] = "maintainer"
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    (target / "rig/rules/local/ours.md").write_text(
        "---\ndescription: ours\ntransfer: craft\norigin: induced\nenforcement: {kind: prose, ref: judgment}\n"
        "occurrences: [\"2026-05-02\"]\n---\nbody\n")
    (target / "CLAUDE.md").write_text("# Our project\n\nOur own notes.\n\n" + (target / "CLAUDE.md").read_text()
                                      .replace("## Harness", "## Harness\n\nAN OLD LINE"))


def test_a_dry_run_says_what_would_change_and_writes_nothing(project):
    age(project)
    before = git(project, "status", "--porcelain").stdout
    out = run(project, "--update", "--dry-run")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "rig/tools/rig/bench.py" in out.stdout and "python -m rig.enforcers --check" in out.stdout
    # Kept either way: "changed in this project" when the source is a git checkout that can show what the
    # file was at install, "differs from the source" when it cannot.
    assert "never-truncate-a-gate.md: " in out.stdout.split("kept as the project has them")[1]
    assert "Dry run: nothing was written." in out.stdout
    assert git(project, "status", "--porcelain").stdout == before


def test_an_update_replaces_the_machinery_and_keeps_what_the_project_decided(project):
    age(project)
    ours = (project / "rig/rules/local/ours.md").read_text()
    constitution = (project / "rig/constitution.md").read_text()
    out = run(project, "--update")
    assert out.returncode == 0, out.stdout + out.stderr

    # Machinery: replaced or restored.
    assert "an old version" not in (project / "rig/tools/rig/status.py").read_text()
    assert (project / "rig/tools/rig/bench.py").is_file()
    assert "person_only_rulings" in json.loads((project / ".claude/hooks/guard-rules.json").read_text())["rules"]
    new_rule = (project / "rig/rules/practice/a-person-makes-the-ruling.md").read_text()
    assert 'ref: "guard:person_only_rulings"' in new_rule                                # added, and recorded as enforced

    # Gates: the missing one is added in its place; the project's own line and its switched-off gate are untouched.
    lines = [ln.strip() for ln in (project / ".githooks/fast-gates.txt").read_text().splitlines()]
    assert "python -m rig.enforcers --check" in lines and lines[-1] == "git diff --cached --check"
    assert "# off: python -m rig.librarian --check  # too slow here" in lines and "python -m rig.librarian --check" not in lines
    assert lines.index("python -m rig.constitution --check") < lines.index("python -m rig.enforcers --check") \
        < lines.index("python -m rig.scorecard --check")

    # Judgment: never touched.
    assert json.loads((project / "rig.config.json").read_text())["owner_role"] == "maintainer"
    assert (project / "rig/rules/local/ours.md").read_text() == ours
    assert (project / "rig/constitution.md").read_text() == constitution
    assert 'occurrences: ["2026-05-01"]' in (project / "rig/rules/practice/never-truncate-a-gate.md").read_text()
    assert "never-truncate-a-gate.md" in out.stdout.split("kept as the project has them")[1]

    # The instruction file: the project's part is kept, the harness section is current.
    claude = (project / "CLAUDE.md").read_text()
    assert claude.startswith("# Our project\n\nOur own notes.") and "AN OLD LINE" not in claude
    assert claude.count("## Harness") == 1 and "rig/constitution.md" in claude

    # Recorded.
    log = (project / "docs/history/harness-log.md").read_text()
    assert log.index("Harness updated from") < log.index("Harness bootstrapped") and "** H-2: Harness updated from" in log and "** H-1: Harness bootstrapped" in log and log.startswith("# Harness log\n\nOne entry")
    assert "Kept as this project has them: rig/rules/practice/never-truncate-a-gate.md" in log
    assert "- updated: " in (project / "rig/BOOTSTRAP-RECORD.md").read_text()

    # It commits on its own, through every gate.
    git(project, "add", "-A")
    done = git(project, "commit", "-m", "Update the harness")
    assert done.returncode == 0, done.stderr
    assert run(project, "--update", "--dry-run").stdout.count("replaced (0)") == 1       # and then there is nothing left to do


def test_where_plans_are_required_the_update_drafts_one_for_the_owner(project):
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["plan"] = {"enforce": True}
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    log = project / "docs/history/harness-log.md"                   # a change to the harness is logged
    head, rest = log.read_text().split("\n- ", 1)
    log.write_text(f"{head}\n- **2026-05-02** H-2: Plans required\n  **Trigger:** [cause:owner] the owner turned plans on\n\n- {rest}")
    status = project / "rig/tools/rig/status.py"                    # committed as an older install would have it,
    status.write_text("# an old version\n" + status.read_text())    # so the update has code to change
    subprocess.run([sys.executable, "rig/tools/rig", "regen"], cwd=project, capture_output=True, env=ENV, check=True)
    git(project, "add", "-A")
    on = git(project, "commit", "-m", "require plans")              # a commit may turn plans on by itself
    assert on.returncode == 0, on.stdout + on.stderr
    out = run(project, "--update")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Plans are required here" in out.stdout
    (plan,) = (project / "docs/records/plans").glob("H-*-plan.md")
    rel = plan.relative_to(project).as_posix()
    assert f"plan:{rel}]" in (project / "docs/history/harness-log.md").read_text()      # the entry closes it on commit
    git(project, "add", "-A")
    refused = git(project, "commit", "-m", "Update the harness")
    assert refused.returncode != 0 and "approved" in refused.stderr                      # not until the owner approves


@pytest.mark.parametrize("rel, cur, new, old, verdict", [
    ("rig/rules/craft/r.md", None, "new", None, "add"),
    ("rig/rules/craft/r.md", "same", "same", "old", "same"),
    ("rig/rules/craft/r.md", "old", "new", "old", "replace"),            # the project never changed it
    ("rig/rules/craft/r.md", "mine", "new", "old", "keep"),              # the project changed it
    ("rig/rules/craft/r.md", "old", "new", None, "keep"),                # cannot tell: keep
    ("docs/templates/plan.md", "old\r\n", "new\n", "old\n", "replace"),  # line endings are not a change
    ("rig/tools/rig/x.py", "mine", "new", "old", "replace"),             # machinery is replaced, and it says so
    ("rig/tools/rig/x.py", "old", "new", None, "replace"),
])
def test_each_shipped_file_is_reconciled_three_ways(rel, cur, new, old, verdict):
    got, why = update.decide(rel, cur, new, old, {})
    assert got == verdict
    if (rel, cur) == ("rig/tools/rig/x.py", "mine"):
        assert "that change is gone" in why


def test_a_rule_the_installer_promoted_still_counts_as_unchanged():
    old = "---\nname: r\nenforcement:\n  kind: prose\n  ref: x\ntrigger: []\n---\nold body\n"
    new = old.replace("old body", "new body")
    guard = {"g1": {"rule": "r"}}
    installed = update.promoted(old, "r", guard)
    assert 'ref: "guard:g1"' in installed and installed != old
    assert update.decide("rig/rules/practice/r.md", installed, new, old, guard)[0] == "replace"
    assert update.decide("rig/rules/practice/r.md", update.promoted(new, "r", guard), new, old, guard)[0] == "same"


def test_a_project_not_installed_by_the_installer_is_told_so(tmp_path):
    (tmp_path / "rig.config.json").write_text("{}")
    out = run(tmp_path, "--update")
    assert out.returncode == 1 and "BOOTSTRAP-RECORD.md is missing" in out.stdout


def test_a_document_class_the_project_recorded_is_not_a_change_to_the_document():
    """Seen on a real project: classifying documents wrote a class into every template, and each then
    looked changed, so none would ever have taken a newer text."""
    block = 'librarian:\n  class: template\n  as_of: "2026-11-29"\n'
    plain, meta = "# Runbook\nold\n", "---\nname: x-plan\napproved:\n  by: null\n---\n# Plan\nold\n"
    classed_plain = f"---\n{block}---\n{plain}"
    classed_meta = meta.replace("---\n# Plan", f"{block}---\n# Plan")
    assert update.split_class(classed_plain) == (plain, block) and update.split_class(classed_meta) == (meta, block)
    assert update.split_class(plain) == (plain, "") and update.split_class(meta) == (meta, "")
    assert update.with_class(plain, block) == classed_plain and update.with_class(meta, block) == classed_meta
    for original, classed in ((plain, classed_plain), (meta, classed_meta)):
        cur, kept = update.split_class(classed)
        new = original.replace("old", "new")
        assert update.decide("docs/templates/x.md", cur, new, original, {})[0] == "replace"
        assert update.with_class(new, kept) == classed.replace("old", "new")           # the class comes back


def test_a_second_update_over_an_uncommitted_one_is_refused(project):
    (project / "rig/tools/rig/status.py").write_text("# an old version\nRIG = {}\n")
    assert run(project, "--update").returncode == 0
    (project / "rig/tools/rig/status.py").write_text("# an old version\nRIG = {}\n")
    again = run(project, "--update")
    assert again.returncode == 1 and "an earlier update is applied here and not committed" in again.stdout
    assert (project / "docs/history/harness-log.md").read_text().count("Harness updated from") == 1


def test_a_shipped_rule_that_resembles_a_local_one_is_put_to_the_owner(project):
    """Found live: the source shipped a rule a project had already written under another name."""
    (project / "rig/rules/practice/never-test-a-tool-against-a-real-record.md").unlink()     # the old source lacked it
    (project / "rig/rules/local/test-a-harness-tool-on-a-copy.md").write_text(
        "---\nname: test-a-harness-tool-on-a-copy\ndescription: \"Never test a harness tool by running a write against a "
        "real record (a plan, a log, a rule); a write you expected to be refused can succeed and put an unmeasured result "
        "on the record. Test on a copy\"\ntransfer: practice\norigin: ruled\nenforcement: {kind: prose, ref: prose}\n"
        "trigger: [\"wanting to know whether a harness tool refuses a write\"]\nrelates: []\n"
        "occurrences: [\"2026-11-30\"]\n---\nbody\n")
    (project / "rig/rules/local/unrelated.md").write_text(
        "---\nname: unrelated\ndescription: \"Colours on the pricing page come from the theme file\"\ntransfer: craft\n"
        "origin: induced\nenforcement: {kind: prose, ref: prose}\ntrigger: [\"styling a page\"]\nrelates: []\n"
        "occurrences: []\n---\nbody\n")
    out = run(project, "--update", "--dry-run").stdout
    assert "added rules that resemble one this project wrote (1): the owner decides" in out
    assert "never-test-a-tool-against-a-real-record  resembles local  test-a-harness-tool-on-a-copy" in out
    assert "keep both (the usual answer)" in out and "forgotten:<local rule>" in out and "do not choose for them" in out
    assert "unrelated" not in out.split("added rules that resemble")[1].split("never touched")[0]


def test_a_rule_enforced_by_two_guard_entries_is_unchanged_under_either(project):
    """Found live: an earlier installer recorded the second entry, the update expected the first, and the rule
    was listed as changed in a project that had never touched it."""
    import update
    guard = json.loads((SOURCE / "adapters/claude-code/guard-rules.json").read_text())["rules"]
    name = "what-is-worth-remembering-goes-in-the-repository"
    ids = [rid for rid, e in guard.items() if e["rule"] == name]
    assert len(ids) == 2
    src = (SOURCE / "rules/practice" / f"{name}.md").read_text()
    rel = f"rig/rules/practice/{name}.md"
    for rid in ids:
        installed = update.promoted(src, name, {rid: guard[rid]})
        assert update.decide(rel, installed, src, src, guard) == ("same", "")
    assert f'ref: "guard:{ids[0]}"' in (project / rel).read_text()               # a fresh install names the first
    assert update.decide(rel, src.replace("occurrences: []", 'occurrences: ["2026-05-01"]'), src, src, guard)[0] == "keep"


def test_the_installer_dates_its_records_in_utc():
    import install
    from datetime import datetime, timezone
    assert install.utc_today() == datetime.now(timezone.utc).date().isoformat()


def test_an_update_brings_the_license_to_an_install_made_before_it(project):
    for name in ("LICENSE", "NOTICE"):
        (project / "rig/tools" / name).unlink(missing_ok=True)                  # an install from before H-9
    out = run(project, "--update")
    assert out.returncode == 0, out.stdout + out.stderr
    for name in ("LICENSE", "NOTICE"):
        assert (project / "rig/tools" / name).read_text(encoding="utf-8") == (SOURCE / name).read_text(encoding="utf-8")
