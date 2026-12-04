"""`rig update`: a project's harness is brought up to the running package. What IntelliRig shipped is updated
where the project never changed it; what the project decided is kept. A project an older IntelliRig set up by
copying its code into the tree is moved onto the package, each copied file checked against what was shipped."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)

from intellirig import __version__, update                                     # noqa: E402

BASE = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-"}
BASE.pop("PYTHONPATH", None)
ENV = {**BASE, "PYTHONPATH": CORE}                    # the package installed: importable by the hooks' interpreter


def rig(target, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=target, capture_output=True, text=True, env=ENV)


def run(target, *args):
    """`rig update` for the project at target."""
    return rig(target, "update", "--target", str(target), *args)


def git(target, *args, env=ENV):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=env)


def sha(text):
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


@pytest.fixture
def project(tmp_path):
    """A project set up by the package earlier, with work of its own done since."""
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    return target


def age(target):
    """Make the install look like one from an older version, and add what a project adds of its own."""
    (target / "rig/rules/practice/a-person-makes-the-ruling.md").unlink()            # a rule the old version lacked
    manifest = target / ".githooks/fast-gates.txt"
    text = "".join(ln for ln in manifest.read_text().splitlines(keepends=True) if "intellirig.enforcers" not in ln)
    text = text.replace("python -m intellirig.librarian --check", "# off: python -m intellirig.librarian --check  # too slow here")
    manifest.write_text(text + "git diff --cached --check\n")                    # the project's own gate, and one it switched off
    guard = target / "rig/guard-rules.json"
    doc = json.loads(guard.read_text())
    doc["rules"].pop("person_only_rulings")
    guard.write_text(json.dumps(doc))
    rule = target / "rig/rules/practice/never-truncate-a-gate.md"
    rule.write_text(rule.read_text().replace("occurrences: []", 'occurrences: ["2026-05-01"]'))   # a strike recorded here
    cfg = json.loads((target / "rig.config.json").read_text())
    cfg["owner_role"] = "maintainer"
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    (target / "rig/rules/local/ours.md").write_text(
        "---\ndescription: ours\ntransfer: craft\norigin: induced\nenforcement: {kind: prose, ref: judgment}\n"
        "occurrences: [\"2026-05-02\"]\n---\nbody\n")
    (target / "CLAUDE.md").write_text("# Our project\n\nOur own notes.\n\n" + (target / "CLAUDE.md").read_text()
                                      .replace("## Harness", "## Harness\n\nAN OLD LINE"))


def as_shipped_earlier(target, rel, text):
    """A shipped file as an older version wrote it: its text, and the record of what was written."""
    (target / rel).write_text(text)
    record = target / "rig/records/shipped.json"
    doc = json.loads(record.read_text())
    doc["files"][rel] = sha(text)
    record.write_text(json.dumps(doc, indent=2))


def test_the_readme_setup_section_takes_the_current_text_and_the_rest_is_kept(tmp_path):
    """A25: where the requirement lives in the README (a Node project), the update rewrites its setup section."""
    from intellirig import init as inst
    target = tmp_path / "web"
    target.mkdir()
    (target / "package.json").write_text('{"name": "web", "version": "0.1.0"}\n')
    (target / "README.md").write_text("# Web\n\nOur intro.\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"]}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    readme = target / "README.md"
    text = readme.read_text()
    assert inst.SETUP_MARK in text
    older = (text[:text.index(inst.SETUP_MARK)] + inst.SETUP_MARK + "\n## Development setup\n\n"
             "Every member, once per clone: install the development requirements.\n\n## Licence\n\nOurs.\n")
    readme.write_text(older)                                               # the section as an earlier wheel wrote it
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    out = run(target)
    assert out.returncode == 0, out.stdout + out.stderr
    now = readme.read_text()
    assert "Every member, once per clone" not in now
    assert inst.setup_block("readme", None).strip() in now
    assert now.startswith("# Web\n\nOur intro.\n") and now.endswith("## Licence\n\nOurs.\n") and now.count(inst.SETUP_MARK) == 1


def test_a_dry_run_says_what_would_change_and_writes_nothing(project):
    age(project)
    before = git(project, "status", "--porcelain").stdout
    out = run(project, "--dry-run")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "rig/rules/practice/a-person-makes-the-ruling.md" in out.stdout and "python -m intellirig.enforcers --check" in out.stdout
    assert "never-truncate-a-gate.md: " in out.stdout.split("kept as the project has them")[1]
    assert f"-> intellirig {__version__}" in out.stdout and "Dry run: nothing was written." in out.stdout
    assert git(project, "status", "--porcelain").stdout == before


def test_an_update_restores_what_was_shipped_and_keeps_what_the_project_decided(project):
    age(project)
    ours = (project / "rig/rules/local/ours.md").read_text()
    constitution = (project / "rig/constitution.md").read_text()
    out = run(project)
    assert out.returncode == 0, out.stdout + out.stderr

    # What was shipped: restored.
    assert "person_only_rulings" in json.loads((project / "rig/guard-rules.json").read_text())["rules"]
    new_rule = (project / "rig/rules/practice/a-person-makes-the-ruling.md").read_text()
    assert 'ref: "guard:person_only_rulings"' in new_rule                                # added, and recorded as enforced

    # Gates: the missing one is added in its place; the project's own line and its switched-off gate are untouched.
    lines = [ln.strip() for ln in (project / ".githooks/fast-gates.txt").read_text().splitlines()]
    assert "python -m intellirig.enforcers --check" in lines and lines[-1] == "git diff --cached --check"
    assert "# off: python -m intellirig.librarian --check  # too slow here" in lines and "python -m intellirig.librarian --check" not in lines
    assert lines.index("python -m intellirig.constitution --check") < lines.index("python -m intellirig.enforcers --check") \
        < lines.index("python -m intellirig.scorecard --check")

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
    assert log.index("Harness updated from") < log.index("Harness bootstrapped") and "** H-2: Harness updated from" in log
    assert "Kept as this project has them: rig/rules/practice/never-truncate-a-gate.md" in log
    assert f"to intellirig {__version__}" in (project / "rig/BOOTSTRAP-RECORD.md").read_text()

    # It commits on its own, through every gate, and then there is nothing left to do.
    git(project, "add", "-A")
    done = git(project, "commit", "-m", "Update the harness")
    assert done.returncode == 0, done.stderr
    again = run(project, "--dry-run").stdout
    assert "rules and templates updated (0)" in again and "added (0)" in again and "gates added (0)" in again
    assert "never-truncate-a-gate.md" in again.split("kept as the project has them")[1]     # still the project's, still kept


def test_a_file_the_project_never_changed_takes_the_new_text_and_a_changed_one_is_kept(project):
    """Told apart by rig/records/shipped.json, the record of what IntelliRig wrote: no clone of the source needed."""
    as_shipped_earlier(project, "docs/templates/runbook.md", "# Runbook\nas an older version shipped it\n")
    (project / "docs/templates/plan.md").write_text("# Plan\nour own template\n")
    out = run(project)
    assert out.returncode == 0, out.stdout + out.stderr
    assert (project / "docs/templates/runbook.md").read_text() == (SOURCE / "templates/runbook.md").read_text()
    assert (project / "docs/templates/plan.md").read_text() == "# Plan\nour own template\n"
    kept = out.stdout.split("kept as the project has them")[1]
    assert "docs/templates/plan.md: " in kept and "runbook" not in kept
    record = json.loads((project / "rig/records/shipped.json").read_text())["files"]
    assert record["docs/templates/runbook.md"] == sha((SOURCE / "templates/runbook.md").read_text())


def test_where_plans_are_required_the_update_drafts_one_for_the_owner(project):
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["plan"] = {"enforce": True}
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    log = project / "docs/history/harness-log.md"                   # a change to the harness is logged
    head, rest = log.read_text().split("\n- ", 1)
    log.write_text(f"{head}\n- **2026-05-02** H-2: Plans required\n  **Trigger:** [cause:owner] the owner turned plans on\n\n- {rest}")
    assert rig(project, "regen").returncode == 0
    git(project, "add", "-A")
    on = git(project, "commit", "-m", "require plans")              # a commit may turn plans on by itself
    assert on.returncode == 0, on.stdout + on.stderr
    (project / "rig/rules/practice/a-person-makes-the-ruling.md").unlink()    # so the update has something to do
    out = run(project)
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
])
def test_each_shipped_file_is_reconciled_three_ways(rel, cur, new, old, verdict):
    assert update.decide(rel, cur, new, old, {})[0] == verdict


def test_a_rule_the_installer_promoted_still_counts_as_unchanged():
    old = "---\nname: r\nenforcement:\n  kind: prose\n  ref: x\ntrigger: []\n---\nold body\n"
    new = old.replace("old body", "new body")
    guard = {"g1": {"rule": "r"}}
    installed = update.promoted(old, "r", guard)
    assert 'ref: "guard:g1"' in installed and installed != old
    assert update.decide("rig/rules/practice/r.md", installed, new, old, guard)[0] == "replace"
    assert update.decide("rig/rules/practice/r.md", update.promoted(new, "r", guard), new, old, guard)[0] == "same"


def test_a_project_not_set_up_by_intellirig_is_told_so(tmp_path):
    (tmp_path / "rig.config.json").write_text("{}")
    out = run(tmp_path)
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
    rule = project / "rig/rules/practice/a-person-makes-the-ruling.md"
    rule.unlink()
    assert run(project).returncode == 0
    rule.unlink()
    again = run(project)
    assert again.returncode == 1 and "an earlier update is applied here and not committed" in again.stdout
    assert (project / "docs/history/harness-log.md").read_text().count("Harness updated from") == 1


def test_a_shipped_rule_that_resembles_a_local_one_is_put_to_the_owner(project):
    """Found live: the source shipped a rule a project had already written under another name."""
    (project / "rig/rules/practice/never-test-a-tool-against-a-real-record.md").unlink()     # the old version lacked it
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
    out = run(project, "--dry-run").stdout
    assert "added rules that resemble one this project wrote (1): the owner decides" in out
    assert "never-test-a-tool-against-a-real-record  resembles local  test-a-harness-tool-on-a-copy" in out
    assert "keep both (the usual answer)" in out and "forgotten:<local rule>" in out and "do not choose for them" in out
    assert "unrelated" not in out.split("added rules that resemble")[1].split("never touched")[0]


def test_a_rule_enforced_by_two_guard_entries_is_unchanged_under_either(project):
    """Found live: an earlier installer recorded the second entry, the update expected the first, and the rule
    was listed as changed in a project that had never touched it."""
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
    from datetime import datetime, timezone
    from intellirig import init
    assert init.utc_today() == datetime.now(timezone.utc).date().isoformat()


def test_an_update_to_a_version_that_is_not_running_is_refused(project):
    out = run(project, "--to", "0.0.1")
    assert out.returncode != 0 and f"IntelliRig {__version__} is running, not 0.0.1" in out.stdout
    assert git(project, "status", "--porcelain").stdout == ""


def test_a_pack_is_switched_on_by_an_update(project):
    out = run(project, "--add-pack", "supply-chain")
    assert out.returncode == 0, out.stdout + out.stderr
    cfg = json.loads((project / "rig.config.json").read_text())
    assert cfg["packs"] == ["supply-chain"] and (project / "rig/supply-chain.json").is_file()
    assert "intellirig.packs.supply_chain.pins --check" in (project / ".githooks/fast-gates.txt").read_text()
    assert "no pack named 'nope'" in run(project, "--add-pack", "nope", "--dry-run").stdout
    git(project, "add", "-A")
    done = git(project, "commit", "-m", "Switch on the supply-chain pack")
    assert done.returncode == 0, done.stderr


# --------------------------------------------- a project an older IntelliRig set up by copying its code

def last_copying_commit() -> str | None:
    """The last commit of this repository whose installer copied the code into the project: the parent of the
    commit that removed install.py, or HEAD while that removal is not committed."""
    gone = subprocess.run(["git", "log", "--diff-filter=D", "--format=%H", "-1", "--", "install.py"], cwd=SOURCE,
                          capture_output=True, text=True).stdout.strip()
    ref = f"{gone}^" if gone else "HEAD"
    has = subprocess.run(["git", "cat-file", "-e", f"{ref}:install.py"], cwd=SOURCE, capture_output=True)
    return ref if has.returncode == 0 else None


@pytest.fixture(scope="module")
def old_source(tmp_path_factory):
    ref = last_copying_commit()
    if ref is None:
        pytest.skip("this clone does not hold the commit of the copying installer")
    clone = tmp_path_factory.mktemp("oldsrc") / "IntelliRig"
    assert git(SOURCE, "clone", "-q", "--no-checkout", str(SOURCE), str(clone), env=BASE).returncode == 0
    sha_ = git(SOURCE, "rev-parse", ref, env=BASE).stdout.strip()
    assert git(clone, "-c", "core.autocrlf=false", "checkout", "-q", sha_, env=BASE).returncode == 0
    return clone


@pytest.fixture
def old_project(tmp_path, old_source):
    """Set up by the copying installer and committed through its own gates, as projects were before H-11."""
    target = tmp_path / "old"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    git(target, "init", "-q", env=BASE)
    git(target, "config", "core.autocrlf", "false", env=BASE)
    answers = tmp_path / "old-answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code", "codex"], "stack": ["python"]}))
    r = subprocess.run([sys.executable, str(old_source / "install.py"), "--target", str(target), "--answers", str(answers)],
                       capture_output=True, text=True, env=BASE)
    assert r.returncode == 0, r.stdout + r.stderr
    git(target, "add", "-A", env=BASE)
    c = git(target, "commit", "-m", "H-1: Bootstrap the harness", env=BASE)
    assert c.returncode == 0, c.stdout + c.stderr
    assert (target / "rig/tools").is_dir() and (target / ".claude/hooks").is_dir()
    return target


def test_an_old_project_moves_to_the_package_and_keeps_every_artifact(old_project, old_source):
    keep = {p.relative_to(old_project).as_posix(): p.read_bytes()
            for d in ("rig/rules", "docs") for p in (old_project / d).rglob("*") if p.is_file()}
    keep["rig/constitution.md"] = (old_project / "rig/constitution.md").read_bytes()
    out = run(old_project, "--source", str(old_source))
    assert out.returncode == 0, out.stdout + out.stderr
    assert "removed: the copied code of an older install, each file checked against what was shipped" in out.stdout
    for gone in ("rig/tools", ".claude/hooks", ".codex/hooks", ".githooks/pre-commit", ".githooks/commit-msg"):
        assert not (old_project / gone).exists(), gone
    assert git(old_project, "config", "--get", "core.hooksPath").stdout.strip() == ""
    assert "intellirig-hook: written by rig join" in (old_project / ".git/hooks/pre-commit").read_text()
    cfg = json.loads((old_project / "rig.config.json").read_text())
    assert cfg["requires"][0] == f"intellirig=={__version__}" and not cfg.get("registry", {}).get("tools_dir")
    settings = json.loads((old_project / ".claude/settings.json").read_text())
    assert all(h["command"].startswith("rig guard claude-code") for g in settings["hooks"]["PreToolUse"] for h in g["hooks"])
    assert (old_project / "rig/guard-rules.json").is_file()
    code = [p.relative_to(old_project).as_posix() for p in old_project.rglob("*")                 # A4, for an update
            if p.is_file() and not p.relative_to(old_project).as_posix().startswith(".git/")
            and (p.suffix in (".py", ".pyc", ".sh", ".ps1", ".cmd") or p.read_bytes()[:2] == b"#!")]
    assert code == ["src/app.py"], code
    assert (old_project / "rig/constitution.md").read_bytes() == keep["rig/constitution.md"]
    for rel in (r for r in keep if r.startswith(("rig/rules/local/", "docs/history/change-log.md"))):
        assert (old_project / rel).read_bytes() == keep[rel], rel
    git(old_project, "add", "-A")
    done = git(old_project, "commit", "-m", "Move the harness to the IntelliRig package")
    assert done.returncode == 0, done.stdout + done.stderr
    (old_project / "src/app.py").write_text("x = 2\n")                          # and the project goes on as before
    git(old_project, "add", "-A")
    assert git(old_project, "commit", "-m", "a product change").returncode == 0


def test_an_old_project_whose_copied_code_was_changed_is_not_moved(old_project, old_source):
    status = old_project / "rig/tools" / next(p.name for p in (old_project / "rig/tools").iterdir() if p.is_dir()) / "status.py"
    status.write_text(status.read_text() + "\n# a fix made here\n")
    before = git(old_project, "status", "--porcelain").stdout
    out = run(old_project, "--source", str(old_source))
    assert out.returncode == 1 and "STOPPED" in out.stdout
    assert f"{status.relative_to(old_project).as_posix()}: changed in this project since it was shipped" in out.stdout
    assert git(old_project, "status", "--porcelain").stdout == before and (old_project / "rig/tools").is_dir()


def test_an_old_project_cannot_be_moved_without_the_source_it_came_from(old_project, monkeypatch):
    """Installed from a wheel, there is no clone to read what was shipped from: the person names one."""
    monkeypatch.setattr(update.shipped, "from_clone", lambda: False)
    said = []
    assert update.main(["--target", str(old_project)], say=said.append) == 1
    out = "\n".join(said)
    assert "cannot be checked against what was shipped" in out
    assert "rig update --source <path to the clone>" in out and (old_project / "rig/tools").is_dir()
