# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Is there a newer version? Asked of an update tool, never answered here.

Three questions about a dependency, three tools, no overlap:

    is there a newer version?   an update tool (this wrapper)
    is it vulnerable?           the release scan
    is it still alive?          the liveness report

An update tool reads transitive dependencies, lockfiles and floating base-image
tags that a registry's JSON API cannot see, so this pack does not reimplement
currency: it runs Renovate from its pinned digest and reads the result.

    python -m intellirig.packs.supply_chain.currency                # run the tool, print what can be updated
    python -m intellirig.packs.supply_chain.currency --from-log F   # read a saved run instead of running one
    python -m intellirig.packs.supply_chain.currency --json

How it is run. Renovate's `local` platform works on the current directory and
defaults to `dryRun=lookup`: the full lookup with no branch, no pull request
and no remote. Its documentation marks the platform experimental. The update
detail is read from the JSON log stream, from the record whose message is
"packageFiles with updates"; that message is not a documented interface, and
was verified in the originating practice against the version it pinned. If a
pinned version stops emitting it, this reports NOT CHECKED, never "nothing to
update".

Intent is read from the records that already hold it (`intent.py`), not from a
second policy file: a manifest upper bound excuses not crossing a MAJOR, which
is what it declares, and does not excuse a patch or minor inside the range.

Never fails a commit. This is a report for planning.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import intent, pins as scanner_pins, settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "report", "fires": ["plan", "on-demand"],
    "reads": ["pins", "manifests", "change-log"],
    "summary": "currency: runs the pinned update tool in lookup mode and reports available updates against recorded intent",
}

TOOL = "renovate"
MARKER = "packageFiles with updates"
_VER = re.compile(r"\d+(?:\.\d+)*")


def _ver(v) -> tuple[int, ...]:
    m = _VER.search(str(v or ""))
    return tuple(int(x) for x in m.group(0).split(".")) if m else ()


def bump_class(current, new) -> str | None:
    """'patch', 'minor' or 'major'; None when there is no forward move."""
    a, b = _ver(current), _ver(new)
    if not a or not b:
        return None
    n = max(len(a), len(b))
    a, b = a + (0,) * (n - len(a)), b + (0,) * (n - len(b))
    if b <= a:
        return None
    return "major" if b[0] != a[0] else "minor" if n > 1 and b[1] != a[1] else "patch"


def parse_log(text: str) -> dict | None:
    """{manager: [package file, ...]} from a JSON log stream, or None when the
    stream holds no update record. None is NOT an empty dict: "did not check"
    must never read as "nothing to update"."""
    found = None
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(rec, dict) and rec.get("msg") == MARKER and isinstance(rec.get("config"), dict):
            found = rec["config"]                         # the last occurrence wins
    return found


def run(root: Path, cfg: dict, timeout: int = 900) -> tuple[dict | None, str]:
    """(updates or None, why not). The tool runs by digest, never by tag."""
    try:
        ref = scanner_pins.scanner_ref(TOOL, root / cfg["pins"])
    except scanner_pins.PinError as e:
        return None, f"{TOOL} is not pinned: {e}"
    cmd = [cfg["engine"], "run", "--rm", "-v", f"{root.resolve()}:/usr/src/app", "-w", "/usr/src/app",
           "-e", "RENOVATE_PLATFORM=local", "-e", "LOG_LEVEL=debug", "-e", "LOG_FORMAT=json", ref]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, stdin=subprocess.DEVNULL)
    except OSError as e:
        return None, f"the container engine could not be started: {e}"
    except subprocess.TimeoutExpired:
        return None, f"{TOOL} did not finish in {timeout}s"
    if r.returncode != 0:
        return None, f"{TOOL} exited {r.returncode}"
    pf = parse_log(r.stdout)
    return pf, "" if pf is not None else f"{TOOL} ran, and its log holds no '{MARKER}' record"


def findings(pf: dict, ceilings: set[str], words: set[str]) -> list[dict]:
    """One finding per dependency with a newer version on offer."""
    out = []
    for manager, files in sorted((pf or {}).items()):
        for pfile in files or []:
            path = pfile.get("packageFile") or "?"
            for dep in pfile.get("deps") or []:
                name = dep.get("depName") or dep.get("packageName")
                current = dep.get("currentValue") or dep.get("currentVersion")
                if not name or not current:
                    continue
                best = None
                for upd in dep.get("updates") or []:
                    nv = upd.get("newVersion") or upd.get("newValue")
                    cls = bump_class(current, nv)
                    if cls and (best is None or _ver(nv) > _ver(best[0])):
                        best = (nv, cls)
                if best is None:
                    continue
                key, status, note = intent.norm(name), "open", ""
                if key in ceilings and best[1] == "major":
                    status, note = "deliberate", "the manifest states an upper bound or a hold"
                elif key in words:
                    status, note = "known", "named by an open deferral"
                out.append({"package": name, "manager": manager, "file": path, "current": str(current),
                            "latest": str(best[0]), "bump": best[1], "status": status, "note": note})
    return sorted(out, key=lambda f: ({"open": 0, "known": 1, "deliberate": 2}[f["status"]],
                                      {"major": 0, "minor": 1, "patch": 2}[f["bump"]], f["file"], f["package"]))


def count_deps(pf: dict) -> tuple[int, int, int]:
    files = [f for fs in pf.values() for f in fs or []]
    return len(pf), len(files), sum(len(f.get("deps") or []) for f in files)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="intellirig.packs.supply_chain.currency", description=__doc__.splitlines()[0])
    ap.add_argument("--from-log", metavar="FILE", help="a saved JSON log of an earlier run")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    try:
        from intellirig import config as rig_config
        root, cfg = sc_settings.load()
        rig_cfg = rig_config.load(root)[1]
    except Exception as e:
        print(f"currency: {e}")
        return 1
    if a.from_log:
        try:
            pf = parse_log(Path(a.from_log).read_text(encoding="utf-8", errors="replace"))
        except OSError as e:
            pf = None
            print(f"currency: {e}")
        why = f"{a.from_log} holds no '{MARKER}' record"
    else:
        pf, why = run(root, cfg)
    if pf is None:
        print(f"NOT CHECKED: {why}. Currency was not checked; this is not a clean result.")
        return 0
    got = findings(pf, intent.ceilinged(root, cfg["liveness"]["python_manifests"]), intent.deferred_words(root, rig_cfg))
    if a.json:
        print(json.dumps(got, indent=1))
        return 0
    managers, files, deps = count_deps(pf)
    for f in got:
        print(f"  {f['status']:<10} {f['bump']:<5} {f['file']}: {f['package']} {f['current']} -> {f['latest']}"
              + (f"  ({f['note']})" if f["note"] else ""))
    n_open = sum(1 for f in got if f["status"] == "open")
    print(f"currency: {managers} manager(s), {files} manifest(s), {deps} dependency(ies); {len(got)} update(s) "
          f"available, {n_open} with no recorded decision")
    return 0


if __name__ == "__main__":
    sys.exit(main())
