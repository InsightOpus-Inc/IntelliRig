"""The documentation says what IntelliRig does now, and every unit sweeps it (H-20, Amendment 1: rows A57, A58, A60
and the setup part of A62). The check itself and the scorecard bit are tested in core/tests/test_release_artifacts.py
(A59, A62) and core/tests/test_self_eval.py (A61)."""
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)

from intellirig import config, init, release_artifacts, rules                  # noqa: E402

BASE = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
        "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-"}
BASE.pop("PYTHONPATH", None)
ENV = {**BASE, "PYTHONPATH": CORE}
RULE = "the-documents-are-swept-at-the-end-of-every-unit"


def rig(target, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=target, capture_output=True, text=True,
                          env=ENV)


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV)


def tracked() -> set[str]:
    out = subprocess.run(["git", "-C", str(SOURCE), "ls-files"], capture_output=True, text=True).stdout.split()
    new = subprocess.run(["git", "-C", str(SOURCE), "ls-files", "--others", "--exclude-standard"],
                         capture_output=True, text=True).stdout.split()
    return set(out) | set(new)


def shipped(folder: str) -> int:
    return len(rules.files(SOURCE / "seeds" / "rules" / folder))


def test_a57_the_readme_counts_the_rules_that_ship_and_the_ones_kept_here():
    text = (SOURCE / "README.md").read_text(encoding="utf-8")
    practice, craft = shipped("practice"), shipped("craft")
    assert f"| Adoptable rules | {practice + craft}: {practice} practice, {craft} craft |" in text
    words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine",
             10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen", 16: "sixteen",
             17: "seventeen", 18: "eighteen", 19: "nineteen", 20: "twenty"}
    local = len([p for p in (SOURCE / "rules/local").glob("*.md") if p.name != "README.md"])
    overlays = len([p for p in (SOURCE / "rules/local/overlays").glob("*.md") if p.name != "README.md"])
    assert f"{words[local]} rules of its own so far" in text, local
    assert f"{words[overlays]} overlays holding its own strikes" in text, overlays


def test_a58_the_adapter_readme_names_every_shipped_guard_entry_and_its_decision():
    entries = json.loads((SOURCE / "seeds/guard/rules.json").read_text(encoding="utf-8"))["rules"]
    text = (SOURCE / "adapters/claude-code/README.md").read_text(encoding="utf-8")
    rows = {m.group(1): (m.group(2), m.group(3)) for m in
            re.finditer(r"^\| `([a-z_]+)` \| `([a-z0-9-]+)` \| (\w+)", text, re.M)}
    missing = sorted(set(entries) - set(rows))
    assert not missing, missing
    for name, entry in entries.items():
        rule, decision = rows[name]
        assert rule == entry["rule"], name
        assert decision.lower() == entry["decision"], (name, decision, entry["decision"])


NUMBER = {7: "seven", 9: "nine", 14: "fourteen", 20: "twenty"}
NUMBER.update({n: w for n, w in ((1, "one"), (2, "two"), (3, "three"), (4, "four"), (5, "five"), (6, "six"),
                                 (8, "eight"), (10, "ten"), (11, "eleven"), (12, "twelve"), (13, "thirteen"),
                                 (15, "fifteen"), (16, "sixteen"), (17, "seventeen"), (18, "eighteen"),
                                 (19, "nineteen"), (21, "twenty-one"), (22, "twenty-two"), (23, "twenty-three"),
                                 (24, "twenty-four"), (25, "twenty-five"))})
ORDINAL = {n: (w[:-2] + "fth" if w.endswith("ve") else w[:-1] + "th" if w.endswith(("t", "e")) else w + "th")
           for n, w in NUMBER.items() if n > 3}


def test_h28_a11_each_count_a_document_states_is_the_count_in_the_code(tmp_path):
    """H-28, row A11: the level-1 gates, the guard's seed entries, the pack's tools, the questions `rig init` asks
    and the seed constitution's articles. A count written from memory is the one that goes stale."""
    from intellirig import gates

    def flat(rel):
        return " ".join((SOURCE / rel).read_text(encoding="utf-8").split())

    level1 = len(gates.parse_manifest((SOURCE / "core/hooks/fast-gates.txt").read_text(encoding="utf-8")))
    assert f"holds {NUMBER[level1]} gates" in flat("spec/gates.md"), level1

    pack = SOURCE / "core/intellirig/packs/supply_chain"
    tools = sorted(p.stem for p in pack.glob("*.py") if '__name__ == "__main__"' in p.read_text(encoding="utf-8"))
    assert f"{NUMBER[len(tools)].capitalize()} tools" in flat("packs/supply-chain/README.md"), tools

    seed = (SOURCE / "seeds/templates/constitution.md").read_text(encoding="utf-8")
    articles = len(re.findall(r"^## Article ", seed, re.M))
    assert f"a seed of {NUMBER[articles]} articles" in flat("spec/constitution.md"), articles

    plain, with_deps = tmp_path / "plain", tmp_path / "deps"
    plain.mkdir()
    with_deps.mkdir()
    (with_deps / "requirements.txt").write_text("requests==2.32.0\n")
    always, more = len(init.inspect(plain)["questions"]), len(init.inspect(with_deps)["questions"])
    assert more == always + 1
    assert (f"There are {NUMBER[always]}, and a {ORDINAL[more]} where the project has a dependency manifest"
            in flat("README.md")), (always, more)

    entries = json.loads((SOURCE / "seeds/guard/rules.json").read_text(encoding="utf-8"))["rules"]
    readme = (SOURCE / "adapters/claude-code/README.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\| `([a-z_]+)` \| `[a-z0-9-]+` \| \w+", readme, re.M)
    assert sorted(rows) == sorted(entries)             # a row for each entry, and none for an entry that does not ship


def test_a60_the_rule_ships_with_its_check_and_the_templates_carry_the_sweep():
    got = rules.load_all(SOURCE / "seeds/rules/practice")
    m = got[RULE]
    assert m["origin"] == "adopted" and m["occurrences"] == [] and m.get("evidence")
    assert m["enforcement"] == {"kind": "gate", "ref": "python -m intellirig.release_artifacts"}
    assert m["index"]["section"] == "Rulings, approvals and plans"
    audit = (SOURCE / "seeds/templates/audit-record.md").read_text(encoding="utf-8")
    body = release_artifacts.section(audit, release_artifacts.SWEEP)
    assert body is not None and f"Result: {release_artifacts.NONE_NEEDED}" in body
    assert all(r in body for r in release_artifacts.SWEEP_RESULTS)
    plan = (SOURCE / "seeds/templates/plan.md").read_text(encoding="utf-8")
    assert "documentation sweep" in plan.lower()


def test_a60_a_new_project_owes_the_sweep_from_its_install_day_with_an_empty_map(tmp_path):
    target = tmp_path / "project"
    target.mkdir()
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    release = json.loads((target / "rig.config.json").read_text())["release"]
    assert release["docs_sweep_from"] == init.utc_today() and release["docs_describe"] == {}

    # An update to a project without the keys adds them, dated the update day; an existing map is kept.
    cfg = json.loads((target / "rig.config.json").read_text())
    del cfg["release"]["docs_sweep_from"], cfg["release"]["docs_describe"]
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    r = rig(target, "update", "--target", str(target), "--refresh")      # at the version running (H-30)
    assert r.returncode == 0, r.stdout + r.stderr
    release = json.loads((target / "rig.config.json").read_text())["release"]
    assert release["docs_sweep_from"] == init.utc_today() and release["docs_describe"] == {}

    cfg = json.loads((target / "rig.config.json").read_text())
    cfg["release"]["docs_sweep_from"] = "2026-01-01"
    cfg["release"]["docs_describe"] = {"README.md": ["src/*.py"]}
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-2: Map the README").returncode == 0
    r = rig(target, "update", "--target", str(target), "--refresh")      # at the version running (H-30)
    assert r.returncode == 0, r.stdout + r.stderr
    release = json.loads((target / "rig.config.json").read_text())["release"]
    assert release["docs_sweep_from"] == "2026-01-01" and release["docs_describe"] == {"README.md": ["src/*.py"]}


def test_h28_a7_a_new_project_has_an_empty_cover_and_an_update_adds_it_and_keeps_a_set_one(tmp_path):
    """H-28, decision 14: the list of files a document must describe starts empty, which checks nothing; `rig update`
    adds it where it is missing, switches no gate on, and changes no value a project set."""
    target = tmp_path / "project"
    target.mkdir()
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["release"]["docs_cover"] == []

    del cfg["release"]["docs_cover"]                                     # a project set up by 0.21.0
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    manifest = (target / ".githooks" / "fast-gates.txt").read_text()
    r = rig(target, "update", "--target", str(target), "--refresh")      # at the version running (H-30)
    assert r.returncode == 0, r.stdout + r.stderr
    after = json.loads((target / "rig.config.json").read_text())
    assert after["release"]["docs_cover"] == []
    assert (target / ".githooks" / "fast-gates.txt").read_text() == manifest                  # no gate switched on
    assert {k: v for k, v in after.items() if isinstance(v, dict) and "enforce" in v} == \
           {k: v for k, v in cfg.items() if isinstance(v, dict) and "enforce" in v}

    after["release"]["docs_cover"] = ["src/**"]
    (target / "rig.config.json").write_text(json.dumps(after, indent=2))
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-2: Ask for documents").returncode == 0
    r = rig(target, "update", "--target", str(target), "--refresh")      # at the version running (H-30)
    assert r.returncode == 0, r.stdout + r.stderr
    assert json.loads((target / "rig.config.json").read_text())["release"]["docs_cover"] == ["src/**"]


def test_a62_every_document_and_glob_in_this_repositorys_map_names_a_real_file():
    _, cfg = config.load(SOURCE, check_requires=False)
    assert config.validate(cfg) == []
    files = tracked()
    mapping = cfg["release"]["docs_describe"]
    assert {"README.md", "BOOTSTRAP.md", "CONTRIBUTING.md", "AGENTS.md"} <= set(mapping)
    for doc, globs in mapping.items():
        assert doc in files, doc
        for g in globs:
            assert any(fnmatch.fnmatch(f, g) for f in files), (doc, g)


def test_h27_a26_contributing_says_what_a_machine_needs_and_the_route_for_each():
    """H-27, row A26: the repository-only rule loads, and the document a developer reads names the four tools and
    where a test of the script check runs first on each kind of machine."""
    slug = "a-destructive-fixture-runs-first-where-nothing-can-be-lost"
    path = SOURCE / "rules/local" / f"{slug}.md"
    meta, body = rules.parse(path.read_text(encoding="utf-8"), path.name)
    assert rules.check(slug, meta) == [] and meta["origin"] == "induced" and body.strip()
    assert f"`{slug}`" in (SOURCE / "rig/memory.md").read_text(encoding="utf-8")

    text = (SOURCE / "CONTRIBUTING.md").read_text(encoding="utf-8")
    assert slug in text
    for tool in ("ShellCheck", "PowerShell 7", "Docker", "Windows Sandbox"):
        assert tool in text, tool
    for command in ("python tests/isolated/run.py image", "python tests/isolated/run.py container",
                    "python tests/isolated/run.py sandbox"):
        assert command in text, command
    rows = {m.group(1).strip(): m.group(2) for m in re.finditer(r"^\| (Windows|Mac or Linux|No Docker[^|]*) \| ([^|]+) \|",
                                                              text, re.M)}
    assert set(rows) == {"Windows", "Mac or Linux", "No Docker, or no Windows Sandbox"}, sorted(rows)
    assert "container" in rows["Windows"] and "Windows Sandbox" in rows["Windows"]
    assert "container" in rows["Mac or Linux"] and "branch" in rows["No Docker, or no Windows Sandbox"]
    assert "Windows jobs on a branch" in text and "Windows Home" in text

    _, cfg = config.load(SOURCE, check_requires=False)
    assert "tests/isolated/*" in cfg["release"]["docs_describe"]["CONTRIBUTING.md"]
