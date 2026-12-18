# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The release scan: no image ships unscanned, and a showstopper stops the release.

Run between BUILD and PUSH, against the exact images that were just built.
Scanning the repository answers what is declared; scanning the built image
answers what ships, and the two differ (a base image's own packages appear in
no lockfile).

    python -m intellirig.packs.supply_chain.release_scan --tag 2.4.0 --baseline 2.3.1
    python -m intellirig.packs.supply_chain.release_scan --tag 2.4.0 --baseline api=2.3.1,web=2.3.0
    python -m intellirig.packs.supply_chain.release_scan --tag 2.4.0 --report-only

Showstopper: a finding at a blocking severity (config `blocking_fixable`) that
has a fix available, or a CRITICAL the live (baseline) image did not have. An
unfixable finding that is already live never stops a release, because nobody
can act on it.

Every other finding worth a decision is written into the scan record as a
PROPOSED deferral for the owner to approve. The work that found it does not act
on it. A package that an open deferral or a manifest hold already names is not
proposed again: deferral is the accept mechanism, and there is no suppression
list.

Native code no package manager installed (`native.py`) is inventoried for each
service that names its Dockerfile in the settings. An undeclared file, or a
declaration whose pin disagrees with the Dockerfile, is a showstopper.

A deferral is a decision about a finding as the world rates it, and the rating
is not ours: the same image rescanned a day later against an updated advisory
database can rate an UNKNOWN as HIGH. So each scan re-reads the baseline
release's proposals against its own findings and reports what moved.

Exit codes: 0 PASS or OVERRIDDEN, 2 STOPPED (showstopper), 3 NOT SCANNED (an
image, the engine or a pinned scanner was missing). A scan that did not happen
is never a pass. `--report-only` exits 0 whatever the scan found.

The scanners run from the digests in the pin file (`pins.py`), never a tag, and
the record's `tools:` line names the exact builds that produced the verdict.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

from . import intent, native, pins as scanner_pins, settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "gate", "fires": ["release"],
    "reads": ["pins", "images"], "writes": ["scan-record"],
    "summary": "scans the exact images about to ship; a showstopper or an unscanned image stops the release",
}

SCANNERS = ("trivy", "osv-scanner")
SEVERITIES = sc_settings.SEVERITIES
BLOCK_RX = re.compile(r"^```supply-chain[ \t]*\r?\n(.*?)^```[ \t]*$", re.M | re.S)
TAG_RX = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


# ------------------------------------------------------------------ the block

def _triples(raw: str | None) -> dict:
    """'api=156/0/0 web=3/3/0' -> {'api': (156, 0, 0), ...}."""
    got = {}
    for part in (raw or "").split():
        name, _, nums = part.partition("=")
        bits = nums.split("/")
        if name and len(bits) == 3 and all(b.isdigit() for b in bits):
            got[name] = tuple(int(b) for b in bits)
    return got


def parse_block(text: str) -> dict | None:
    """The ONE fenced ```supply-chain block of a record, parsed; None when there
    is none. Parsed from fences, never matched as a substring: prose that quotes
    the block is not a record. More than one block is ambiguous and is None too."""
    blocks = BLOCK_RX.findall(text)
    if len(blocks) != 1:
        return None
    out: dict = {}
    for line in blocks[0].splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            out[k.strip()] = v.strip()
    out["findings"] = _triples(out.get("findings"))
    return out


def render_block(b: dict) -> str:
    counts = " ".join(f"{s}={t}/{f}/{c}" for s, (t, f, c) in b["findings"].items())
    lines = [f"scanned_at: {b['scanned_at']}", f"tag: {b['tag']}",
             f"baseline: {b['baseline']}", f"verdict: {b['verdict']}"]
    if b.get("reason"):
        lines.append(f"reason: {b['reason']}")
    lines += [f"findings: {counts}", f"lockfiles: {b['lockfiles']}"]
    if b.get("tools"):
        lines.append(f"tools: {b['tools']}")
    return "```supply-chain\n" + "\n".join(lines) + "\n```"


# ------------------------------------------------------------------- scanning

class Scanner:
    def __init__(self, root: Path, cfg: dict):
        self.root, self.cfg = root, cfg
        self.engine = cfg["engine"]
        self.pins = root / cfg["pins"]
        self._base_inventories: dict = {}

    def run(self, *args: str) -> subprocess.CompletedProcess | None:
        """None when the engine itself cannot be started."""
        try:
            return subprocess.run([self.engine, *args], capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        except OSError:
            return None

    def image_id(self, ref: str) -> str | None:
        r = self.run("image", "inspect", ref, "--format", "{{.Id}}")
        return r.stdout.strip().split(":")[-1][:12] if r and r.returncode == 0 else None

    def ensure_local(self, ref: str) -> bool:
        if self.image_id(ref):
            return True
        r = self.run("pull", "-q", ref)
        return bool(r) and r.returncode == 0

    def pinned(self, name: str) -> str | None:
        """The scanner's `image@digest`, or None (the caller reports NOT SCANNED)."""
        try:
            return scanner_pins.scanner_ref(name, self.pins)
        except scanner_pins.PinError:
            return None

    def image_findings(self, ref: str) -> list[dict] | None:
        """Vulnerabilities in a built image, or None when the scan did not happen."""
        trivy = self.pinned("trivy")
        if trivy is None:
            return None
        r = self.run("run", "--rm", "-v", "/var/run/docker.sock:/var/run/docker.sock", trivy,
                     "image", "--quiet", "--scanners", "vuln", "--format", "json", ref)
        if r is None or r.returncode != 0:
            return None
        try:
            return vulns(json.loads(r.stdout))
        except json.JSONDecodeError:
            return None

    def native_files(self, svc: str, ref: str) -> list[str] | None:
        """Unowned native files in the image beyond its Dockerfile's base, or
        None when the Dockerfile, the base or an export could not be read."""
        try:
            text = (self.root / self.cfg["native"]["dockerfiles"][svc]).read_text(encoding="utf-8")
        except (KeyError, OSError):
            return None
        base = native.base_image(text)
        if not base or not self.ensure_local(base):
            return None
        return native.unpackaged(self.engine, ref, base, self._base_inventories)

    def lockfile_findings(self) -> list[dict] | None:
        """Vulnerabilities in what the repository declares, or None when not run."""
        osv = self.pinned("osv-scanner")
        if osv is None:
            return None
        src = (self.root / self.cfg["lockfile_root"]).resolve()
        r = self.run("run", "--rm", "-v", f"{src}:/src", osv, "--format", "json", "-r", "/src")
        if r is None:
            return None
        try:
            return lockfile_rows(json.loads(r.stdout))
        except json.JSONDecodeError:
            return None


def vulns(doc: dict) -> list[dict]:
    out = []
    for res in doc.get("Results") or []:
        for v in res.get("Vulnerabilities") or []:
            out.append({"id": v.get("VulnerabilityID"), "pkg": v.get("PkgName"),
                        "installed": v.get("InstalledVersion"), "fixed": v.get("FixedVersion") or "",
                        "severity": (v.get("Severity") or "UNKNOWN").upper(), "target": res.get("Target")})
    return out


def lockfile_rows(doc: dict) -> list[dict]:
    """One row per advisory GROUP, not per id: two ids for the same issue are
    aliases, and counting ids doubles the number of vulnerabilities."""
    out = []
    for res in doc.get("results") or []:
        src = (res.get("source") or {}).get("path", "").replace("/src/", "")
        for p in res.get("packages") or []:
            pk = p.get("package") or {}
            groups = p.get("groups") or [{"ids": [v.get("id")]} for v in p.get("vulnerabilities") or []]
            for grp in groups:
                ids = sorted(i for i in (grp.get("ids") or []) if i)
                out.append({"id": ids[0] if ids else None, "aliases": ids, "pkg": pk.get("name"),
                            "installed": pk.get("version"), "source": src, "severity": "-", "fixed": ""})
    return out


# -------------------------------------------------------------------- deciding

def showstoppers(new: list[dict], baseline: list[dict] | None, blocking: tuple) -> list[dict]:
    """`baseline is None` means there is no live image to compare with: the
    fixable rule alone applies, and the caller records why."""
    live_crit = {v["id"] for v in baseline or [] if v["severity"] == "CRITICAL"}
    out = []
    for v in new:
        if v["fixed"] and v["severity"] in blocking:
            out.append({**v, "why": f"fixable {v['severity']}"})
        elif baseline is not None and v["severity"] == "CRITICAL" and v["id"] not in live_crit:
            out.append({**v, "why": "CRITICAL not in the live image"})
    return out


def proposed(findings: list[dict], blocked_ids: set, baseline_ids: set | None,
             decided: set | None = None) -> list[dict]:
    """Non-blocking findings worth the owner's decision: fixable ones, ones this
    release introduced, and declared ones from the lockfile scan. Unfixable
    findings that are already live are counted, not proposed one by one, or a
    hundred base-image rows bury the signal. A package in `decided` (named by
    an open deferral or held in a manifest) is not proposed again."""
    by_pkg: dict[str, dict] = {}
    for v in findings:
        if v["id"] in blocked_ids:
            continue
        new_here = baseline_ids is not None and v["id"] not in baseline_ids
        if not (v.get("fixed") or new_here or v.get("source")):
            continue
        if intent.norm(v["pkg"] or "") in (decided or ()):
            continue
        row = by_pkg.setdefault((v["pkg"] or "").lower(), {
            "pkg": v["pkg"], "installed": v.get("installed"), "fixed": v.get("fixed") or "",
            "ids": [], "where": set(), "severity": v.get("severity") or "-"})
        row["ids"].extend(v.get("aliases") or [v["id"]])
        row["where"].add(v.get("image") or v.get("source") or "-")
    return sorted(by_pkg.values(), key=lambda r: r["pkg"] or "")


# ------------------------------------------------------------------- re-rating

_PROP_ROW = re.compile(r"^\| (?P<pkg>[^|]+?) \| (?P<inst>[^|]+?) \| (?P<fixed>[^|]+?) \| (?P<sev>[^|]+?) \| "
                       r"(?P<ids>[^|]+?) \| [^|]*\| [^|]*\|\s*$", re.M)


def previous_proposals(record: Path) -> list[dict]:
    """The proposed-deferral rows of an earlier scan record."""
    if not record.is_file():
        return []
    sec = re.search(r"^## Proposed deferrals\s*$(.*?)(?=^## |\Z)", record.read_text(encoding="utf-8"), re.M | re.S)
    rows = []
    for r in _PROP_ROW.finditer(sec.group(1) if sec else ""):
        if r["pkg"].strip() in ("package", "---"):
            continue
        rows.append({"pkg": r["pkg"].strip(), "installed": r["inst"].strip(), "fixed": r["fixed"].strip(),
                     "severity": r["sev"].strip(),
                     "ids": [i.strip() for i in r["ids"].replace("...", "").split(",") if i.strip()]})
    return rows


def rerate(prev_rows: list[dict], findings: list[dict]) -> list[str]:
    """One line per earlier proposal whose rating moved or that is gone. An id
    match first, then the same package at the same installed version: the same
    advisory can come back under another id, and matching ids alone would read
    that as "no longer present", which is exactly backwards."""
    now: dict[str, dict] = {}
    for v in findings:
        for i in (v.get("aliases") or []) + [v.get("id")]:
            if i:
                now.setdefault(i, v)
    by_pkg = {((v.get("pkg") or "").lower(), str(v.get("installed"))): v for v in findings}
    out = []
    for row in prev_rows:
        hit = next((now[i] for i in row["ids"] if i in now), None) or by_pkg.get((row["pkg"].lower(), row["installed"]))
        label = f"`{row['pkg']}` {row['installed']} ({', '.join(row['ids'][:2])})"
        if hit is None:
            out.append(f"- {label}: **no longer present** in this scan; the evidence a deferral closes on")
            continue
        moved = []
        sev_now = hit.get("severity") or "-"
        if sev_now not in ("-", row["severity"]):
            moved.append(f"severity {row['severity']} -> **{sev_now}**")
        if row["fixed"] in ("-", "") and hit.get("fixed"):
            moved.append(f"a fix is now available ({hit['fixed']})")
        if moved:
            out.append(f"- {label}: " + "; ".join(moved))
    return out


# ------------------------------------------------------------------ the record

def history(path: Path) -> list[str]:
    if not path.is_file():
        return []
    _, _, tail = path.read_text(encoding="utf-8").partition("## Run history")
    return [ln for ln in tail.splitlines() if ln.startswith("- ")]


def write_record(path: Path, block: dict, per_image: dict, stops: list[dict], props: list[dict],
                 notes: list[str], runs: list[str], owner: str, sections: list[str] | None = None) -> None:
    L = [f"# Release {block['tag']}: supply-chain scan", "",
         "> Generated by `python -m intellirig.packs.supply_chain.release_scan`, run between build and push.",
         "> Do not edit by hand; re-run the scan.", "", render_block(block), "", "## Images", "",
         "| service | image | id | total | " + " | ".join(SEVERITIES) + " | fixable |",
         "|---|---|---|---|" + "---|" * len(SEVERITIES) + "---|"]
    for svc, d in per_image.items():
        sev = " | ".join(str(d["sev"].get(s, 0)) for s in SEVERITIES)
        L.append(f"| {svc} | `{d['ref']}` | `{d['id']}` | {d['total']} | {sev} | {d['fixable']} |")
    L += ["", "## Showstoppers", ""]
    if stops:
        L += ["| service | package | installed | fixed | id | why |", "|---|---|---|---|---|---|"]
        L += [f"| {v['image']} | {v['pkg']} | {v['installed']} | {v['fixed'] or '-'} | {v['id']} | {v['why']} |"
              for v in stops]
    else:
        L.append("None.")
    L += ["", "## Proposed deferrals", "",
          f"For the {owner} to approve, act on, or re-scope. Not acted on by the work that found them.", ""]
    if props:
        L += ["| package | installed | fixed | severity | ids | where | suggested |", "|---|---|---|---|---|---|---|"]
        for p in props:
            ids = sorted(set(p["ids"]))
            L.append(f"| {p['pkg']} | {p['installed']} | {p['fixed'] or '-'} | {p['severity']} | "
                     f"{', '.join(ids[:4])}{' ...' if len(ids) > 4 else ''} | "
                     f"{', '.join(sorted(p['where']))} | `blocked_by:{owner}` |")
    else:
        L.append("None.")
    L += sections or []
    if notes:
        L += ["", "## Notes", ""] + [f"- {n}" for n in notes]
    L += ["", "## Run history", ""] + runs + [""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L), encoding="utf-8")


# ----------------------------------------------------------------------- main

def baseline_map(raw: str | None, services: list[str]) -> dict[str, str | None]:
    if not raw:
        return dict.fromkeys(services)
    if "=" not in raw:
        return dict.fromkeys(services, raw)
    out: dict[str, str | None] = dict.fromkeys(services)
    for part in raw.split(","):
        k, _, v = part.partition("=")
        if k.strip() in out:
            out[k.strip()] = v.strip() or None
    return out


def scan(root: Path, cfg: dict, owner: str, tag: str, baseline: str | None = None,
         override: str | None = None, out: Path | None = None, now: str | None = None,
         scanner: Scanner | None = None, echo=print) -> tuple[str, Path]:
    """Run the scan and write the record. Returns (verdict, record path)."""
    sc = scanner or Scanner(root, cfg)
    images: dict = cfg["images"]
    exempt: dict = cfg["exempt"]
    scanned = [s for s in images if s not in exempt]
    notes = [f"`{s}` not scanned: {why}" for s, why in exempt.items()]
    bases = baseline_map(baseline, scanned)
    now = now or dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")

    not_scanned: list[str] = []
    if not scanned:
        not_scanned.append("no-images")
        notes.append("no images are configured in rig/supply-chain.json, so nothing was scanned")
    # A pin file that cannot name every scanner by digest is a scan that did not
    # happen. It is a configuration error, so it stops the release as NOT SCANNED.
    pin_problems = scanner_pins.check(sc.pins)
    tools = None
    if pin_problems:
        not_scanned.append("scanner-pins")
        notes += [f"scanner pin: {p}" for p in pin_problems]
    else:
        try:
            tools = scanner_pins.tools_line(list(SCANNERS), sc.pins)
        except scanner_pins.PinError as e:
            not_scanned.append("scanner-pins")
            notes.append(f"scanner pin: {e}")

    per_image, all_new, all_stops = {}, [], []
    native_lines: list[str] = []
    stale_props: list[dict] = []
    base_ids: set = set()
    missing_base = False
    blocking = tuple(cfg["blocking_fixable"])
    for svc in scanned:
        ref = images[svc].replace("{tag}", tag)
        iid = sc.image_id(ref)
        found = sc.image_findings(ref) if iid else None
        if found is None:
            echo(f"  scan {ref} ... NOT SCANNED")
            not_scanned.append(svc)
            continue
        new = [{**v, "image": svc} for v in found]
        base_tag, base = bases.get(svc), None
        if base_tag:
            bref = images[svc].replace("{tag}", base_tag)
            base = sc.image_findings(bref) if sc.ensure_local(bref) else None
        if base is None:
            missing_base = True
            notes.append(f"`{svc}`: no baseline image ({base_tag or 'none given'}); the fixable rule "
                         "alone applied, and a new CRITICAL could not be told apart")
        else:
            base_ids |= {v["id"] for v in base}
        stops = showstoppers(new, base, blocking)
        sev: dict[str, int] = {}
        for v in new:
            sev[v["severity"]] = sev.get(v["severity"], 0) + 1
        per_image[svc] = {"ref": ref, "id": iid, "total": len(new), "sev": sev,
                          "fixable": sum(1 for v in new if v["fixed"]), "critical": sev.get("CRITICAL", 0)}
        all_new += new
        all_stops += stops
        echo(f"  scan {ref} ... {len(new)} findings, {per_image[svc]['fixable']} fixable, "
             f"{len(stops)} showstopper(s)")
        if svc not in cfg["native"]["dockerfiles"]:
            continue
        files = sc.native_files(svc, ref)
        got = native.assess(root, cfg, svc, files) if files is not None else None
        if got is None:
            echo(f"  inventory {ref} ... NOT SCANNED")
            not_scanned.append(f"{svc}-native")
            notes.append(f"`{svc}`: the native-code inventory could not be taken (the Dockerfile, the base "
                         "image, the export or the declarations could not be read)")
            continue
        for f in got["undeclared"]:
            all_stops.append({"image": svc, "pkg": f, "installed": "-", "fixed": "", "id": "UNDECLARED",
                              "why": f"a native file no package manager installed, not declared in "
                                     f"{cfg['native']['declarations']}"})
        for p in got["pin_problems"]:
            all_stops.append({"image": svc, "pkg": p.split(":", 1)[0], "installed": "-", "fixed": "",
                              "id": "PIN-MISMATCH", "why": p.split(": ", 1)[-1]})
        for name in got["stale"]:
            stale_props.append({"pkg": name, "installed": "-", "fixed": "", "ids": ["STALE-DECLARATION"],
                                "where": {svc}, "severity": "-"})
        native_lines.append(f"- `{svc}`: {got['files']} unowned native file(s) beyond the base; "
                            f"{got['files'] - len(got['undeclared'])} declared, {len(got['undeclared'])} undeclared"
                            + "".join(f"\n  - **undeclared** `{f}`" for f in got["undeclared"])
                            + "".join(f"\n  - `{n}`: declared, and none of its paths is in the image" for n in got["stale"]))
        echo(f"  inventory {ref} ... {got['files']} unowned, {len(got['undeclared'])} undeclared")

    lock = sc.lockfile_findings() if "scanner-pins" not in not_scanned else None
    if lock is None:
        notes.append("the lockfile scan did not run: what the repository declares was NOT checked this release")
    decided: set = set()
    try:
        from intellirig import config as rig_config
        decided = intent.ceilinged(root, cfg["liveness"]["python_manifests"]) | \
            intent.deferred_words(root, rig_config.load(root)[1])
    except Exception as e:                                # intent is a refinement; without it, propose everything
        notes.append(f"recorded holds and open deferrals could not be read ({e.__class__.__name__}); "
                     "every finding was proposed")
    everything = all_new + (lock or [])
    props = proposed(everything, {v["id"] for v in all_stops}, None if missing_base else base_ids, decided)
    held = sorted({v["pkg"] for v in everything if v.get("pkg") and intent.norm(v["pkg"]) in decided})
    if held:
        notes.append(f"not proposed again, already decided by a manifest hold or an open deferral: {', '.join(held)}")
    props += stale_props

    sections: list[str] = []
    if native_lines:
        sections += ["", "## Native code no package manager installed", ""] + native_lines
    base_tags = sorted({t for t in bases.values() if t})
    prev = [r for t in base_tags for r in previous_proposals(root / cfg["records"] / f"release-{t}-scan.md")]
    if prev:
        moved = rerate(prev, everything)
        sections += ["", f"## Re-rated since {', '.join(base_tags)}", "",
                     f"The {len(prev)} proposal(s) of the baseline release, read against this scan.", ""]
        sections += moved or ["Nothing moved: every earlier proposal is present at the same rating."]

    verdict = "NOT_SCANNED" if not_scanned else "STOPPED" if all_stops else "PASS"
    reason = None
    if verdict != "PASS" and override:
        reason, verdict = override.replace("\n", " "), "OVERRIDDEN"
    if not_scanned:
        notes.insert(0, f"NOT SCANNED: {', '.join(not_scanned)}")

    block = {"scanned_at": now, "tag": tag, "verdict": verdict, "reason": reason,
             "baseline": ",".join(sorted({t for t in bases.values() if t})) or "none",
             "lockfiles": len(lock) if lock is not None else "not-run", "tools": tools,
             "findings": {s: (d["total"], d["fixable"], d["critical"]) for s, d in per_image.items()}}
    path = out or root / cfg["records"] / f"release-{tag}-scan.md"
    runs = history(path) + [f"- {now} {verdict}" + (f" ({reason})" if reason else "")
                            + (f", {len(all_stops)} showstopper(s)" if all_stops else "")]
    write_record(path, block, per_image, all_stops, props, notes, runs, owner, sections)

    echo(f"\n  verdict: {verdict}   record: {path.relative_to(root).as_posix() if path.is_relative_to(root) else path}")
    for v in all_stops:
        echo(f"  SHOWSTOPPER {v['image']}: {v['pkg']} {v['installed']} -> {v['fixed'] or '(no fix)'}  "
             f"{v['id']}  [{v['why']}]")
    echo(f"  proposed deferrals: {len(props)} (for the {owner}; not acted on by this work)")
    return verdict, path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True, help="the release being shipped, e.g. 2.4.0")
    ap.add_argument("--baseline", help="live tag(s): '2.3.1' or 'api=2.3.1,web=2.3.0'")
    ap.add_argument("--allow-showstopper", metavar="REASON",
                    help="proceed past STOPPED / NOT SCANNED; the record says OVERRIDDEN with the reason")
    ap.add_argument("--report-only", action="store_true", help="write the record, always exit 0")
    ap.add_argument("--out", help="record path (default <records>/release-<tag>-scan.md)")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if not TAG_RX.match(args.tag):
        print(f"release scan: '{args.tag}' is not a tag")
        return 3
    try:
        from intellirig import config as rig_config
        root, cfg = sc_settings.load()
        owner = rig_config.load(root)[1]["owner_role"]
    except Exception as e:
        print(f"release scan: {e}")
        return 3
    verdict, _ = scan(root, cfg, owner, args.tag, args.baseline, args.allow_showstopper,
                      Path(args.out) if args.out else None)
    if args.report_only:
        return 0
    return {"PASS": 0, "OVERRIDDEN": 0, "STOPPED": 2, "NOT_SCANNED": 3}[verdict]


if __name__ == "__main__":
    sys.exit(main())
