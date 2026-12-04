# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The ways a dependency sweep can be run, and which of them this machine has.

A project picks ONE method and writes it in rig/supply-chain.json. Every
member then sweeps by that method, at that version; nothing here falls back to
another one. A different scanner reads different advisories, so two members on
two methods would be keeping two different records.

This module imports nothing from the harness, so the installer can load it by
path, before anything is installed, to see what the machine has.

    python -m intellirig.packs.supply_chain.runners        what is installed here
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "library",
    "summary": "the dependency-sweep methods, what each sends off the machine, and which are installed here",
}

OFF = "off"
BUILT_IN = "osv-api"

# method -> how it runs and what choosing it means. `sends` is what leaves the
# machine; it is shown to the person before they choose.
METHODS: dict[str, dict] = {
    BUILT_IN: {
        "label": "Built-in lookup",
        "needs": "nothing to install; network access to api.osv.dev",
        "sends": "the name and version of every locked dependency goes to OSV.dev, a public vulnerability "
                 "database run by Google",
        "reads": "package-lock.json, pinned requirements files and Pipfile.lock; other lockfiles are reported "
                 "as not covered",
    },
    "trivy": {
        "label": "Trivy",
        "command": "trivy", "version_args": ["--version"], "version_rx": r"Version:\s*v?(\d+\.\d+\.\d+)",
        "needs": "the trivy program on every member's machine, at the same version",
        "sends": "nothing about the project; it downloads a vulnerability database and matches on the machine",
        "reads": "most lockfile formats",
        "install": "https://trivy.dev (a single program; no container engine needed)",
    },
    "osv-scanner": {
        "label": "OSV-Scanner",
        "command": "osv-scanner", "version_args": ["--version"], "version_rx": r"version:\s*v?(\d+\.\d+\.\d+)",
        "needs": "the osv-scanner program on every member's machine, at the same version",
        "sends": "the name and version of every locked dependency goes to OSV.dev, as the built-in lookup does",
        "reads": "most lockfile formats",
        "install": "https://google.github.io/osv-scanner (a single program; no container engine needed)",
    },
}

# Not sweep methods: reported so the person knows what the rest of the pack can use.
OTHER = {"docker": ["--version"], "node": ["--version"], "npx": ["--version"]}


def version_of(method: str, run=subprocess.run, which=shutil.which) -> str | None:
    """The installed version of a method's program; None when it is not installed.
    'unknown' when it is installed and would not say."""
    spec = METHODS[method]
    if "command" not in spec:
        return "built in"
    path = which(spec["command"])
    if not path:
        return None
    try:
        r = run([path, *spec["version_args"]], capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    m = re.search(spec["version_rx"], (r.stdout or "") + (r.stderr or ""))
    return m.group(1) if m else "unknown"


def found(run=subprocess.run, which=shutil.which) -> dict:
    """{"methods": {name: version | None}, "other": {name: bool}} for this machine."""
    return {"methods": {m: version_of(m, run, which) for m in METHODS},
            "other": {name: bool(which(name)) for name in OTHER}}


def ready(method: str, version: str | None, run=subprocess.run, which=shutil.which) -> tuple[bool, str]:
    """Can this machine sweep by the project's method? (yes/no, what to tell the person)."""
    if method == OFF:
        return True, "no dependency sweep is configured for this project"
    if method not in METHODS:
        return False, f"sweep.method '{method}' is not one of: {OFF}, {', '.join(METHODS)}"
    spec = METHODS[method]
    if "command" not in spec:
        return True, f"{spec['label']}: {spec['needs']}"
    have = version_of(method, run, which)
    if have is None:
        return False, (f"this project sweeps its dependencies with {spec['label']}"
                       + (f" {version}" if version else "") + f", which is not installed here. Install it: {spec['install']}")
    if version and have != version:
        return False, (f"this project sweeps with {spec['label']} {version}; this machine has {have}. Install "
                       f"{version}, or have the project move to {have} in rig/supply-chain.json (sweep.version) "
                       "so every member moves together")
    return True, f"{spec['label']} {have}"


def main() -> int:
    print(json.dumps(found(), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
