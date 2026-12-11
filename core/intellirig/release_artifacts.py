# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Does the release carry the artifacts its checks leave? A level-2 run (H-17, decision 9).

A check that leaves no artifact cannot be told from one that was skipped. At a
release, the release's change-log entry (the one this commit adds) names the
unit's plan and audit, and this run reads them:

  * the scan record    with the supply-chain pack and images to scan: a release
                       scan record (`release-<tag>-scan.md`) for a tag the
                       entry names, whose verdict is PASS, or OVERRIDDEN with
                       its reason
  * the tools table    the audit's "Tools used" table, where a tool marked
                       unavailable reads `proceed (<owner>): <reason>`, because
                       an unavailable tool halts the work unless the owner ruled
  * a probe row        when the commit changes agent settings, rig.config.json,
                       an image file (Dockerfile*) or a dependency manifest:
                       a `probe` row in the plan's acceptance table or the
                       runbook's, which checks the change took effect
  * parallel paths     when the commit adds or moves a shared helper (a path
                       config `release.shared_helpers` lists): a row in the
                       audit's "Parallel paths" table
  * the docs sweep     for an entry dated on or after `release.docs_sweep_from`
                       (H-20, Amendment 1): the audit's "Documentation sweep"
                       section, recorded every unit, also when no document
                       needed a change: a row per document read (`current`,
                       `updated` or `deferred D-<id>`) and a `Result:` line that
                       agrees with them; every `living` document the change
                       touches, and every document `release.docs_describe` maps
                       to a file it touches, listed. The scorecard's `docs_swept`
                       is judged by the same function

    python -m intellirig.release_artifacts          # exit 1, naming each missing artifact
"""
from __future__ import annotations

import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

from . import changelog, config as rig_config, separation

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-l2"],
    "reads": ["change-log", "plans", "audits", "supply-chain-records", "config", "doc-catalog"],
    "summary": "a release carries its artifacts: the scan record, the audit's tools table, a probe row, a parallel-paths "
               "row, the documentation sweep",
}

SETTINGS_GLOBS = (".claude/settings*.json", ".codex/*", ".cursor/*", ".gemini/settings*.json", "rig.config.json")
ROW = re.compile(r"^\s*\|(.+)\|\s*$")


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else ""


def release_entries(root: Path, cfg: dict) -> list[dict]:
    """The change-log entries this commit adds: the staged log's, less HEAD's."""
    rel = cfg["paths"]["change_log"]
    before = {e["text"].split("\n", 1)[0] for e in changelog.entries(_git(root, "show", f"HEAD:{rel}"))}
    return [e for e in changelog.entries(_git(root, "show", f":{rel}")) if e["text"].split("\n", 1)[0] not in before]


def token(entry: dict, name: str) -> str | None:
    m = re.search(rf"(?:^|[\s\[]){name}:([^\s\]]+)", entry["text"])
    return m.group(1) if m else None


def section(text: str, title: str) -> str | None:
    """The body under a `##` or `###` heading named `title`, to the next heading of that level or higher."""
    m = re.search(rf"^(#{{2,3}})\s+{re.escape(title)}\b.*$", text, re.M | re.I)
    if not m:
        return None
    level = len(m.group(1))
    rest = text[m.end():]
    end = re.search(rf"^#{{1,{level}}}\s", rest, re.M)
    return rest[:end.start()] if end else rest


def rows(body: str) -> list[list[str]]:
    """The data rows of the first table in `body`: the header and its rule are not rows."""
    out, seen_rule = [], False
    for line in body.splitlines():
        m = ROW.match(line)
        if not m:
            if seen_rule and out:
                break
            continue
        cells = [c.strip() for c in m.group(1).split("|")]
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            seen_rule = True
            continue
        if seen_rule:
            out.append(cells)
    return out


def staged(root: Path) -> list[tuple[str, str]]:
    """(status, path) of each staged change; a rename gives its new path."""
    out = []
    for line in _git(root, "diff", "--cached", "--name-status", "-M").splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            out.append((parts[0][:1], parts[-1]))
    return out


def scan_problems(root: Path, cfg: dict, entry: dict) -> list[str]:
    if "supply-chain" not in cfg.get("packs", []):
        return []
    from .packs.supply_chain import release_scan, settings as sc_settings
    try:
        _, sc = sc_settings.load(root)
    except Exception as e:                          # a pack that cannot read its settings checks nothing
        return [f"the supply-chain settings cannot be read: {e}"]
    if not sc.get("images"):
        return []                                    # no image ships, so none is scanned
    folder = root / sc["records"]
    records = {}
    for p in sorted(folder.glob("release-*-scan.md")) if folder.is_dir() else []:
        block = release_scan.parse_block(p.read_text(encoding="utf-8", errors="replace"))
        if block and block.get("tag"):
            records[block["tag"]] = (p, block)
    if not records:
        return [f"no release scan record under {sc['records']}/: run the release scan against the images this "
                "release ships (`python -m intellirig.packs.supply_chain.release_scan --tag <tag>`)"]
    said = entry["title"] + "\n" + entry["text"]
    named = [t for t in records if re.search(rf"(?<![\w.]){re.escape(t)}(?![\w.])", said)]
    if not named:
        return [f"no release scan record names a tag this release's entry names (scanned: {', '.join(sorted(records))}). "
                "Scan this release's images, and name its tag in the entry"]
    out = []
    for t in named:
        p, block = records[t]
        verdict = block.get("verdict", "")
        if verdict == "OVERRIDDEN" and block.get("reason") not in (None, "", "None"):
            continue
        if verdict != "PASS":
            out.append(f"{p.relative_to(root).as_posix()}: the scan of {t} is {verdict or 'without a verdict'}, "
                       "not PASS, and no override with a reason is recorded")
    return out


def tools_problems(audit_text: str, audit_rel: str, owner: str) -> list[str]:
    body = section(audit_text, "Tools used")
    table = rows(body) if body is not None else []
    if not table:
        return [f"{audit_rel} has no \"Tools used\" table: list every tool the audit relied on and its status"]
    out = []
    for cells in table:
        if any("unavailable" in c.lower() for c in cells[1:2]) and not any(
                re.search(rf"proceed \({re.escape(owner)}\):\s*\S", c, re.I) for c in cells):
            out.append(f"{audit_rel}: the tool `{cells[0]}` was unavailable, and its row does not read "
                       f"`proceed ({owner}): <reason>`. An unavailable tool halts the work unless the {owner} rules")
    return out


def probe_problems(root: Path, cfg: dict, changed: list[str], plan_text: str, entry: dict) -> list[str]:
    touched = [p for p in changed if any(fnmatch.fnmatch(p, g) for g in SETTINGS_GLOBS)
               or Path(p).name.startswith("Dockerfile") or separation.is_requirement_file(Path(p).name)]
    if not touched:
        return []
    texts = [plan_text]
    runbook = token(entry, "runbook")
    if runbook and runbook != "waived" and (root / runbook).is_file():
        texts.append((root / runbook).read_text(encoding="utf-8", errors="replace"))
    for text in texts:
        for body in (section(text, "Acceptance") or "", section(text, "Release runbook") or "",
                     section(text, "Checks after release") or ""):
            for cells in rows(body):
                if len(cells) > 1 and (cells[1].lower() == "probe" or re.fullmatch(r"P\d+", cells[0])):
                    return []
    return [f"this release changes {', '.join(touched[:4])}, and neither the plan nor the runbook has a probe row "
            "that checks the change took effect"]


def parallel_problems(cfg: dict, changes: list[tuple[str, str]], audit_text: str, audit_rel: str) -> list[str]:
    helpers = cfg["release"].get("shared_helpers") or []
    moved = sorted(p for s, p in changes if s in ("A", "R") and any(fnmatch.fnmatch(p, g) for g in helpers))
    if not moved:
        return []
    body = section(audit_text, "Parallel paths")
    if body is None or not rows(body):
        return [f"this release adds or moves the shared helper {', '.join(moved)}, and {audit_rel} has no row in its "
                "\"Parallel paths\" table: list every caller and each caller's sibling side effects"]
    return []


SWEEP = "Documentation sweep"
SWEEP_RESULTS = ("current", "updated", "deferred")
NONE_NEEDED = "no document needed a change"


def sweep_due(cfg: dict, entry: dict) -> bool:
    """Is this entry's audit owed a documentation sweep (H-20, Amendment 1, item 7)?"""
    since = cfg["release"].get("docs_sweep_from")
    return bool(since) and entry.get("date", "") >= since


def living(catalog: dict | None) -> set[str]:
    """The documents a catalogue classes `living`."""
    return {c["path"] for c in (catalog or {}).get("cards", []) if c.get("class") == "living"}


def described(cfg: dict, changed: list[str]) -> list[tuple[str, str]]:
    """(document, changed file) for each document `release.docs_describe` maps to a file this change touches."""
    out = []
    for doc, globs in sorted((cfg["release"].get("docs_describe") or {}).items()):
        hit = next((p for p in changed for g in globs if fnmatch.fnmatch(p, g)), None)
        if hit and hit != doc:
            out.append((doc, hit))
    return out


def sweep_problems(audit_text: str, audit_rel: str, cfg: dict, changed: list[str],
                   catalog: dict | None) -> list[str]:
    """What the audit's documentation sweep lacks. One function for the release check and the scorecard's
    `docs_swept`, so the two never disagree. A sweep is recorded every unit, also when nothing changed."""
    body = section(audit_text, SWEEP)
    if body is None:
        return [f"{audit_rel} has no \"{SWEEP}\" section: read each living document the change touches or describes, "
                f"and record each one read (`current`, `updated` or `deferred D-<id>`) and a `Result:` line, also "
                f"when {NONE_NEEDED}"]
    table = rows(body)
    if not table:
        return [f"{audit_rel}: the \"{SWEEP}\" table has no row. A sweep that read nothing is not a sweep: list each "
                f"document read"]
    out, listed, counts = [], set(), {r: 0 for r in SWEEP_RESULTS}
    for cells in table:
        doc = cells[0].strip("` ")
        result = (cells[1] if len(cells) > 1 else "").strip("` ")
        listed.add(doc)
        kind = result.split()[0].lower() if result else ""
        if kind not in SWEEP_RESULTS:
            out.append(f"{audit_rel}: the sweep row for `{doc}` reads {result!r}; its result is `current`, "
                       f"`updated` or `deferred D-<id>`")
            continue
        counts[kind] += 1
        if kind == "deferred" and not re.search(r"\bD-[A-Za-z0-9-]+-\d+\b", result):
            out.append(f"{audit_rel}: the sweep row for `{doc}` is deferred and names no deferral id")
    m = re.search(r"^\s*Result:\s*(.+?)\s*$", body, re.M)
    if not m:
        out.append(f"{audit_rel}: the \"{SWEEP}\" section has no `Result:` line (`Result: {NONE_NEEDED}`, or "
                   f"`Result: <n> updated, <m> deferred`)")
    else:
        said = m.group(1).rstrip(".").lower()
        nothing = counts["updated"] == 0 and counts["deferred"] == 0
        if said == NONE_NEEDED:
            if not nothing:
                out.append(f"{audit_rel}: `Result: {NONE_NEEDED}` beside {counts['updated']} updated and "
                           f"{counts['deferred']} deferred row(s)")
        else:
            n = re.fullmatch(r"(\d+) updated, (\d+) deferred", said)
            if not n or (int(n.group(1)), int(n.group(2))) != (counts["updated"], counts["deferred"]):
                out.append(f"{audit_rel}: `Result: {m.group(1)}` does not match the rows ({counts['updated']} "
                           f"updated, {counts['deferred']} deferred)")
    for doc in sorted(p for p in changed if p in living(catalog) and p not in listed):
        out.append(f"{audit_rel}: the change touches the living document `{doc}`, and the sweep does not list it")
    for doc, hit in described(cfg, changed):
        if doc not in listed:
            out.append(f"{audit_rel}: `{doc}` describes `{hit}`, which this change touches (release.docs_describe), "
                       f"and the sweep does not list it")
    return out


def _catalog(root: Path, cfg: dict) -> dict | None:
    path = root / cfg["paths"]["doc_catalog"]
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
    except (OSError, ValueError):
        return None


def problems(root: Path, cfg: dict) -> list[str]:
    entries = release_entries(root, cfg)
    if not entries:
        return []                                    # not a release by its log: nothing to carry
    entry = entries[0]
    owner = cfg["owner_role"]
    changes = staged(root)
    out = scan_problems(root, cfg, entry)
    audit_rel = token(entry, "audit")
    audit_text = ""
    if audit_rel and audit_rel != "waived":
        path = root / audit_rel
        if not path.is_file():
            out.append(f"the entry cites the audit {audit_rel}, which does not exist")
        else:
            audit_text = path.read_text(encoding="utf-8", errors="replace")
            out += tools_problems(audit_text, audit_rel, owner)
    elif not audit_rel:
        out.append("the release's entry cites no audit: name the unit's audit record with `audit:<path>`")
    plan_rel = token(entry, "plan")
    plan_text = (root / plan_rel).read_text(encoding="utf-8", errors="replace") \
        if plan_rel and (root / plan_rel).is_file() else ""
    out += probe_problems(root, cfg, [p for _, p in changes], plan_text, entry)
    if audit_text:
        out += parallel_problems(cfg, changes, audit_text, audit_rel)
        if sweep_due(cfg, entry):
            out += sweep_problems(audit_text, audit_rel, cfg, [p for _, p in changes], _catalog(root, cfg))
    return out


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"release artifacts: {e}")
        return 1
    found = problems(root, cfg)
    if not found:
        print("release artifacts: every artifact is on record")
        return 0
    print(f"release artifacts: {len(found)} missing")
    for p in found:                                  # the reason on the last line, as every gate prints it
        print(f"release artifacts: {p}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
