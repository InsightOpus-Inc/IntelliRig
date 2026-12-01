# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The one reader of rule files.

A rule is one markdown file: YAML frontmatter (the typed metadata a tool reads)
and a prose body (what the agent reasons over). The metadata may sit at the top
level of the frontmatter or under a `metadata:` key, so a corpus written for an
agent runtime that owns the top-level keys loads unchanged.

A file whose frontmatter does not parse is an ERROR, never a skipped file: a
reader that drops what it cannot parse stays green while rules go missing.
"""
from __future__ import annotations

from pathlib import Path

import yaml

RIG = {
    "scope": "harness", "block": "memory", "role": "library", "reads": ["rules"],
    "summary": "the one reader of rule files: frontmatter to typed metadata",
}

TRANSFER = ("practice", "craft", "ecosystem", "codebase")
ORIGIN = ("induced", "ruled", "adopted", "contained")
ENFORCEMENT_KINDS = ("prose", "gate", "hook", "oracle", "test")
RELATION_KINDS = ("sibling", "supersedes", "specializes", "see-also")


class RuleError(Exception):
    pass


def parse(text: str, name: str = "<rule>") -> tuple[dict, str]:
    """(metadata, body) of one rule file."""
    if not text.startswith("---"):
        raise RuleError(f"{name}: no frontmatter")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise RuleError(f"{name}: frontmatter is not closed")
    try:
        front = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as e:
        raise RuleError(f"{name}: frontmatter is not valid YAML: {e}") from e
    if not isinstance(front, dict):
        raise RuleError(f"{name}: frontmatter must be a mapping")
    nested = front.get("metadata")
    meta = {**front, **nested} if isinstance(nested, dict) else dict(front)
    meta.pop("metadata", None)
    return meta, parts[2].lstrip("\n")


def check(slug: str, meta: dict) -> list[str]:
    """Problems with one rule's metadata. Empty = well formed."""
    out = []
    if not str(meta.get("description") or "").strip():
        out.append(f"{slug}: no description (the one line that decides whether the rule is recalled)")
    if meta.get("transfer") not in TRANSFER:
        out.append(f"{slug}: transfer must be one of {', '.join(TRANSFER)}")
    if meta.get("origin") not in ORIGIN:
        out.append(f"{slug}: origin must be one of {', '.join(ORIGIN)}")
    if meta.get("origin") == "adopted":
        if meta.get("transfer") not in ("practice", "craft"):
            out.append(f"{slug}: only practice and craft rules can be adopted; nobody outside "
                       "a system holds the evidence for its codebase or ecosystem rules")
        if not str(meta.get("evidence") or "").strip():
            out.append(f"{slug}: an adopted rule records its external evidence")
    enf = meta.get("enforcement")
    if not isinstance(enf, dict) or enf.get("kind") not in ENFORCEMENT_KINDS:
        out.append(f"{slug}: enforcement.kind must be one of {', '.join(ENFORCEMENT_KINDS)}")
    elif not str(enf.get("ref") or "").strip():
        out.append(f"{slug}: enforcement.ref names the check, or says why the rule is prose")
    for rel in meta.get("relates") or []:
        if not isinstance(rel, dict) or not rel.get("to") or rel.get("kind") not in RELATION_KINDS:
            out.append(f"{slug}: a relates item is {{to, kind}} with kind in {', '.join(RELATION_KINDS)}")
    occ = meta.get("occurrences") or []
    if not isinstance(occ, list):
        out.append(f"{slug}: occurrences must be a list of dates")
    return out


def load_all(rules_dir: Path) -> dict[str, dict]:
    """{slug: metadata} for every rule under rules_dir, recursively. The slug is
    the file stem. README.md files are documentation, not rules."""
    files: dict[str, dict] = {}
    for path in sorted(Path(rules_dir).rglob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        meta, _ = parse(path.read_text(encoding="utf-8"), str(path))
        if path.stem in files:
            raise RuleError(f"two rules are named {path.stem}; a pattern: tag could not tell them apart")
        files[path.stem] = meta
    return files
