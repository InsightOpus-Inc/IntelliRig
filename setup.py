# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The one build step pyproject.toml cannot say: put the shipped data inside the package.

The wheel carries the `intellirig` package from `core/`, plus what IntelliRig
ships besides its code (rules, templates, adapter guards and examples, pack
examples, the license) under `intellirig/_shipped/`. Only paths `product.json`
lists as shipped are taken, and never tests or caches, so nothing the boundary
keeps back can reach a wheel.
"""
import json
import shutil
from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py

HERE = Path(__file__).resolve().parent
# Shipped paths that are not data: the package itself, the build files, and the clone-only machine check.
NOT_DATA = {"core/intellirig", "preflight.py", "pyproject.toml", "setup.py"}
SKIP = {"__pycache__", "tests", ".pytest_cache"}


def shipped() -> list[str]:
    paths = json.loads((HERE / "product.json").read_text(encoding="utf-8"))["shipped"]["paths"]
    out = []
    for p in paths:
        if p == "core":                                  # from core/, only the data beside the package
            out += ["core/hooks", "core/surface.example.json", "core/surface.personal.json"]
        elif p not in NOT_DATA:
            out.append(p)
    return out


class BuildWithShipped(build_py):
    def run(self):
        super().run()
        dest = Path(self.build_lib) / "intellirig" / "_shipped"
        if dest.exists():
            shutil.rmtree(dest)
        for rel in shipped():
            src = HERE / rel
            if src.is_dir():
                shutil.copytree(src, dest / rel, ignore=lambda d, names: [n for n in names if n in SKIP or n.endswith(".pyc")])
            elif src.is_file():
                (dest / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest / rel)


setup(cmdclass={"build_py": BuildWithShipped})
