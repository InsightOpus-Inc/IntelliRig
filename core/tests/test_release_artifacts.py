# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-17, decision 9: a release carries the artifacts its checks leave. A7."""
import json

import pytest

from intellirig import config, release_artifacts

LOG = "docs/history/change-log.md"
HEAD = "# Change log\n\n"
OLD = "- **2026-12-01** H-1: the first\n  **Trigger:** [cause:owner files:src/a.py] start\n"
ENTRY = ("- **2026-12-09** H-2: the second (2.4.0)\n  **Trigger:** [cause:owner plan:docs/records/plans/H-2-plan.md "
         "audit:docs/records/audits/H-2-audit.md files:src/a.py] built\n\n")
AUDIT = """# H-2: audit

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| rig-graph | fresh, canary ok | do-not-repeat lookup | |
{extra}
### Do-not-repeat lookup

x
{parallel}"""
PLAN = """# H-2: plan

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | x | y | z |
{probe}
## Release runbook: NONE
"""
SCAN = "# Release scan\n\n```supply-chain\nscanned_at: 2026-12-09T10:00:00Z\ntag: {tag}\nbaseline: none\nverdict: {verdict}\n{reason}findings: api=0/0/0\nlockfiles: 1\n```\n"


def put(repo, rel, text):
    p = repo / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


@pytest.fixture
def release(repo):
    """A committed first entry, then a release staged: its entry, plan and audit."""
    repo.configure(packs=["supply-chain"], release={"shared_helpers": ["src/shared/*.py"]})
    put(repo, "rig/supply-chain.json", json.dumps({"images": {"api": "registry.example/api:{tag}"}}))
    put(repo, LOG, HEAD + OLD)
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "src/shared/helper.py", "def h(): pass\n")
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-1: the first")

    def stage(audit_extra="", parallel="", probe="", scan=("2.4.0", "PASS", ""), files=()):
        put(repo, LOG, HEAD + ENTRY + OLD)
        put(repo, "docs/records/audits/H-2-audit.md", AUDIT.format(extra=audit_extra, parallel=parallel))
        put(repo, "docs/records/plans/H-2-plan.md", PLAN.format(probe=probe))
        put(repo, "src/a.py", "x = 2\n")
        if scan:
            tag, verdict, reason = scan
            put(repo, f"docs/records/supply-chain/release-{tag}-scan.md", SCAN.format(tag=tag, verdict=verdict, reason=reason))
        for rel, text in files:
            put(repo, rel, text)
        repo.git("add", "-A")
        return release_artifacts.problems(*config.load(repo))

    repo.stage = stage
    return repo


def test_a_release_with_every_artifact_passes(release):
    assert release.stage() == []


def test_not_a_release_owes_nothing(repo):
    put(repo, "src/a.py", "x = 1\n")
    repo.git("add", "-A")
    assert release_artifacts.problems(*config.load(repo)) == []


def test_no_scan_record(release):
    (found,) = release.stage(scan=None)
    assert "no release scan record under docs/records/supply-chain/" in found


def test_a_scan_record_for_another_tag(release):
    (found,) = release.stage(scan=("2.3.9", "PASS", ""))
    assert "no release scan record names a tag this release's entry names (scanned: 2.3.9)" in found


def test_a_stopped_scan_and_an_override_with_its_reason(release):
    (found,) = release.stage(scan=("2.4.0", "STOPPED", ""))
    assert "the scan of 2.4.0 is STOPPED" in found
    assert release.stage(scan=("2.4.0", "OVERRIDDEN", "reason: the owner accepted CVE-1 for this release\n")) == []


def test_an_unavailable_tool_needs_the_owners_ruling(release):
    (found,) = release.stage(audit_extra="| rig-docs | unavailable | catalog lookup | |\n")
    assert "the tool `rig-docs` was unavailable" in found and "proceed (owner): <reason>" in found
    assert release.stage(audit_extra="| rig-docs | unavailable | catalog lookup | proceed (owner): "
                                     "the catalog was rebuilt by hand |\n") == []


def test_an_audit_without_its_tools_table(release):
    release.stage()
    put(release, "docs/records/audits/H-2-audit.md", "# H-2: audit\n\nNo table.\n")
    release.git("add", "-A")
    (found,) = release_artifacts.problems(*config.load(release))
    assert "has no \"Tools used\" table" in found


def test_a_settings_change_needs_a_probe_row(release):
    (found,) = release.stage(files=[(".claude/settings.json", "{}\n")])
    assert "this release changes .claude/settings.json" in found and "probe row" in found
    assert release.stage(files=[(".claude/settings.json", "{}\n")],
                         probe="| P1 | probe | PASS | local | read the hook list | the guard is listed | listed |\n") == []
    (found,) = release.stage(files=[("services/api/Dockerfile.prod", "FROM x\n")])
    assert "services/api/Dockerfile.prod" in found


SWEEP = """
## Documentation sweep

| document | result |
|---|---|
{rows}
{result}
"""


def sweep(release, since="2026-12-01", describe=None, living=()):
    """Turn the documentation sweep on for this project (H-20, Amendment 1), with a catalogue naming `living`."""
    release.configure(packs=["supply-chain"], release={"shared_helpers": ["src/shared/*.py"], "docs_sweep_from": since,
                                                       "docs_describe": describe or {}})
    put(release, "rig/records/doc-catalog.json", json.dumps(
        {"cards": [{"path": p, "class": "living"} for p in living] + [{"path": "docs/old.md", "class": "record"}]}))
    release.git("add", "rig.config.json", "rig/records/doc-catalog.json")      # in force before the release
    release.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-1: the sweep's settings", "--allow-empty")


def table(*rows, result="Result: no document needed a change"):
    return SWEEP.format(rows="\n".join(f"| `{d}` | {r} |" for d, r in rows), result=result)


@pytest.mark.parametrize("sweep_text,files,must", [
    ("", (), 'has no "Documentation sweep" section'),
    ("\n## Documentation sweep\n\n| document | result |\n|---|---|\n\nResult: no document needed a change\n", (),
     "has no row"),
    (table(("README.md", "current"), result=""), (), "no `Result:` line"),
    (table(("README.md", "updated")), (), "beside 1 updated"),
    (table(("README.md", "maybe")), (), "reads 'maybe'"),
    (table(("README.md", "deferred"), result="Result: 0 updated, 1 deferred"), (), "names no deferral id"),
    (table(("README.md", "current")), (("docs/guide.md", "changed\n"),),
     "touches the living document `docs/guide.md`"),
])
def test_a59_a_release_without_a_whole_sweep_is_refused(release, sweep_text, files, must):
    """A59, the seven refusals: each names what is missing."""
    sweep(release, living=["docs/guide.md", "README.md"])
    found = release.stage(parallel=sweep_text, files=files)
    assert any(must in f for f in found), found


def test_a59_a_whole_sweep_passes_also_when_nothing_needed_a_change(release):
    """A59, the three passes: all current with "no document needed a change"; updated rows with a matching
    `Result:`; an entry dated before `release.docs_sweep_from`, which owes no section."""
    sweep(release, living=["docs/guide.md"])
    assert release.stage(parallel=table(("README.md", "current"), ("docs/guide.md", "current"))) == []
    assert release.stage(parallel=table(("docs/guide.md", "updated"), ("README.md", "deferred D-H-2-1"),
                                         result="Result: 1 updated, 1 deferred"),
                         files=[("docs/guide.md", "changed\n")]) == []
    sweep(release, since="2026-12-10")
    assert release.stage() == []


def test_a62_a_document_mapped_to_changed_code_must_be_read(release):
    """A62: `release.docs_describe` maps README.md to the install code; a change to it lists README.md."""
    sweep(release, describe={"README.md": ["src/install.py"]})
    assert release.stage(parallel=table(("docs/other.md", "current")), files=[("src/unmapped.py", "x = 1\n")]) == []
    found = release.stage(parallel=table(("docs/other.md", "current")), files=[("src/install.py", "x = 1\n")])
    assert any("`README.md` describes `src/install.py`" in f for f in found), found
    assert release.stage(parallel=table(("README.md", "current")), files=[("src/install.py", "x = 2\n")]) == []


def test_a_moved_shared_helper_needs_a_parallel_paths_row(release):
    release.git("mv", "src/shared/helper.py", "src/shared/helpers.py")
    (found,) = release.stage()
    assert "the shared helper src/shared/helpers.py" in found and "Parallel paths" in found
    assert release.stage(parallel="## Parallel paths\n\n| helper | callers | each caller's sibling side effects | "
                                  "verified |\n|---|---|---|---|\n| h | a.py, b.py | both log | read |\n") == []


def test_a_stale_code_graph_fails_the_release_naming_the_files(repo, monkeypatch, capsys):
    """H-17, A13 (decision 11)."""
    from intellirig import code_graph_fresh, init, verify
    put(repo, "src/a.py", "x = 1\n")
    put(repo, "src/b.py", "y = 1\n")
    put(repo, "index.txt", "src/a.py\nsrc/gone.py\n")                   # the server's index, behind the tree
    put(repo, "list_index.py", "print(open('index.txt').read())\n")
    repo.configure(code_graph={"files": "python list_index.py", "include": ["src/*.py"]})
    repo.git("add", "-A")
    monkeypatch.chdir(repo)
    assert code_graph_fresh.main() == 1
    out = capsys.readouterr().out
    assert "1 file(s) in the tree and not in the code graph: src/b.py" in out
    assert "1 file(s) in the code graph and not in the tree: src/gone.py" in out
    assert "code graph fresh" in [r["label"] for r in init.default_release_runs(config.load(repo)[1])]
    put(repo, "index.txt", "src/a.py\nsrc/b.py\n")
    assert code_graph_fresh.main() == 0
    repo.configure()                                                    # none declared
    assert code_graph_fresh.main() == 0 and "no code-graph server is declared" in capsys.readouterr().out
    rows = verify.checks(*config.load(repo))
    assert ("advisory", "code-graph server declared",
            "no code-graph server is declared (config code_graph): nothing checks a code index against the tree") in rows


# ------------------------------------------------- H-28, section B: a changed file no document describes is answered

READ = table(("README.md", "current"))
WHY = "\n| file | why no document describes it |\n|---|---|\n{rows}\n"


def cover(release, globs, describe=None):
    """Turn the sweep and the cover check on: `globs` are the files a document must describe."""
    release.configure(packs=["supply-chain"], release={
        "shared_helpers": ["src/shared/*.py"], "docs_sweep_from": "2026-12-01", "docs_describe": describe or {},
        "docs_cover": globs})
    put(release, "rig/records/doc-catalog.json", json.dumps({"cards": []}))
    release.git("add", "rig.config.json", "rig/records/doc-catalog.json")
    release.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-1: the cover's settings", "--allow-empty")


def why(*rows):
    return WHY.format(rows="\n".join(f"| `{f}` | {reason} |" for f, reason in rows))


def test_h28_a5_a_changed_file_no_document_describes_is_refused_with_both_answers(release):
    cover(release, ["src/a.py"])
    (found,) = release.stage(parallel=READ)                              # every release here changes src/a.py
    assert "this change touches `src/a.py`, which no document describes" in found
    assert "add it to a document's entry in release.docs_describe" in found
    assert "`| file | why no document describes it |`, with the reason" in found


def test_h28_a5_adding_the_file_to_a_documents_entry_puts_the_document_in_the_sweep(release):
    cover(release, ["src/a.py"], describe={"docs/guide.md": ["src/a.py"]})
    (found,) = release.stage(parallel=READ)
    assert "`docs/guide.md` describes `src/a.py`" in found and "no document describes" not in found
    assert release.stage(parallel=table(("docs/guide.md", "current"))) == []


def test_h28_a5_a_reason_in_the_sweeps_second_table_answers_it_and_an_empty_one_does_not(release):
    cover(release, ["src/a.py"])
    assert release.stage(parallel=READ + why(("src/a.py", "a one-line constant; nothing to say"))) == []
    (found,) = release.stage(parallel=READ + why(("src/a.py", "")))
    assert "lists `src/a.py` as described by no document and gives no reason" in found
    # Read as a table: the file's name in the section's prose, or in the table of documents, answers nothing.
    prose = READ + "\n`src/a.py` needs no document.\n"
    assert len(release.stage(parallel=prose)) == 1
    assert any("no document describes" in f for f in release.stage(parallel=table(("src/a.py", "current"))))


def test_h28_a5_an_empty_cover_checks_nothing_and_a_removed_file_is_owed_no_document(release):
    cover(release, [])
    assert release.stage(parallel=READ) == []
    cover(release, ["src/*"])                                            # fnmatch: the helper under src/shared too
    release.git("rm", "-q", "src/shared/helper.py")
    assert release.stage(parallel=READ + why(("src/a.py", "generated"))) == []


def test_h28_a6_the_standing_check_lists_every_undescribed_file(release, monkeypatch, capsys):
    cover(release, ["src/*.py"], describe={"README.md": ["src/shared/*"]})
    put(release, "src/new.py", "z = 1\n")                                # not staged yet, and counted
    monkeypatch.chdir(release)
    assert release_artifacts.main(["--cover"]) == 1
    out = capsys.readouterr().out
    assert "2 file(s) no document describes" in out and "  src/a.py" in out and "  src/new.py" in out
    assert "helper.py" not in out
    assert release_artifacts.main(["--cover", "--json"]) == 1
    assert json.loads(capsys.readouterr().out) == {"docs_cover": ["src/*.py"], "undescribed": ["src/a.py", "src/new.py"]}
    release.configure(release={"docs_cover": ["src/*.py"], "docs_describe": {"README.md": ["src/*"]}})
    assert release_artifacts.main(["--cover"]) == 0
    assert "every file release.docs_cover matches is described" in capsys.readouterr().out
    release.configure()
    assert release_artifacts.main(["--cover"]) == 0 and "docs_cover is empty" in capsys.readouterr().out


def test_h28_a7_the_cover_is_a_list_of_globs(repo):
    assert config.DEFAULTS["release"]["docs_cover"] == []
    for bad in ("src/**", [""], {"src/**": True}):
        repo.configure(release={"docs_cover": bad})
        with pytest.raises(config.ConfigError, match="release.docs_cover is a list of globs"):
            config.load(repo)
