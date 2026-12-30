"""IntelliRig runs under its own harness, from core/, with nothing copied."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import config, gates, rules, surface                # noqa: E402


def tool(*args):
    return subprocess.run([sys.executable, "core/intellirig", *args], cwd=SOURCE, capture_output=True, text=True)


def test_the_live_hook_and_manifest_are_the_ones_adopters_receive():
    root, cfg = config.load(SOURCE)
    assert cfg["paths"]["gates_manifest"] == "core/hooks/fast-gates.txt" and cfg["registry"]["tools_dir"] == "core"
    assert json.loads((SOURCE / "rig/surface.json").read_text())["git_hooks_path"] == "core/hooks"
    assert not (SOURCE / "rig" / "tools").exists()                       # no second copy of the core to fall behind
    assert "intellirig.memory --check" in " ".join(label for label, _ in gates.read_manifest(root / cfg["paths"]["gates_manifest"]))
    # Everything on the surface holds, apart from the hook path, which each clone sets for itself.
    assert [p for p in surface.surface_problems(root, cfg) if "hooksPath" not in p] == []


@pytest.mark.parametrize("gate", ["compiler --check", "causal_lint", "causal_graph --check", "registry --check",
                                  "librarian --check", "memory --check", "scorecard --check", "seeds --check",
                                  "constitution --check", "plan_gate"])
def test_every_commit_gate_passes_on_this_repository(gate):
    r = tool(*gate.split())
    assert r.returncode == 0, r.stdout + r.stderr


def test_every_session_here_is_given_the_index_and_no_record_as_the_state_of_the_work():
    """H-16 A14."""
    import re
    from intellirig import librarian
    text = (SOURCE / "CLAUDE.md").read_text(encoding="utf-8")
    assert "\n@rig/memory.md\n" in text
    assert not re.search(r"docs/records/[^`\s]*\.md`?:? the state of the work", text)
    assert not re.search(r"handoff-\d{4}-\d{2}-\d{2}\.md", text), "CLAUDE.md names a dated handoff"
    root, cfg = config.load(SOURCE)
    assert cfg["librarian"]["enforce"] is True
    cards = librarian.build(root, cfg)["cards"]
    # Under docs/records/: a record carries its as_of (an approved plan's is its approval date); a scorecard is
    # generated; only a plan not yet approved, which records nothing yet, has no date.
    undated = [c["path"] for c in cards if c["path"].startswith("docs/records/") and c["class"] != "generated"
               and not (c["class"] == "record" and c["as_of"])]
    from intellirig import plan_gate
    drafts = [p for p in undated if p.startswith(cfg["paths"]["plans"] + "/") and plan_gate.record_problems(
        plan_gate.approval_record((SOURCE / p).read_text(encoding="utf-8")))]
    assert undated == drafts, sorted(set(undated) - set(drafts))
    assert tool("librarian", "--check").returncode == 0


def test_its_own_rules_are_kept_apart_from_the_shipped_ones():
    local = rules.load_all(config.rule_folders(SOURCE, config.load(SOURCE, check_requires=False)[1]))
    local = {k: v for k, v in local.items() if v.get("source") == "own"}
    assert len(local) >= 2 and all(m["origin"] != "adopted" and m["occurrences"] for m in local.values())
    shipped = {p.stem for p in rules.files(SOURCE / "seeds" / "rules")}
    assert not shipped & set(local) and len(shipped) == 112
    log = (SOURCE / "docs/history/change-log.md").read_text()
    assert all(slug in log for slug in local)                           # each was compiled from a recorded entry


def test_no_seed_holds_this_repositorys_judgment():
    """A8 (decision 12): this repository's strikes and rulings on a shipped rule are in its overlays."""
    for p in rules.files(SOURCE / "seeds" / "rules"):
        meta = rules.parse(p.read_text(encoding="utf-8"), p.name)[0]
        assert not meta.get("occurrences") and not meta.get("retired") and "decided" not in (meta.get("enforcement") or {}), p
    for p in (SOURCE / "rules/local/overlays").glob("*.md"):
        if p.name != "README.md":
            assert rules.parse(p.read_text(encoding="utf-8"), p.name)[0].get("extends", "").startswith("intellirig/")


def test_a_moved_seed_keeps_the_history_of_its_old_path():
    """A7 (decision 10)."""
    r = tool("causal_graph", "--query-files", "seeds/rules/practice/harness-surface-is-declared.md")
    assert r.returncode == 0 and "H-10" in r.stdout
    assert "(as rules/practice/harness-surface-is-declared.md)" in r.stdout


def test_the_seeds_read_in_place_are_in_force_and_the_moved_guard_entries_still_refuse():
    """A20 (Amendment 3)."""
    root, cfg = config.load(SOURCE)
    folders = config.rule_folders(root, cfg)
    assert [f.path.as_posix() for f in folders] == ["rules", "seeds/rules"]
    in_force = rules.load(folders)
    assert {"never-bypass-a-gate", "two-strike-compile"} <= set(in_force)                 # the compiler's and recall's set
    from intellirig import memory
    found = {r["slug"] for r in memory.for_task(root, cfg, "commit while a gate is failing and skip the hook", limit=20)}
    assert "never-bypass-a-gate" in found
    sys.path.insert(0, str(SOURCE / "adapters" / "claude-code"))
    import rig_guard
    payload = {"session_id": "s", "tool_name": "Bash", "tool_input": {"command": "git commit --no-verify -m x"}}
    out = rig_guard.evaluate(payload, SOURCE / "seeds" / "guard" / "rules.json")
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"


def test_this_repositorys_own_guard_entry_is_not_shipped():
    """A9 (D-H-4-24): its own entries are in rig/guard-rules.json, on top of the seed's, and in no shipped file."""
    own = json.loads((SOURCE / "rig/guard-rules.json").read_text(encoding="utf-8"))["rules"]
    seed = json.loads((SOURCE / "seeds/guard/rules.json").read_text(encoding="utf-8"))["rules"]
    assert own and not set(own) & set(seed)
    assert owner_of("rig/guard-rules.json") == ["own"]
    shipped_text = "\n".join((SOURCE / f).read_text(encoding="utf-8", errors="replace") for f in shipped_files())
    assert all(rid not in shipped_text for rid in own)


def test_every_command_an_agent_template_registers_is_on_its_declared_surface():
    """A hook command changed in the template and not in the fragment makes the guard deny every call."""
    for agent, template in (("claude-code", "settings.example.json"), ("codex", "hooks.example.json"),
                            ("cursor", "hooks.example.json")):
        commands = []

        def walk(o):
            if isinstance(o, dict):
                if isinstance(o.get("command"), str):
                    commands.append(o["command"])
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(json.loads((SOURCE / "adapters" / agent / template).read_text(encoding="utf-8")))
        fragment = (SOURCE / "adapters" / agent / "surface.fragment.json").read_text(encoding="utf-8")
        declared = json.dumps(json.loads(fragment))
        assert commands and all(json.dumps(c) in declared for c in commands), agent


def test_a_rule_this_repository_ships_is_in_the_adopted_form():
    """A21: a shipped rule carries no strikes of this repository's own; a project's strikes are its own."""
    practice = rules.load_all(SOURCE / "seeds" / "rules" / "practice")
    assert len(practice) == 64
    m = practice["state-the-precondition-with-the-instruction"]
    assert m["origin"] == "adopted" and m["occurrences"] == [] and m.get("evidence")
    shipped = set(practice) | set(rules.load_all(SOURCE / "seeds" / "rules" / "craft"))
    assert all(r["to"] in shipped for r in m.get("relates") or [])     # it points only at rules a project receives


def test_a_release_here_runs_the_test_suite():
    cfg = config.load(SOURCE)[1]
    runs = {r["label"]: r for r in cfg["release"]["level2"]}
    assert "pytest core adapters packs tests" in runs["tests"]["cmd"] and runs["tests"]["requires"]
    assert cfg["grammar"]["adopted"] == cfg["compiler"]["promotion_adopted"] and cfg["memory"]["enforce"] is True


def test_the_session_guard_runs_from_the_adapter_and_its_lint_is_not_shipped_to_everyone():
    root, cfg = config.load(SOURCE)
    guard = "$CLAUDE_PROJECT_DIR/adapters/claude-code/rig_guard.py"
    settings = json.loads((SOURCE / ".claude" / "settings.json").read_text())
    assert all(guard in h["command"] for g in settings["hooks"]["PreToolUse"] for h in g["hooks"])
    assert not (SOURCE / ".claude" / "hooks").exists()                  # nothing copied to fall behind
    assert cfg["registry"]["guard_rules"] == "rig/guard-rules.json"              # its own; the shipped entries are a seed
    assert cfg["seeds"] == [{"source": "intellirig", "dev": "seeds"}]          # read in place (H-12, decision 12)
    # The lint runs here at release; the shipped manifest gets it only from the installer, for a project with the guard.
    assert any(r["cmd"] == "python adapters/claude-code/guard_lint.py" for r in cfg["release"]["level2"])
    assert "guard_lint" not in (root / cfg["paths"]["gates_manifest"]).read_text()


def test_h29_a20_this_repository_registers_a_sessions_start_and_its_compactions_with_its_own_guard():
    """H-29 A20 (Amendment 1, in A17's place; D-H-26-8): without the two events this repository's ledger never held
    a start model or counted a compaction. A compaction is recorded when it has completed, at PostCompact. Each of
    the four events runs the one command the surface allows, and the surface holds."""
    root, cfg = config.load(SOURCE)
    hooks = json.loads((SOURCE / ".claude" / "settings.json").read_text(encoding="utf-8"))["hooks"]
    declared = json.loads((SOURCE / "rig" / "surface.json").read_text(encoding="utf-8"))
    allowed = declared["settings_files"][".claude/settings.json"]
    assert sorted(hooks) == ["PostCompact", "PreToolUse", "SessionStart", "Stop"] == sorted(allowed["allowed_events"])
    commands = {h["command"] for groups in hooks.values() for g in groups for h in g["hooks"]}
    assert len(commands) == 1 and commands <= set(allowed["allowed_commands"])
    for event in ("SessionStart", "PostCompact"):                       # as the adapter's template registers them
        assert [[(h["type"], h["timeout"]) for h in g["hooks"]] for g in hooks[event]] == [[("command", 10)]]
        assert all("matcher" not in g for g in hooks[event])
    assert [p for p in surface.surface_problems(root, cfg) if "hooksPath" not in p] == []


def test_the_guard_repair_rule_is_held_by_this_repositorys_own_guard_entry():
    """H-26 A19 (Amendment 1): the third hand-unlock made the rule a check. The entry is this repository's own,
    because an installed project's guard is in the package, outside its tree."""
    rule = "a-change-the-guard-judges-by-leaves-every-repair-open"
    own = json.loads((SOURCE / "rig" / "guard-rules.json").read_text(encoding="utf-8"))["rules"]
    assert own["guard_file_loads"]["kind"] == "guard_loads" and own["guard_file_loads"]["rule"] == rule
    assert own["guard_file_loads"]["decision"] == "deny"
    assert "guard_file_loads" not in (SOURCE / "seeds" / "guard" / "rules.json").read_text(encoding="utf-8")
    overlay = (SOURCE / "rules" / "local" / "overlays" / f"{rule}.md").read_text(encoding="utf-8")
    assert "- '2026-12-15'" in overlay and "kind: hook" in overlay and "ref: guard:guard_file_loads" in overlay
    # The lint, as the release runs it: the entries and the rules agree in both directions, and this repository's
    # own hooks send the guard every tool its entries check.
    env = {k: v for k, v in __import__("os").environ.items() if k not in ("CLAUDE_PROJECT_DIR", "RIG_PROJECT_DIR")}
    r = subprocess.run([sys.executable, "adapters/claude-code/guard_lint.py"], cwd=SOURCE, capture_output=True,
                       text=True, env={**env, "CLAUDE_PROJECT_DIR": str(SOURCE)})
    assert r.returncode == 0 and "each naming a rule" in r.stdout, r.stdout + r.stderr


# --------------------------------------------- product and own files stay apart

PRODUCT = json.loads((SOURCE / "product.json").read_text())
# Ignored: scratch and build output. Each name mirrors a line of `.gitignore`, and adding one here is the moment a
# folder's kind is decided. `temp` (H-40): reference material a person copies in to read, never committed from there.
SCRATCH = {".git", "__pycache__", ".pytest_cache", ".benchmarks", ".venv", "venv", "build", "dist", "temp"}


def owner_of(rel: str) -> list[str]:
    return [kind for kind in ("shipped", "guides", "own")
            if any(rel == p or rel.startswith(p + "/") for p in PRODUCT[kind]["paths"])]


def unclaimed_paths(names, rule_names) -> list[str]:
    """The top-level paths that are in no list of `product.json`, or in more than one."""
    top = [n for n in names if n not in SCRATCH and n != "rules"]
    top += [f"rules/{n}" for n in rule_names if n not in SCRATCH]
    return sorted(t for t in top if len(owner_of(t)) != 1)


def test_every_path_is_shipped_a_guide_or_this_repositorys_own():
    unclaimed = unclaimed_paths([p.name for p in SOURCE.iterdir()], [p.name for p in (SOURCE / "rules").iterdir()])
    assert unclaimed == [], f"not in exactly one list of product.json: {unclaimed}"
    for kind in ("shipped", "guides"):                    # an own path, such as .github, may be absent in a checkout
        missing = [p for p in PRODUCT[kind]["paths"] if not (SOURCE / p).exists()]
        assert missing == [], f"product.json lists paths that do not exist: {missing}"


def test_h40_a10_a_folder_named_temp_is_scratch_and_a_folder_named_for_no_list_is_not():
    """H-40 A10. The test above lists what is on disk, ignored by git or not: with a folder `temp` at the top it
    failed on `['temp']` up to 0.25.6, and only a release run on that machine said so. The names here are given
    to the same function, so the case does not depend on what this checkout holds."""
    names = [p.name for p in SOURCE.iterdir()]
    rule_names = [p.name for p in (SOURCE / "rules").iterdir()]
    assert unclaimed_paths(names + ["temp"], rule_names) == []
    assert unclaimed_paths(names + ["temp", "a-folder-named-for-no-list"], rule_names) == ["a-folder-named-for-no-list"]
    assert unclaimed_paths(names, rule_names + ["a-folder-named-for-no-list"]) == ["rules/a-folder-named-for-no-list"]
    ignored = (SOURCE / ".gitignore").read_text(encoding="utf-8").splitlines()
    assert "temp/" in ignored                             # scratch here is what git ignores too


def test_the_installer_copies_only_what_is_shipped(tmp_path):
    from intellirig import init as installer
    answers = installer.load_answers(None)
    answers.update(agents=list(installer.AGENTS), packs=list(installer.PACKS), stack=["python", "web"])
    target = tmp_path / "project"
    target.mkdir()
    plan = installer.Plan(target, answers)
    copied = [src.relative_to(SOURCE).as_posix() for _, src in plan.files if isinstance(src, Path)]
    copied += [f"seeds/{rel}" for rel in plan.seeds]                  # imported by rig seeds import
    assert len(copied) > 80
    assert not any(c.endswith((".py", ".sh")) or c.startswith("core/") for c in copied)     # data only
    assert [c for c in copied if owner_of(c) != ["shipped"]] == []
    # And nothing of this repository's own harness has a place in a project.
    written = {rel for rel, _ in plan.files}
    assert not any(rel.startswith("rig/rules/local/") and rel.endswith(".md") for rel in written)
    assert not {"product.json", "CLAUDE.md"} & written


def test_a_local_rule_and_a_shipped_rule_never_share_a_name():
    shipped = {p.stem for d in ("practice", "craft") for p in (SOURCE / "seeds" / "rules" / d).glob("*.md")}
    local = {p.stem for p in (SOURCE / "rules" / "local").glob("*.md") if p.name != "README.md"}
    assert shipped and not shipped & local


def test_the_shards_of_this_suite_are_a_partition():
    """Every test is in exactly one shard, whatever its name, so sharding cannot lose one."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("rig_root_conftest", SOURCE / "conftest.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ids = [f"tests/test_x.py::test_{i}" for i in range(400)] + ["core\\tests\\test_y.py::test_a", "core/tests/test_y.py::test_a"]
    for n in (1, 2, 4, 7):
        shards = [mod.shard_of(i, n) for i in ids]
        assert all(1 <= s <= n for s in shards) and len(set(shards)) == n
    assert mod.shard_of(ids[-1], 4) == mod.shard_of(ids[-2], 4)          # the same test on Windows and elsewhere
    cfg = json.loads((SOURCE / "rig.config.json").read_text())
    run = cfg["release"]["level2"][0]
    assert run["shards"] == cfg["release"]["parallel"] and "RIG_SHARD" not in run.get("set", {})


# ------------------------------------------------------------ the license (Article 10)

SPDX = "SPDX-License-Identifier: Apache-2.0"
APACHE_2_0_SHA256 = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"   # apache.org/licenses/LICENSE-2.0.txt


def shipped_files() -> list[str]:
    paths = json.loads((SOURCE / "product.json").read_text(encoding="utf-8"))["shipped"]["paths"]
    return subprocess.run(["git", "ls-files", "--", *paths], cwd=SOURCE, capture_output=True, text=True).stdout.split()


def test_intellirig_is_under_the_apache_license_with_its_notice():
    text = (SOURCE / "LICENSE").read_bytes().decode("utf-8").replace(chr(13) + chr(10), chr(10))
    assert hashlib.sha256(text.encode("utf-8")).hexdigest() == APACHE_2_0_SHA256       # the publisher's text, unchanged
    notice = (SOURCE / "NOTICE").read_text(encoding="utf-8")
    assert "Copyright The IntelliRig Authors" in notice and "Apache License, Version 2.0" in notice


def test_every_shipped_file_that_can_carry_its_license_does():
    files = [f for f in shipped_files() if f.endswith(".py") or (f.startswith("core/hooks/") and "." not in Path(f).name)]
    head = lambda f: "".join((SOURCE / f).read_text(encoding="utf-8").splitlines(keepends=True)[:6])   # noqa: E731
    assert len(files) > 90 and [f for f in files if SPDX not in head(f)] == []


CONFTEST_IMPORT = r"^[ \t]*(from[ \t]+conftest[ \t]+import\b|import[ \t]+conftest\b)"


def conftest_imports(base: Path, folders) -> list[str]:
    """Test files under `folders` that import from conftest, as `path:line`."""
    import re
    pattern = re.compile(CONFTEST_IMPORT, re.M)
    out = []
    for folder in folders:
        for f in sorted((base / folder).rglob("test_*.py")):
            text = f.read_text(encoding="utf-8", errors="replace")
            for m in pattern.finditer(text):
                out.append(f"{f.relative_to(base).as_posix()}:{text.count(chr(10), 0, m.start()) + 1}")
    return out


def test_no_test_imports_from_conftest(tmp_path):
    """H-15 A1, rule a-test-never-imports-from-conftest: with several conftest files in one run, the module named
    conftest is whichever loaded first, so such an import passes with its own folder and fails in the full suite."""
    assert conftest_imports(SOURCE, ["core", "adapters", "packs", "tests"]) == []
    planted = tmp_path / "pkg" / "tests"
    planted.mkdir(parents=True)
    (planted / "test_planted.py").write_text("import os\n\nfrom conftest import X\n", encoding="utf-8")
    (planted / "test_clean.py").write_text("from conftest_helpers import X  # a module of its own name\n", encoding="utf-8")
    assert conftest_imports(tmp_path, ["pkg"]) == ["pkg/tests/test_planted.py:3"]


COVENANT_2_1_SHA256 ="977d781349351fd7c1f076e4c7dc7de2a05b40e12c773542c3815dd4ce7f37ba"   # contributor-covenant.org, v2.1


def test_the_code_of_conduct_is_the_contributor_covenant_with_only_its_contact_filled():
    import re
    text = (SOURCE / "CODE_OF_CONDUCT.md").read_bytes().decode("utf-8").replace(chr(13) + chr(10), chr(10))
    restored = re.sub(r"(for enforcement at ).*?(\. All complaints)", r"\1[INSERT CONTACT METHOD]\2", text, count=1)
    assert hashlib.sha256(restored.encode("utf-8")).hexdigest() == COVENANT_2_1_SHA256
    security = (SOURCE / "SECURITY.md").read_text(encoding="utf-8")
    assert "Report a vulnerability" in security and "public issue" in security


def test_a63_article_19_says_what_holds_it_now():
    """H-20 Amendment 3: the test-run log and the flaky record are built, so Article 19 no longer calls them pending."""
    from intellirig import constitution
    root, cfg = config.load(SOURCE)
    articles = constitution.parse(constitution.path_of(root, cfg).read_text(encoding="utf-8"))
    held = {a["n"]: a for a in articles}[19]["held"]
    assert ("test", "tests/test_test_runs.py") in held
    assert constitution.article_problems(articles, root, cfg) == []
    judgment = " ".join(ref for kind, ref in held if kind == "judgment")
    assert "D-H-13-5" not in judgment and "D-H-13-7" not in judgment


def test_h28_a21_a_draft_plan_is_not_in_this_repositorys_catalog(tmp_path):
    """H-28, decision 38: a draft is untracked and belongs to no commit. With this repository's own librarian
    settings, a catalog built while a draft is in the folder is still a fresh build once the draft is gone, so no
    draft is moved out before a commit."""
    from intellirig import librarian
    own = config.load(SOURCE)[1]["librarian"]
    assert "docs/records/plans/drafts/**" in own["exclude"]
    (tmp_path / "rig.config.json").write_text(json.dumps({"librarian": {
        "enforce": True, "include": own["include"], "exclude": own["exclude"]}}), encoding="utf-8")
    plans = tmp_path / "docs" / "records" / "plans"
    (plans / "drafts").mkdir(parents=True)
    (plans / "X-1-plan.md").write_text("---\nname: X-1\n---\n# X-1\n", encoding="utf-8")
    draft = plans / "drafts" / "X-2-plan.md"
    draft.write_text("---\nname: X-2\n---\n# X-2\n", encoding="utf-8")
    root, cfg = config.load(tmp_path)
    librarian.write(root, cfg)
    cards = json.loads(librarian.stored(root, cfg))["cards"]
    assert [c["path"] for c in cards] == ["docs/records/plans/X-1-plan.md"]          # the draft has no card
    draft.unlink()
    assert librarian.stored(root, cfg) == librarian.to_text(librarian.build(root, cfg))


def test_h28_a22_the_catalog_rule_names_one_command_and_no_step_for_drafts():
    text = (SOURCE / "rules" / "local" / "the-catalog-is-rebuilt-after-the-last-edit.md").read_text(encoding="utf-8")
    meta, body = rules.parse(text, "the-catalog-is-rebuilt-after-the-last-edit.md")
    apply = body.split("**How to apply.**")[1]
    assert "python core/intellirig regen" in apply and "librarian --write" not in apply
    assert "hold the drafts" not in apply and "drafts" not in apply
    assert meta["enforcement"] == {"kind": "gate", "ref": "python -m intellirig.librarian --check"}
