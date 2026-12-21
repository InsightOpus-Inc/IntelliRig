"""H-19, section D: the data-classification template a project may take, and its gate. A4 to A10."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)

from intellirig import classification, config, constitution, seeds, update       # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-", "PYTHONPATH": CORE}
TEMPLATE = json.loads((SOURCE / "seeds/templates/classification.json").read_text(encoding="utf-8"))
PAPER_CLASSES = {"Institutional", "Attributed-Institutional", "Shared-by-Consent", "Personal", "Inalienable",
                 "Unclassified"}


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV,
                          stdin=subprocess.DEVNULL)


def cfg_for(**classification_keys) -> dict:
    return config._merge(config.DEFAULTS, {"classification": {"enforce": True, **classification_keys}})


@pytest.fixture
def repo(tmp_path):
    """A git repository with a rig.config.json that has the gate on and a committed classification file."""
    git(tmp_path, "init", "-q")
    (tmp_path / "rig.config.json").write_text(json.dumps({"classification": {"enforce": True}}), encoding="utf-8")
    (tmp_path / "data").mkdir()
    for name in ("orders.csv", "profiles.json", "notes.txt"):
        (tmp_path / "data" / name).write_text("x\n", encoding="utf-8")
    doc = json.loads(json.dumps(TEMPLATE))
    doc["inventory"] = ["data/*"]
    doc["stores"] = {"orders": {"bin": "institution", "paths": ["data/orders.csv"]},
                     "profiles": {"bin": "never-transferable", "paths": ["data/profiles.json"]},
                     "notes": {"bin": "personal", "paths": ["data/notes.txt"]}}
    write_doc(tmp_path, doc)
    git(tmp_path, "add", "-A")
    assert git(tmp_path, "commit", "-qm", "H-1: classified").returncode == 0
    return tmp_path


def write_doc(root: Path, doc: dict) -> None:
    (root / "rig").mkdir(exist_ok=True)
    (root / "rig/classification.json").write_text(json.dumps(doc, indent=2), encoding="utf-8")


def gate(root: Path, ruling_ids=frozenset()) -> list[str]:
    cfg = cfg_for()
    doc = classification.read((root / cfg["classification"]["file"]).read_text(encoding="utf-8"))
    return classification.problems(root, cfg, doc, classification.committed(root, cfg), set(ruling_ids),
                                   classification.tracked(root))


def edited(root: Path, change) -> dict:
    doc = json.loads((root / "rig/classification.json").read_text(encoding="utf-8"))
    change(doc)
    write_doc(root, doc)
    git(root, "add", "-A")
    return doc


# ------------------------------------------------------------------ A4 to A6: the gate

def test_a4_off_and_with_no_file_the_gate_passes(tmp_path):
    cfg = config._merge(config.DEFAULTS, {})
    assert cfg["classification"]["enforce"] is False
    assert classification.check(tmp_path, cfg) == ([], "off (rig classify --adopt to take it)")


def test_a4_a_classified_project_passes(repo):
    assert gate(repo) == []


def test_a5_an_unclassified_store_fails_naming_the_owner(repo):
    edited(repo, lambda d: d["stores"].update({"exports": {"bin": "unclassified", "paths": ["data/exports/*"]}}))
    found = gate(repo)
    assert len(found) == 1 and "store exports is unclassified" in found[0]
    assert "owner's call (Escalate)" in found[0] and "Never default it to `institution`" in found[0]


def test_a5_a_data_file_no_store_claims_fails_naming_the_file(repo):
    (repo / "data/new.csv").write_text("x\n", encoding="utf-8")
    git(repo, "add", "-A")
    found = gate(repo)
    assert len(found) == 1 and found[0].startswith("data/new.csv holds stored data (inventory) and no store claims it")


def test_a5_a_file_two_stores_claim_fails_naming_both(repo):
    edited(repo, lambda d: d["stores"]["notes"]["paths"].append("data/orders.csv"))
    found = gate(repo)
    assert len(found) == 1 and "data/orders.csv is claimed by stores notes and orders" in found[0]


def test_a5_a_store_in_an_undeclared_bin_fails_naming_the_bin(repo):
    edited(repo, lambda d: d["stores"]["notes"].update({"bin": "private"}))
    found = gate(repo)
    assert any("store notes is in bin `private`, which rig/classification.json does not declare" in f for f in found)


def test_a6_a_bin_change_needs_a_ruling_the_store_holds(repo):
    edited(repo, lambda d: d["stores"]["profiles"].update({"bin": "institution"}))
    found = gate(repo)
    assert len(found) == 1 and "moved from `never-transferable` to `institution` with no ruling" in found[0]
    assert "constitutional change" in found[0]
    edited(repo, lambda d: d["stores"]["profiles"].update({"ruled": "2026-12-10-profiles"}))
    assert gate(repo, {"2026-12-10-profiles"}) == []
    found = gate(repo, {"some-other-ruling"})
    assert len(found) == 1 and "citing ruling 2026-12-10-profiles, which is not in the rulings store" in found[0]


def test_a6_classifying_an_unclassified_store_needs_no_ruling(repo):
    edited(repo, lambda d: d["stores"].update({"exports": {"bin": "unclassified", "paths": []}}))
    assert git(repo, "commit", "-qm", "H-2: exports, unclassified").returncode == 0
    edited(repo, lambda d: d["stores"]["exports"].update({"bin": "institution"}))
    assert gate(repo) == []


# ------------------------------------------------------------------ A7: adopting

def project(tmp_path: Path, constitution_text: str | None) -> tuple[Path, dict]:
    root = tmp_path / "p"
    root.mkdir()
    (root / "rig.config.json").write_text(json.dumps({"owner_role": "maintainer"}, indent=2), encoding="utf-8")
    if constitution_text is not None:
        (root / "rig").mkdir()
        (root / "rig/constitution.md").write_text(constitution_text, encoding="utf-8")
    return root, config._merge(config.DEFAULTS, {"owner_role": "maintainer"})


DRAFT = "# Constitution\n\n## Article 1: People own what is theirs\n\nText.\n\n**Held by:** judgment: none yet\n"


def test_a7_adopting_on_a_draft_writes_the_files_sets_enforce_and_adds_the_article(tmp_path):
    root, cfg = project(tmp_path, DRAFT)
    said = []
    assert classification.adopt(root, cfg, said.append) == 0
    doc = json.loads((root / "rig/classification.json").read_text(encoding="utf-8"))
    assert doc["owner"] == "maintainer" and doc["stores"] == {} and "unclassified" in doc["bins"]
    assert (root / "rig/data-ownership.md").is_file()
    assert json.loads((root / "rig.config.json").read_text(encoding="utf-8"))["classification"]["enforce"] is True
    text = (root / "rig/constitution.md").read_text(encoding="utf-8")
    assert "## Article 2: What is stored is classified" in text and "**Held by:** gate:classification" in text
    assert any("binds nothing until a person ratifies it" in s for s in said)


def test_a7_adopting_on_a_ratified_constitution_leaves_it_and_prints_the_article(tmp_path, monkeypatch):
    root, cfg = project(tmp_path, DRAFT)
    real = constitution.state
    monkeypatch.setattr(constitution, "state", lambda r, c: {**real(r, c), "state": constitution.RATIFIED})
    said = []
    assert classification.adopt(root, cfg, said.append) == 0
    assert (root / "rig/constitution.md").read_text(encoding="utf-8") == DRAFT
    assert (root / "rig/classification.json").is_file() and (root / "rig/data-ownership.md").is_file()
    assert any("only a person changes it" in s and "## Article 2:" in s for s in said)


def test_a7_adopting_again_refuses_and_writes_nothing(tmp_path):
    root, cfg = project(tmp_path, DRAFT)
    assert classification.adopt(root, cfg, lambda s: None) == 0
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    said = []
    assert classification.adopt(root, cfg, said.append) == 1
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before
    assert "already exists: nothing was written" in said[0]


# ------------------------------------------------------------------ A8: the template

def test_a8_every_bin_maps_to_the_paper_s_classes_each_exactly_once():
    classes = [c for b in TEMPLATE["bins"].values() for c in b["classes"]]
    assert sorted(classes) == sorted(PAPER_CLASSES)
    assert set(TEMPLATE["bins"]) == {"institution", "shared-by-consent", "personal", "never-transferable",
                                     "unclassified"}
    assert TEMPLATE["bins"]["unclassified"]["classes"] == ["Unclassified"]
    for b in TEMPLATE["bins"].values():
        assert b["means"] and b["on_exit"] and b["consent"]


# ------------------------------------------------------------------ A9 and A10: init and update

def install(tmp_path: Path, **extra) -> Path:
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"], **extra}))
    r = subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(target), "--answers", str(answers)],
                       cwd=tmp_path, capture_output=True, text=True, env=ENV, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout + r.stderr
    return target


def test_a9_init_answering_no_writes_nothing_and_yes_adopts(tmp_path):
    no = install(tmp_path / "no")
    assert not (no / "rig/classification.json").exists()
    assert json.loads((no / "rig.config.json").read_text()).get("classification", {}).get("enforce") in (None, False)
    yes = install(tmp_path / "yes", classify_data=True)
    assert (yes / "rig/classification.json").is_file() and (yes / "rig/data-ownership.md").is_file()
    assert json.loads((yes / "rig.config.json").read_text())["classification"]["enforce"] is True
    assert "## Article" in (yes / "rig/constitution.md").read_text() and \
        "What is stored is classified" in (yes / "rig/constitution.md").read_text()


@pytest.fixture
def older(tmp_path):
    """A project set up without the template, committed."""
    target = install(tmp_path)
    shutil.rmtree(target / ".git", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: set up").returncode == 0
    return target


def test_a9_update_offers_the_template_and_adopts_on_yes(older, capsys):
    asked = []

    def ask(question):
        asked.append(question)
        return "y" if "data-classification template" in question else "n"

    assert update.main(["--target", str(older)], say=print, ask=ask) == 0, capsys.readouterr().out
    assert sum("data-classification template" in q for q in asked) == 1
    assert (older / "rig/classification.json").is_file()
    assert json.loads((older / "rig.config.json").read_text())["classification"]["enforce"] is True


def test_a9_update_with_no_terminal_adds_nothing_and_prints_the_offer(older, capsys):
    assert update.main(["--target", str(older)], say=print, ask=None) == 0
    out = capsys.readouterr().out
    assert "offered, not added (no terminal" in out and "data-classification template" in out
    assert not (older / "rig/classification.json").exists()


def test_a9_a_project_that_took_it_is_not_offered_it_again(older):
    cfg = config._merge(config.DEFAULTS, json.loads((older / "rig.config.json").read_text()))
    assert any(o["id"] == "classification" for o in update.offers(cfg, older))
    assert classification.adopt(older, cfg, lambda s: None) == 0
    cfg = config._merge(config.DEFAULTS, json.loads((older / "rig.config.json").read_text()))
    assert not any(o["id"] == "classification" for o in update.offers(cfg, older))


def test_a10_the_dry_run_lists_the_new_seeds_with_the_shipped_local_rules(older, capsys):
    """A project whose imported copy predates this version's new seeds is shown them as new."""
    cfg = config._merge(config.DEFAULTS, json.loads((older / "rig.config.json").read_text()))
    lock = next(s for s in cfg["seeds"] if s.get("source") == "intellirig")
    folder = older / config.seed_dir(lock)
    new = ["test-on-the-inputs-production-passes", "read-back-what-a-tool-wrote",
           "write-escapes-with-the-file-tool-not-a-heredoc"]
    for name in new:
        for p in folder.glob(f"rules/*/{name}.md"):
            p.unlink()
        # A project from before the seed has no overlay extending it either (init writes one for a hook-held seed).
        for p in (older / "rig/rules").glob(f"{name}.md"):
            p.unlink()
    raw = json.loads((older / "rig.config.json").read_text())
    for s in raw["seeds"]:
        if s.get("source") == "intellirig":
            s["sha256"] = seeds.tree_hash(folder)
    (older / "rig.config.json").write_text(json.dumps(raw, indent=2))
    assert update.main(["--target", str(older), "--dry-run"], say=print) == 0
    out = capsys.readouterr().out
    for name in new:
        assert name in out


def test_h30_a16_the_classification_file_travels_with_the_harness_or_the_product(tmp_path):
    """H-30, decision 14: the classification file is not product code, so the separation gate lets it travel with a
    harness change (an update, `rig classify --adopt`) or with a product change that adds a store."""
    from intellirig import plan_gate, separation
    root, cfg = project(tmp_path, DRAFT)
    stores = cfg["classification"]["file"]
    assert not plan_gate.is_code(stores, cfg) and not plan_gate.is_code("./" + stores, cfg)
    assert plan_gate.is_code("src/app.py", cfg)
    entry = "- **2026-12-20** H-2: Update the harness"
    assert separation.problems(["rig.config.json", stores], entry, cfg) == []               # the update's commit
    assert separation.problems(["src/store.py", stores], "", cfg) == []                     # a product change
    assert classification.adopt(root, cfg, lambda s: None) == 0
    adopted = ["rig.config.json", stores, "rig/data-ownership.md", "rig/constitution.md"]
    assert separation.problems(adopted, entry, cfg) == []                                   # after rig classify --adopt
    refused = separation.problems(["rig.config.json", stores, "src/app.py"], entry, cfg)
    assert refused and "src/app.py" in refused[0] and stores not in refused[0]               # product is still product


def _without_tested_article(target):
    """The project's constitution without the tested-commit article, so an update offers it; committed."""
    path = target / "rig/constitution.md"
    text = path.read_text(encoding="utf-8")
    cut = re.sub(r"^## Article \d+: " + re.escape(update.TESTED_TITLE) + r"\n.*?(?=^## |\Z)", "", text,
                 flags=re.M | re.S)
    path.write_text(cut, encoding="utf-8")
    git(target, "commit", "-qam", "H-1: the constitution as this project wrote it")
    cfg = config._merge(config.DEFAULTS, json.loads((target / "rig.config.json").read_text()))
    return len(constitution.state(target, cfg)["articles"])


@pytest.mark.parametrize("ratified", [True, False])
def test_h30_a17_two_articles_in_one_update_are_numbered_in_turn(older, capsys, monkeypatch, ratified):
    """H-30, decision 15: the classification article and the tested-commit article, offered and taken in one run,
    are N+1 and N+2, printed for a ratified constitution and written into a draft one."""
    n = _without_tested_article(older)
    if ratified:
        real = constitution.state
        monkeypatch.setattr(constitution, "state", lambda r, c: {**real(r, c), "state": constitution.RATIFIED})
    asked = []

    def ask(question):
        asked.append(question)
        return "y" if "data-classification template" in question or "tested commit" in question else "n"

    assert update.main(["--target", str(older)], say=print, ask=ask) == 0
    out = capsys.readouterr().out
    assert sum("tested commit" in q for q in asked) == 1, asked
    where = out if ratified else (older / "rig/constitution.md").read_text(encoding="utf-8")
    first = re.search(r"^## Article (\d+): What is stored is classified", where, re.M)
    second = re.search(r"^## Article (\d+): " + re.escape(update.TESTED_TITLE), where, re.M)
    assert first and second, where
    assert (int(first.group(1)), int(second.group(1))) == (n + 1, n + 2)
