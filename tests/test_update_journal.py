"""H-30, sections A and B: the update's preflight, and the update as one transaction (`update_journal`).

The journal's own behaviour (A4, A5, A8 to A12) is tested on a small git repository, with the update's writes made
by the test between `begin` and `finish`. The preflight and the whole path (A1 to A3, A6, A13, A14, A20) run
`rig update` on a project `rig init` set up. Every project here lives under pytest's temporary folder; `--undo`
deletes only what a journal in that folder records. This module runs in the container and in Windows Sandbox
before it first runs on a developer's machine (tests/isolated/run.py)."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
if CORE not in sys.path:
    sys.path.insert(0, CORE)

from intellirig import __version__, command, update, update_journal as journal              # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-", "PYTHONPATH": CORE}
STORES = {"rig/records/catalog.json"}


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV,
                          stdin=subprocess.DEVNULL)


def rig(target, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=target, capture_output=True, text=True,
                          env=ENV, stdin=subprocess.DEVNULL)


def put(target, rel, text):
    path = target / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode())


def body(path):
    """A file's content with its line endings in one form: git brings a file back with CRLF where the machine's
    own configuration sets `core.autocrlf` (Git for Windows does by default), which the suite's neutral global
    configuration does not override (`normalise-before-converting-a-fixture`)."""
    return path.read_bytes().replace(b"\r\n", b"\n")


def status(target):
    return git(target, "status", "--porcelain=v1", "--untracked-files=all").stdout


def stashes(target):
    return [ln for ln in git(target, "stash", "list", "--format=%H %s").stdout.splitlines() if ln.strip()]


def yes(question):
    return "y"


class Said(list):
    def __call__(self, text=""):
        self.append(str(text))

    @property
    def text(self):
        return "\n".join(self)


# --- the journal on a small repository -----------------------------------------------------------------------------

@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "repo"
    r.mkdir()
    assert git(r, "init", "-q").returncode == 0
    for rel, text in (("src/app.py", "x = 1\n"), ("pyproject.toml", "[project]\nname = \"p\"\n"),
                      ("README.md", "# P\n"), ("rig/records/catalog.json", "{}\n")):
        put(r, rel, text)
    git(r, "add", "-A")
    assert git(r, "commit", "-qm", "start").returncode == 0
    return r


def person_works(r, staged=True):
    """A changed product file (staged) and a new one."""
    put(r, "src/app.py", "x = 2\n")
    if staged:
        git(r, "add", "src/app.py")
    put(r, "src/new.py", "y = 1\n")


def the_update_writes(r):
    """What an update writes: a changed file, a store, a created file."""
    put(r, "README.md", "# P\n\n## Harness\n")
    put(r, "rig/records/catalog.json", "{\"built\": 1}\n")
    put(r, "docs/plan.md", "# H-2\n")


def test_h30_a4_setting_aside_stashes_the_work_by_its_id_before_the_first_write(repo):
    person_works(repo)
    doc = journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    assert status(repo) == ""                                       # clean before the first write
    (entry,) = stashes(repo)
    assert "rig update 0.1.0 to 0.2.0" in entry and entry.split(" ", 1)[0] == doc["stash"]
    assert doc["stash"] == git(repo, "rev-parse", "refs/stash").stdout.strip()
    assert journal.load(repo) == doc and doc["head"] == journal.head(repo)
    assert journal.where(repo).resolve().is_relative_to((repo / ".git").resolve())    # in the clone, not the tree
    assert doc["before"] == {}


def test_h30_a5_with_the_work_in_place_each_path_is_hashed_and_copied(repo):
    person_works(repo)
    before = status(repo)
    doc = journal.begin(repo, "0.1.0", "0.2.0", set_aside=False)
    assert status(repo) == before and stashes(repo) == [] and doc["stash"] is None
    assert set(doc["before"]) == {"src/app.py", "src/new.py"}
    copies = journal.where(repo, journal.COPIES)
    for rel, entry in doc["before"].items():
        assert (copies / entry["copy"]).read_bytes() == (repo / rel).read_bytes()
        assert entry["hash"] == journal._hash(repo / rel)
    assert doc["before"]["src/app.py"]["in_head"] and not doc["before"]["src/new.py"]["in_head"]


def test_h30_a5_a_staged_rename_gives_both_of_its_paths(repo):
    git(repo, "mv", "README.md", "READ.md")
    assert journal.uncommitted(repo) == ["READ.md", "README.md"]


def test_h30_a8_stage_stages_exactly_what_the_update_wrote(repo):
    person_works(repo, staged=False)
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    the_update_writes(repo)
    journal.finish(repo)
    said = Said()
    assert journal.stage(repo, said) == 0
    staged = sorted(git(repo, "diff", "--cached", "--name-only").stdout.split())
    assert staged == ["README.md", "docs/plan.md", "rig/records/catalog.json"]
    assert all(p in said.text for p in staged) and "git add -p" not in said.text


def test_h30_a8_a_path_that_held_the_persons_change_is_named_and_not_staged(repo):
    put(repo, "pyproject.toml", "[project]\nname = \"p\"\n# mine\n")
    put(repo, "src/app.py", "x = 2\n")
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=False)
    put(repo, "pyproject.toml", "[project]\nname = \"p\"\n# mine\n[dependency-groups]\nharness = []\n")
    put(repo, "docs/plan.md", "# H-2\n")
    doc = journal.finish(repo)
    assert doc["written"]["pyproject.toml"]["held_work"] and "src/app.py" not in doc["written"]
    said = Said()
    assert journal.stage(repo, said) == 0
    assert git(repo, "diff", "--cached", "--name-only").stdout.split() == ["docs/plan.md"]
    assert "pyproject.toml" in said.text and "git add -p" in said.text


def test_h30_a9_undo_puts_back_the_tree_and_the_index_and_brings_the_work_back(repo):
    person_works(repo)
    before, cached = status(repo), git(repo, "diff", "--cached").stdout
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    the_update_writes(repo)
    journal.finish(repo)
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 0, said.text
    assert status(repo) == before and git(repo, "diff", "--cached").stdout == cached
    assert body(repo / "src/app.py") == b"x = 2\n" and (repo / "src/new.py").is_file()
    assert not (repo / "docs/plan.md").exists() and stashes(repo) == [] and journal.load(repo) is None


def test_h30_a9_undo_with_the_work_in_place_keeps_the_persons_edits(repo):
    mine = "[project]\nname = \"p\"\n# mine\n"
    put(repo, "pyproject.toml", mine)
    before = status(repo)
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=False)
    put(repo, "pyproject.toml", mine + "[dependency-groups]\n")
    the_update_writes(repo)
    journal.finish(repo)
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 0, said.text
    assert body(repo / "pyproject.toml") == mine.encode() and body(repo / "README.md") == b"# P\n"
    assert status(repo) == before and journal.load(repo) is None


def test_h30_a9_undo_refuses_and_changes_nothing(repo):
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 1 and "no update is recorded" in said.text
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=False)
    the_update_writes(repo)
    journal.finish(repo)
    after = status(repo)
    said = Said()
    assert journal.undo(repo, STORES, ask=None, say=said) == 1                     # no terminal: listed, not done
    assert "restore README.md" in said.text and "delete  docs/plan.md" in said.text and status(repo) == after
    said = Said()
    assert journal.undo(repo, STORES, ask=lambda q: "n", say=said) == 1 and status(repo) == after
    put(repo, "README.md", "# P\n\nedited since\n")                                # a path the update wrote, edited
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 1 and "README.md" in said.text
    assert body(repo / "README.md") == b"# P\n\nedited since\n" and (repo / "docs/plan.md").is_file()
    git(repo, "add", "-A")
    assert git(repo, "commit", "-qm", "H-2: the update").returncode == 0
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 1 and "git revert" in said.text


def test_h30_a10_undo_deletes_nothing_outside_the_root_or_changed_since(repo, tmp_path):
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=False)
    the_update_writes(repo)
    doc = journal.finish(repo)
    outside = tmp_path / "outside.txt"
    outside.write_bytes(b"keep me\n")
    doc["written"]["../outside.txt"] = {"kind": "created", "hash": journal._hash(outside), "held_work": False}
    journal._save(repo, doc)
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 1
    assert "outside the project" in said.text and "../outside.txt" in said.text and outside.is_file()
    del doc["written"]["../outside.txt"]
    journal._save(repo, doc)
    put(repo, "docs/plan.md", "# H-2, changed by the person\n")
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 1 and "docs/plan.md" in said.text
    assert (repo / "docs/plan.md").is_file()


def commit_the_update(r):
    assert journal.stage(r, Said()) == 0
    assert git(r, "commit", "-qm", "H-2: the update").returncode == 0


def test_h30_a11_restore_refuses_before_the_commit_and_brings_the_work_back_after(repo):
    person_works(repo)
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    the_update_writes(repo)
    journal.finish(repo)
    said = Said()
    assert journal.restore(repo, STORES, say=said) == 1 and "neither committed nor undone" in said.text
    commit_the_update(repo)
    said = Said()
    assert journal.restore(repo, STORES, say=said) == 0, said.text
    assert body(repo / "src/app.py") == b"x = 2\n" and (repo / "src/new.py").is_file()
    assert git(repo, "diff", "--cached", "--name-only").stdout.split() == ["src/app.py"]      # the staged state kept
    assert stashes(repo) == [] and journal.load(repo) is None


def test_h30_a11_a_generated_store_in_conflict_takes_the_committed_copy(repo):
    put(repo, "rig/records/catalog.json", "{\"mine\": 1}\n")
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    the_update_writes(repo)
    journal.finish(repo)
    commit_the_update(repo)
    said = Said()
    assert journal.restore(repo, STORES, say=said) == 0, said.text
    assert body(repo / "rig/records/catalog.json") == b"{\"built\": 1}\n" and "rig regen" in said.text
    assert stashes(repo) == [] and journal.load(repo) is None


def test_h30_a11_a_product_file_in_conflict_is_left_named_until_done(repo):
    put(repo, "src/app.py", "x = 2\n")
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    put(repo, "src/app.py", "x = 3\n")                                  # the update wrote the same file
    journal.finish(repo)
    commit_the_update(repo)
    said = Said()
    assert journal.restore(repo, STORES, say=said) == 1
    assert "src/app.py" in said.text and "--restore --done" in said.text
    assert len(stashes(repo)) == 1 and journal.load(repo) is not None
    assert "rig update --restore" in journal.pending_step(journal.load(repo), repo)
    git(repo, "checkout", "HEAD", "--", "src/app.py")                     # the person settles it
    said = Said()
    assert journal.restore(repo, STORES, done=True, say=said) == 0
    assert stashes(repo) == [] and journal.load(repo) is None


def test_h30_a12_the_updates_stash_is_found_by_its_id_not_its_place(repo):
    person_works(repo)
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    the_update_writes(repo)
    journal.finish(repo)
    commit_the_update(repo)
    put(repo, "pyproject.toml", "[project]\nname = \"p\"\n# later\n")
    assert git(repo, "stash", "push", "-m", "mine, later").returncode == 0     # now stash@{0}; the update's is @{1}
    said = Said()
    assert journal.restore(repo, STORES, say=said) == 0, said.text
    assert body(repo / "src/app.py") == b"x = 2\n"
    (left,) = stashes(repo)
    assert left.endswith("mine, later")
    assert body(repo / "pyproject.toml") == b"[project]\nname = \"p\"\n"


def test_h30_a9_undo_brings_back_work_set_aside_in_a_file_the_update_also_wrote(repo):
    put(repo, "src/app.py", "x = 2\n")
    journal.begin(repo, "0.1.0", "0.2.0", set_aside=True)
    put(repo, "src/app.py", "x = 3\n")
    journal.finish(repo)
    said = Said()
    assert journal.undo(repo, STORES, ask=yes, say=said) == 0, said.text       # put back from HEAD first: no conflict
    assert body(repo / "src/app.py") == b"x = 2\n" and stashes(repo) == [] and journal.load(repo) is None


# --- the preflight and the whole path, on a project `rig init` set up ----------------------------------------------

def make_project(tmp_path, plans=False, older=False):
    """A project `rig init` set up and committed; with `plans`, plans required; with `older`, without the two
    switches an earlier version left out, so the update offers them."""
    target = tmp_path / "project"
    put(target, "src/app.py", "x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    cfg = json.loads((target / "rig.config.json").read_text())
    if older:
        cfg["grammar"].pop("lookup_from", None)
        cfg["compiler"].pop("resolve_refs", None)
    if plans:
        cfg["plan"] = {"enforce": True}
    if plans or older:
        (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    if plans:
        log = target / "docs/history/harness-log.md"
        head, rest = log.read_text().split("\n- ", 1)
        log.write_text(f"{head}\n- **2026-05-02** H-2: Plans required\n  **Trigger:** [cause:owner] the owner turned "
                       f"plans on\n\n- {rest}")
        assert rig(target, "regen").returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: Bootstrap the harness").returncode == 0
    return target


@pytest.fixture
def project(tmp_path):
    return make_project(tmp_path)


def main(target, *args, ask=None):
    said = Said()
    code = update.main(["--target", str(target), *args], say=said, ask=ask)
    return code, said.text


class Asked(list):
    """A person at the terminal: each answer in turn, then Enter (no). Every question is kept."""
    def __init__(self, *answers):
        super().__init__()
        self.answers = list(answers)

    def __call__(self, question):
        self.append(question)
        return self.answers.pop(0) if self.answers else ""


def test_h30_a1_a_newer_rig_on_the_machine_stops_an_older_one(project, monkeypatch):
    newer = Path("/home/me/.local/bin/rig")
    monkeypatch.setattr(command, "installed", lambda: [(newer, "99.0.0")])
    for args in ((), ("--dry-run",)):
        code, text = main(project, *args)
        assert code == 1 and "Nothing was written" in text, text
        assert f"IntelliRig {__version__} is running (from " in text and f"99.0.0 at {newer}" in text
        assert f"{newer} update --to 99.0.0" in text
    assert status(project) == ""
    monkeypatch.setattr(command, "installed", lambda: [(newer, __version__), (Path("/opt/rig"), "0.0.1")])
    code, text = main(project, "--dry-run")
    assert code == 0 and "Dry run" in text, text


@pytest.mark.skipif(os.name == "nt", reason="a stand-in `rig` here is a shell script; Windows starts only rig.exe")
def test_h30_a1_installed_finds_each_rig_on_path_and_in_the_persons_bin_folder(tmp_path):
    def fake(folder, version):
        folder.mkdir(parents=True)
        p = folder / "rig"
        p.write_text(f"#!/bin/sh\necho intellirig {version}\n")
        p.chmod(0o755)
        return p

    home = tmp_path / "home"
    on_path = fake(tmp_path / "bin", "0.30.0")
    in_home = fake(home / ".local/bin", "0.31.0")
    other = tmp_path / "other"
    other.mkdir()
    (other / "rig").write_text("#!/bin/sh\necho something else\n")
    (other / "rig").chmod(0o755)
    found = command.installed({"PATH": os.pathsep.join([str(on_path.parent), str(other)])}, home, windows=False)
    assert found == [(on_path, "0.30.0"), (in_home, "0.31.0")]
    assert update.newer_rigs([(on_path, "0.0.1"), (in_home, "99.0.0")]) == [(in_home, "99.0.0")]


def test_h30_a2_to_names_the_copy_installed_at_that_version(project, monkeypatch):
    there = Path("/opt/rig-0.0.1/rig")
    monkeypatch.setattr(command, "installed", lambda: [(there, "0.0.1")])
    code, text = main(project, "--to", "0.0.1")
    assert code == 1 and f"0.0.1 at {there}" in text and "not 0.0.1" in text and status(project) == ""


def test_h30_a3_at_the_running_version_with_nothing_to_add(project):
    log = (project / "docs/history/harness-log.md").read_bytes()
    code, text = main(project)
    assert code == 0 and "would add nothing" in text and "--refresh" in text, text
    assert status(project) == "" and (project / "docs/history/harness-log.md").read_bytes() == log
    assert journal.load(project) is None
    claude = project / "CLAUDE.md"
    claude.write_text(claude.read_text().replace("## Harness", "## Harness\n\nAN OLD LINE", 1))
    code, text = main(project, "--refresh", ask=Asked("n", "y"))         # the stale section kept in place
    assert code == 0, text
    assert "AN OLD LINE" not in claude.read_text()


def test_h30_a3_one_offer_taken_titles_the_entry_by_the_offer(project):
    code, text = main(project, ask=lambda q: "y" if "data-classification" in q else "n")
    assert code == 0, text
    log = (project / "docs/history/harness-log.md").read_text()
    assert "took classification" in log
    assert f"updated from intellirig {__version__} to intellirig {__version__}" not in log


def test_h30_a4_a5_the_person_places_their_work(project):
    put(project, "src/app.py", "x = 2\n")
    put(project, "src/new.py", "y = 1\n")
    asked = Asked("y")
    code, text = main(project, "--refresh", ask=asked)
    assert code == 0, text
    assert "Set this work aside" in asked[0]
    doc = journal.load(project)
    assert doc["stash"] and body(project / "src/app.py") == b"x = 1\n"
    assert text.rstrip().splitlines()[-1].strip().endswith("rig update --restore")
    assert journal.undo(project, update.generated_stores(project), ask=yes, say=Said()) == 0
    assert body(project / "src/app.py") == b"x = 2\n" and (project / "src/new.py").is_file()
    asked = Asked("n", "y")
    code, text = main(project, "--refresh", ask=asked)
    assert code == 0 and len([q for q in asked if "[y/N]" in q and "work" in q]) == 2, text
    doc = journal.load(project)
    assert doc["stash"] is None and set(doc["before"]) == {"src/app.py", "src/new.py"}
    assert journal.undo(project, update.generated_stores(project), ask=yes, say=Said()) == 0
    before = status(project)
    code, text = main(project, "--refresh", ask=Asked("n", "n"))
    assert code == 1 and "stopped. Nothing was written" in text and status(project) == before
    assert journal.load(project) is None


def test_h30_a6_with_no_terminal_or_a_dry_run_nothing_is_asked(project, tmp_path):
    put(project, "src/app.py", "x = 2\n")
    before = status(project)
    code, text = main(project, "--refresh", ask=None)
    assert code == 1 and "src/app.py" in text and "commits or stashes the work first" in text, text
    assert status(project) == before and journal.load(project) is None

    def never(question):
        raise AssertionError(f"asked: {question}")

    code, text = main(project, "--dry-run", ask=never)
    assert code == 0 and "A real run asks whether to set this work aside" in text, text
    git(project, "checkout", "--", "src/app.py")
    asked = Asked()
    code, text = main(project, "--refresh", ask=asked)
    assert code == 0 and not [q for q in asked if "work" in q], text


def test_h30_a6_a_personal_setup_is_not_asked(tmp_path):
    me = tmp_path / "me"
    put(me, "src/app.py", "x = 1\n")
    git(me, "init", "-q")
    git(me, "add", "-A")
    assert git(me, "commit", "-qm", "start").returncode == 0
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "mode": "personal"}))
    r = rig(tmp_path, "init", "--target", str(me), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    put(me, "src/app.py", "x = 2\n")
    asked = Asked()
    code, text = main(me, "--refresh", ask=asked)
    assert code == 0 and not [q for q in asked if "work" in q], text
    assert journal.load(me) is None


@pytest.mark.parametrize("failing", ["regen", "verify"])
def test_h30_a13_a_failure_after_the_first_write_names_undo_and_undo_returns_all(project, monkeypatch, failing):
    put(project, "src/app.py", "x = 2\n")
    before = status(project)
    real = update.inst.run_tool

    def run_tool(target, tool, *args):
        return (1, f"{tool}: MISSING something") if tool == failing else real(target, tool, *args)

    monkeypatch.setattr(update.inst, "run_tool", run_tool)
    code, text = main(project, "--refresh", ask=Asked("y"))
    assert code == 1 and "rig update --undo" in text, text
    monkeypatch.setattr(update.inst, "run_tool", real)
    code, text = main(project, "--undo", ask=yes)
    assert code == 0, text
    assert status(project) == before and body(project / "src/app.py") == b"x = 2\n"
    assert stashes(project) == [] and journal.load(project) is None


def test_h30_a13_an_exception_after_the_first_write_still_names_undo_and_records_what_was_written(project,
                                                                                                    monkeypatch):
    put(project, "src/app.py", "x = 2\n")
    before = status(project)
    real = update.inst.run_tool

    def run_tool(target, tool, *args):
        if tool == "join":
            raise RuntimeError("join broke")
        return real(target, tool, *args)

    monkeypatch.setattr(update.inst, "run_tool", run_tool)
    said = Said()
    with pytest.raises(RuntimeError):
        update.main(["--target", str(project), "--refresh"], say=said, ask=Asked("y"))
    assert "rig update --undo" in said.text and journal.load(project)["written"]
    monkeypatch.setattr(update.inst, "run_tool", real)
    code, text = main(project, "--undo", ask=yes)
    assert code == 0, text
    assert status(project) == before and stashes(project) == [] and journal.load(project) is None


def test_h30_a14_while_a_journal_exists_the_way_on_is_named(project):
    put(project, "src/app.py", "x = 2\n")
    code, text = main(project, "--refresh", ask=Asked("y"))
    assert code == 0, text
    code, text = main(project, "--refresh", ask=Asked("y"))
    assert code == 1 and "is not settled here" in text and "rig update --stage" in text
    assert rig(project, "update", "--target", str(project), "--stage").returncode == 0
    done = git(project, "commit", "-m", "H-2: Update the harness")
    assert done.returncode == 0, done.stdout + done.stderr
    verify = rig(project, "verify")
    assert "advisory" in verify.stdout and "work was set aside" in verify.stdout
    assert "rig update --restore" in verify.stdout
    assert rig(project, "update", "--target", str(project), "--restore").returncode == 0
    assert body(project / "src/app.py") == b"x = 2\n" and journal.load(project) is None
    source = (SOURCE / "core/intellirig/update.py").read_text(encoding="utf-8")
    assert "git checkout -- ." not in source and source.count("rig update --undo") >= 3


def test_h30_a20_every_offer_taken_then_approve_regen_stage_and_commit_through_the_hooks(tmp_path):
    """The path a person takes after an update, every offer answered yes, through every gate."""
    target = make_project(tmp_path, plans=True, older=True)
    code, text = main(target, ask=yes)
    assert code == 0, text
    (plan,) = [p for p in (target / "docs/records/plans").glob("H-*-plan.md")]
    approved = rig(target, "approve", plan.relative_to(target).as_posix(), "--message", "approved as written")
    assert approved.returncode == 0, approved.stdout + approved.stderr
    assert rig(target, "regen").returncode == 0
    staged = rig(target, "update", "--target", str(target), "--stage")
    assert staged.returncode == 0, staged.stdout + staged.stderr
    unstaged = git(target, "diff", "--name-only").stdout.split()
    assert unstaged == [], unstaged
    number = plan.name.split("-plan")[0]
    done = git(target, "commit", "-m", f"{number}: Update the harness")
    assert done.returncode == 0, done.stdout + done.stderr
    assert "FAIL" not in done.stdout + done.stderr
    assert status(target) == ""
    assert "an update is settled" not in rig(target, "verify").stdout              # committed, nothing set aside
    code, text = main(target, "--dry-run")
    assert code == 0 and journal.load(target) is None, text                         # the next run removes it
