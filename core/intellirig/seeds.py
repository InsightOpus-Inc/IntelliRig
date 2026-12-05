# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Seeds: what IntelliRig offers a project, imported whole into `rig/seeds/<source>/` and never edited there.

A seed is a rule, a template, the constitution draft or a guard entry, dedicated to the public domain under
CC0 1.0 (Article 10). A project imports the groups it chooses into `rig/seeds/<source>/`, a byte-for-byte copy
of one version with its LICENSE and seed.json, locked in rig.config.json by version and tree hash:

    "seeds": [{"source": "intellirig", "version": "0.12.0", "sha256": "<tree hash>",
               "include": ["rules/practice", "rules/craft", "templates", "guard"], "stack": ["python"],
               "new": "review"}]

What the project grows from a seed stays in its own files: an overlay of a seed rule (`rig/rules/<slug>.md`,
`extends: intellirig/<slug>@<version>`), its own rules, its own guard entries (`rig/guard-rules.json`), and
its choices (`rig/seed-choices.json`): which seeds are proposed, declined, changed or held.

    rig seeds list                         every seed by state
    rig seeds show <slug>                  one rule: its state, the seed's text, the overlay, its strikes
    rig seeds review [--list | --accept-all | --accept <slug>... | --decline <slug>... --reason "..."]
    rig seeds accept <slug>...             put proposed or declined seeds in force
    rig seeds decline <slug>... --reason "..."
    rig seeds import [--include <groups>] [--stack <tags>] [--propose]
    rig seeds update [intellirig] [--to <version>] [--dry-run]
    rig seeds choose --include <groups> [--dry-run]
    rig seeds remove intellirig
    rig seeds detach <slug>                 keep a seed rule as the project's own
    rig seeds adopt <local slug> <seed slug>
    rig seeds rename-local <slug> <new slug>
    rig seeds --check                      the commit gate: every imported file is what its lock says

Guard entries are named `guard:<id>`. Groups: rules/practice, rules/craft, templates, guard.
"""
from __future__ import annotations

import argparse
import copy
import difflib
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import __version__, config as rig_config, rules as rig_rules, shipped

RIG = {
    "scope": "harness", "block": "memory", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["config", "rules", "seeds"], "writes": ["config", "rules", "seeds"],
    "summary": "imports seeds into rig/seeds/ and keeps them as published; the project's choices about them; --check is a commit gate",
}

SOURCE = "intellirig"
GROUPS = ("rules/practice", "rules/craft", "templates", "guard")
ALWAYS = ("LICENSE", "seed.json", "README.md")           # every import carries its license and what it is
REPORT = "rig/reports/seed-update.md"
RESEMBLES = 0.45                                           # a likely repeat, put to the owner (decision 14)
NEW_STATES = ("review", "accept")


class SeedError(Exception):
    pass


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def who(root: Path) -> str:
    r = subprocess.run(["git", "-C", str(root), "config", "user.name"], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    m = subprocess.run(["git", "-C", str(root), "config", "user.email"], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    name, mail = r.stdout.strip(), m.stdout.strip()
    return f"{name} <{mail}>" if name and mail else name or mail or "unknown"


# ------------------------------------------------------------------ the published seeds and the copy

def published() -> Path:
    """The seeds the running package carries."""
    return shipped.path("seeds")


def version_of(folder: Path) -> str:
    try:
        return str(json.loads((folder / "seed.json").read_text(encoding="utf-8"))["version"])
    except (OSError, ValueError, KeyError) as e:
        raise SeedError(f"{folder / 'seed.json'} does not say its version ({e})") from e


def _norm(data: bytes) -> bytes:
    """A text file's bytes with LF endings, so a checkout that converts line endings is the same copy."""
    return data.replace(b"\r\n", b"\n")


def tree_hash(folder: Path) -> str:
    """One hash over every file under the folder, path and content."""
    return hash_of({p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()})


def hash_of(files: dict[str, bytes]) -> str:
    """tree_hash of a copy given as {path in the folder: bytes}, before it is written."""
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(_norm(files[rel])).hexdigest().encode() + b"\n")
    return h.hexdigest()


def _applies(text: str, stack: list[str]) -> bool:
    meta = rig_rules.parse(text, "<seed>")[0]
    tags = {str(t).lower() for t in meta.get("applies_to") or []}
    return not tags or bool(tags & {str(s).lower() for s in stack})


def selected(src: Path, include: list[str], stack: list[str]) -> dict[str, bytes]:
    """{path in the copy: bytes} of what a lock of these groups and this stack imports from `src`."""
    out = {rel: (src / rel).read_bytes() for rel in ALWAYS if (src / rel).is_file()}
    for group in include:
        if group not in GROUPS:
            raise SeedError(f"no seed group named {group!r}; the groups are {', '.join(GROUPS)}")
        if group == "guard":
            if (src / "guard" / "rules.json").is_file():
                out["guard/rules.json"] = (src / "guard" / "rules.json").read_bytes()
            continue
        for p in sorted((src / group).rglob("*")) if (src / group).is_dir() else []:
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            rel = p.relative_to(src).as_posix()
            if group == "rules/craft" and p.suffix == ".md" and p.name.lower() != "readme.md" \
                    and not _applies(p.read_text(encoding="utf-8"), stack):
                continue
            out[rel] = p.read_bytes()
    return out


def folder_of(root: Path, source: str = SOURCE) -> Path:
    return root / rig_config.SEEDS_DIR / source


# ------------------------------------------------------------------ the lock, in rig.config.json

def read_config(root: Path) -> dict:
    return json.loads((root / rig_config.CONFIG_NAME).read_text(encoding="utf-8"))


def write_config(root: Path, raw: dict) -> None:
    path = root / rig_config.CONFIG_NAME
    crlf = b"\r\n" in path.read_bytes()
    path.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8", newline="\r\n" if crlf else "\n")


def lock_of(raw: dict, source: str = SOURCE) -> dict | None:
    return next((s for s in raw.get("seeds") or [] if isinstance(s, dict) and s.get("source") == source), None)


def set_lock(raw: dict, entry: dict | None, source: str = SOURCE) -> None:
    rest = [s for s in raw.get("seeds") or [] if not (isinstance(s, dict) and s.get("source") == source)]
    raw["seeds"] = rest + ([entry] if entry else [])


# ------------------------------------------------------------------ the project's choices

EMPTY = {"proposed": {}, "declined": {}, "changed": {}, "held": {}, "accepted": {}}


def load_choices(root: Path) -> dict:
    out = copy.deepcopy(EMPTY)
    path = root / rig_config.SEED_CHOICES
    if path.is_file():
        doc = json.loads(path.read_text(encoding="utf-8"))
        for k in out:
            out[k] = dict(doc.get(k) or {})
    return out


def choices_text(c: dict) -> str:
    doc = {"_about": "The project's choices about its seeds (rig seeds). A proposed or declined seed is shown, never "
                     "applied; a held guard entry stays at the version the owner kept. Written by rig seeds; a change "
                     "is the owner's commit."}
    doc.update({k: dict(sorted(c.get(k, {}).items())) for k in EMPTY})
    return json.dumps(doc, indent=2) + "\n"


def save_choices(root: Path, c: dict) -> None:
    path = root / rig_config.SEED_CHOICES
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(choices_text(c), encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ what a folder holds

def rules_in(files: dict[str, bytes]) -> dict[str, tuple[str, dict, str]]:
    """{slug: (path, metadata, text)} of the rule files among a copy's files."""
    out = {}
    for rel, data in files.items():
        if rel.startswith("rules/") and rel.endswith(".md") and not rel.lower().endswith("readme.md"):
            text = _norm(data).decode("utf-8")
            out[rel.rsplit("/", 1)[-1][:-3]] = (rel, rig_rules.parse(text, rel)[0], text)
    return out


def guard_in(files: dict[str, bytes]) -> dict[str, dict]:
    data = files.get("guard/rules.json")
    return dict(json.loads(_norm(data).decode("utf-8")).get("rules") or {}) if data else {}


def current_files(folder: Path) -> dict[str, bytes]:
    """The copy as it is, less the held guard entries (they are written by the update, not published)."""
    if not folder.is_dir():
        return {}
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in sorted(folder.rglob("*"))
            if p.is_file() and not p.relative_to(folder).as_posix().startswith("guard/held/")}


def own_rules(root: Path, cfg: dict) -> dict[str, dict]:
    """The project's rules and overlays: {slug: rule} from its own folder alone."""
    got = rig_rules.resolve(rig_rules.read(rig_rules.Folder(Path(cfg["paths"]["rules"]), base=root)), tolerant=True)
    return got.rules


def overlays(root: Path, cfg: dict) -> dict[str, Path]:
    """{seed slug: the project's overlay file}."""
    out = {}
    for where, _, text in rig_rules.read(rig_rules.Folder(Path(cfg["paths"]["rules"]), base=root)):
        try:
            meta = rig_rules.parse(text, where)[0]
        except rig_rules.RuleError:
            continue
        if meta.get("extends"):
            out[where.rsplit("/", 1)[-1][:-3]] = root / where
    return out


# ------------------------------------------------------------------ resemblance (decision 14, D-H-4-8)

_STOP = set("""a an the and or of to in on for with by is are be it its this that as at from not no do does if then
when what which who should must never always each every any all one more most than into over under before after
can may will would your their there here so such only also very just been being was were has have had rule
rules project""".split())
_SUFFIXES = ("ations", "ation", "ments", "ment", "ingly", "ings", "ing", "edly", "ies", "ied", "ed", "es", "ers",
             "er", "ly", "s")


def stem(word: str) -> str:
    for s in _SUFFIXES:
        if word.endswith(s) and len(word) - len(s) >= 4:
            return word[: -len(s)] + ("y" if s in ("ies", "ied") else "")
    return word


def terms(text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for w in re.findall(r"[a-z][a-z0-9-]+", text.lower()):
        for part in w.split("-"):
            if len(part) > 2 and part not in _STOP:
                out[stem(part)] = out.get(stem(part), 0) + 1
    return out


def profile(meta: dict, body: str) -> dict[str, float]:
    """A rule as weighted stems: what triggers it counts most, then what it says it is, then how it is
    enforced, then its prose."""
    vec: dict[str, float] = {}
    trig = " ".join(str(t) for t in (meta.get("trigger") or [] if isinstance(meta.get("trigger"), list)
                                     else [meta.get("trigger") or ""]))
    enf = str((meta.get("enforcement") or {}).get("ref") or "")
    enf = "" if enf.strip().lower().startswith("prose") else enf          # "prose" names no mechanism to share
    for text, weight in ((trig, 3.0), (str(meta.get("description") or ""), 2.0), (enf, 1.5), (body, 0.5)):
        for t, n in terms(text).items():
            vec[t] = vec.get(t, 0) + weight * n
    return vec


def similarity(a: dict[str, float], b: dict[str, float]) -> float:
    dot = sum(v * b.get(t, 0) for t, v in a.items())
    na, nb = math.sqrt(sum(v * v for v in a.values())), math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


def nearest(seed_meta: dict, seed_body: str, mine: dict[str, dict], n: int = 3) -> list[tuple[str, float]]:
    """The project's rules nearest a seed rule, by meaning as well as words: stems of what triggers each, what
    it says it is, how it is enforced and its prose; an identical enforcement reference counts for more."""
    me = profile(seed_meta, seed_body)
    ref = str((seed_meta.get("enforcement") or {}).get("ref") or "").strip()
    scored = []
    for slug, r in mine.items():
        if r["source"] != "own":
            continue
        s = similarity(me, profile(r["meta"], r["body"]))
        if ref and ref == str((r["meta"].get("enforcement") or {}).get("ref") or "").strip() \
                and not ref.lower().startswith("prose"):
            s = min(1.0, s + 0.25)
        scored.append((slug, round(s, 3)))
    return sorted(scored, key=lambda x: (-x[1], x[0]))[:n]


def resemblance_report(root: Path, cfg: dict, added: dict[str, tuple[str, dict, str]]) -> list[tuple[str, str, float]]:
    """Write rig/reports/seed-update.md (local, never committed): each added seed rule with the project's three
    nearest rules. Returns the likely repeats, (seed, project rule, score)."""
    mine = own_rules(root, cfg)
    lines = ["# Seeds this update adds, and the project's rules nearest each", "",
             "Written by `rig seeds update`; local, not committed. A score is how much two rules share in what "
             "triggers them, what they say, how they are enforced and their prose, with words reduced to their "
             f"stems. A pair at {RESEMBLES} or more is marked LIKELY REPEAT.", "",
             "The agent reads each new seed against the project's rules for meaning, not words, and puts every "
             "likely repeat to the owner with three choices:", "",
             "- keep both, linked (the project's rule gains `relates: [{to: <seed>, kind: see-also}]`)",
             "- adopt the seed: `rig seeds adopt <project rule> <seed>`",
             "- decline the seed: `rig seeds decline <seed> --reason \"...\"`", "",
             "Nothing changes until the owner chooses.", ""]
    likely = []
    for slug, (rel, meta, text) in sorted(added.items()):
        body = rig_rules.parse(text, rel)[1]
        near = nearest(meta, body, mine)
        lines += [f"## {slug}", "", f"{meta.get('description', '')}", ""]
        for other, score in near:
            mark = " LIKELY REPEAT" if score >= RESEMBLES else ""
            lines.append(f"- {other}: {score}{mark}")
            if mark:
                likely.append((slug, other, score))
        lines += ["" if near else "- the project has no rules of its own yet", ""]
    out = root / REPORT
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return likely


# ------------------------------------------------------------------ planning an import, an update or a choice

def plan(root: Path, cfg: dict, include: list[str], stack: list[str], src: Path | None = None,
         source: str = SOURCE, choosing: bool = False) -> dict:
    """What bringing the copy to `src`'s version with these groups would do, without doing it."""
    src = src or published()
    folder = folder_of(root, source)
    raw = read_config(root)
    lock = lock_of(raw, source)
    old_version = (lock or {}).get("version")
    new_version = version_of(src)
    before, after = current_files(folder), selected(src, include, stack)
    old_rules, new_rules = rules_in(before), rules_in(after)
    old_guard, new_guard = guard_in(before), guard_in(after)
    choices = load_choices(root)
    mine, laid = own_rules(root, cfg), overlays(root, cfg)
    out_of_force = set(choices["proposed"]) | set(choices["declined"])
    u = {"source": source, "folder": folder, "from": old_version, "to": new_version, "include": include, "stack": stack,
         "files": after, "added": sorted(set(after) - set(before)), "removed": sorted(set(before) - set(after)),
         "changed": sorted(r for r in set(before) & set(after) if _norm(before[r]) != _norm(after[r])),
         "new_rules": {s: v for s, v in new_rules.items() if s not in old_rules},
         "gone_rules": sorted(set(old_rules) - set(new_rules)),
         "changed_rules": sorted(s for s in set(old_rules) & set(new_rules) if old_rules[s][2] != new_rules[s][2]),
         "new_guard": sorted(set(new_guard) - set(old_guard)),
         "changed_guard": sorted(i for i in set(old_guard) & set(new_guard) if old_guard[i] != new_guard[i]),
         "gone_guard": sorted(set(old_guard) - set(new_guard)),
         "old_guard": old_guard, "stops": [], "notes": [], "likely": []}
    # Decision 8: a new seed rule with a project rule's name stops until the owner adopts it or renames theirs.
    for slug in sorted(u["new_rules"]):
        if slug in mine and mine[slug]["source"] == "own" and slug not in choices["declined"]:
            u["stops"].append(f"the seed rule {slug} has the name of the project's rule {mine[slug]['files'][0]}: "
                              f"adopt the seed (rig seeds adopt {slug} {slug}) or rename yours "
                              f"(rig seeds rename-local {slug} <new name>)")
    # Overlays: one whose seed rule leaves would no longer load, unless the rule was declined (kept as history).
    for slug in u["gone_rules"]:
        if slug in laid and slug not in choices["declined"]:
            why = "leaves with a group you are dropping" if choosing else "is removed in this version"
            u["stops"].append(f"the seed rule {slug} {why}, and the project's overlay {laid[slug].relative_to(root).as_posix()} "
                              f"depends on it: detach it (rig seeds detach {slug}) or decline it first")
    for slug in u["changed_rules"]:
        if slug in laid:
            ov = rig_rules.parse(laid[slug].read_text(encoding="utf-8"), str(laid[slug]))[0]
            old_m, new_m = old_rules[slug][1], new_rules[slug][1]
            clash = sorted(k for k in ov if k != "extends" and old_m.get(k) != new_m.get(k))
            if clash:
                u["notes"].append(f"{slug}: the seed changed {', '.join(clash)}, which the project's overlay also sets; "
                                  "read both (rig seeds show " + slug + ")")
    u["out_of_force"] = out_of_force
    return u


def render(u: dict, dry: bool) -> str:
    out = [f"seeds {u['source']}: {u['from'] or 'none'} -> {u['to']}; groups {', '.join(u['include']) or 'none'}"
           + (f"; stack {', '.join(u['stack'])}" if u["stack"] else "")]
    for label, key in (("added", "added"), ("changed", "changed"), ("removed", "removed")):
        if u[key]:
            out += [f"  {label}: {len(u[key])}"] + [f"    {r}" for r in u[key]]
    if u["new_rules"]:
        out.append(f"  new rules: {', '.join(sorted(u['new_rules']))}")
    if u["changed_guard"]:
        out.append(f"  guard entries changed (held at the earlier version until accepted): {', '.join(u['changed_guard'])}")
    out += [f"  note: {n}" for n in u["notes"]]
    out += [f"  likely repeat: the seed {s} and the project's rule {o} ({sc}); see {REPORT}" for s, o, sc in u["likely"]]
    out += [f"  STOP: {s}" for s in u["stops"]]
    if dry:
        out.append("dry run: nothing written")
    return "\n".join(out)


def apply_plan(root: Path, u: dict, new_state: str, initial: bool = False) -> None:
    """Write the copy, the held guard entries, the choices and the lock. New seeds arrive proposed unless the
    setting (or the first import) puts them in force."""
    if u["stops"]:
        raise SeedError("stopped:\n  " + "\n  ".join(u["stops"]))
    folder, choices = u["folder"], load_choices(root)
    old_files = current_files(folder)
    for rel in u["removed"]:
        (folder / rel).unlink()
    for rel, data in u["files"].items():
        dst = folder / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.is_file() or dst.read_bytes() != data:
            dst.write_bytes(data)
    _prune(folder)
    if not initial:
        propose = new_state != "accept"
        for slug in u["new_rules"]:
            if propose and slug not in choices["declined"]:
                choices["proposed"][slug] = {"since": u["to"]}
        for gid in u["new_guard"]:
            if propose and f"guard:{gid}" not in choices["declined"]:
                choices["proposed"][f"guard:{gid}"] = {"since": u["to"]}
        for slug in u["changed_rules"]:
            if slug not in u["out_of_force"]:
                choices["changed"][slug] = {"from": u["from"], "to": u["to"]}
        for gid in u["changed_guard"]:
            key = f"guard:{gid}"
            if key in choices["proposed"] or key in choices["declined"]:
                continue
            held = choices["held"].get(key)
            keep = held["keep"] if held else u["from"]
            if not held:
                copy_path = folder / "guard" / "held" / f"{gid}@{keep}.json"
                copy_path.parent.mkdir(parents=True, exist_ok=True)
                copy_path.write_text(json.dumps(u["old_guard"][gid], indent=1) + "\n", encoding="utf-8", newline="\n")
            choices["held"][key] = {"keep": keep, "offered": u["to"]}
    gone = set(u["gone_rules"]) | {f"guard:{g}" for g in u["gone_guard"]}
    if not initial and u["to"] != u["from"]:
        # A held entry, declined or waiting, is offered again at the newest version (decision 17); one the new
        # version puts back as the owner kept it is held no longer.
        now = guard_in(current_files(folder))
        for key in [k for k in choices["held"] if k not in gone and k.removeprefix("guard:") in now]:
            h = choices["held"][key]
            kept = folder / "guard" / "held" / f"{key.removeprefix('guard:')}@{h.get('keep')}.json"
            was = json.loads(kept.read_text(encoding="utf-8")) if kept.is_file() else None
            if was == now[key.removeprefix("guard:")]:
                _drop_held(folder, key, choices["held"].pop(key))
            else:
                h["offered"] = u["to"]
                h.pop("declined", None)
    for part in ("proposed", "changed", "held"):
        for k in [k for k in choices[part] if k in gone]:
            if part == "held":
                _drop_held(folder, k, choices[part][k])
            del choices[part][k]
    save_choices(root, choices)
    raw = read_config(root)
    lock = dict(lock_of(raw, u["source"]) or {"source": u["source"]})
    lock.update({"version": u["to"], "include": list(u["include"]), "stack": list(u["stack"]), "sha256": tree_hash(folder)})
    lock.setdefault("new", "review")
    set_lock(raw, lock, u["source"])
    write_config(root, raw)
    del old_files


def _prune(folder: Path) -> None:
    for d in sorted((p for p in folder.rglob("*") if p.is_dir()), key=lambda p: -len(p.parts)):
        if not any(d.iterdir()):
            d.rmdir()


def _drop_held(folder: Path, key: str, held: dict) -> None:
    p = folder / "guard" / "held" / f"{key.removeprefix('guard:')}@{held.get('keep')}.json"
    if p.is_file():
        p.unlink()
    _prune(folder)


def relock(root: Path, source: str = SOURCE) -> None:
    raw = read_config(root)
    lock = lock_of(raw, source)
    if lock and not lock.get("dev"):
        lock["sha256"] = tree_hash(folder_of(root, source))
        write_config(root, raw)


# ------------------------------------------------------------------ the commit gate

def check(root: Path, cfg: dict) -> list[str]:
    """Every imported copy is what its lock says; nothing under rig/seeds/ is unaccounted for; the choices name
    seeds that exist."""
    out = []
    base = root / rig_config.SEEDS_DIR
    locked = {s["source"]: s for s in cfg["seeds"] if not s.get("dev")}
    for d in sorted(p for p in base.iterdir()) if base.is_dir() else []:
        if d.name not in locked:
            out.append(f"{d.relative_to(root).as_posix()} is not an imported seed: no lock in rig.config.json names "
                       f"{d.name}. Seeds are imported by rig seeds import, never added by hand")
    for name, lock in sorted(locked.items()):
        folder = folder_of(root, name)
        if not folder.is_dir():
            out.append(f"rig/seeds/{name} is locked in rig.config.json but not there. Restore it: git checkout -- rig/seeds/{name}")
            continue
        if tree_hash(folder) != lock.get("sha256"):
            named = _changed_files(root, f"{rig_config.SEEDS_DIR}/{name}")
            out.append(f"rig/seeds/{name} differs from its lock (intellirig {lock.get('version')}): "
                       + (", ".join(named) if named else "a file was changed, added or removed")
                       + ". A seed is never edited in place: undo it (git checkout -- rig/seeds), and put the project's "
                         "change in an overlay in its own rules folder")
    try:
        choices = rig_config.seed_choices(root)
    except rig_config.ConfigError as e:
        return out + [str(e)]
    known = set()
    for f in rig_config.rule_folders(root, cfg)[1:]:
        known |= {p.stem for p in rig_rules.files(f)}
        known |= {f"guard:{g}" for g in guard_in(current_files(f.dir.parent))}
    for part in ("proposed", "declined", "changed", "held"):
        out += [f"{rig_config.SEED_CHOICES}: {part} names {k}, which no imported seed holds" for k in choices[part]
                if k not in known and not (part == "declined" and _has_overlay(root, cfg, k))]
    return out


def _has_overlay(root: Path, cfg: dict, slug: str) -> bool:
    return slug in overlays(root, cfg) or (root / cfg["paths"]["rules"] / "local" / f"{slug}.md").is_file()


def _changed_files(root: Path, rel: str) -> list[str]:
    seen = []
    for args in (["diff", "--name-status", "HEAD", "--", rel], ["diff", "--cached", "--name-status", "--", rel],
                 ["ls-files", "--others", "--exclude-standard", "--", rel]):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, stdin=subprocess.DEVNULL)
        for line in r.stdout.splitlines():
            parts = line.split("\t")
            name = parts[-1]
            status = {"M": "changed", "A": "added", "D": "removed"}.get(parts[0][:1], "added") if len(parts) > 1 else "added"
            item = f"{name} ({status})"
            if name and item not in seen and not any(s.startswith(name + " ") for s in seen):
                seen.append(item)
    return seen


# ------------------------------------------------------------------ reading what you have

def states(root: Path, cfg: dict) -> dict[str, list[str]]:
    """Every seed rule and guard entry by state."""
    choices = load_choices(root)
    folders = rig_config.rule_folders(root, cfg)[1:]
    slugs = sorted({p.stem for f in folders for p in rig_rules.files(f)})
    guards = sorted({f"guard:{g}" for f in folders for g in guard_in(current_files(f.dir.parent))})
    out = {"in force": [], "proposed": [], "declined": [], "changed": [], "held": []}
    for k in slugs + guards:
        if k in choices["declined"]:
            out["declined"].append(k)
        elif k in choices["proposed"]:
            out["proposed"].append(k)
        else:
            out["in force"].append(k)
    out["changed"] = sorted(choices["changed"])
    out["held"] = sorted(choices["held"])
    return out


def waiting(root: Path) -> int:
    """How many seeds wait for the owner's review: proposed, changed, or a guard entry held at its earlier version."""
    try:
        c = rig_config.seed_choices(root)
    except rig_config.ConfigError:
        return 0
    return len(c["proposed"]) + len(c["changed"]) + sum(1 for h in c["held"].values() if not (h or {}).get("declined"))


def show(root: Path, cfg: dict, slug: str) -> str:
    rules = rig_rules.load(rig_config.rule_folders(root, cfg), everything=True)
    choices = load_choices(root)
    r = rules.get(slug)
    if not r or r["source"] == "own":
        raise SeedError(f"no seed rule named {slug}")
    state = ("declined: " + str(choices["declined"][slug].get("reason"))) if slug in choices["declined"] else \
        "proposed, not yet accepted" if slug in choices["proposed"] else "in force"
    out = [f"{slug}: {state}", f"seed: {r['seed']}, {r['files'][0]}"]
    if slug in choices["changed"]:
        out.append(f"changed in {choices['changed'][slug].get('to')}, not yet reviewed")
    strikes = [str(d)[:10] for d in r["meta"].get("occurrences") or []]
    out.append(f"strikes: {', '.join(strikes) if strikes else 'none'}")
    dec = (r["meta"].get("enforcement") or {}).get("decided")
    if dec:
        out.append(f"ruling: {dec}")
    out += ["", "--- the seed's text (never edited here) ---", r["paths"][0].read_text(encoding="utf-8").rstrip()]
    if r["source"] == "overlay":
        out += ["", f"--- the project's overlay: {r['files'][-1]} ---", r["paths"][-1].read_text(encoding="utf-8").rstrip()]
    else:
        out += ["", "--- no overlay: the project has recorded nothing on this rule ---"]
    return "\n".join(out)


def listing(root: Path, cfg: dict) -> str:
    s, choices = states(root, cfg), load_choices(root)
    out = []
    for state in ("in force", "proposed", "changed", "held", "declined"):
        items = s[state]
        out.append(f"{state} ({len(items)})")
        for k in items:
            extra = ""
            if state == "declined":
                d = choices["declined"][k]
                extra = f"  {d.get('at', '')[:10]} by {d.get('by', '?')}: {d.get('reason', '')}"
            elif state == "held":
                h = choices["held"][k]
                extra = f"  kept at {h.get('keep')}, {h.get('offered')} offered" + (" (declined)" if h.get("declined") else "")
            elif state == "changed":
                extra = f"  {choices['changed'][k].get('from')} -> {choices['changed'][k].get('to')}"
            out.append(f"  {k}{extra}")
    n = waiting(root)
    out.append(f"{n} waiting for review: rig seeds review" if n else "nothing waits for review")
    return "\n".join(out)


# ------------------------------------------------------------------ changing state

def accept(root: Path, keys: list[str]) -> list[str]:
    choices, folder, done = load_choices(root), folder_of(root), []
    for k in keys:
        hit = False
        for part in ("proposed", "declined", "changed"):
            if k in choices[part]:
                del choices[part][k]
                hit = True
        if k in choices["held"]:
            _drop_held(folder, k, choices["held"].pop(k))           # the offered version is now in force
            hit = True
        if not hit:
            raise SeedError(f"{k} is not proposed, declined, changed or held")
        choices["accepted"][k] = {"at": utc_now(), "by": who(root)}
        done.append(k)
    save_choices(root, choices)
    relock(root)
    return done


def decline(root: Path, keys: list[str], reason: str) -> list[str]:
    if not reason.strip():
        raise SeedError("a seed is declined with the owner's reason: --reason \"...\"")
    choices = load_choices(root)
    for k in keys:
        if k in choices["held"]:                                   # the earlier version stays in force
            choices["held"][k]["declined"] = {"reason": reason, "by": who(root), "at": utc_now()}
            continue
        choices["proposed"].pop(k, None)
        choices["changed"].pop(k, None)
        choices["accepted"].pop(k, None)
        choices["declined"][k] = {"reason": reason, "by": who(root), "at": utc_now()}
    save_choices(root, choices)
    return keys


def _front(meta: dict) -> str:
    import yaml
    return yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000)


def detach(root: Path, cfg: dict, slug: str) -> Path:
    """Keep a seed rule as the project's own: the merged rule as rig/rules/local/<slug>.md, with no `extends`.
    The overlay goes (its data is in the new file); the seed is declined, so the project's rule has the name."""
    rules = rig_rules.load(rig_config.rule_folders(root, cfg), everything=True)
    r = rules.get(slug)
    if not r or r["source"] == "own":
        raise SeedError(f"no seed rule named {slug}")
    meta = {k: v for k, v in r["meta"].items() if k not in ("source", "seed", "overlay", "extends", "in_force")}
    dest = root / cfg["paths"]["rules"] / "local" / f"{slug}.md"
    if dest.exists():
        raise SeedError(f"{dest.relative_to(root).as_posix()} exists")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(f"---\n{_front(meta)}---\n\n{r['body'].strip()}\n", encoding="utf-8", newline="\n")
    if r["source"] == "overlay":
        r["paths"][-1].unlink()
    decline(root, [slug], f"detached: kept as the project's own rule, {dest.relative_to(root).as_posix()}")
    return dest


def adopt(root: Path, cfg: dict, local: str, seed: str) -> Path:
    """The project's rule becomes the seed's overlay: its strikes, ruling and enforcement move there, and the
    project's rule is retired by a recorded ruling, its file kept, so its history follows."""
    rules = rig_rules.load(rig_config.rule_folders(root, cfg), everything=True)
    target = rules.get(seed)
    folder = rig_rules.Folder(Path(cfg["paths"]["rules"]), base=root)
    mine = rig_rules.resolve(rig_rules.read(folder), tolerant=True).rules.get(local)
    if not mine or mine["source"] != "own":
        raise SeedError(f"no rule of the project's own named {local}")
    seeds_only = rig_rules.resolve(rig_rules.read(rig_config.rule_folders(root, cfg)[1:]), everything=True).rules
    if seed not in seeds_only:
        raise SeedError(f"no seed rule named {seed}")
    version = seeds_only[seed]["seed"]
    src, ver = version.split("@", 1)
    m = mine["meta"]
    ov: dict = {"extends": f"{src}/{seed}@{ver}"}
    if m.get("occurrences"):
        ov["occurrences"] = list(m["occurrences"])
    enf = {k: v for k, v in (m.get("enforcement") or {}).items()}
    if enf and (enf.get("kind") != "prose" or enf.get("decided")):
        ov["enforcement"] = enf
    if m.get("relates"):
        ov["relates"] = [x for x in m["relates"] if not (isinstance(x, dict) and x.get("to") == seed)]
    existing = overlays(root, cfg).get(seed)
    if existing and existing != mine["paths"][0]:
        old = rig_rules.parse(existing.read_text(encoding="utf-8"), str(existing))[0]
        ov["occurrences"] = list(old.get("occurrences") or []) + list(ov.get("occurrences") or [])
    dest = existing or (root / cfg["paths"]["rules"] / f"{seed}.md")
    note = f"Adopted from the project's rule `{local}`, which this seed now replaces.\n"
    if local == seed:                                              # same name: the project's file becomes the overlay
        dest = mine["paths"][0]
        dest.write_text(f"---\n{_front(ov)}---\n\n{note}", encoding="utf-8", newline="\n")
    else:
        dest.write_text(f"---\n{_front(ov)}---\n\n{note}", encoding="utf-8", newline="\n")
        text = mine["paths"][0].read_text(encoding="utf-8")
        retired = f"retired: \"adopted into the seed rule {seed}, {utc_now()[:10]}\"\n"
        mine["paths"][0].write_text(text.replace("---\n", "---\n" + retired, 1), encoding="utf-8", newline="\n")
        _ruling(root, cfg, f"retired:{local}", f"retired by adopting the seed rule {seed}; its strikes and rulings "
                                               f"moved to the overlay {dest.relative_to(root).as_posix()}")
    choices = load_choices(root)
    for part in ("proposed", "declined"):
        choices[part].pop(seed, None)
    choices["accepted"][seed] = {"at": utc_now(), "by": who(root), "adopted_from": local}
    save_choices(root, choices)
    return dest


def _ruling(root: Path, cfg: dict, rid: str, text: str) -> None:
    path = root / cfg["paths"]["rulings"]
    doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    rows = doc.get("rulings", []) if isinstance(doc, dict) else list(doc)
    rows.append({"id": rid, "date": utc_now()[:10], "ruling": text, "by": who(root)})
    doc = {**(doc if isinstance(doc, dict) else {}), "rulings": rows}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")


def rename_local(root: Path, cfg: dict, slug: str, new: str) -> Path:
    """Rename a rule of the project's own: git keeps its history (moves.json follows the rename), and the rule
    records its former name so the record's strikes still reach it."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", new):
        raise SeedError("a rule's name is lower case words joined by hyphens")
    folder = rig_rules.Folder(Path(cfg["paths"]["rules"]), base=root)
    mine = rig_rules.resolve(rig_rules.read(folder), tolerant=True).rules.get(slug)
    if not mine or mine["source"] != "own":
        raise SeedError(f"no rule of the project's own named {slug}")
    old = mine["paths"][0]
    dest = old.with_name(f"{new}.md")
    if dest.exists():
        raise SeedError(f"{dest.name} exists")
    r = subprocess.run(["git", "-C", str(root), "mv", str(old), str(dest)], capture_output=True, text=True)
    if r.returncode != 0:
        old.rename(dest)
    text = dest.read_text(encoding="utf-8")
    meta, body = rig_rules.parse(text, str(dest))
    meta["name"] = new
    meta["formerly"] = list(meta.get("formerly") or []) + [slug]
    dest.write_text(f"---\n{_front(meta)}---\n{body if body.startswith(chr(10)) else chr(10) + body}",
                    encoding="utf-8", newline="\n")
    return dest


def remove(root: Path, cfg: dict, source: str = SOURCE) -> None:
    raw = read_config(root)
    if not lock_of(raw, source):
        raise SeedError(f"no seeds from {source} are imported")
    laid = overlays(root, cfg)
    folder_rules = {p.stem for p in rig_rules.files(rig_rules.Folder(Path(rig_config.SEEDS_DIR) / source / "rules", base=root))}
    depend = sorted(s for s in laid if s in folder_rules)
    if depend:
        raise SeedError("the project's overlays depend on these seed rules: " + ", ".join(depend)
                        + ". Detach each first (rig seeds detach <slug>), so no history leaves with the seeds")
    shutil.rmtree(folder_of(root, source), ignore_errors=True)
    set_lock(raw, None, source)
    write_config(root, raw)
    choices = load_choices(root)
    for part in ("proposed", "changed", "held", "accepted"):
        choices[part] = {k: v for k, v in choices[part].items() if k not in folder_rules and not k.startswith("guard:")}
    save_choices(root, choices)


def review(root: Path, cfg: dict, ask=input, say=print) -> int:
    """One item at a time: each proposed seed with its text, each changed rule with its difference, each held
    guard entry with both versions. accept, decline (with a reason) or later."""
    choices = load_choices(root)
    folder = folder_of(root)
    items = [("proposed", k) for k in sorted(choices["proposed"])] + [("changed", k) for k in sorted(choices["changed"])] \
        + [("held", k) for k in sorted(choices["held"]) if not choices["held"][k].get("declined")]
    if not items:
        say("nothing waits for review")
        return 0
    for part, k in items:
        say("")
        say(describe(root, cfg, part, k, choices, folder))
        answer = (ask("accept, decline or later? ") or "later").strip().lower()
        if answer.startswith("a"):
            accept(root, [k])
        elif answer.startswith("d"):
            reason = ask("the reason: ").strip()
            decline(root, [k], reason)
        else:
            say(f"{k}: later (stays {part})")
    return 0


def _earlier(root: Path, rel: str, now: str) -> str:
    """The committed copy of a seed file before its text became `now`: HEAD's while the update is uncommitted, else
    the copy before the commit that last changed it. Empty when there is none."""
    def show(rev: str) -> str | None:
        r = subprocess.run(["git", "-C", str(root), "show", f"{rev}:{rel}"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        return r.stdout if r.returncode == 0 else None
    norm = lambda t: (t or "").replace("\r\n", "\n")                                     # noqa: E731
    head = show("HEAD")
    if head is not None and norm(head) != norm(now):
        return head
    r = subprocess.run(["git", "-C", str(root), "log", "-n1", "--format=%H", "--", rel], capture_output=True,
                       text=True, stdin=subprocess.DEVNULL)
    last = r.stdout.strip() if r.returncode == 0 else ""
    return (show(f"{last}^") or "") if last else ""


def describe(root: Path, cfg: dict, part: str, k: str, choices: dict, folder: Path) -> str:
    if k.startswith("guard:"):
        gid = k.removeprefix("guard:")
        now = guard_in(current_files(folder)).get(gid)
        if part == "held":
            h = choices["held"][k]
            held = folder / "guard" / "held" / f"{gid}@{h['keep']}.json"
            was = json.loads(held.read_text(encoding="utf-8")) if held.is_file() else None
            return (f"{k}: changed in {h['offered']}; the guard applies {h['keep']} until accepted\n"
                    f"  in force ({h['keep']}): {json.dumps(was)}\n  offered ({h['offered']}): {json.dumps(now)}")
        return f"{k}: a new guard entry ({choices[part][k].get('since')})\n  {json.dumps(now)}"
    path = next((p for f in rig_config.rule_folders(root, cfg)[1:] for p in rig_rules.files(f) if p.stem == k), None)
    text = path.read_text(encoding="utf-8") if path else ""
    if part == "changed":
        before = _earlier(root, path.relative_to(root).as_posix(), text) if path else ""
        diff = "".join(difflib.unified_diff(before.splitlines(True), text.splitlines(True), "before", "now"))
        return f"{k}: changed ({choices['changed'][k].get('from')} -> {choices['changed'][k].get('to')}), in force\n{diff or '  (no earlier copy committed to compare)'}"
    return f"{k}: a new seed rule ({choices['proposed'][k].get('since')}), not in force until accepted\n{text}"


# ------------------------------------------------------------------ main

def _groups(text: str | None) -> list[str]:
    if text is None:
        return list(GROUPS)
    out = [g.strip() for g in text.split(",") if g.strip()]
    if out == ["none"]:
        return []
    bad = [g for g in out if g not in GROUPS]
    if bad:
        raise SeedError(f"no seed group named {bad[0]!r}; the groups are {', '.join(GROUPS)}")
    return out


def import_seeds(root: Path, include: list[str], stack: list[str], propose: bool = False, src: Path | None = None) -> dict:
    """The first import. Everything chosen is in force, or every rule proposed (to be picked in review)."""
    cfg = rig_config.load(root, check_requires=False)[1]
    raw = read_config(root)
    if lock_of(raw):
        raise SeedError("seeds from intellirig are already imported: rig seeds update or rig seeds choose")
    u = plan(root, cfg, include, stack, src)
    apply_plan(root, u, "accept", initial=True)
    if propose:
        choices = load_choices(root)
        for slug in u["new_rules"]:
            choices["proposed"][slug] = {"since": u["to"]}
        save_choices(root, choices)
    return u


def main(argv: list[str] | None = None, say=print) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["--check"]:
        try:
            root, cfg = rig_config.load()
            problems = check(root, cfg)
        except (rig_config.ConfigError, SeedError) as e:
            say(f"intellirig.seeds: {e}")
            return 1
        for p in problems:
            say(f"FAIL: {p}")
        say(f"intellirig.seeds: {len(problems)} failing" if problems else
            f"intellirig.seeds: every imported seed is what its lock says ({sum(1 for s in cfg['seeds'] if not s.get('dev'))} imported)")
        return 1 if problems else 0
    ap = argparse.ArgumentParser(prog="rig seeds", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p = sub.add_parser("show")
    p.add_argument("slug")
    p = sub.add_parser("review")
    p.add_argument("--list", action="store_true")
    p.add_argument("--accept-all", action="store_true")
    p.add_argument("--accept", nargs="+", default=[])
    p.add_argument("--decline", nargs="+", default=[])
    p.add_argument("--reason", default="")
    p = sub.add_parser("accept")
    p.add_argument("keys", nargs="+")
    p = sub.add_parser("decline")
    p.add_argument("keys", nargs="+")
    p.add_argument("--reason", required=True)
    p = sub.add_parser("import")
    p.add_argument("--include")
    p.add_argument("--stack", default="")
    p.add_argument("--propose", action="store_true")
    p = sub.add_parser("update")
    p.add_argument("source", nargs="?", default=SOURCE)
    p.add_argument("--to")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("choose")
    p.add_argument("--include", required=True)
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("remove")
    p.add_argument("source")
    p = sub.add_parser("detach")
    p.add_argument("slug")
    p = sub.add_parser("adopt")
    p.add_argument("local")
    p.add_argument("seed")
    p = sub.add_parser("rename-local")
    p.add_argument("slug")
    p.add_argument("new")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load(check_requires=a.cmd != "update")
        if a.cmd == "list":
            say(listing(root, cfg))
        elif a.cmd == "show":
            say(show(root, cfg, a.slug))
        elif a.cmd == "review":
            if a.list or not (a.accept_all or a.accept or a.decline) and not sys.stdin.isatty():
                choices = load_choices(root)
                waiting_items = [("proposed", k) for k in sorted(choices["proposed"])] + \
                    [("changed", k) for k in sorted(choices["changed"])] + \
                    [("held", k) for k in sorted(choices["held"]) if not choices["held"][k].get("declined")]
                for part, k in waiting_items:
                    say(describe(root, cfg, part, k, choices, folder_of(root)))
                    say("")
                say(f"{len(waiting_items)} waiting. Answer with: rig seeds review --accept <slug>... | "
                    "--decline <slug>... --reason \"...\" | --accept-all" if waiting_items else "nothing waits for review")
                return 0
            if a.accept_all:
                c = load_choices(root)
                keys = sorted(set(c["proposed"]) | set(c["changed"]) | {k for k, h in c["held"].items() if not h.get("declined")})
                say("accepted: " + (", ".join(accept(root, keys)) if keys else "nothing waited"))
            if a.accept:
                say("accepted: " + ", ".join(accept(root, a.accept)))
            if a.decline:
                say("declined: " + ", ".join(decline(root, a.decline, a.reason)))
            if not (a.accept_all or a.accept or a.decline):
                return review(root, cfg, say=say)
        elif a.cmd == "accept":
            say("accepted: " + ", ".join(accept(root, a.keys)))
        elif a.cmd == "decline":
            say("declined: " + ", ".join(decline(root, a.keys, a.reason)))
        elif a.cmd == "import":
            stack = [s for s in a.stack.split(",") if s.strip()]
            u = import_seeds(root, _groups(a.include), stack, propose=a.propose)
            say(render(u, False))
        elif a.cmd in ("update", "choose"):
            lock = lock_of(read_config(root), a.source if a.cmd == "update" else SOURCE)
            if not lock:
                raise SeedError("no seeds are imported here: rig seeds import")
            if lock.get("dev"):
                raise SeedError("these seeds are read in place (dev); there is nothing to update")
            src = published()
            if a.cmd == "update" and a.to and a.to != version_of(src):
                raise SeedError(f"this package carries the seeds of {version_of(src)}, not {a.to}. Install "
                                f"intellirig=={a.to}, then run rig seeds update")
            include = lock.get("include", list(GROUPS)) if a.cmd == "update" else _groups(a.include)
            u = plan(root, cfg, include, lock.get("stack", []), src, choosing=a.cmd == "choose")
            if u["new_rules"]:
                u["likely"] = resemblance_report(root, cfg, u["new_rules"])
            say(render(u, a.dry_run))
            if a.dry_run:
                return 1 if u["stops"] else 0
            if u["stops"]:
                return 1
            apply_plan(root, u, lock.get("new", "review"))
            say(next_steps(root, u))
        elif a.cmd == "remove":
            remove(root, cfg, a.source)
            say(f"removed the seeds of {a.source}; commit it on its own, as a change to the harness")
        elif a.cmd == "detach":
            say(f"detached: {detach(root, cfg, a.slug).relative_to(root).as_posix()} is now the project's own rule")
        elif a.cmd == "adopt":
            say(f"adopted: the project's {a.local} is now the overlay {adopt(root, cfg, a.local, a.seed).relative_to(root).as_posix()}")
        elif a.cmd == "rename-local":
            say(f"renamed: {rename_local(root, cfg, a.slug, a.new).relative_to(root).as_posix()}")
    except (SeedError, rig_rules.RuleError, rig_config.ConfigError) as e:
        say(f"rig seeds: {e}")
        return 1
    return 0


def next_steps(root: Path, u: dict) -> str:
    n = waiting(root)
    out = ["Next:"]
    if u["new_rules"]:
        out.append(f"  - Read {REPORT}: judge each new seed against the project's rules for meaning, not words, and "
                   "put every likely repeat to the owner (keep both linked, adopt, or decline). Nothing changes until "
                   "they choose")
    if n:
        out.append(f"  - {n} seed(s) wait for review: run  rig seeds review --list,  put each to the owner in plain "
                   "words, and record only what they answered")
    out.append("  - Commit the update on its own, as a change to the harness")
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
