# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The pack's settings: rig/supply-chain.json beside the harness config.

The core refuses config keys it does not know, so a pack keeps its own file.
"""
from __future__ import annotations

import copy
import json
from pathlib import Path

from intellirig import config as rig_config

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "library",
    "summary": "the one reader of rig/supply-chain.json",
}

SETTINGS = "rig/supply-chain.json"
SEVERITIES = ("CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN")

DEFAULTS: dict = {
    "pins": "rig/scanner-pins.json",
    "records": "docs/records/supply-chain",
    # The container engine's command. The scanners run as containers.
    "engine": "docker",
    # service -> image reference; {tag} is the release being shipped.
    "images": {},
    # service -> why it is not scanned. An exemption is recorded in every scan.
    "exempt": {},
    # A finding at one of these severities WITH a fix available stops the release.
    "blocking_fixable": ["CRITICAL", "HIGH", "MEDIUM"],
    # Directory whose lockfiles the declared-vulnerability scan reads.
    "lockfile_root": ".",
    "native": {
        # service -> its Dockerfile. A service listed here has its image
        # inventoried for native files no package manager installed.
        "dockerfiles": {},
        "declarations": "rig/unpackaged-components.json",
    },
    # The dependency sweep run at the start of each unit of work.
    "sweep": {
        # off | osv-api | trivy | osv-scanner. ONE method for the whole project:
        # every member sweeps by it, and a record made any other way is refused.
        "method": "off",
        # The scanner version every member runs. null = any; the built-in lookup has none.
        "version": None,
        # A record older than this no longer counts, whatever the lockfiles say.
        "max_age_days": 14,
        # finding id -> why it is held. A held finding is not asked about again.
        "holds": {},
    },
    "liveness": {
        "stale_days": 730,
        "python_manifests": ["requirements.txt"],
        "npm_manifests": ["package.json"],
        "report": "rig/reports/dependency-findings.jsonl",
    },
}


class SettingsError(Exception):
    pass


def load(start: Path | None = None) -> tuple[Path, dict]:
    """(repo root, settings). The root is where rig.config.json lives."""
    root = rig_config.find_root(start)
    path = root / SETTINGS
    try:
        raw = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    except json.JSONDecodeError as e:
        raise SettingsError(f"{SETTINGS} is not valid JSON: {e}") from e
    cfg = copy.deepcopy(DEFAULTS)
    for key, val in raw.items():
        if key.startswith("_"):
            continue
        if key not in DEFAULTS:
            raise SettingsError(f"unknown key '{key}' in {SETTINGS}")
        if key in ("liveness", "native", "sweep"):
            unknown = set(val) - set(DEFAULTS[key])
            if unknown:
                raise SettingsError(f"unknown key '{key}.{sorted(unknown)[0]}' in {SETTINGS}")
            cfg[key].update(val)
        else:
            cfg[key] = val
    bad = [s for s in cfg["blocking_fixable"] if s not in SEVERITIES]
    if bad:
        raise SettingsError(f"blocking_fixable: '{bad[0]}' is not one of {', '.join(SEVERITIES)}")
    from . import runners
    method = cfg["sweep"]["method"]
    if method != runners.OFF and method not in runners.METHODS:
        raise SettingsError(f"sweep.method: '{method}' is not one of {runners.OFF}, {', '.join(runners.METHODS)}")
    return root, cfg
