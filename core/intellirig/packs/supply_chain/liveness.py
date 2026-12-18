# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Is each dependency still alive? A report, never a gate.

Three questions about a dependency have three different tools, with no overlap:

    is there a newer version?   an update tool (Renovate and the like)
    is it vulnerable?           the lockfile and image scans (release_scan.py)
    is it still ALIVE?          this module

Only the third has no vendor. A direct dependency with no release in years, no
"inactive" marker and no yanked version is reported by an update tool as "no
update available", which reads like good news.

This module never fails a commit. Findings surface at planning time, beside the
open deferrals, and the owner chooses: act, or defer with a constraint.

    python -m intellirig.packs.supply_chain.liveness            # print the findings
    python -m intellirig.packs.supply_chain.liveness --json     # machine-readable

It reads what the project DECLARES (requirements files and package.json), not
the resolved tree: the question is whether what we chose is abandoned.

A lookup that fails is reported as NOT-CHECKED. "Could not check" is not
"current".
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from . import settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "report", "fires": ["on-demand"],
    "reads": ["manifests"], "writes": ["dependency-report"],
    "network": "reads public package registries for each dependency's status; sends dependency names only, as any install does",
    "summary": "dependency liveness: abandonment, inactive markers, yanked pins; a report, never a gate",
}

DEPRECATION = re.compile(
    r"\b(deprecat|unmaintained|abandoned|no longer maintained|end of life|superseded|use .{0,30} instead)\b",
    re.I)
_REQ_LINE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*(?:(==|>=|<=|~=|>|<|!=)\s*([^\s;,#]+))?")


def _get(url: str, accept: str | None = None) -> dict:
    req = urllib.request.Request(url, headers={"Accept": accept} if accept else {})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def _newest(stamps) -> dt.datetime | None:
    newest = None
    for ts in stamps:
        try:
            when = dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        except ValueError:
            continue
        if when.tzinfo is None:
            when = when.replace(tzinfo=dt.timezone.utc)
        if newest is None or when > newest:
            newest = when
    return newest


def _age(newest: dt.datetime | None, now: dt.datetime) -> int | None:
    return (now - newest).days if newest else None


def pypi(name: str, pinned: str, now: dt.datetime, fetch=_get) -> dict:
    try:
        d = fetch(f"https://pypi.org/pypi/{name}/json")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
        return {"unknown": type(e).__name__}
    info, releases = d.get("info", {}), d.get("releases", {})
    newest = _newest(f.get("upload_time_iso_8601") for files in releases.values() for f in files
                     if f.get("upload_time_iso_8601"))
    ours = releases.get(pinned) or []
    return {"latest": info.get("version"), "age_days": _age(newest, now),
            "yanked": bool(ours) and all(f.get("yanked") for f in ours),
            "inactive": any("Development Status :: 7" in c for c in (info.get("classifiers") or [])),
            "dead_text": bool(DEPRECATION.search(info.get("summary") or "")), "note": ""}


def npm(name: str, pinned: str, now: dt.datetime, fetch=_get) -> dict:
    """The npm registry carries an explicit `deprecated` string per version, a
    stronger signal than a release date."""
    try:
        d = fetch(f"https://registry.npmjs.org/{name}")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as e:
        return {"unknown": type(e).__name__}
    times = d.get("time") or {}
    newest = _newest(ts for v, ts in times.items() if v not in ("created", "modified"))
    ours = (d.get("versions") or {}).get(pinned) or {}
    return {"latest": (d.get("dist-tags") or {}).get("latest"), "age_days": _age(newest, now),
            "yanked": False, "inactive": False, "dead_text": bool(ours.get("deprecated")),
            "note": str(ours.get("deprecated") or "")[:90]}


# ------------------------------------------------------------------ manifests

def python_packages(path: Path) -> dict[str, str]:
    """{name: pinned version or ''} from a requirements file. Includes, options
    and URLs are skipped; they are not names a registry can answer for."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.split(" #", 1)[0].strip()
        if not line or line.startswith(("#", "-", "git+", "http:", "https:")):
            continue
        m = _REQ_LINE.match(line)
        if m:
            out[m.group(1).lower().replace("_", "-")] = m.group(3) if m.group(2) == "==" else ""
    return out


def npm_packages(path: Path) -> dict[str, str]:
    pkg = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for section in ("dependencies", "devDependencies"):
        for name, spec in (pkg.get(section) or {}).items():
            out[name] = str(spec).lstrip("^~>=< ")
    return out


# -------------------------------------------------------------------- assessing

def assess(name: str, pinned: str, facts: dict, stale_days: int) -> dict | None:
    """A finding, or None when the package looks alive."""
    if "unknown" in facts:
        return {"package": name, "pinned": pinned, "reasons": ["NOT-CHECKED"],
                "note": f"lookup failed: {facts['unknown']}", "latest": None, "age_days": None}
    reasons = []
    if facts["yanked"]:
        reasons.append("PIN-YANKED")
    if facts["inactive"]:
        reasons.append("INACTIVE-MARKER")
    if facts["dead_text"]:
        reasons.append("DEPRECATION-TEXT")
    if (facts["age_days"] or 0) > stale_days:
        reasons.append(f"NO-RELEASE-{facts['age_days'] // 365}Y")
    if not reasons:
        return None
    return {"package": name, "pinned": pinned, "reasons": reasons, "note": facts.get("note", ""),
            "latest": facts["latest"], "age_days": facts["age_days"]}


def report(root: Path, cfg: dict, now: dt.datetime | None = None, fetch=_get) -> tuple[list[dict], list[str]]:
    """(findings, manifests read). A manifest that is configured and missing is skipped: it is not among those read."""
    live = cfg["liveness"]
    now = now or dt.datetime.now(dt.timezone.utc)
    findings, read = [], []
    for kind, lookup, parse in (("python", pypi, python_packages), ("npm", npm, npm_packages)):
        for rel in live[f"{kind}_manifests"]:
            path = root / rel
            if not path.is_file():
                continue
            read.append(rel)
            for name, pinned in sorted(parse(path).items()):
                f = assess(name, pinned, lookup(name, pinned, now, fetch), live["stale_days"])
                if f:
                    findings.append({**f, "surface": kind, "manifest": rel})
    return findings, read


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = sc_settings.load()
    except Exception as e:
        print(f"dependency liveness: {e}")
        return 0                                          # a report never fails a commit
    findings, read = report(root, cfg)
    out = root / cfg["liveness"]["report"]
    out.parent.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    with out.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": stamp, "manifests": read, "findings": findings}) + "\n")
    if a.json:
        print(json.dumps({"manifests": read, "findings": findings}, indent=1))
        return 0
    if not read:
        print("dependency liveness: no manifest found; set liveness.python_manifests / npm_manifests "
              "in rig/supply-chain.json")
        return 0
    for f in findings:
        age = f"{f['age_days']}d since last release" if f["age_days"] is not None else "age unknown"
        print(f"  {f['surface']:<6} {f['package']:<32} {', '.join(f['reasons']):<34} {age}"
              + (f"  ({f['note']})" if f["note"] else ""))
    unchecked = sum(1 for f in findings if f["reasons"] == ["NOT-CHECKED"])
    print(f"dependency liveness: {len(findings) - unchecked} finding(s), {unchecked} not checked, "
          f"across {', '.join(read)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
