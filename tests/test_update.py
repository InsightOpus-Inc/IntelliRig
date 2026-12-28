"""`rig update`: a project's harness is brought up to the running package: the requirement, the gates, the hook
settings and the imported seeds. What the project decided is kept. A project laid out before seeds is refused
and set up again (H-12, decision 11). The seeds update itself is tested in tests/test_seeds.py."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from intellirig import __version__, update                                     # noqa: E402
import update_answers                                                          # noqa: E402
from update_answers import IN_PLACE                                            # noqa: E402

BASE = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-"}
BASE.pop("PYTHONPATH", None)
ENV = {**BASE, "PYTHONPATH": CORE}                    # the package installed: importable by the hooks' interpreter


def rig(target, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=target, capture_output=True, text=True,
                          env=ENV, stdin=subprocess.DEVNULL)          # no terminal: a question is never answered here


def run(target, *args):
    """`rig update` for the project at target."""
    return rig(target, "update", "--target", str(target), *args)


def answered(target, answers, *args):
    """`rig update` for the project at target, with a person answering each question in turn (H-30, decision 5)."""
    return update_answers.answered(target, answers, ENV, *args)


def git(target, *args, env=ENV):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=env)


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
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    return target


def age(target):
    """Make the install look like one from an older version, and add what a project adds of its own."""
    manifest = target / ".githooks/fast-gates.txt"
    text = "".join(ln for ln in manifest.read_text().splitlines(keepends=True) if "intellirig.enforcers" not in ln)
    text = text.replace("python -m intellirig.librarian --check", "# off: python -m intellirig.librarian --check  # too slow here")
    manifest.write_text(text + "git diff --cached --check\n")                    # the project's own gate, and one it switched off
    overlay = target / "rig/rules/never-truncate-a-gate.md"                       # a strike recorded here
    overlay.write_text("---\nextends: intellirig/never-truncate-a-gate@" + __version__ + "\noccurrences: [\"2026-05-01\"]\n---\n")
    cfg = json.loads((target / "rig.config.json").read_text())
    cfg["owner_role"] = "maintainer"
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    (target / "rig/rules/local/ours.md").write_text(
        "---\ndescription: ours\ntransfer: craft\norigin: induced\nenforcement: {kind: prose, ref: judgment}\n"
        "occurrences: [\"2026-05-02\"]\n---\nbody\n\n**How to apply.** Ours.\n")
    (target / "CLAUDE.md").write_text("# Our project\n\nOur own notes.\n\n" + (target / "CLAUDE.md").read_text()
                                      .replace("## Harness", "## Harness\n\nAN OLD LINE"))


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
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    out = run(target, "--refresh")                          # at the version running: H-30, decision 4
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
    assert "python -m intellirig.enforcers --check" in out.stdout
    assert f"seeds intellirig: {__version__} -> {__version__}" in out.stdout
    assert f"-> intellirig {__version__}" in out.stdout and "Dry run: nothing was written." in out.stdout
    assert git(project, "status", "--porcelain").stdout == before


def test_an_update_keeps_what_the_project_decided(project):
    age(project)
    keep = {rel: (project / rel).read_bytes() for rel in ("rig/rules/local/ours.md", "rig/constitution.md",
                                                          "rig/rules/never-truncate-a-gate.md", "rig/guard-rules.json")}
    seeds_before = {p.relative_to(project).as_posix(): p.read_bytes() for p in (project / "rig/seeds").rglob("*") if p.is_file()}
    out = answered(project, IN_PLACE)
    assert out.returncode == 0, out.stdout + out.stderr

    # Gates: the missing one is added in its place; the project's own line and its switched-off gate are untouched.
    lines = [ln.strip() for ln in (project / ".githooks/fast-gates.txt").read_text().splitlines()]
    assert "python -m intellirig.enforcers --check" in lines and lines[-1] == "git diff --cached --check"
    assert "# off: python -m intellirig.librarian --check  # too slow here" in lines and "python -m intellirig.librarian --check" not in lines
    assert lines.index("python -m intellirig.constitution --check") < lines.index("python -m intellirig.enforcers --check") \
        < lines.index("python -m intellirig.scorecard --check")

    # Judgment: never touched. The seeds, at the same version, are as they were.
    assert json.loads((project / "rig.config.json").read_text())["owner_role"] == "maintainer"
    # The project's own rule had no `index:`: it is filed, one line added, nothing else changed (H-16 Amendment 1).
    filed = keep.pop("rig/rules/local/ours.md").decode().splitlines()
    now = (project / "rig/rules/local/ours.md").read_bytes().decode().splitlines()
    assert [ln for ln in now if ln not in filed] == ["index: {section: \"This project's rules\", order: 1}"] \
        and len(now) == len(filed) + 1
    for rel, data in keep.items():
        assert (project / rel).read_bytes() == data, rel
    assert {p.relative_to(project).as_posix(): p.read_bytes() for p in (project / "rig/seeds").rglob("*") if p.is_file()} \
        == seeds_before

    # The instruction file: the project's part is kept, the harness section is current.
    claude = (project / "CLAUDE.md").read_text()
    assert claude.startswith("# Our project\n\nOur own notes.") and "AN OLD LINE" not in claude
    assert claude.count("## Harness") == 1 and "rig/constitution.md" in claude and "rig/seeds/intellirig/" in claude

    # Recorded.
    log = (project / "docs/history/harness-log.md").read_text()
    assert log.index("Harness updated from") < log.index("Harness bootstrapped") and "** H-2: Harness updated from" in log
    assert f"to intellirig {__version__}" in (project / "rig/BOOTSTRAP-RECORD.md").read_text()

    # It commits on its own, through every gate, and then there is nothing left to do.
    git(project, "add", "-A")
    done = git(project, "commit", "-m", "H-2: Update the harness")
    assert done.returncode == 0, done.stdout + done.stderr
    again = run(project, "--dry-run").stdout
    assert "gates added (0)" in again and "added:" not in again and "changed:" not in again


WORKFLOW = ".github/workflows/intellirig.yml"
OUR_STEP = ["      - name: Our own check", "        run: ./scripts/our-check.sh"]


def an_older_workflow_with_a_step_of_ours(target) -> str:
    """The workflow as the version before wrote it, with a step the project added, as the file's header allows
    with a harness-log entry. Returns the header line of the version before."""
    path = target / WORKFLOW
    text = path.read_text(encoding="utf-8")
    assert f"# Written by IntelliRig {__version__} " in text and "    branches: [main]" in text
    assert git(target, "branch", "-M", "main").returncode == 0     # the branch the workflow names, whatever git's default
    older = text.replace(f"# Written by IntelliRig {__version__} ", "# Written by IntelliRig 0.0.1 ")
    path.write_text(older + "\n".join(OUR_STEP) + "\n", encoding="utf-8", newline="\n")
    return next(ln for ln in older.splitlines() if ln.startswith("# Written by IntelliRig 0.0.1 "))


def test_h39_a7_an_update_names_each_line_of_the_workflow_it_replaces(project):
    """H-39 A7, decision 12: the update writes the workflow whole, and said only "wrote ... for <version>": a step
    a project had added left without a word, and the dry run did not name the file."""
    age(project)
    header = an_older_workflow_with_a_step_of_ours(project)
    held = (project / WORKFLOW).read_bytes()
    named = [header, *OUR_STEP]

    dry = run(project, "--dry-run")
    assert dry.returncode == 0, dry.stdout + dry.stderr
    assert (f"{WORKFLOW}: would replace 3 line(s) the new file does not hold:\n"
            + "".join(f"  | {ln}\n" for ln in named)) in dry.stdout, dry.stdout
    assert "Dry run: nothing was written." in dry.stdout and (project / WORKFLOW).read_bytes() == held

    out = answered(project, IN_PLACE)
    assert out.returncode == 0, out.stdout + out.stderr
    assert (f"wrote {WORKFLOW} for {__version__}: rig gates --ci, IntelliRig pinned\n"
            "it replaced 3 line(s) the new file does not hold:\n"
            + "".join(f"  | {ln}\n" for ln in named)) in out.stdout, out.stdout
    now = (project / WORKFLOW).read_text(encoding="utf-8")
    assert OUR_STEP[0] not in now and f"# Written by IntelliRig {__version__} " in now
    assert "rig update writes this file again for each version, and names every line it replaces" in now

    # A workflow that is already the one this version writes is not mentioned, in a dry run or a real one.
    git(project, "add", "-A")
    assert git(project, "commit", "-m", "H-2: Update the harness").returncode == 0
    again = run(project, "--dry-run", "--refresh")
    assert again.returncode == 0, again.stdout + again.stderr
    assert "would replace" not in again.stdout and WORKFLOW + ":" not in again.stdout, again.stdout
    real = answered(project, IN_PLACE, "--refresh")
    assert "it replaced" not in real.stdout and f"wrote {WORKFLOW}" not in real.stdout, real.stdout


def test_h39_a8_an_update_keeps_the_hook_command_a_project_allowed_in_its_surface(project):
    """H-39 A8, decision 13 (D-H-29-6): a project runs a hook of its own beside the guard, and lists its command in
    the surface, as the surface check asks. Each update merged IntelliRig's entry for the settings file over the
    project's, so the command left the surface and the check then refused the project's own settings."""
    age(project)
    ours = "sh ./scripts/our-stop-hook.sh"
    settings_path, surface_path = project / ".claude/settings.json", project / "rig/surface.json"
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    settings["hooks"]["Stop"] = [{"hooks": [{"type": "command", "command": ours}]}] + settings["hooks"].get("Stop", [])
    settings_path.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    refused = rig(project, "surface")
    assert refused.returncode != 0 and "our-stop-hook" in refused.stdout, refused.stdout   # not on the surface yet
    surface = json.loads(surface_path.read_text(encoding="utf-8"))
    entry = surface["settings_files"][".claude/settings.json"]
    shipped_commands = list(entry["allowed_commands"])
    entry["allowed_commands"] = shipped_commands + [ours]
    surface_path.write_text(json.dumps(surface, indent=2) + "\n", encoding="utf-8")
    assert rig(project, "surface").returncode == 0

    out = answered(project, IN_PLACE)
    assert out.returncode == 0, out.stdout + out.stderr
    after = json.loads(surface_path.read_text(encoding="utf-8"))["settings_files"][".claude/settings.json"]
    assert ours in after["allowed_commands"] and set(shipped_commands) <= set(after["allowed_commands"]), after
    assert ours in settings_path.read_text(encoding="utf-8")                   # the hook itself was kept, as before
    passed = rig(project, "surface")
    assert passed.returncode == 0, passed.stdout + passed.stderr


def test_h39_a7_the_lines_an_update_replaces_are_the_files_own_each_once_and_in_its_order(tmp_path):
    from intellirig import workflow
    assert workflow.replaced(tmp_path, "none") == []                           # no file: nothing is replaced
    path = tmp_path / WORKFLOW
    path.parent.mkdir(parents=True)
    new = workflow.text("none", workflow.default_branch(tmp_path), workflow.wheel_hash())
    path.write_text(new, encoding="utf-8", newline="\n")
    assert workflow.replaced(tmp_path, "none") == []                           # the file this version writes
    lines = new.splitlines()
    ours = ["      - name: Ours", "        run: echo one", "", "      - name: Ours", "        run: echo two"]
    path.write_text("\n".join(lines[:8] + ours + lines[8:]) + "\n", encoding="utf-8", newline="\n")
    assert workflow.replaced(tmp_path, "none") == ["      - name: Ours", "        run: echo one", "        run: echo two"]
    assert workflow.replaced_note(["a", "b"]) == "it replaced 2 line(s) the new file does not hold:\n  | a\n  | b"


def test_where_plans_are_required_the_update_drafts_one_for_the_owner(project):
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["plan"] = {"enforce": True}
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    log = project / "docs/history/harness-log.md"                   # a change to the harness is logged
    head, rest = log.read_text().split("\n- ", 1)
    log.write_text(f"{head}\n- **2026-05-02** H-2: Plans required\n  **Trigger:** [cause:owner] the owner turned plans on\n\n- {rest}")
    assert rig(project, "regen").returncode == 0
    git(project, "add", "-A")
    on = git(project, "commit", "-m", "H-2: require plans")              # a commit may turn plans on by itself
    assert on.returncode == 0, on.stdout + on.stderr
    out = run(project, "--refresh")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "Plans are required here" in out.stdout
    (plan,) = (project / "docs/records/plans").glob("H-*-plan.md")
    rel = plan.relative_to(project).as_posix()
    assert f"plan:{rel}]" in (project / "docs/history/harness-log.md").read_text()      # the entry closes it on commit
    # The draft says what this update did and nothing it did not (audit finding 26): no seed waits, no report written.
    draft = plan.read_text()
    assert "Nothing waits for review" in draft and "seed-update.md" not in draft and "{" not in draft
    assert "`rig verify` was run after the update: 0 missing." in draft
    git(project, "add", "-A")
    refused = git(project, "commit", "-m", "H-2: Update the harness")
    assert refused.returncode != 0 and "approved" in refused.stderr                      # not until the owner approves


def test_h30_a18_the_document_catalogue_is_current_after_the_update_and_after_approve_and_regen(project):
    """H-30, decision 16: the update rebuilds every store once, after the record and the plan draft, the catalogue
    last; approving the draft edits a document, and `rig regen` brings the catalogue current again."""
    from intellirig import config as rig_config, librarian
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["plan"] = {"enforce": True}
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    log = project / "docs/history/harness-log.md"
    head, rest = log.read_text().split("\n- ", 1)
    log.write_text(f"{head}\n- **2026-05-02** H-2: Plans required\n  **Trigger:** [cause:owner] the owner turned plans on\n\n- {rest}")
    merged = rig_config.merged(json.loads((project / "rig.config.json").read_text()))
    librarian.write(project, merged)                                    # a project that keeps a catalogue
    assert rig(project, "regen").returncode == 0
    git(project, "add", "-A")
    assert git(project, "commit", "-m", "H-2: require plans").returncode == 0

    def current():
        c = rig_config.merged(json.loads((project / "rig.config.json").read_text()))
        return librarian.stored(project, c) == librarian.to_text(librarian.build(project, c))

    assert current()
    out = run(project, "--refresh")
    assert out.returncode == 0, out.stdout + out.stderr
    assert current(), "the catalogue is stale after the update"
    assert "After the approval, run  rig regen" in out.stdout
    (plan,) = (project / "docs/records/plans").glob("H-*-plan.md")
    assert "then `rig update --stage`" in plan.read_text() and "`rig regen`, `rig update --stage`" in plan.read_text()
    approved = rig(project, "approve", str(plan.relative_to(project)), "--message", "approved as written")
    assert approved.returncode == 0, approved.stdout + approved.stderr
    assert not current()                                                  # approving edited a document
    assert rig(project, "regen").returncode == 0
    assert current()


def test_a_project_not_set_up_by_intellirig_is_told_so(tmp_path):
    (tmp_path / "rig.config.json").write_text("{}")
    out = run(tmp_path)
    assert out.returncode == 1 and "BOOTSTRAP-RECORD.md is missing" in out.stdout


def test_a_project_laid_out_before_seeds_is_refused_and_told_to_set_up_again(project):
    """A11 (H-12, decision 11): no migration. Nothing is written."""
    old = project / "rig/rules/practice"
    old.mkdir(parents=True)
    (old / "never-bypass-a-gate.md").write_text("---\nname: never-bypass-a-gate\n---\nbody\n")
    before = git(project, "status", "--porcelain").stdout
    out = answered(project, IN_PLACE)
    assert out.returncode == 1 and "set up before IntelliRig 0.12.0" in out.stdout and "rig init" in out.stdout
    assert "Nothing was written" in out.stdout and git(project, "status", "--porcelain").stdout == before
    # The migration code is gone from the package.
    code = "\n".join(p.read_text(encoding="utf-8") for p in (SOURCE / "core/intellirig").rglob("*.py"))
    assert "def legacy_files" not in code and "def check_legacy" not in code and "def record_shipped" not in code
    assert "--source" not in (SOURCE / "core/intellirig/update.py").read_text(encoding="utf-8")


def test_the_installer_dates_its_records_in_utc():
    from datetime import datetime, timezone
    from intellirig import init
    assert init.utc_today() == datetime.now(timezone.utc).date().isoformat()


def test_a_second_update_over_an_uncommitted_one_is_refused(project):
    assert run(project, "--refresh").returncode == 0
    again = run(project, "--refresh")
    assert again.returncode == 1 and "is not settled here" in again.stdout and "rig update --stage" in again.stdout
    assert (project / "docs/history/harness-log.md").read_text().count("Harness updated from") == 1


def test_an_update_to_a_version_that_is_not_running_is_refused(project):
    out = run(project, "--to", "0.0.1")
    assert out.returncode != 0 and f"IntelliRig {__version__} is running (from " in out.stdout and "not 0.0.1" in out.stdout
    assert git(project, "status", "--porcelain").stdout == ""


def test_a_pack_is_switched_on_by_an_update(project):
    out = run(project, "--add-pack", "supply-chain")
    assert out.returncode == 0, out.stdout + out.stderr
    cfg = json.loads((project / "rig.config.json").read_text())
    assert cfg["packs"] == ["supply-chain"] and (project / "rig/supply-chain.json").is_file()
    assert "intellirig.packs.supply_chain.pins --check" in (project / ".githooks/fast-gates.txt").read_text()
    git(project, "add", "-A")
    done = git(project, "commit", "-m", "H-2: Switch on the supply-chain pack")
    assert done.returncode == 0, done.stderr
    assert "no pack named 'nope'" in run(project, "--add-pack", "nope", "--dry-run").stdout   # once it is committed


OLD = "0.11.0"
MOVE = ["rig.config.json", ".githooks/fast-gates.txt", "rig/BOOTSTRAP-RECORD.md", "rig/guard-rules.json",
        "rig/surface.json", "rig/supply-chain.json", "rig/records/shipped.json", "rig/rules/practice", "rig/rules/craft",
        "docs/templates"]


def old_project(tmp_path) -> Path:
    """A project as IntelliRig 0.11.0 left it: shipped rules planted in rig/rules/practice and craft, the full guard
    registry in rig/guard-rules.json, templates in docs/templates, no rig/seeds/, 0.11.0 required and named in the
    harness section. Its history starts fresh, as an old project's would, before any hook of this version exists."""
    import shutil
    target = tmp_path / "old"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "old-answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    assert rig(tmp_path, "init", "--target", str(target), "--answers", str(answers)).returncode == 0
    shutil.rmtree(target / "rig/seeds")
    (target / "rig/seed-choices.json").unlink(missing_ok=True)
    shutil.rmtree(target / ".github", ignore_errors=True)               # the CI workflow and test-run log are 0.17.0's
    (target / "rig/records/test-runs.jsonl").unlink(missing_ok=True)
    for overlay in (target / "rig/rules").glob("*.md"):
        overlay.unlink()
    for group in ("practice", "craft"):
        shutil.copytree(SOURCE / "seeds/rules" / group, target / "rig/rules" / group)
    shutil.copytree(SOURCE / "seeds/templates", target / "docs/templates")
    shutil.copy(SOURCE / "seeds/guard/rules.json", target / "rig/guard-rules.json")
    (target / "rig/records/shipped.json").write_text("{}\n")
    cfg = json.loads((target / "rig.config.json").read_text())
    cfg.pop("seeds", None)
    cfg["requires"] = [r if not str(r).startswith("intellirig") else f"intellirig=={OLD}" for r in cfg["requires"]]
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    claude = target / "CLAUDE.md"
    claude.write_text("# Our project\n\nOur own notes.\n\n" + claude.read_text().replace(__version__, OLD))
    constitution = target / "rig/constitution.md"
    constitution.write_text(constitution.read_text() + "\nA line the project wrote.\n")
    shutil.rmtree(target / ".git")
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "the project under 0.11.0").returncode == 0
    return target


def test_a_project_set_up_again_as_the_refusal_says_keeps_its_own_and_commits_with_the_new_version(tmp_path):
    """A21 and A22's first case (Amendment 4): set up again by following the refusal, then committed with the
    version it moves to."""
    import shutil
    target = old_project(tmp_path)                                  # its shipped.json holds no hashes (Amendment 5)
    constitution = (target / "rig/constitution.md").read_bytes()
    refused = run(target)
    assert refused.returncode == 1
    for rel in [m for m in MOVE if m != "rig/records/shipped.json"] + ["rig/constitution.md", "rig/rules/local/",
                                                                         "the rule manifest is append-only"]:
        assert rel in refused.stdout, rel
    aside = tmp_path / "aside"
    for rel in MOVE:
        if (target / rel).exists():
            (aside / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(target / rel), str(aside / rel))
    answers = tmp_path / "again.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    out = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert out.returncode == 0, out.stdout + out.stderr
    assert "IN THE WAY" not in out.stdout and "the project's own, kept as it is:\n  rig/constitution.md" in out.stdout
    assert (target / "rig/constitution.md").read_bytes() == constitution
    claude = (target / "CLAUDE.md").read_text()
    assert claude.startswith("# Our project\n\nOur own notes.") and OLD not in claude and __version__ in claude
    assert claude.count("intellirig: harness section") == 1
    log = (target / "docs/history/harness-log.md").read_text()
    assert f"H-2: Harness set up again with intellirig {__version__}" in log and log.count("H-1: Harness bootstrapped") == 1
    for gate in ("memory", "causal_graph", "registry", "seeds"):
        r = rig(target, gate, "--check")
        assert r.returncode == 0, gate + r.stdout + r.stderr
    git(target, "add", "-A")
    done = git(target, "commit", "-m", "H-2: Set the harness up again")      # HEAD requires 0.11.0; this one, the running
    assert done.returncode == 0, done.stdout + done.stderr


def test_the_requirement_a_commit_sets_or_the_one_before_it_must_be_met(project):
    """A22, the other two cases (Amendment 4)."""
    def move_to(version):
        log = project / "docs/history/harness-log.md"
        head, rest = log.read_text().split("\n- ", 1)
        log.write_text(f"{head}\n- **2026-12-04** Require {version}\n  **Trigger:** [cause:owner files:rig.config.json] "
                       f"the team moves to {version}\n\n- {rest}")
        rig(project, "regen")
        cfg = json.loads((project / "rig.config.json").read_text())
        cfg["requires"] = [r if not str(r).startswith("intellirig") else f"intellirig=={version}" for r in cfg["requires"]]
        if not any(str(r).startswith("intellirig") for r in cfg["requires"]):
            cfg["requires"].append(f"intellirig=={version}")
        (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
        git(project, "add", "-A")
        return git(project, "commit", "-m", f"H-2: Require {version}")
    ahead = move_to("9.9.9")                                    # made with the version HEAD requires
    assert ahead.returncode == 0, ahead.stdout + ahead.stderr
    neither = move_to("9.9.8")                                  # the running version meets neither
    assert neither.returncode != 0 and 'pip install "intellirig==9.9.9"' in neither.stdout + neither.stderr


def test_seeds_check_under_a_version_not_required_says_so_without_a_traceback(project):
    """A23 (Amendment 4)."""
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["requires"] = [r for r in cfg["requires"] if not str(r).startswith("intellirig")] + ["intellirig==9.9.9"]
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    out = rig(project, "seeds", "--check")
    assert out.returncode == 1 and 'pip install "intellirig==9.9.9"' in out.stdout and "Traceback" not in out.stderr


MIGRATION_TESTED = '0.12.0-seeds'


def _sha(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def planted_project(tmp_path) -> Path:
    """A project as 0.11.0 set it up, with rig/records/shipped.json holding each planted file's hash as written,
    committed; then the project's own changes, committed after: a strike on one planted rule, the body of another
    changed, one deleted, a planted rule the seeds lack, a guard entry changed and one added, one template changed,
    a line in its constitution and a rule of its own."""
    target = old_project(tmp_path)
    old_rule = "---\nname: an-old-rule\ndescription: a rule 0.12.0 no longer ships\ntransfer: practice\norigin: adopted\n" \
               "evidence: \"from the old practice\"\nenforcement: {kind: prose, ref: judgment}\noccurrences: []\n---\n\nold body\n\n**How to apply.** As the old practice did.\n"
    (target / "rig/rules/practice/an-old-rule.md").write_text(old_rule)
    from intellirig import seeds as rig_seeds                       # 0.11.0 planted the rules of the project's stack
    chosen = {rel.rsplit("/", 1)[-1] for rel in rig_seeds.selected(SOURCE / "seeds", ["rules/practice", "rules/craft"],
                                                                      ["python"])}
    for p in (target / "rig/rules/craft").glob("*.md"):
        if p.name not in chosen:
            p.unlink()
    shipped = {}
    for folder in ("rig/rules/practice", "rig/rules/craft", "docs/templates"):
        for p in sorted((target / folder).glob("*.md")):
            shipped[p.relative_to(target).as_posix()] = _sha(p.read_text(encoding="utf-8"))
    (target / "rig/records/shipped.json").write_text(json.dumps({"_about": "as 0.11.0 wrote it", "version": OLD,
                                                                  "files": shipped}, indent=1) + "\n")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: Bootstrap the harness (0.11.0)").returncode == 0
    # The project's own work since.
    struck = target / "rig/rules/practice/never-truncate-a-gate.md"
    struck.write_text(struck.read_text().replace("occurrences: []", 'occurrences: ["2026-05-01"]'))
    rewritten = target / "rig/rules/practice/two-strike-compile.md"
    rewritten.write_text(rewritten.read_text() + "\nA line the project added.\n")
    (target / "rig/rules/practice/read-the-logs-before-speculating.md").unlink()
    guard = json.loads((target / "rig/guard-rules.json").read_text())
    guard["rules"]["gate_output_truncated"]["why"] = "our own reason"
    guard["rules"]["our_entry"] = {**guard["rules"]["gate_bypass"], "rule": "never-bypass-a-gate"}
    (target / "rig/guard-rules.json").write_text(json.dumps(guard, indent=2))
    plan = target / "docs/templates/plan.md"
    plan.write_text(plan.read_text() + "\nOur own template line.\n")
    (target / "rig/rules/local/ours.md").write_text(
        "---\ndescription: ours\ntransfer: craft\norigin: induced\nenforcement: {kind: prose, ref: judgment}\n"
        "occurrences: [\"2026-05-02\"]\n---\nbody\n\n**How to apply.** Ours.\n")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "The project's own changes under 0.11.0").returncode == 0
    return target


def test_an_update_moves_a_project_laid_out_before_seeds_and_keeps_what_it_changed(tmp_path):
    """A24 (Amendment 5): the 0.12.0 migration, on a project as 0.11.0 left it."""
    target = planted_project(tmp_path)
    constitution = (target / "rig/constitution.md").read_bytes()
    manifest = (target / "rig/records/rules-manifest.json").read_bytes()

    dry = run(target, "--dry-run")
    assert dry.returncode == 0, dry.stdout + dry.stderr
    assert git(target, "status", "--porcelain").stdout == "" and "Dry run: nothing was written." in dry.stdout
    for line in ("0.12.0-seeds (to 0.12.0): IntelliRig's rules and templates are now seeds",
                 "remove rig/rules/practice/never-bypass-a-gate.md", "remove docs/templates/rule.md",
                 "RULES STAY IN FORCE:", "is an overlay: the project's own data on one seed rule",
                 "rig/records/shipped.json goes: it held the hashes of what 0.11.0 planted",
                 "the project's changed ones in docs/templates/ are kept and read first",
                 "add rig/rules/never-truncate-a-gate.md", "add rig/rules/local/two-strike-compile.md",
                 "add rig/rules/local/an-old-rule.md", "remove rig/records/shipped.json",
                 "the guard entry gate_output_truncated was changed", "the guard entry our_entry was added",
                 "docs/templates/plan.md was changed here and is kept"):
        assert line in dry.stdout, line

    out = run(target)
    assert out.returncode == 0, out.stdout + out.stderr
    # The seeds are imported and locked; what IntelliRig planted unchanged is gone.
    assert (target / "rig/seeds/intellirig/rules/practice/never-bypass-a-gate.md").is_file()
    assert rig(target, "seeds", "--check").returncode == 0
    assert not (target / "rig/rules/practice").exists() and not (target / "rig/rules/craft").exists()
    assert not (target / "docs/templates/rule.md").exists() and not (target / "rig/records/shipped.json").exists()
    # The strike is in the overlay; the rule with a changed body and the one the seeds lack are the project's own.
    overlay = (target / "rig/rules/never-truncate-a-gate.md").read_text()
    assert f"extends: intellirig/never-truncate-a-gate@{__version__}" in overlay and "2026-05-01" in overlay
    assert "A line the project added." in (target / "rig/rules/local/two-strike-compile.md").read_text()
    assert "old body" in (target / "rig/rules/local/an-old-rule.md").read_text()
    choices = json.loads((target / "rig/seed-choices.json").read_text())
    assert "two-strike-compile" in choices["declined"] and "read-the-logs-before-speculating" in choices["declined"]
    # The project's guard entries: the changed and the added; the ones as shipped are the seed's.
    own = json.loads((target / "rig/guard-rules.json").read_text())["rules"]
    assert sorted(own) == ["gate_output_truncated", "our_entry"] and own["gate_output_truncated"]["why"] == "our own reason"
    # Kept: the changed template, the constitution, the project's rule, the config's decisions, the rule manifest.
    assert "Our own template line." in (target / "docs/templates/plan.md").read_text()
    assert (target / "rig/constitution.md").read_bytes() == constitution
    assert (target / "rig/rules/local/ours.md").is_file()
    assert (target / "rig/records/rules-manifest.json").read_bytes().startswith(manifest.rstrip(b"\n]}").rstrip())
    cfg = json.loads((target / "rig.config.json").read_text())
    assert f"intellirig=={__version__}" in cfg["requires"] and cfg["seeds"][0]["version"] == __version__
    log = (target / "docs/history/harness-log.md").read_text()
    assert f"Harness updated from intellirig {OLD} to intellirig {__version__}; IntelliRig's rules and templates are now seeds" in log
    rules = rig(target, "rules", "--check")
    assert rules.returncode == 0, rules.stdout + rules.stderr
    git(target, "add", "-A")
    done = git(target, "commit", "-m", "H-2: Update the harness")       # HEAD requires 0.11.0; this one, the running
    assert done.returncode == 0, done.stdout + done.stderr


def test_an_update_of_a_project_laid_out_before_seeds_without_its_shipped_record_stops(tmp_path):
    """A25 (Amendment 5)."""
    target = old_project(tmp_path)
    (target / "rig/records/shipped.json").unlink()
    git(target, "commit", "-qam", "no shipped record")
    out = run(target)
    assert out.returncode == 1 and "rig/records/shipped.json is missing or holds no hashes" in out.stdout
    assert "Set the project up again" in out.stdout and "rig init" in out.stdout
    assert git(target, "status", "--porcelain").stdout == ""


def test_an_update_with_a_migration_due_refuses_uncommitted_harness_changes(tmp_path):
    """A30 (Amendment 5)."""
    target = planted_project(tmp_path)
    for rel in ("rig.config.json", "rig/constitution.md"):
        path = target / rel
        saved = path.read_bytes()
        path.write_bytes(saved + b"\n")
        out = answered(target, IN_PLACE)                                  # H-30, A7: the work kept in place
        assert out.returncode == 1 and "a migration is due" in out.stdout and rel in out.stdout, rel
        assert "Nothing was written" in out.stdout and (target / "rig/rules/practice").is_dir()
        path.write_bytes(saved)
    (target / "src/app.py").write_text("x = 2\n")                        # outside the harness's own files
    out = answered(target, IN_PLACE)
    assert out.returncode == 0, out.stdout + out.stderr


def guard_call(target, command, tool="Bash"):
    payload = {"tool_name": tool, "tool_input": {"command": command} if tool in ("Bash", "PowerShell") else {"file_path": str(target / "src/app.py")},
               "session_id": "s", "cwd": str(target)}
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                       capture_output=True, text=True, env={**ENV, "CLAUDE_PROJECT_DIR": str(target)})
    out = json.loads(r.stdout) if r.stdout.strip() else {}
    return (out.get("hookSpecificOutput") or {}).get("permissionDecision", "allow"), r.stdout


def test_the_guard_allows_only_the_update_when_the_project_requires_an_older_version(project):
    """A26 (Amendment 5)."""
    def require(version):
        cfg = json.loads((project / "rig.config.json").read_text())
        cfg["requires"] = [r if not str(r).startswith("intellirig") else f"intellirig=={version}" for r in cfg["requires"]]
        (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    updates = ("rig update --dry-run", "rig update", "python -m intellirig update",
               f"rig update --to {__version__} --dry-run", f"rig update --to {__version__}",     # H-30, decision 3
               f"rig update --dry-run --to={__version__}", "rig update --to 9")
    require("0.0.1")
    for cmd in updates:
        assert guard_call(project, cmd)[0] == "allow", cmd
        assert guard_call(project, cmd, "PowerShell")[0] == "allow", cmd      # Claude Code's shell on Windows
    assert guard_call(project, "Get-Content rig.config.json", "PowerShell")[0] == "deny"
    for cmd, tool in (("", "Read"), ("ls", "Bash"), ("rig update; ls", "Bash"), ("rig update --undo", "Bash"),
                      ("rig update --to 9; ls", "Bash"), ("rig update --to 9;ls", "Bash"),
                      ("rig update --stage", "Bash"), ("rig update --to", "Bash")):
        decision, text = guard_call(project, cmd, tool)
        assert decision == "deny", (cmd, text)
        assert "rig update --dry-run" in text and "owner" in text and "then run `rig update`" in text
    require("9.9.9")
    for cmd in updates + ("ls",):
        decision, text = guard_call(project, cmd)
        assert decision == "deny" and 'pip install \\"intellirig==9.9.9\\"' in text, (cmd, text)


def test_approving_the_projects_servers_does_not_halt_the_guard(project):
    """A32 (Amendment 6): `rig init` gives the surface the entry, `rig update` gives it to a surface that lacks it."""
    local_rel = ".claude/settings.local.json"
    servers = sorted(json.loads((project / ".mcp.json").read_text())["mcpServers"])
    assert servers

    def entry():
        return json.loads((project / "rig/surface.json").read_text())["settings_files"][local_rel].get("server_keys")

    def approve_and_read():
        (project / local_rel).write_text(json.dumps({"enabledMcpjsonServers": servers}, indent=2))  # as Claude Code writes it
        decision, text = guard_call(project, "", "Read")
        (project / local_rel).unlink()
        return decision, text

    assert entry() == ["disabledMcpjsonServers", "enabledMcpjsonServers"]          # from rig init
    assert approve_and_read()[0] == "allow"
    surface = json.loads((project / "rig/surface.json").read_text())
    del surface["settings_files"][local_rel]["server_keys"]                         # a surface from before Amendment 6
    (project / "rig/surface.json").write_text(json.dumps(surface, indent=2))
    assert approve_and_read()[0] == "deny"
    out = answered(project, IN_PLACE, "--refresh")              # the surface is rewritten with the hook settings
    assert out.returncode == 0, out.stdout + out.stderr
    assert entry() == ["disabledMcpjsonServers", "enabledMcpjsonServers"]          # from rig update
    assert approve_and_read()[0] == "allow"
    ours = json.loads((SOURCE / "rig/surface.json").read_text())["settings_files"][local_rel]["server_keys"]
    assert ours == ["disabledMcpjsonServers", "enabledMcpjsonServers"]             # this repository's own surface


def test_merge_manifest_adds_only_the_missing_gates_in_their_place():
    current = "a\n# off: b  # slow\nmine\n"
    wanted = "a\n# note on b\nb\n# note on c\nc\n"
    merged, added = update.merge_manifest(current, wanted)
    assert added == ["c"] and merged == "a\n# off: b  # slow\n# note on c\nc\nmine\n"
