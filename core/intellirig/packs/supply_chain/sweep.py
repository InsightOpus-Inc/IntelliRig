# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The dependency sweep: what is known to be wrong with what the project locks.

Run at the start of each unit of work, so the plan starts from current
findings: a serious finding with a fix is taken into the plan, deferred in the
log, or held with a reason. The commit gate checks the record, not the network.

    python -m intellirig.packs.supply_chain.sweep            sweep by the project's method and write the record
    python -m intellirig.packs.supply_chain.sweep --check    the commit gate: is there a current record, all findings answered?
    python -m intellirig.packs.supply_chain.sweep --ready    can this machine sweep by the project's method?
    python -m intellirig.packs.supply_chain.sweep --show     the last record

The project names ONE method in rig/supply-chain.json (sweep.method, and
sweep.version for a scanner program). A sweep runs by that method or does not
run: there is no fallback to another one, and the gate refuses a record made
any other way. A member whose machine lacks the scanner installs it.

A sweep that could not run writes no record. "Could not check" is not "clean".
A lockfile the method cannot read is listed in the record as not covered.

The record pins, and the gate compares, the lockfiles git tracks or has
staged: what a commit holds, so the checkout, the commit hook's snapshot and
a replay on a server give one list. A lockfile on disk that git does not
track (in a folder git ignores, or new and not yet added) is named by the
sweep and listed in the record as not tracked; the gate does not read it.
Outside a git repository the files on disk are the list.

Exit: 0 swept (or the gate passes); 1 the gate fails; 3 not swept.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

from intellirig import config as rig_config

from . import runners
from . import settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["lockfiles", "sweep-record", "plans", "change-log"], "writes": ["sweep-record"],
    "network": "only when sweeping, never as a gate: by the method the project chose, which may send the name and "
               "version of each locked dependency to OSV.dev or download a scanner's vulnerability database",
    "summary": "dependency sweep at the start of a unit: one method for every member; findings taken, deferred or held",
}

OSV = "https://api.osv.dev/v1"
LOCKFILES = ("package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "Pipfile.lock", "poetry.lock",
             "uv.lock", "go.sum", "Cargo.lock", "Gemfile.lock", "composer.lock")
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build", ".next", "rig", "site-packages"}
RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1, "UNKNOWN": 0}
NOT_SWEPT = 3


class NotSwept(Exception):
    pass


# ------------------------------------------------------------------ lockfiles

def tracked(root: Path, base: str = ".") -> set[str] | None:
    """The paths git tracks or has staged under the lockfile root, as repository paths. None where git gives no
    list: the root is in no work tree, or git cannot be started. A work tree whose files git cannot list is not
    read as one that tracks nothing: that raises NotSwept."""
    def git(*args: str):
        return subprocess.run(["git", *args], cwd=root, capture_output=True, stdin=subprocess.DEVNULL)
    try:
        inside = git("rev-parse", "--is-inside-work-tree")
    except OSError:
        return None
    if inside.returncode or inside.stdout.strip() != b"true":
        return None
    listed = git("ls-files", "--cached", "-z", "--", base)
    if listed.returncode:
        raise NotSwept("git could not list the files it tracks: "
                       + listed.stderr.decode("utf-8", errors="replace").strip()[-300:])
    return {p for p in listed.stdout.decode("utf-8", errors="replace").split("\0") if p}


def lockfiles(root: Path, base: str = ".") -> list[str]:
    """The lockfiles and requirements files the record pins and the gate compares, as repository paths: those on
    disk under the lockfile root that git tracks or has staged. Where git gives no list, every one on disk."""
    found, known = on_disk(root, base), tracked(root, base)
    return found if known is None else [p for p in found if p in known]


def not_tracked(root: Path, base: str = ".") -> list[str]:
    """The lockfiles and requirements files on disk that git does not track: named, never compared. None of them
    where git gives no list."""
    known = tracked(root, base)
    return [] if known is None else [p for p in on_disk(root, base) if p not in known]


def on_disk(root: Path, base: str = ".") -> list[str]:
    """Every lockfile and requirements file under the lockfile root, as repository paths. A folder of SKIP_DIRS
    and a folder whose name starts with a dot are not entered."""
    out = []
    top = (root / base).resolve()
    stack = [top]
    while stack:
        here = stack.pop()
        try:
            entries = sorted(here.iterdir())
        except OSError:
            continue
        for p in entries:
            if p.is_dir():
                if p.name not in SKIP_DIRS and not p.name.startswith("."):
                    stack.append(p)
            elif p.name in LOCKFILES or re.fullmatch(r"requirements[\w.-]*\.txt", p.name):
                out.append(p.relative_to(root).as_posix())
    return sorted(out)


def digests(root: Path, rels: list[str]) -> dict[str, str]:
    # Line endings are normalised so one checkout on Windows and one on Linux agree.
    return {rel: hashlib.sha256((root / rel).read_bytes().replace(b"\r\n", b"\n")).hexdigest() for rel in rels}


def _npm_name(key: str) -> str:
    return key.rsplit("node_modules/", 1)[-1]


def read_package_lock(text: str) -> list[tuple[str, str, str]]:
    """(ecosystem, name, version) for every installed package in a package-lock.json."""
    doc = json.loads(text)
    out = set()
    for key, meta in (doc.get("packages") or {}).items():
        if key and isinstance(meta, dict) and meta.get("version") and not meta.get("link"):
            out.add(("npm", meta.get("name") or _npm_name(key), str(meta["version"])))
    if not out:                                            # lockfile version 1
        def walk(deps: dict) -> None:
            for name, meta in (deps or {}).items():
                if isinstance(meta, dict) and meta.get("version"):
                    out.add(("npm", name, str(meta["version"])))
                    walk(meta.get("dependencies") or {})
        walk(doc.get("dependencies") or {})
    return sorted(out)


_PIN = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)\s*(?:\[[^\]]*\])?\s*==\s*([^\s;,#\\]+)")


def read_requirements(text: str) -> tuple[list[tuple[str, str, str]], int]:
    """(pinned packages, lines that name a dependency without pinning it)."""
    pinned, loose = set(), 0
    for line in text.splitlines():
        line = line.split(" #", 1)[0].strip()
        if not line or line.startswith(("#", "--hash", "-")):
            continue
        m = _PIN.match(line)
        if m:
            pinned.add(("PyPI", re.sub(r"[-_.]+", "-", m.group(1)).lower(), m.group(2)))
        else:
            loose += 1
    return sorted(pinned), loose


def read_pipfile_lock(text: str) -> list[tuple[str, str, str]]:
    doc = json.loads(text)
    out = set()
    for section in ("default", "develop"):
        for name, meta in (doc.get(section) or {}).items():
            version = str((meta or {}).get("version", "")).lstrip("=")
            if version:
                out.add(("PyPI", re.sub(r"[-_.]+", "-", name).lower(), version))
    return sorted(out)


def read_locked(root: Path, rels: list[str]) -> tuple[list[dict], list[str]]:
    """What the built-in lookup can read: ([{ecosystem, name, version, lockfile}], [not covered, with why])."""
    packages, uncovered = [], []
    for rel in rels:
        name = Path(rel).name
        try:
            text = (root / rel).read_text(encoding="utf-8", errors="replace")
            if name in ("package-lock.json", "npm-shrinkwrap.json"):
                found = read_package_lock(text)
            elif name == "Pipfile.lock":
                found = read_pipfile_lock(text)
            elif name.startswith("requirements"):
                found, loose = read_requirements(text)
                if loose:
                    uncovered.append(f"{rel}: {loose} dependency line(s) are not pinned with ==, so no version to look up")
            else:
                uncovered.append(f"{rel}: the built-in lookup cannot read this format")
                continue
        except (OSError, ValueError) as e:
            uncovered.append(f"{rel}: could not be read ({e})")
            continue
        packages += [{"ecosystem": eco, "name": n, "version": v, "lockfile": rel} for eco, n, v in found]
    return packages, uncovered


# ------------------------------------------------------------------- findings

def _severity(vuln: dict) -> str:
    raw = str((vuln.get("database_specific") or {}).get("severity") or "").upper()
    return {"MODERATE": "MEDIUM"}.get(raw, raw if raw in RANK else "UNKNOWN")


def _fixed(vuln: dict, name: str) -> list[str]:
    out = []
    for aff in vuln.get("affected") or []:
        if re.sub(r"[-_.]+", "-", str((aff.get("package") or {}).get("name", ""))).lower() != re.sub(r"[-_.]+", "-", name).lower():
            continue
        for rng in aff.get("ranges") or []:
            out += [str(ev["fixed"]) for ev in rng.get("events") or [] if ev.get("fixed")]
    return sorted(set(out))


def finding(vuln: dict, pkg: dict) -> dict:
    return {"id": vuln["id"], "aliases": sorted(set(vuln.get("aliases") or [])), "package": pkg["name"],
            "ecosystem": pkg.get("ecosystem", ""), "version": pkg["version"], "lockfile": pkg.get("lockfile", ""),
            "severity": _severity(vuln), "fixed": _fixed(vuln, pkg["name"]),
            "summary": str(vuln.get("summary") or "").strip()[:200]}


def merged(findings: list[dict]) -> list[dict]:
    """One finding per advisory per package version. Two databases often list
    the same advisory under two ids; they are joined through their aliases."""
    out: list[dict] = []
    for f in sorted(findings, key=lambda f: (f["package"], f["version"], f["id"])):
        names = {f["id"], *f["aliases"]}
        same = next((o for o in out if (o["package"], o["version"]) == (f["package"], f["version"])
                     and names & {o["id"], *o["aliases"]}), None)
        if same is None:
            out.append(dict(f))
            continue
        same["aliases"] = sorted(({same["id"], *same["aliases"]} | names) - {same["id"]})
        if RANK[f["severity"]] > RANK[same["severity"]]:
            same["severity"] = f["severity"]
        same["fixed"] = sorted(set(same["fixed"]) | set(f["fixed"]))
        same["summary"] = same["summary"] or f["summary"]
    return out


# -------------------------------------------------------------------- methods

# The network is loaded only by what reaches it (H-24, decision 3): `--check`, `--ready` and `--show` never load
# `urllib.request`, `http.client` or `ssl`, whose native libraries a gate's process has no use for.

def _http(url: str, body: dict | None = None) -> dict:
    import urllib.request
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"} if data else {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def by_osv_api(root: Path, rels: list[str], fetch=_http) -> dict:
    import urllib.error                               # bound before the try its handler reads it in
    packages, uncovered = read_locked(root, rels)
    if not packages:
        raise NotSwept("the built-in lookup found no locked package version to look up"
                       + (": " + "; ".join(uncovered) if uncovered else " (no lockfile it can read)"))
    unique = sorted({(p["ecosystem"], p["name"], p["version"]) for p in packages})
    hits: dict[tuple, list[str]] = {}
    try:
        for i in range(0, len(unique), 1000):
            batch = unique[i:i + 1000]
            got = fetch(f"{OSV}/querybatch", {"queries": [
                {"package": {"ecosystem": e, "name": n}, "version": v} for e, n, v in batch]}).get("results") or []
            if len(got) != len(batch):
                raise NotSwept(f"OSV.dev answered {len(got)} of {len(batch)} lookups")
            for key, res in zip(batch, got):
                if (res or {}).get("next_page_token"):
                    uncovered.append(f"{key[1]} {key[2]}: more advisories than one answer holds; only the first page was read")
                hits[key] = [v["id"] for v in (res or {}).get("vulns") or []]
        details = {vid: fetch(f"{OSV}/vulns/{vid}") for vid in sorted({v for ids in hits.values() for v in ids})}
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise NotSwept(f"OSV.dev could not be reached or answered badly: {e}") from e
    findings = [finding(details[vid], p) for p in packages for vid in hits[(p["ecosystem"], p["name"], p["version"])]]
    return {"tool_version": "built in", "packages": len(unique), "not_covered": uncovered, "findings": merged(findings)}


def _program(method: str, args: list[str], root: Path, run, ok: tuple[int, ...]) -> dict:
    spec = runners.METHODS[method]
    try:
        r = run([spec["command"], *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                errors="replace", stdin=subprocess.DEVNULL, timeout=900)
    except (OSError, subprocess.SubprocessError) as e:
        raise NotSwept(f"{spec['label']} could not be run: {e}") from e
    if r.returncode not in ok:
        raise NotSwept(f"{spec['label']} exited {r.returncode}: {(r.stderr or r.stdout or '').strip()[-400:]}")
    try:
        return json.loads(r.stdout)
    except ValueError as e:
        raise NotSwept(f"{spec['label']} did not print JSON: {e}") from e


def by_trivy(root: Path, rels: list[str], run=subprocess.run) -> dict:
    doc = _program("trivy", ["fs", "--scanners", "vuln", "--format", "json", "--quiet", "."], root, run, (0,))
    findings, packages = [], 0
    for res in doc.get("Results") or []:
        for v in res.get("Vulnerabilities") or []:
            sev = str(v.get("Severity") or "").upper()
            findings.append({"id": v["VulnerabilityID"], "aliases": [], "package": v.get("PkgName", ""),
                             "ecosystem": res.get("Type", ""), "version": v.get("InstalledVersion", ""),
                             "lockfile": str(res.get("Target", "")).replace("\\", "/"),
                             "severity": sev if sev in RANK else "UNKNOWN",
                             "fixed": [x.strip() for x in str(v.get("FixedVersion") or "").split(",") if x.strip()],
                             "summary": str(v.get("Title") or "").strip()[:200]})
        packages += len(res.get("Packages") or [])
    read = {str(res.get("Target", "")).replace("\\", "/") for res in doc.get("Results") or []}
    return {"packages": packages or None, "findings": merged(findings),
            "not_covered": [f"{rel}: Trivy reported nothing for this file" for rel in rels if rel not in read]}


def _cvss_band(score) -> str:
    try:
        n = float(score)
    except (TypeError, ValueError):
        return "UNKNOWN"
    return "CRITICAL" if n >= 9 else "HIGH" if n >= 7 else "MEDIUM" if n >= 4 else "LOW" if n > 0 else "UNKNOWN"


def by_osv_scanner(root: Path, rels: list[str], run=subprocess.run) -> dict:
    # Exit 1 means "vulnerabilities found", which is an answer, not a failure.
    doc = _program("osv-scanner", ["scan", "source", "--recursive", "--format", "json", "."], root, run, (0, 1))
    findings, packages, read = [], 0, set()
    for res in doc.get("results") or []:
        rel = str((res.get("source") or {}).get("path", "")).replace("\\", "/")
        try:
            rel = Path(rel).resolve().relative_to(root.resolve()).as_posix()
        except (ValueError, OSError):
            pass
        read.add(rel)
        for entry in res.get("packages") or []:
            packages += 1
            pkg = {**(entry.get("package") or {}), "lockfile": rel}
            if not pkg.get("name") or not pkg.get("version"):
                continue
            bands = {i: _cvss_band(g.get("max_severity")) for g in entry.get("groups") or [] for i in g.get("ids") or []}
            for v in entry.get("vulnerabilities") or []:
                f = finding(v, pkg)
                if f["severity"] == "UNKNOWN":
                    f["severity"] = bands.get(v["id"], "UNKNOWN")
                findings.append(f)
    return {"packages": packages, "findings": merged(findings),
            "not_covered": [f"{rel}: OSV-Scanner reported nothing for this file" for rel in rels if rel not in read]}


METHOD_RUN = {"osv-api": by_osv_api, "trivy": by_trivy, "osv-scanner": by_osv_scanner}


# --------------------------------------------------------------------- record

def record_dir(root: Path, cfg: dict) -> Path:
    return root / cfg["records"]


def latest(root: Path, cfg: dict) -> tuple[Path, dict] | None:
    best = None
    for p in sorted(record_dir(root, cfg).glob("sweep-*.json")) if record_dir(root, cfg).is_dir() else []:
        try:
            doc = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if best is None or str(doc.get("at", "")) >= str(best[1].get("at", "")):
            best = (p, doc)
    return best


def sweep(root: Path, cfg: dict, now: dt.datetime | None = None, **inject) -> tuple[Path, dict]:
    """Sweep by the project's method and write the record. Raises NotSwept."""
    sw = cfg["sweep"]
    method = sw["method"]
    if method == runners.OFF:
        raise NotSwept("no method is chosen: set sweep.method in rig/supply-chain.json to one of "
                       + ", ".join(runners.METHODS))
    ok, why = runners.ready(method, sw["version"], **{k: v for k, v in inject.items() if k in ("run", "which")})
    if not ok:
        raise NotSwept(why)
    rels = lockfiles(root, cfg["lockfile_root"])
    apart = not_tracked(root, cfg["lockfile_root"])
    if not rels and apart:
        raise NotSwept(f"no lockfile or requirements file that git tracks was found; on disk and not tracked: "
                       f"{', '.join(apart[:4])}. Add the project's own with `git add`, then sweep")
    if not rels:
        raise NotSwept("no lockfile or requirements file found; a project with dependencies locks them first")
    if method == runners.BUILT_IN:
        result = by_osv_api(root, rels, **({"fetch": inject["fetch"]} if "fetch" in inject else {}))
    else:
        result = METHOD_RUN[method](root, rels, **({"run": inject["run"]} if "run" in inject else {}))
        result["tool_version"] = runners.version_of(method, **{k: v for k, v in inject.items() if k in ("run", "which")})
    now = now or dt.datetime.now(dt.timezone.utc)
    doc = {"at": now.replace(microsecond=0).isoformat().replace("+00:00", "Z"), "method": method,
           "tool_version": result["tool_version"], "lockfiles": digests(root, rels), "not_tracked": apart,
           "packages": result["packages"], "not_covered": result["not_covered"],
           "findings": sorted(result["findings"], key=lambda f: (-RANK[f["severity"]], f["package"], f["id"]))}
    out = record_dir(root, cfg) / f"sweep-{doc['at'][:10]}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out, doc


# ----------------------------------------------------------------------- gate

def blocking(doc: dict, cfg: dict) -> list[dict]:
    """Findings a person must answer: a fix exists and the severity is one the
    project stops on, or is unknown. Unknown is not treated as minor."""
    levels = set(cfg["blocking_fixable"]) | {"UNKNOWN"}
    return [f for f in doc.get("findings") or [] if f["fixed"] and f["severity"] in levels]


def _answered_text(root: Path, cfg: dict) -> str:
    """Everything a finding can be answered in: the open plans and both logs."""
    try:
        _, rig = rig_config.load(root)
    except Exception:
        return ""
    paths = rig["paths"]
    files = [root / paths["change_log"], root / paths["harness_log"]]
    plans = root / paths["plans"]
    files += sorted(plans.glob("*.md")) if plans.is_dir() else []
    return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in files if p.is_file())


def unanswered(root: Path, cfg: dict, doc: dict) -> list[dict]:
    text, holds = _answered_text(root, cfg), cfg["sweep"]["holds"]
    out = []
    for f in blocking(doc, cfg):
        names = [f["id"], *f["aliases"]]
        if any(n in holds and str(holds[n]).strip() for n in names):
            continue
        if any(re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", text) for n in names):
            continue
        out.append(f)
    return out


def problems(root: Path, cfg: dict, now: dt.datetime | None = None) -> list[str]:
    sw = cfg["sweep"]
    if sw["method"] == runners.OFF:
        return []
    found = latest(root, cfg)
    if found is None:
        return ["no dependency sweep is on record. Run `rig sweep` before planning the next unit"]
    path, doc = found
    rel = path.relative_to(root).as_posix()
    out = []
    if doc.get("method") != sw["method"]:
        out.append(f"{rel} was made with '{doc.get('method')}'; this project sweeps with '{sw['method']}'. "
                   "Every member uses the one method: run `rig sweep`")
    elif sw["version"] and doc.get("tool_version") != sw["version"]:
        out.append(f"{rel} was made with version {doc.get('tool_version')}; this project's is {sw['version']}. "
                   "Run `rig sweep` with that version")
    try:
        known = tracked(root, cfg["lockfile_root"])
        current = digests(root, lockfiles(root, cfg["lockfile_root"]))
    except NotSwept as e:
        return out + [f"{e}. The record cannot be compared"]
    pinned = doc.get("lockfiles")
    # A record made before the gate compared what git tracks, or one whose files have since left the repository.
    strays = sorted(k for k in pinned or {} if known is not None and k not in known)
    if strays:
        out.append(f"{rel} pins {len(strays)} file(s) git does not track ({', '.join(strays[:4])}): it was made "
                   "before the sweep pinned only tracked files, or they have left the repository. Run `rig sweep`")
        pinned = {k: v for k, v in pinned.items() if k not in strays}
    if current != pinned:
        moved = sorted(k for k in set(current) | set(pinned or {}) if current.get(k) != (pinned or {}).get(k))
        out.append(f"dependencies changed since the last sweep ({', '.join(moved[:4])}). Run `rig sweep`")
    try:
        at = dt.datetime.fromisoformat(str(doc.get("at", "")).replace("Z", "+00:00"))
        age = ((now or dt.datetime.now(dt.timezone.utc)) - at).days
    except ValueError:
        age = None
    if age is None or age > int(sw["max_age_days"]):
        out.append(f"the last sweep is {age if age is not None else 'of unknown age'} day(s) old; advisories "
                   f"published since are not in it (limit {sw['max_age_days']}). Run `rig sweep`")
    for f in unanswered(root, cfg, doc):
        out.append(f"{f['severity']} {f['id']} in {f['package']} {f['version']} has a fix ({', '.join(f['fixed'])}) "
                   "and no answer: name it in a plan that takes the fix, defer it in the log, or hold it "
                   "with a reason under sweep.holds")
    return out


def installing(root: Path) -> bool:
    """Is the commit in progress the one that adds the harness? The first sweep comes after it."""
    r = subprocess.run(["git", "diff", "--cached", "--name-status", "--", rig_config.CONFIG_NAME], cwd=root,
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return r.returncode == 0 and r.stdout.startswith("A")


# ------------------------------------------------------------------------ cli

def render(doc: dict, cfg: dict, root: Path) -> str:
    spec = runners.METHODS.get(doc.get("method"), {})
    lines = [f"dependency sweep {doc['at']} by {spec.get('label', doc.get('method'))} ({doc.get('tool_version')}): "
             f"{len(doc['findings'])} finding(s) across {len(doc['lockfiles'])} lockfile(s)"
             + (f", {doc['packages']} package version(s)" if doc.get("packages") else "")]
    owed = {(f["id"], f["package"], f["version"]) for f in unanswered(root, cfg, doc)}
    for f in doc["findings"]:
        mark = "ANSWER" if (f["id"], f["package"], f["version"]) in owed else "      "
        fix = f"fix: {', '.join(f['fixed'])}" if f["fixed"] else "no fix published"
        lines.append(f"  {mark} {f['severity']:<8} {f['id']:<22} {f['package']} {f['version']}  {fix}"
                     + (f"  {f['summary'][:70]}" if f["summary"] else ""))
    lines += [f"  not covered: {x}" for x in doc.get("not_covered") or []]
    lines += [f"  not tracked by git, so not compared: {x}" for x in doc.get("not_tracked") or []]
    if owed:
        lines.append(f"{len(owed)} finding(s) marked ANSWER need one before the next commit: take the fix in the "
                     "plan (name the id), defer it in the log, or hold it under sweep.holds with a reason.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--check", action="store_true", help="the commit gate; reads the record, never the network")
    ap.add_argument("--ready", action="store_true", help="can this machine sweep by the project's method?")
    ap.add_argument("--show", action="store_true", help="print the last record")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = sc_settings.load()
    except Exception as e:
        print(f"dependency sweep: {e}")
        return 1
    sw = cfg["sweep"]
    if a.ready:
        ok, why = runners.ready(sw["method"], sw["version"])
        print(("ready: " if ok else "NOT READY: ") + why)
        return 0 if ok else 1
    if a.check:
        if sw["method"] != runners.OFF and installing(root):
            print("dependency sweep: this commit installs the harness; the first sweep is owed straight after it")
            return 0
        found = problems(root, cfg)
        for p in found:
            print(f"dependency sweep: {p}")
        if not found:
            print("dependency sweep: " + ("off (sweep.method in rig/supply-chain.json)" if sw["method"] == runners.OFF
                                          else "current, every finding answered"))
        return 1 if found else 0
    if a.show:
        found = latest(root, cfg)
        if found is None:
            print("dependency sweep: nothing on record")
            return NOT_SWEPT
        print(json.dumps(found[1], indent=1) if a.json else render(found[1], cfg, root))
        return 0
    try:
        path, doc = sweep(root, cfg)
    except NotSwept as e:
        print(f"dependency sweep: NOT SWEPT. {e}")
        return NOT_SWEPT
    print(json.dumps(doc, indent=1) if a.json else render(doc, cfg, root))
    print(f"record: {path.relative_to(root).as_posix()} (commit it, so the next member starts from it)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
