"""Seeds in a project (H-12): imported whole into rig/seeds/intellirig/, kept as published, locked; what the project
grows from them stays in its own files; new and changed seeds wait for the owner. Each test runs in a temporary
project set up by `rig init` from this clone's source, the way the package runs installed."""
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
sys.path.insert(0, str(Path(__file__).resolve().parent))

from intellirig import __version__, config as rig_config, memory, rules as rig_rules, seeds, update  # noqa: E402
from update_answers import in_place                                                                 # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}
for k in ("CLAUDE_PROJECT_DIR", "RIG_PROJECT_DIR", "RIG_GUARD_OWN", "RIG_GUARD_CHOICES", "RIG_GUARD_REGISTRY"):
    ENV.pop(k, None)
NEXT = "0.13.0"


def said(stdout: str) -> dict:
    """What the Claude Code guard told the hook, as a decision: it prints nothing to allow, and context with no
    decision to allow with a warning (H-13 Amendment 5)."""
    import json as _json
    spec = (_json.loads(stdout) if stdout.strip() else {}).get("hookSpecificOutput") or {}
    return {"hookEventName": "PreToolUse", "permissionDecision": "allow", **spec}


def rig(cwd, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *map(str, args)], cwd=cwd, capture_output=True, text=True,
                          env=ENV)


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=ENV)


def set_up(where: Path, answers: dict, *flags) -> Path:
    target = where / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    path = where / "answers.json"
    path.write_text(json.dumps({"requirement": "none", **answers}))
    r = rig(where, "init", "--target", target, "--answers", path, *flags)
    assert r.returncode == 0, r.stdout + r.stderr
    return target


HARNESS_LOG = "docs/history/harness-log.md"


def commit(repo, message="change"):
    """Regenerate, stage everything, commit. A commit that changes the seeds or the choices about them changes the
    harness, so it carries a harness-log entry, as the owner's commit would."""
    git(repo, "add", "-A")
    staged = git(repo, "diff", "--cached", "--name-only").stdout.split()
    if HARNESS_LOG not in staged and any(f.startswith("rig/seeds/") or f == "rig/seed-choices.json" for f in staged):
        log = repo / HARNESS_LOG
        text = log.read_text()
        head, sep, rest = text.partition("\n- **")
        log.write_text(f"{head}\n- **2026-12-04** {message}\n  **Trigger:** [cause:planned] the seeds or the "
                       f"choices about them changed\n{sep[1:]}{rest}" if sep else
                       f"{text}\n- **2026-12-04** {message}\n  **Trigger:** [cause:planned] the seeds changed\n")
    assert rig(repo, "regen").returncode == 0
    git(repo, "add", "-A")
    return git(repo, "commit", "-q", "-m", message)


def copy_of(src: Path, dst: Path) -> Path:
    """A copy of a project, joined as a fresh clone is: what join writes (.mcp.json, hooks) names the copy."""
    shutil.copytree(src, dst)
    r = rig(dst, "join")
    assert r.returncode == 0, r.stdout + r.stderr
    return dst


def cfg_of(root):
    return rig_config.load(root, check_requires=False)[1]


def in_force(root) -> set:
    return set(rig_rules.load(rig_config.rule_folders(root, cfg_of(root))))


def recalled(root, work) -> set:
    return {r["slug"] for r in memory.for_task(root, cfg_of(root), work, limit=200)}


class Decision(str):
    """The guard's decision, which equals "allow" or "deny"; its reason rides along for a failing assert."""
    reason = ""

    def __repr__(self):
        return f"{str.__repr__(self)} ({self.reason[:600]})"


def guard(root, tool, **ti) -> str:
    payload = {"session_id": "s", "cwd": str(root), "tool_name": tool, "tool_input": ti}
    r = subprocess.run([sys.executable, "-m", "intellirig", "guard", "claude-code"], input=json.dumps(payload),
                       capture_output=True, text=True, env={**ENV, "CLAUDE_PROJECT_DIR": str(root)}, cwd=root)
    out = said(r.stdout)
    d = Decision(out["permissionDecision"])
    d.reason = out.get("permissionDecisionReason", "")
    return d


def guard_entries(root) -> dict:
    from intellirig import guard as rig_guard
    return rig_guard.entries(root)


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    """Every seed, with the session guard, for a Python project; committed through every gate."""
    target = set_up(tmp_path_factory.mktemp("base"), {"agents": ["claude-code"], "stack": ["python"]})
    c = commit(target, "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    return target


@pytest.fixture
def project(base, tmp_path):
    return copy_of(base, tmp_path / "project")


RULE = """---
name: {name}
description: {desc}
trigger: {trigger}
transfer: {transfer}
{extra}origin: adopted
evidence: "a published practice"
occurrences: []
enforcement:
  kind: prose
  ref: "{ref}"
relates: []
---

{body}

**How to apply.** {desc}
"""


def rule(name, desc, trigger=("always",), transfer="practice", extra="", ref="prose", body="Body."):
    return RULE.format(name=name, desc=desc, trigger=json.dumps(list(trigger)), transfer=transfer, extra=extra, ref=ref,
                       body=body)


def next_version(where: Path) -> Path:
    """This clone's seeds as a later version would publish them."""
    nxt = where / "next-seeds"
    shutil.copytree(SOURCE / "seeds", nxt)
    (nxt / "seed.json").write_text(json.dumps({"source": "intellirig", "version": NEXT, "license": "CC0-1.0"}))
    return nxt


def seeds_update(project, nxt, monkeypatch, *args):
    """`rig update` with the package carrying the seeds of `nxt`; the project's uncommitted overlays and rules are
    kept in place, as a person at the terminal would answer (H-30, decision 5)."""
    monkeypatch.setattr(update.inst, "SEEDS", nxt)
    said = []
    code = update.main(["--target", str(project), *args], say=said.append, ask=in_place)
    return code, "\n".join(said)


def tree(root) -> dict:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in (root / "rig/seeds").rglob("*") if p.is_file()}


# ------------------------------------------------------------------------ A2: no seeds is a full setup

def test_a_project_with_no_seeds_is_a_full_setup(tmp_path):
    target = set_up(tmp_path, {"agents": ["claude-code"], "stack": ["python"]}, "--seeds", "none")
    assert not (target / "rig/seeds").exists()
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg.get("seeds", []) == [] and json.loads((target / "rig/guard-rules.json").read_text())["rules"] == {}
    constitution = (target / "rig/constitution.md").read_text()
    assert "## Article 1:" in constitution and "**Held by:** judgment:" in constitution          # the bare form
    c = commit(target, "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    # The guard runs and allows, and its lint passes with no entries at all.
    assert guard(target, "Bash", command="git push --force origin main") == "allow"
    assert rig(target, "guard", "lint").returncode == 0
    # A strike recorded as a new local rule; compile; regen; scorecard; constitution --init with no template.
    (target / "rig/rules/local/check-the-input.md").write_text(
        rule("check-the-input", "Check the input before using it", ("reading input",), "craft").replace(
            "origin: adopted", "origin: induced").replace("occurrences: []", 'occurrences: ["2026-12-02"]'))
    log = target / "docs/history/change-log.md"
    log.write_text(log.read_text() + "\n- **2026-12-02** Fix the input check\n"
                   "  **Trigger:** [cause:bug pattern:check-the-input] the input was used unchecked\n")
    (target / "src/app.py").write_text("x = 2\n")
    c = commit(target, "Phase 1.0: Fix the input check")
    assert c.returncode == 0, c.stdout + c.stderr
    assert rig(target, "compiler", "--check").returncode == 0 and rig(target, "scorecard", "--check").returncode == 0
    (target / "rig/constitution.md").unlink()
    out = rig(target, "constitution", "--init")
    assert out.returncode == 0 and "the bare form" in out.stdout and (target / "rig/constitution.md").is_file()
    # A plan approved with no template: the required sections come from the configuration.
    plan = target / "docs/records/plans/phase-1.0-plan.md"
    sections = cfg_of(target)["plan"]["required_sections"]
    plan.write_text("---\nname: phase-1.0-plan\napproved:\n  by: null\n  at: null\n  message: null\n---\n# Phase 1.0\n\n"
                    + "".join(f"## {s}\n\nText.\n\n" for s in sections))
    out = rig(target, "approve", plan, "--message", "approved", "--at", "2026-12-04T00:00:00Z")
    assert out.returncode == 0, out.stdout + out.stderr


# ---------------------------------------------------------------- A3: seeds are fixed

def test_the_import_matches_its_lock_and_a_hand_change_is_refused(project):
    lock = seeds.lock_of(json.loads((project / "rig.config.json").read_text()))
    assert lock["version"] == __version__ and lock["sha256"] == seeds.tree_hash(project / "rig/seeds/intellirig")
    assert set(lock["include"]) == set(seeds.GROUPS) and lock["stack"] == ["python"] and lock["new"] == "review"
    assert (project / "rig/seeds/intellirig/LICENSE").read_bytes() == (SOURCE / "seeds/LICENSE").read_bytes()
    folder = project / "rig/seeds/intellirig"
    edited = folder / "rules/practice/two-strike-compile.md"
    # The session guard refuses a write there, and a shell command that writes there; reading is allowed.
    assert guard(project, "Write", file_path=str(edited), content="x") == "deny"
    assert guard(project, "Bash", command="echo x >> rig/seeds/intellirig/seed.json") == "deny"
    assert guard(project, "Bash", command="cat rig/seeds/intellirig/seed.json") == "allow"
    assert guard(project, "Write", file_path=str(project / "rig/rules/two-strike-compile.md"), content="x") == "allow"
    edited.write_text(edited.read_text() + "\nmine\n")
    (folder / "rules/practice/added-by-hand.md").write_text("x")
    (folder / "templates/runbook.md").unlink()
    git(project, "add", "-A")
    refused = git(project, "commit", "-m", "edit a seed")
    assert refused.returncode != 0
    for name in ("rules/practice/two-strike-compile.md (changed)", "rules/practice/added-by-hand.md (added)",
                 "templates/runbook.md (removed)"):
        assert f"rig/seeds/intellirig/{name}" in refused.stderr, name


# ------------------------------------------------------- A4/A6: overlays, and detaching

def test_a_detached_rule_is_the_merged_rule_as_the_projects_own(project):
    overlay = project / "rig/rules/never-truncate-a-gate.md"
    overlay.write_text(f"---\nextends: intellirig/never-truncate-a-gate@{__version__}\noccurrences: ['2026-12-01']\n---\n"
                       "Here the gate output goes to a file.\n")
    merged = rig_rules.load(rig_config.rule_folders(project, cfg_of(project)))["never-truncate-a-gate"]
    assert merged["source"] == "overlay"
    out = rig(project, "seeds", "detach", "never-truncate-a-gate")
    assert out.returncode == 0, out.stdout + out.stderr
    own = project / "rig/rules/local/never-truncate-a-gate.md"
    text = own.read_text()
    assert "extends" not in text and not overlay.exists()
    now = rig_rules.load(rig_config.rule_folders(project, cfg_of(project)))["never-truncate-a-gate"]
    assert now["source"] == "own"
    strip = lambda m: {k: v for k, v in m.items() if k not in ("source", "seed", "overlay", "extends", "in_force")}  # noqa: E731
    assert strip(now["meta"]) == strip(merged["meta"]) and now["body"].strip() == merged["body"].strip()
    assert "detached" in seeds.load_choices(project)["declined"]["never-truncate-a-gate"]["reason"]
    assert (project / "rig/seeds/intellirig/rules/practice/never-truncate-a-gate.md").is_file()   # the seed stays
    assert commit(project, "H-2: Detach a seed rule").returncode == 0


# ------------------------------------------------------------- A5: an update to the next version

def test_an_update_adds_by_group_and_stack_stops_on_an_orphaned_overlay_and_lists_the_rest(project, tmp_path, monkeypatch):
    nxt = next_version(tmp_path)
    (nxt / "rules/practice/new-practice.md").write_text(rule("new-practice", "A new practice"))
    (nxt / "rules/craft/new-python.md").write_text(rule("new-python", "A Python habit", ("python code",), "craft",
                                                       "applies_to: [python]\n"))
    (nxt / "rules/craft/new-rust.md").write_text(rule("new-rust", "A Rust habit", ("rust code",), "craft",
                                                     "applies_to: [rust]\n"))
    (nxt / "rules/practice/two-strike-compile.md").unlink()                          # overlaid below: would not load
    changed = nxt / "rules/practice/never-truncate-a-gate.md"                         # a field another overlay sets
    changed.write_text(changed.read_text().replace("trigger:", "trigger:\n- a new trigger", 1))
    (project / "rig/rules/two-strike-compile.md").write_text(
        f"---\nextends: intellirig/two-strike-compile@{__version__}\noccurrences: ['2026-12-01']\n---\n")
    (project / "rig/rules/never-truncate-a-gate.md").write_text(
        f"---\nextends: intellirig/never-truncate-a-gate@{__version__}\ntrigger: [our own trigger]\n---\n")
    assert commit(project, "H-2: Strikes on seed rules").returncode == 0
    overlays = {p.name: p.read_bytes() for p in (project / "rig/rules").glob("*.md")}
    before = tree(project)

    code, out = seeds_update(project, nxt, monkeypatch, "--dry-run")
    assert code == 1 and "STOP: the seed rule two-strike-compile is removed in this version" in out
    assert "new rules: new-practice, new-python" in out and "new-rust" not in out
    assert "note: never-truncate-a-gate: the seed changed trigger" in out
    assert tree(project) == before and git(project, "status", "--porcelain").stdout == ""

    code, out = seeds_update(project, nxt, monkeypatch)                                # stops, writing nothing
    assert code == 1 and tree(project) == before

    assert rig(project, "seeds", "detach", "two-strike-compile").returncode == 0
    code, out = seeds_update(project, nxt, monkeypatch)
    assert code == 0, out
    lock = seeds.lock_of(json.loads((project / "rig.config.json").read_text()))
    assert lock["version"] == NEXT and lock["sha256"] == seeds.tree_hash(project / "rig/seeds/intellirig")
    folder = project / "rig/seeds/intellirig/rules"
    assert (folder / "practice/new-practice.md").is_file() and (folder / "craft/new-python.md").is_file()
    assert not (folder / "craft/new-rust.md").exists() and not (folder / "practice/two-strike-compile.md").exists()
    for name, data in overlays.items():
        if name != "two-strike-compile.md":                                            # detached, so gone
            assert (project / "rig/rules" / name).read_bytes() == data, name
    assert (project / seeds.REPORT).is_file() and "rig/reports/" in (project / ".gitignore").read_text()
    assert "Read rig/reports/seed-update.md" in out
    c = commit(project, "H-3: Update the harness")
    assert c.returncode == 0, c.stdout + c.stderr


# --------------------------------------------- A13/A14: a new seed that repeats a project rule

def _with_local_rules(project):
    (project / "rig/rules/local/test-a-harness-tool-on-a-copy.md").write_text(rule(
        "test-a-harness-tool-on-a-copy",
        "Never test a harness tool by running a write against a real record; test it on a copy",
        ("wanting to know whether a harness tool refuses a write",), body="Copy the record first.").replace(
        "occurrences: []", 'occurrences: ["2026-11-30"]'))
    (project / "rig/rules/local/theme-colours.md").write_text(rule(
        "theme-colours", "Colours on the pricing page come from the theme file", ("styling a page",), "craft"))
    (project / "rig/rules/local/release-notes-name-the-ticket.md").write_text(rule(
        "release-notes-name-the-ticket", "Every release note names the ticket it closes", ("writing release notes",)))
    c = commit(project, "H-2: Rules of our own")
    assert c.returncode == 0, c.stdout + c.stderr


def test_a_new_seed_that_says_what_a_project_rule_says_is_marked_and_put_to_the_owner(project, tmp_path, monkeypatch):
    """A14 (D-H-4-8): on meaning as well as words."""
    _with_local_rules(project)
    nxt = next_version(tmp_path)
    (nxt / "rules/practice/try-a-tool-on-a-copy-of-the-record.md").write_text(rule(
        "try-a-tool-on-a-copy-of-the-record", "A tool that writes is tried on a copy of a record, never on the real one",
        ("wanting to know whether a harness tool refuses a write",), body="Writes to a real record can succeed."))
    (nxt / "rules/practice/page-copy-is-reviewed.md").write_text(rule(
        "page-copy-is-reviewed", "The copy on a pricing page is reviewed by a person before release",
        ("publishing a page",), body="Words on the page."))
    (nxt / "rules/practice/rotate-keys.md").write_text(rule(
        "rotate-keys", "Signing keys are rotated every year", ("a key's anniversary",)))
    code, out = seeds_update(project, nxt, monkeypatch, "--dry-run")
    assert code == 0, out
    report = (project / seeds.REPORT).read_text()
    sections = {s.split("\n", 1)[0]: s for s in report.split("\n## ")[1:]}
    reworded = sections["try-a-tool-on-a-copy-of-the-record"]
    assert reworded.split("\n- ")[1].startswith("test-a-harness-tool-on-a-copy") and "LIKELY REPEAT" in reworded
    assert "LIKELY REPEAT" not in sections["rotate-keys"]
    # Sharing words is not saying the same thing: the word-sharing seed is listed with its nearest for the agent
    # to judge, and ranks below the reworded one (decision 14: the agent reads for meaning, not words).
    top = lambda sec: float(sec.split("\n- ")[1].split(": ")[1].split()[0])            # noqa: E731
    assert sections["page-copy-is-reviewed"].split("\n- ")[1].startswith("theme-colours")
    assert top(reworded) > top(sections["page-copy-is-reviewed"])
    assert all(s.count("\n- ") == 3 for s in sections.values())                       # three nearest each
    assert "likely repeat: the seed try-a-tool-on-a-copy-of-the-record and the project's rule " \
           "test-a-harness-tool-on-a-copy" in out
    assert git(project, "check-ignore", seeds.REPORT).returncode == 0                  # never committed
    skill = (SOURCE / "skills/intellirig-bootstrap/SKILL.md").read_text()
    assert "rig/reports/seed-update.md" in skill and "for meaning, not words" in skill
    code, out = seeds_update(project, nxt, monkeypatch)
    assert code == 0 and "judge each new seed against the project's rules for meaning, not words" in out


def test_adopt_keep_and_decline_answer_a_repeat(project, tmp_path, monkeypatch):
    """A13: each of the three answers."""
    _with_local_rules(project)
    nxt = next_version(tmp_path)
    seed = "try-a-tool-on-a-copy-of-the-record"
    (nxt / f"rules/practice/{seed}.md").write_text(rule(seed, "A tool that writes is tried on a copy",
                                                        ("wanting to know whether a harness tool refuses a write",)))
    assert seeds_update(project, nxt, monkeypatch, "--to", __version__)[0] == 0
    assert rig(project, "seeds", "accept", seed).returncode == 0
    assert commit(project, "H-3: Update the harness").returncode == 0

    decline = tmp_path / "decline"
    copy_of(project, decline)
    out = rig(decline, "seeds", "decline", seed, "--reason", "ours says it")
    assert out.returncode == 0, out.stdout + out.stderr
    d = seeds.load_choices(decline)["declined"][seed]
    assert d["reason"] == "ours says it" and d["at"] and d["by"]
    assert seed not in in_force(decline) and seed not in recalled(decline, "whether a harness tool refuses a write")
    assert commit(decline, "H-4: Decline a seed").returncode == 0

    adopt = tmp_path / "adopt"
    copy_of(project, adopt)
    local = "test-a-harness-tool-on-a-copy"
    theirs = adopt / f"rig/rules/local/{local}.md"                  # H-28: its one strike was refused by its check
    theirs.write_text(theirs.read_text().replace('occurrences: ["2026-11-30"]',
                                                 'occurrences: ["2026-11-30"]\nrefused: ["2026-11-30"]'))
    out = rig(adopt, "seeds", "adopt", local, seed)
    assert out.returncode == 0, out.stdout + out.stderr
    ov = rig_rules.parse((adopt / f"rig/rules/{seed}.md").read_text())[0]
    assert ov["extends"] == f"intellirig/{seed}@{NEXT}" and ov["occurrences"] == ["2026-11-30"]
    assert ov["refused"] == ["2026-11-30"]                         # the mark moves with the strike
    mine = adopt / f"rig/rules/local/{local}.md"
    assert mine.is_file() and "retired:" in mine.read_text() and local not in in_force(adopt)
    rulings = json.loads((adopt / "rig/records/rulings.json").read_text())["rulings"]
    assert any(r["id"] == f"retired:{local}" for r in rulings)
    assert in_force(adopt) >= {seed}
    assert commit(adopt, "H-4: Adopt a seed").returncode == 0

    keep = tmp_path / "keep"
    copy_of(project, keep)
    p = keep / "rig/rules/local/test-a-harness-tool-on-a-copy.md"
    p.write_text(p.read_text().replace("relates: []", f"relates: [{{to: {seed}, kind: see-also}}]"))
    assert commit(keep, "H-4: Keep both, linked").returncode == 0
    from intellirig import causal_graph as cg
    graph = cg.build(keep, cfg_of(keep))
    assert {"f": "rule:test-a-harness-tool-on-a-copy", "kind": "relates:see-also", "t": f"rule:{seed}"} in graph["edges"]


def test_a_new_seed_with_a_project_rules_name_stops_until_adopted_or_renamed(project, tmp_path, monkeypatch):
    """A13: the same name (decision 8)."""
    name = "check-the-input"
    (project / f"rig/rules/local/{name}.md").write_text(rule(name, "Check the input", ("reading input",), "craft").replace(
        "occurrences: []", 'occurrences: ["2026-12-01"]'))
    log = project / "docs/history/change-log.md"
    log.write_text(log.read_text() + f"\n- **2026-12-01** Fix\n  **Trigger:** [cause:bug pattern:{name}] unchecked\n")
    assert commit(project, "Phase 1.0: Fix").returncode == 0
    nxt = next_version(tmp_path)
    (nxt / f"rules/practice/{name}.md").write_text(rule(name, "Input is checked where it enters"))
    code, out = seeds_update(project, nxt, monkeypatch)
    assert code == 1 and f"the seed rule {name} has the name of the project's rule" in out

    renamed = tmp_path / "renamed"
    copy_of(project, renamed)
    out = rig(renamed, "seeds", "rename-local", name, "check-our-input")
    assert out.returncode == 0, out.stdout + out.stderr
    assert seeds_update(renamed, nxt, monkeypatch)[0] == 0
    c = commit(renamed, "H-2: Update the harness")
    assert c.returncode == 0, c.stdout + c.stderr                       # the old strike still reaches the rule
    q = rig(renamed, "causal_graph", "--query-files", "src/app.py")
    graph = json.loads((renamed / "rig/records/causal-graph.json").read_text())
    assert any(e["kind"] == "occurrence_of" and e["t"] == "rule:check-our-input" for e in graph["edges"]), q.stdout

    adopted = tmp_path / "adopted"
    copy_of(project, adopted)
    out = rig(adopted, "seeds", "adopt", name, name)
    assert out.returncode == 1                                          # not imported yet: the update stopped
    cfg = cfg_of(adopted)
    u = seeds.plan(adopted, cfg, list(seeds.GROUPS), ["python"], nxt)
    assert u["stops"]


# -------------------------------------------------------- A15: changing what is imported

def test_choosing_fewer_groups_stops_on_an_overlay_and_a_declined_seed_is_shown_apart(project, tmp_path):
    craft = sorted((project / "rig/seeds/intellirig/rules/craft").glob("*.md"))[0].stem
    (project / f"rig/rules/{craft}.md").write_text(
        f"---\nextends: intellirig/{craft}@{__version__}\noccurrences: ['2026-12-01']\n---\n")
    assert commit(project, "H-2: A strike on a craft rule").returncode == 0
    before = tree(project)
    dry = rig(project, "seeds", "choose", "--include", "rules/practice,templates,guard", "--dry-run")
    assert dry.returncode == 1 and "removed:" in dry.stdout and f"STOP: the seed rule {craft} leaves with a group" in dry.stdout
    assert tree(project) == before
    assert rig(project, "seeds", "choose", "--include", "rules/practice,templates,guard").returncode == 1
    assert rig(project, "seeds", "detach", craft).returncode == 0
    done = rig(project, "seeds", "choose", "--include", "rules/practice,templates,guard")
    assert done.returncode == 0, done.stdout
    lock = seeds.lock_of(json.loads((project / "rig.config.json").read_text()))
    assert lock["include"] == ["rules/practice", "templates", "guard"] and not (project / "rig/seeds/intellirig/rules/craft").exists()
    assert lock["sha256"] == seeds.tree_hash(project / "rig/seeds/intellirig")
    out = rig(project, "seeds", "decline", "audit-after-every-sub-unit", "--reason", "we audit once per unit")
    assert out.returncode == 0
    assert (project / "rig/seeds/intellirig/rules/practice/audit-after-every-sub-unit.md").is_file()
    listing = rig(project, "seeds", "list").stdout
    declined = listing.split("declined (")[1]
    assert "audit-after-every-sub-unit" in declined and "we audit once per unit" in declined
    assert "audit-after-every-sub-unit" not in listing.split("proposed (")[0]
    status = json.loads(rig(project, "status", "--json").stdout)
    rows = status["sections"]["rules"]["seeds_declined"] if "sections" in status else status["rules"]["seeds_declined"]
    assert any(r["key"] == "audit-after-every-sub-unit" and r["reason"] == "we audit once per unit" and r["at"] for r in rows)
    c = commit(project, "H-3: Fewer seeds")
    assert c.returncode == 0, c.stdout + c.stderr
    clone = tmp_path / "clone"
    assert git(tmp_path, "clone", "-q", str(project), str(clone)).returncode == 0
    assert rig(clone, "join").returncode == 0
    assert rig(clone, "seeds", "--check").returncode == 0 and in_force(clone) == in_force(project)


# -------------------------------------------------------- A16/A18: what waits for the owner

def test_new_seeds_arrive_proposed_and_review_records_only_the_answers(project, tmp_path, monkeypatch):
    nxt = next_version(tmp_path)
    for n in ("first-new", "second-new", "third-new"):
        (nxt / f"rules/practice/{n}.md").write_text(rule(n, f"The {n} rule", (f"doing the {n} thing",)))
    changed = nxt / "rules/practice/never-truncate-a-gate.md"
    changed.write_text(changed.read_text().rstrip("\n") + "\n\nA sentence added in the next version.\n")
    assert seeds_update(project, nxt, monkeypatch)[0] == 0
    choices = seeds.load_choices(project)
    assert set(choices["proposed"]) == {"first-new", "second-new", "third-new"}
    assert "never-truncate-a-gate" in choices["changed"] and "never-truncate-a-gate" in in_force(project)
    assert not {"first-new", "second-new"} & in_force(project)
    assert "first-new" not in recalled(project, "doing the first-new thing")
    assert commit(project, "H-2: Update the harness").returncode == 0

    listed = rig(project, "seeds", "review", "--list")
    assert "The first-new rule" in listed.stdout and "+A sentence added in the next version." in listed.stdout
    assert git(project, "status", "--porcelain").stdout == ""                               # --list writes nothing

    answers = iter(["accept", "decline", "not ours", "later", "accept"])
    said = []
    seeds.review(project, cfg_of(project), ask=lambda _: next(answers), say=said.append)
    choices = seeds.load_choices(project)
    assert "first-new" in in_force(project) and choices["declined"]["second-new"]["reason"] == "not ours"
    assert "third-new" in choices["proposed"] and "never-truncate-a-gate" not in choices["changed"]
    assert {p for p in git(project, "status", "--porcelain").stdout.split() if "/" in p} <= {"rig/seed-choices.json"}
    assert rig(project, "seeds", "accept", "second-new").returncode == 0 and "second-new" in in_force(project)
    assert "first-new" in recalled(project, "doing the first-new thing")
    assert set(seeds.load_choices(project)["accepted"]) >= {"first-new", "second-new"}

    flags = tmp_path / "flags"
    copy_of(project, flags)
    assert rig(flags, "seeds", "review", "--decline", "third-new", "--reason", "no").returncode == 0
    assert seeds.load_choices(flags)["declined"]["third-new"]["reason"] == "no"
    assert rig(flags, "seeds", "review", "--accept-all").returncode == 0
    assert seeds.waiting(flags) == 0

    eager = tmp_path / "eager"
    copy_of(project, eager)
    raw = json.loads((eager / "rig.config.json").read_text())
    seeds.lock_of(raw)["new"] = "accept"
    (eager / "rig.config.json").write_text(json.dumps(raw, indent=2))
    nxt2 = tmp_path / "nxt2"
    shutil.copytree(nxt, nxt2)
    (nxt2 / "seed.json").write_text(json.dumps({"source": "intellirig", "version": "0.14.0"}))
    (nxt2 / "rules/practice/fourth-new.md").write_text(rule("fourth-new", "The fourth rule"))
    assert commit(eager, "H-3: New seeds in force at once").returncode == 0
    assert seeds_update(eager, nxt2, monkeypatch)[0] == 0
    assert "fourth-new" in in_force(eager) and "fourth-new" not in seeds.load_choices(eager)["proposed"]


def test_a_seed_without_an_index_line_is_listed_and_never_written_to(project, tmp_path, monkeypatch):
    """H-16 Amendment 1, A23."""
    raw = json.loads((project / "rig.config.json").read_text())
    seeds.lock_of(raw)["new"] = "accept"
    (project / "rig.config.json").write_text(json.dumps(raw, indent=2))
    nxt = next_version(tmp_path)
    (nxt / "rules/practice/a-seed-unfiled.md").write_text(rule("a-seed-unfiled", "A seed nobody filed"))
    assert seeds_update(project, nxt, monkeypatch)[0] == 0
    [copy] = list((project / "rig/seeds").rglob("a-seed-unfiled.md"))
    before = copy.read_bytes()
    regen = rig(project, "regen")
    assert regen.returncode == 0, regen.stdout + regen.stderr
    assert copy.read_bytes() == before and "a-seed-unfiled" not in regen.stdout
    text = (project / "rig/memory.md").read_text(encoding="utf-8")
    assert text.index("### This project's rules") < text.index("- `a-seed-unfiled`: A seed nobody filed")
    checked = rig(project, "memory", "--check")
    assert checked.returncode == 0, checked.stdout + checked.stderr


def test_a_changed_guard_entry_is_held_until_the_owner_accepts_it(project, tmp_path, monkeypatch):
    """A18 (decision 17)."""
    nxt = next_version(tmp_path)
    reg = json.loads((nxt / "guard/rules.json").read_text())
    assert reg["rules"]["gate_bypass"]["decision"] == "deny"
    reg["rules"]["gate_bypass"]["decision"] = "warn"                                   # loosened in the next version
    (nxt / "guard/rules.json").write_text(json.dumps(reg, indent=2))
    push = "git commit --no-verify -m x"
    assert guard(project, "Bash", command=push) == "deny"
    assert seeds_update(project, nxt, monkeypatch)[0] == 0
    held = seeds.load_choices(project)["held"]["guard:gate_bypass"]
    assert held == {"keep": __version__, "offered": NEXT}
    assert (project / f"rig/seeds/intellirig/guard/held/gate_bypass@{__version__}.json").is_file()
    assert rig(project, "seeds", "--check").returncode == 0
    assert guard(project, "Bash", command=push) == "deny"                              # the earlier entry still applies
    assert commit(project, "H-2: Update the harness").returncode == 0

    declined = tmp_path / "declined"
    copy_of(project, declined)
    assert rig(declined, "seeds", "decline", "guard:gate_bypass", "--reason", "keep it strict").returncode == 0
    assert guard(declined, "Bash", command=push) == "deny"
    assert commit(declined, "H-3: Keep the strict entry").returncode == 0
    nxt2 = tmp_path / "nxt2"
    shutil.copytree(nxt, nxt2)
    (nxt2 / "seed.json").write_text(json.dumps({"source": "intellirig", "version": "0.14.0"}))
    assert seeds_update(declined, nxt2, monkeypatch)[0] == 0
    again = seeds.load_choices(declined)["held"]["guard:gate_bypass"]
    assert again["keep"] == __version__ and again["offered"] == "0.14.0"                # offered again

    assert rig(project, "seeds", "accept", "guard:gate_bypass").returncode == 0
    # The new entry, a warning: no longer refused. A commit the agent makes is asked (H-20, decision 2).
    assert guard(project, "Bash", command=push) == "ask"
    assert not (project / "rig/seeds/intellirig/guard/held").exists() and rig(project, "seeds", "--check").returncode == 0


def test_the_commit_and_push_questions_are_in_force_on_install_and_proposed_on_update(project, tmp_path, monkeypatch):
    """H-20 A7: a project set up now asks before the agent's commit and push; a project whose seeds came before the
    two entries is offered them through `rig seeds review`, never given them unasked."""
    commit_cmd, push_cmd = "git commit -m x", "git push"
    assert guard(project, "Bash", command=commit_cmd) == "ask" and guard(project, "Bash", command=push_cmd) == "ask"

    older = tmp_path / "older-seeds"                              # a version published before the two entries
    shutil.copytree(SOURCE / "seeds", older)
    (older / "seed.json").write_text(json.dumps({"source": "intellirig", "version": NEXT, "license": "CC0-1.0"}))
    reg = json.loads((older / "guard/rules.json").read_text())
    for gid in ("commit_needs_the_owner", "push_needs_the_owner"):
        del reg["rules"][gid]
    (older / "guard/rules.json").write_text(json.dumps(reg, indent=2))
    assert seeds_update(project, older, monkeypatch)[0] == 0
    for p in (project / "rig/rules").glob("*.md"):                 # the hook enforcement an install gave the rule
        if "commit_needs_the_owner" in p.read_text() or "push_needs_the_owner" in p.read_text():
            p.unlink()
    c = commit(project, "H-2: Seeds before the commit question")
    assert c.returncode == 0, c.stdout + c.stderr
    assert guard(project, "Bash", command=commit_cmd) != "ask"

    later = next_version(tmp_path / "later")
    (later / "seed.json").write_text(json.dumps({"source": "intellirig", "version": "0.14.0", "license": "CC0-1.0"}))
    assert seeds_update(project, later, monkeypatch)[0] == 0
    proposed = seeds.load_choices(project)["proposed"]
    assert {"guard:commit_needs_the_owner", "guard:push_needs_the_owner"} <= set(proposed)
    assert guard(project, "Bash", command=commit_cmd) != "ask"                   # proposed, not in force
    assert rig(project, "seeds", "accept", "guard:commit_needs_the_owner").returncode == 0
    assert guard(project, "Bash", command=commit_cmd) == "ask"


def test_h29_a24_the_boundary_entry_and_its_rule_arrive_proposed_and_an_older_ledger_still_passes(project, tmp_path,
                                                                                                  monkeypatch):
    """H-29 A24 (decision 20; in the place of A18 and A21): a project whose seeds came before the entry and its
    rule is offered both through `rig seeds review`, never given them unasked. Taking the seeds changes no hook
    file, setting or surface, and a ledger line written before `boundary` existed still passes. What `rig update`
    does to the settings is held in `tests/test_remove.py`."""
    entry, rule = "next_plan_in_a_closed_session", "a-new-unit-starts-in-a-new-session"
    assert entry in guard_entries(project) and rule in in_force(project)         # a project set up now has both

    older = tmp_path / "older-seeds"                              # the seeds as the version before published them
    shutil.copytree(SOURCE / "seeds", older)
    (older / "seed.json").write_text(json.dumps({"source": "intellirig", "version": NEXT, "license": "CC0-1.0"}))
    reg = json.loads((older / "guard/rules.json").read_text())
    del reg["rules"][entry]
    (older / "guard/rules.json").write_text(json.dumps(reg, indent=2))
    (older / "rules/practice" / f"{rule}.md").unlink()
    for p in (project / "rig/rules").glob("*.md"):                 # the hook enforcement an install gave the rule:
        if entry in p.read_text():                                 # an update stops while an overlay needs a seed
            p.unlink()                                             # rule that the new version no longer holds
    code, said = seeds_update(project, older, monkeypatch)
    assert code == 0, said
    ledger = project / cfg_of(project)["paths"]["sessions"]       # a line as the version before wrote it
    ledger.parent.mkdir(parents=True, exist_ok=True)
    ledger.write_text(json.dumps({
        "from": "2026-12-01T09:00:00Z", "to": "2026-12-01T10:00:00Z", "parent": None, "agent": "claude-code",
        "agent_version": "unknown", "models": {"unknown": {"calls": 2}}, "model_source": "unknown", "calls": 2,
        "refusals": {}, "asks": 1, "gate_failures": 0}, sort_keys=True) + "\n")
    c = commit(project, "H-2: Seeds before the session boundary")
    assert c.returncode == 0, c.stdout + c.stderr
    assert entry not in guard_entries(project) and rule not in in_force(project)
    assert rig(project, "sessions", "--check").returncode == 0

    held = [".claude/settings.json", "rig/surface.json", ".githooks/fast-gates.txt"]
    held += sorted(p.relative_to(project).as_posix() for p in (project / ".githooks").iterdir() if p.is_file())
    before = {rel: (project / rel).read_bytes() for rel in dict.fromkeys(held)}
    later = next_version(tmp_path / "later")
    (later / "seed.json").write_text(json.dumps({"source": "intellirig", "version": "0.14.0", "license": "CC0-1.0"}))
    assert seeds_update(project, later, monkeypatch)[0] == 0
    proposed = seeds.load_choices(project)["proposed"]
    assert {f"guard:{entry}", rule} <= set(proposed)
    assert entry not in guard_entries(project) and rule not in in_force(project)     # proposed, not in force
    assert {rel: (project / rel).read_bytes() for rel in before} == before           # no hook, setting or surface
    check = rig(project, "sessions", "--check")
    assert check.returncode == 0 and "1 line(s), each well formed" in check.stdout, check.stdout + check.stderr
    for key in (f"guard:{entry}", rule):
        r = rig(project, "seeds", "accept", key)
        assert r.returncode == 0, r.stdout + r.stderr
    assert entry in guard_entries(project) and rule in in_force(project)


# ------------------------------------------------------------- A9: the project's own guard entries

def test_the_projects_own_guard_entries_add_replace_and_switch_off(project):
    own = project / "rig/guard-rules.json"
    doc = json.loads(own.read_text())
    doc["rules"] = {
        "no_force_push": {"rule": "never-bypass-a-gate", "kind": "command", "decision": "deny",
                          "pattern": r"push\s+--force", "why": "ours"},
        "outward_publish": {**json.loads((project / "rig/seeds/intellirig/guard/rules.json").read_text())["rules"][
            "outward_publish"], "decision": "deny"},
        "gate_output_truncated": {"off": True, "reason": "we pipe through our own pager"}}
    own.write_text(json.dumps(doc, indent=2))
    entries = guard_entries(project)
    assert entries["outward_publish"]["decision"] == "deny" and "gate_output_truncated" not in entries
    assert guard(project, "Bash", command="git push --force-with-lease x") == "deny"
    assert guard(project, "Bash", command="gh release create v1") == "deny"
    assert guard(project, "Bash", command="git log | head -5") == "allow"
    # The rule the switched-off entry enforced now claims a hook that enforces nothing: lint says so and where.
    lint = rig(project, "guard", "lint")
    assert lint.returncode == 1 and "switched off" in lint.stdout and "rig/rules/never-truncate-a-gate.md" in lint.stdout
    overlay = project / "rig/rules/never-truncate-a-gate.md"
    overlay.write_text(overlay.read_text().replace("kind: hook", "kind: prose").replace(
        '"guard:gate_output_truncated"', '"prose"'))
    lint = rig(project, "guard", "lint")
    assert lint.returncode == 0, lint.stdout
    doc["rules"]["broken"] = {"off": True}
    own.write_text(json.dumps(doc))
    assert "switched off with no reason" in rig(project, "guard", "lint").stdout


# ------------------------------------------------------ A10/A17: the question at setup

def test_the_seed_question_is_offered_with_all_as_its_default(tmp_path):
    t = tmp_path / "p"
    t.mkdir()
    out = json.loads(rig(tmp_path, "init", "--target", t, "--inspect").stdout)
    q = next(q for q in out["questions"] if q["key"] == "seeds")
    assert q["default"] == "all" and out["suggested_answers"]["seeds"] == "all"
    assert [o["label"].split(" ")[0] for o in q["options"]] == ["All", "Choose", "None"]
    assert [x["key"] for x in q["options"][1]["then"]] == ["seeds.include", "seeds.pick"]


def test_choose_without_picking_puts_only_those_groups_in_force(tmp_path):
    target = set_up(tmp_path, {"agents": ["claude-code"], "seeds": {"include": ["rules/practice", "templates"]}})
    lock = seeds.lock_of(json.loads((target / "rig.config.json").read_text()))
    assert lock["include"] == ["rules/practice", "templates"]
    assert not (target / "rig/seeds/intellirig/rules/craft").exists() and not (target / "rig/seeds/intellirig/guard").exists()
    assert seeds.waiting(target) == 0 and in_force(target) == {p.stem for p in (target / "rig/seeds/intellirig/rules").rglob("*.md")}
    assert guard(target, "Bash", command="git push --force origin main") == "allow"      # no guard entries chosen
    c = commit(target, "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr


def test_picking_rule_by_rule_starts_with_exactly_the_rules_accepted(tmp_path):
    picked = ["never-bypass-a-gate", "two-strike-compile", "timestamps-are-utc-rfc-3339"]
    target = set_up(tmp_path, {"agents": ["claude-code"],
                               "seeds": {"include": ["rules/practice", "templates", "guard"], "pick": picked}})
    assert in_force(target) == set(picked)
    choices = seeds.load_choices(target)
    practice = {p.stem for p in (target / "rig/seeds/intellirig/rules/practice").glob("*.md")}
    assert set(choices["declined"]) == practice - set(picked) and not choices["proposed"]
    assert rig(target, "seeds", "--check").returncode == 0
    assert guard(target, "Bash", command="git push origin main") == "allow"             # its rule was not picked
    assert guard(target, "Bash", command="git commit --no-verify -m x") == "deny"       # its rule was
    assert "pick the rules one by one" in (SOURCE / "skills/intellirig-bootstrap/SKILL.md").read_text()
    c = commit(target, "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr


def test_picking_later_leaves_every_rule_proposed_for_review(tmp_path):
    target = set_up(tmp_path, {"seeds": {"include": ["rules/practice"], "pick": True}})
    assert in_force(target) == set() and seeds.waiting(target) > 0
    (tmp_path / "other").mkdir()
    out = rig(tmp_path, "init", "--target", tmp_path / "other", "--seeds", "all", "--dry-run")
    assert "in force" in out.stdout


# --------------------------------------------------------------- A19: reading what you have

def test_show_list_status_and_story_say_what_is_whose_and_what_waits(project, tmp_path, monkeypatch):
    name = "never-truncate-a-gate"
    (project / f"rig/rules/{name}.md").write_text(
        f"---\nextends: intellirig/{name}@{__version__}\noccurrences: ['2026-12-01']\n---\nWe pipe to a file.\n")
    shown = rig(project, "seeds", "show", name).stdout
    assert f"{name}: in force" in shown and f"seed: intellirig@{__version__}" in shown and "strikes: 2026-12-01" in shown
    assert "--- the seed's text (never edited here) ---" in shown and f"--- the project's overlay: rig/rules/{name}.md" in shown
    nxt = next_version(tmp_path)
    (nxt / "rules/practice/a-new-one.md").write_text(rule("a-new-one", "A new one"))
    assert seeds_update(project, nxt, monkeypatch)[0] == 0
    listing = rig(project, "seeds", "list").stdout
    assert "proposed (1)\n  a-new-one" in listing and "1 waiting for review: rig seeds review" in listing
    status = rig(project, "status").stdout
    assert "1 seed waits for the owner's review: rig seeds review" in status
    # A proposed seed is out of force: no session is meant to get it, so live recall does not ask its index line.
    recall = next(r for r in memory.health(project, cfg_of(project)) if r.n == 4)
    assert not any("a-new-one" in ln for ln in recall.lines), recall.lines
    assert rig(project, "seeds", "decline", "a-new-one", "--reason", "not here").returncode == 0
    from intellirig import story
    data = story.collect(project, cfg_of(project))
    assert any(r["key"] == "a-new-one" and r["ruling"] == "declined" and r["reason"] == "not here" and r["date"]
               for r in data["seed_rulings"])
