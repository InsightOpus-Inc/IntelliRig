# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Every file this repository ships is described by a document, and every tool, gate and specification is named in
one (H-28, decisions 16 to 18: rows A9 and A10).

The sweep at the end of a unit reads the documents `release.docs_describe` ties to the files the unit changed. That
finds a document that says something false. It cannot find a module no document's entry names: nothing ties it to
a document, so nothing is read. These tests close that side: a new module, tool, gate, adapter or specification
fails here until a document's entry covers it and the document names it."""
import fnmatch
import json
import re
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import __main__ as dispatcher, config, gates, release_artifacts     # noqa: E402

PACKAGE = SOURCE / "core" / "intellirig"

# Documents that describe no code, each with its reason. A document not listed here has an entry in the map.
NO_CODE = {
    "CODE_OF_CONDUCT.md": "the Contributor Covenant, word for word",
    "SECURITY.md": "the policy for reporting a vulnerability: it describes what a person does, not what code does",
    "docs/history/change-log.md": "the record of what shipped; every release adds its entry, and no entry is rewritten",
    "spec/sealed-mode.md": "a design that is not built: there is no code for it to describe yet",
}


def load():
    return config.load(SOURCE, check_requires=False)


def mapping() -> dict[str, list[str]]:
    return load()[1]["release"]["docs_describe"]


def documents_of(rel: str) -> list[str]:
    """The documents the map ties to this file."""
    return sorted(d for d, globs in mapping().items() if any(fnmatch.fnmatch(rel, g) for g in globs))


def text_of(doc: str) -> str:
    return (SOURCE / doc).read_text(encoding="utf-8")


def named(name: str, text: str) -> bool:
    """Is the tool or module named in the text: `rig <name>`, `intellirig.<name>`, `<name>.py`, or the bare name in
    code quotes. Never a looser match: `rules` the word is not `rules` the tool."""
    n = re.escape(name)
    return bool(re.search(rf"(?:\brig\s+|\bintellirig[. /]|`){n}(?![\w-])|(?<![\w-]){n}\.(?:py|html|ps1)\b", text))


# ------------------------------------------------------------------------------------------------ A9: the map

def test_h28_a9_no_file_the_cover_matches_is_left_without_a_document():
    root, cfg = load()
    assert cfg["release"]["docs_cover"], "this repository asks for a document for what it ships"
    assert release_artifacts.cover(root, cfg) == []
    assert "spec/self-evaluation.md" in documents_of("core/intellirig/sessions.py")          # D-H-26-10
    assert documents_of("core/intellirig/config.py") == ["spec/README.md"]


def test_h28_a9_every_cover_glob_names_a_real_file():
    root, cfg = load()
    files = release_artifacts.all_files(root)
    for g in cfg["release"]["docs_cover"]:
        assert any(fnmatch.fnmatch(f, g) for f in files), g


def documents() -> list[str]:
    """The living documents of the catalog, and the documents of the folders the catalog here does not hold."""
    root, cfg = load()
    catalog = json.loads((root / cfg["paths"]["doc_catalog"]).read_text(encoding="utf-8"))
    living = {c["path"] for c in catalog["cards"] if c["class"] == "living"}
    files = release_artifacts.all_files(root)
    others = {f for f in files if f.endswith(".md") and "/tests/" not in f and (
        f.startswith(("spec/", "skills/")) or re.fullmatch(r"(?:adapters|packs)/(?:[^/]+/)?README\.md", f)
        or f == "seeds/templates/README.md")}            # the other files of seeds/templates are the templates
    return sorted(living | others)


def test_h28_a9_every_document_has_an_entry_or_a_stated_reason():
    have, docs = mapping(), documents()
    assert len(docs) > 30, docs
    missing = [d for d in docs if d not in have and d not in NO_CODE]
    assert not missing, f"no entry in release.docs_describe, and no reason in NO_CODE: {missing}"
    both = [d for d in NO_CODE if d in have]
    assert not both, f"listed as describing no code, and given code to describe: {both}"
    assert all(d in docs and reason for d, reason in NO_CODE.items())


# ---------------------------------------------------------------------------------- A10: what a document names

def tools() -> list[tuple[str, str]]:
    """(the name `rig --help` lists, the file that holds it), for every tool and every pack tool."""
    out = []
    for p in sorted(PACKAGE.glob("*.py")):
        if not p.stem.startswith("_") and not p.stem.endswith("_server"):
            out.append((p.stem, f"core/intellirig/{p.name}"))
    for alias, (module, _) in sorted(dispatcher.ALIASES.items()):
        if alias in dispatcher.COMMON:
            out.append((alias, f"core/intellirig/{module}.py"))
    for d in dispatcher.pack_dirs():
        for p in sorted(d.glob("*.py")):
            if not p.stem.startswith("_") and "__main__" in p.read_text(encoding="utf-8", errors="replace"):
                out.append((p.stem, f"core/intellirig/packs/{d.name}/{p.name}"))
    return out


def test_h28_a10_the_list_of_tools_is_the_one_the_help_prints():
    listed = set(re.findall(r"^  ([a-z_-]+)\s", dispatcher.usage(sorted(
        p.stem for p in PACKAGE.glob("*.py") if not p.stem.startswith("_"))), re.M))
    assert listed == {name for name, _ in tools()}


@pytest.mark.parametrize("name,rel", tools())
def test_h28_a10_every_tool_is_named_in_a_document_tied_to_its_file(name, rel):
    docs = documents_of(rel)
    assert docs, f"{rel} is tied to no document"
    assert any(named(name, text_of(d)) for d in docs), f"none of {docs} names `{name}`"


def level1() -> list[str]:
    root, cfg = load()
    return [line for line, _ in gates.parse_manifest((SOURCE / "core/hooks/fast-gates.txt").read_text(encoding="utf-8"))]


@pytest.mark.parametrize("line", level1())
def test_h28_a10_every_level_1_gate_is_named_in_the_gates_specification(line):
    module = re.search(r"intellirig\.([a-z_]+)", line).group(1)
    assert named(module, text_of("spec/gates.md")), f"spec/gates.md does not name the gate `{line}`"
    assert documents_of(f"core/intellirig/{module}.py"), module


def test_h28_a10_every_adapter_and_pack_is_named_where_adapters_and_packs_are_described():
    adapters = sorted(p.name for p in (SOURCE / "adapters").iterdir() if (p / "README.md").is_file())
    assert len(adapters) >= 3
    for doc in ("adapters/README.md", "README.md"):
        for a in adapters:
            assert f"adapters/{a}" in text_of(doc) or f"({a}/" in text_of(doc), (doc, a)
    packs = sorted(p.name for p in (SOURCE / "packs").iterdir() if (p / "README.md").is_file())
    for p in packs:
        assert p in text_of("packs/README.md") and p in text_of("README.md"), p


def test_h28_a10_every_specification_has_a_row_in_the_index():
    index = text_of("spec/README.md")
    specs = sorted(p.name for p in (SOURCE / "spec").glob("*.md") if p.name != "README.md")
    missing = [s for s in specs if f"]({s})" not in index]
    assert not missing, missing
