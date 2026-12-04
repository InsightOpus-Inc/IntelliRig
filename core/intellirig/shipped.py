# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Where the package finds what IntelliRig ships besides its code.

Installed, the wheel carries the shipped data (the rules, templates, adapter
guards and their examples, pack examples, the git hook template, the license)
under `intellirig/_shipped/`, as `product.json`'s `shipped` paths. Run from a
clone of the IntelliRig repository, the same paths are read in place. Every
reader asks `root()` and never assumes either.
"""
from __future__ import annotations

import json
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "finds the shipped data: inside the installed package, or in place in a clone",
}

HERE = Path(__file__).resolve().parent
PACKAGED = HERE / "_shipped"
CLONE = HERE.parents[1]                 # core/intellirig/ -> the repository


def root() -> Path:
    """The folder that holds the shipped paths (`rules/`, `templates/`, `adapters/`, ...)."""
    return PACKAGED if PACKAGED.is_dir() else CLONE


def path(rel: str) -> Path:
    return root() / rel


def from_clone() -> bool:
    """True when running from a clone of the IntelliRig repository, not an installed package."""
    return not PACKAGED.is_dir() and (CLONE / "product.json").is_file()


def version() -> str:
    from . import __version__
    return __version__


def shipped_paths() -> list[str]:
    """`product.json`'s shipped list: what may go into the package at all."""
    doc = json.loads((CLONE / "product.json").read_text(encoding="utf-8"))
    return list(doc["shipped"]["paths"])
