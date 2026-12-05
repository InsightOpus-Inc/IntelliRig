# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""0.12.0: IntelliRig's rules and templates are seeds, kept apart from the project's (H-12, Amendment 5).

Up to 0.11.0, `rig init` planted IntelliRig's rules in rig/rules/practice/ and rig/rules/craft/, its templates in
docs/templates/, its whole guard registry in rig/guard-rules.json, and recorded the hash of each planted rule and
template in rig/records/shipped.json. From 0.12.0 they are seeds in rig/seeds/intellirig/, and the project's own
data about them is in overlays (rig/rules/<name>.md), its own rules, and its own guard entries.

What the project changed is kept, and nothing it holds is dropped:
- a planted rule or template still at its shipped hash is removed; the seed takes its place;
- a planted rule changed only in what an overlay holds gets an overlay with the change;
- a planted rule changed in anything else, or one the seeds no longer have, becomes the project's own in
  rig/rules/local/ (its seed, if any, declined, as `rig seeds detach` leaves it);
- a planted rule the project deleted has its seed declined;
- a changed template is kept: the project's own template is read before the seed's;
- a guard entry the project changed or added stays as its own; one it deleted is switched off.
The text each file had when IntelliRig wrote it is read from the project's git history, and checked against
shipped.json; where it is not there, a changed rule is kept whole as the project's own.
"""
from __future__ import annotations

import hashlib
import json
import subprocess

import yaml

from . import MigrationError

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "migration to 0.12.0: the rules and templates 0.11.0 planted become seeds, overlays and the project's own",
}

ID = "0.12.0-seeds"
TARGET = "0.12.0"
SUMMARY = "IntelliRig's rules and templates are now seeds"

SHIPPED = "rig/records/shipped.json"
GROUPS = ("practice", "craft")
OWN_GUARD = "rig/guard-rules.json"
TEMPLATES = "docs/templates"


def _sha(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def _first_text(root, rel: str) -> str | None:
    """The file as the commit that added it held it."""
    r = subprocess.run(["git", "-C", str(root), "log", "--diff-filter=A", "--format=%H", "--", rel],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL)
    commits = r.stdout.split()
    if r.returncode or not commits:
        return None
    s = subprocess.run(["git", "-C", str(root), "show", f"{commits[-1]}:{rel}"], capture_output=True,
                       stdin=subprocess.DEVNULL)
    return s.stdout.decode("utf-8", "replace").replace("\r\n", "\n") if s.returncode == 0 else None


def _front(meta: dict) -> str:
    return yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=1000)


def _added(now, was) -> list:
    """The items of list `now` that `was` did not hold, kept in order and counted (a strike may repeat a date)."""
    left = list(was or [])
    out = []
    for x in now or []:
        if x in left:
            left.remove(x)
        else:
            out.append(x)
    return out


def overlay_of(was: dict, now: dict, overlay_fields) -> dict | None:
    """The overlay that turns the rule `was` into `now`, or None when they differ outside what an overlay holds."""
    from .. import rules as rig_rules
    if {k: v for k, v in was.items() if k not in overlay_fields} != {k: v for k, v in now.items() if k not in overlay_fields}:
        return None
    out = {}
    for k in overlay_fields:
        if k == "extends" or was.get(k) == now.get(k):
            continue
        if k in ("occurrences", *rig_rules.JOINED):
            if not isinstance(now.get(k), list) or any(x not in now[k] for x in was.get(k) or []):
                return None                               # the project took something away: an overlay only adds
            out[k] = _added(now.get(k), was.get(k))
        elif k == "enforcement":
            a, b = was.get(k) or {}, now.get(k) or {}
            if any(x not in b for x in a):
                return None
            out[k] = {x: b[x] for x in b if a.get(x) != b[x]}
        else:
            out[k] = now.get(k)
    return out


def plan(tree, ctx) -> list[str]:
    from .. import config as rig_config, rules as rig_rules, seeds as rig_seeds, init as inst
    root, running = tree.root, ctx["running"]
    raw = json.loads(tree.read_text("rig.config.json"))
    rules_dir = ((raw.get("paths") or {}).get("rules") or "rig/rules").rstrip("/")
    planted_dirs = [f"{rules_dir}/{g}" for g in GROUPS if tree.files(f"{rules_dir}/{g}")]
    if rig_seeds.lock_of(raw) and not planted_dirs:
        return ["the seeds are already imported and no rule is planted: nothing to move"]
    shipped_text = tree.read_text(SHIPPED)
    try:
        shipped = dict(json.loads(shipped_text).get("files") or {}) if shipped_text is not None else {}
    except (ValueError, AttributeError):
        shipped = {}
    if not shipped:
        raise MigrationError(
            f"{SHIPPED} is missing or holds no hashes, so the project's changes to the rules IntelliRig planted cannot be told from "
            "IntelliRig's own. Set the project up again instead: 1. Move these out of the project (they are the old "
            "harness): rig.config.json, .githooks/fast-gates.txt, rig/BOOTSTRAP-RECORD.md, rig/guard-rules.json, "
            "rig/surface.json, rig/supply-chain.json, rig/rules/practice/ and rig/rules/craft/, and docs/templates/ "
            "if IntelliRig wrote it. 2. Leave what is the project's own where it is: rig/constitution.md, "
            "rig/rules/local/, rig/records/ (the rule manifest is append-only history), and the logs and plans under "
            "docs/. 3. Run rig init, giving the answers recorded in the BOOTSTRAP-RECORD.md you moved. 4. A strike "
            "the project recorded in a moved rule is recorded again in that rule's overlay, rig/rules/<name>.md")
    notes: list[str] = []
    by, at = ctx["who"], ctx["at"]

    # The seeds of the running package, all groups, for the project's stack.
    stack = [str(s) for s in (ctx.get("answers") or {}).get("stack") or []]
    include = list(rig_seeds.GROUPS)
    files = rig_seeds.selected(inst.SEEDS, include, stack)
    version = rig_seeds.version_of(inst.SEEDS)
    folder = f"{rig_config.SEEDS_DIR}/{rig_seeds.SOURCE}"
    for rel, data in sorted(files.items()):
        tree.write(f"{folder}/{rel}", data)
    seed_rules = rig_seeds.rules_in(files)                 # {slug: (rel, meta, text)}
    seed_guard = rig_seeds.guard_in(files)
    choices = rig_seeds.load_choices(root) if tree.exists(rig_config.SEED_CHOICES) else \
        json.loads(json.dumps(rig_seeds.EMPTY))
    planted = {f"{rules_dir}/{rel[len('rules/'):]}": slug for slug, (rel, _, _) in seed_rules.items()}

    def decline(key: str, reason: str) -> None:
        choices["declined"][key] = {"reason": reason, "by": by, "at": at}

    own_names = {r.rsplit("/", 1)[-1][:-3] for r in tree.files(f"{rules_dir}/local") if r.endswith(".md")}

    def keep_as_own(rel: str, text: str, why: str) -> None:
        slug = rel.rsplit("/", 1)[-1][:-3]
        dest = f"{rules_dir}/local/{slug}.md"
        if tree.exists(dest) or slug in own_names:
            raise MigrationError(f"{rel} is to be kept as the project's own rule, and {dest} already exists: rename "
                                 "one of them, commit, and update again")
        tree.write(dest, text.replace("\r\n", "\n"))
        own_names.add(slug)
        tree.remove(rel)
        notes.append(f"{rel} is the project's own rule now, {dest}: {why}")

    overlays: dict[str, dict] = {}
    # 1. The planted rules.
    for d in planted_dirs:
        for rel in tree.files(d):
            if not rel.endswith(".md"):
                continue
            text = tree.read_text(rel).replace("\r\n", "\n")         # as git stores it, whatever the checkout did
            slug = planted.get(rel) or (rel.rsplit("/", 1)[-1][:-3] if rel.rsplit("/", 1)[-1][:-3] in seed_rules else None)
            if slug is None:
                keep_as_own(rel, text, "the seeds of " + version + " have no rule of that name")
                continue
            if shipped.get(rel) == _sha(text):
                tree.remove(rel)                              # as IntelliRig wrote it: the seed takes its place
                continue
            first = _first_text(root, rel)
            if first is None or shipped.get(rel) != _sha(first):
                keep_as_own(rel, text, "it was changed here, and the text IntelliRig wrote is not in the history")
                decline(slug, f"detached when the project moved to {TARGET}: kept as its own rule, "
                              f"{rules_dir}/local/{slug}.md")
                continue
            try:
                was, was_body = rig_rules.parse(first, rel)
                now, now_body = rig_rules.parse(text, rel)
            except rig_rules.RuleError:
                was = now = None
            ov = overlay_of(was, now, rig_rules.OVERLAY_FIELDS) if was is not None and was_body.strip() == now_body.strip() else None
            if ov is None:
                keep_as_own(rel, text, "it was changed beyond what an overlay holds (its description, body or "
                                       "another field); its seed is declined")
                decline(slug, f"detached when the project moved to {TARGET}: kept as its own rule, "
                              f"{rules_dir}/local/{slug}.md")
                continue
            tree.remove(rel)
            if ov:
                overlays[slug] = ov
                notes.append(f"{rel}: the project's change ({', '.join(ov)}) is in its overlay, {rules_dir}/{slug}.md")
    # Seed rules: one IntelliRig planted that the project deleted stays out; one 0.11.0 did not ship is new.
    for slug, (rel, _, _) in sorted(seed_rules.items()):
        old = f"{rules_dir}/{rel[len('rules/'):]}"
        if slug in choices["declined"]:
            continue
        if slug in own_names:
            decline(slug, f"the project has a rule of this name, {rules_dir}/local/{slug}.md")
            notes.append(f"the seed {slug} has the name of the project's own rule; it is declined. To take the seed "
                         f"instead: rig seeds adopt {slug} {slug}")
        elif old in shipped and not (root / old).is_file():
            decline(slug, f"removed from the project before {TARGET}")
        elif old not in shipped:
            choices["proposed"][slug] = {"since": version}

    # 2. The templates.
    for rel in tree.files(TEMPLATES):
        if rel in shipped:
            if shipped[rel] == _sha(tree.read_text(rel)):
                tree.remove(rel)
            else:
                notes.append(f"{rel} was changed here and is kept: the project's own template is read before the seed's")

    # 3. The guard registry: what the project changed or added stays its own.
    own_entries: dict = {}
    if tree.exists(OWN_GUARD):
        current = dict(json.loads(tree.read_text(OWN_GUARD)).get("rules") or {})
        first = _first_text(root, OWN_GUARD)
        try:
            original = dict(json.loads(first).get("rules") or {}) if first else dict(seed_guard)
        except ValueError:
            original = dict(seed_guard)
        for gid, entry in sorted(current.items()):
            if original.get(gid) == entry or (gid not in original and seed_guard.get(gid) == entry):
                continue
            own_entries[gid] = entry
            notes.append(f"the guard entry {gid} was " + ("changed" if gid in original else "added")
                         + f" here and is the project's own, in {OWN_GUARD}")
        for gid in sorted(set(original) - set(current)):
            if gid in seed_guard:
                own_entries[gid] = {"off": True, "reason": f"removed from {OWN_GUARD} before {TARGET}"}
                notes.append(f"the guard entry {gid} was removed here, so it is switched off in {OWN_GUARD}")
        for gid in sorted(set(seed_guard) - set(original) - set(current)):
            choices["proposed"][f"guard:{gid}"] = {"since": version}
        doc = dict(inst.OWN_GUARD)
        doc["rules"] = own_entries
        tree.write(OWN_GUARD, json.dumps(doc, indent=2) + "\n")

    # 4. A seed rule a guard entry in force enforces is recorded as hook-enforced, in its overlay (as rig init does).
    out_of_force = set(choices["proposed"]) | set(choices["declined"])
    entries = {**seed_guard, **own_entries}
    seen = set()
    for gid, entry in entries.items():
        name = entry.get("rule") if isinstance(entry, dict) and not entry.get("off") else None
        if not name or name in seen or name not in seed_rules or name in out_of_force or f"guard:{gid}" in out_of_force:
            continue
        seen.add(name)
        if (seed_rules[name][1].get("enforcement") or {}).get("kind") == "hook":
            continue
        ov = overlays.setdefault(name, {})
        if "kind" not in (ov.get("enforcement") or {}):
            ov["enforcement"] = {"kind": "hook", "ref": f"guard:{gid}", **(ov.get("enforcement") or {})}

    for slug, ov in sorted(overlays.items()):
        if slug in out_of_force:
            continue
        dest = f"{rules_dir}/{slug}.md"
        if tree.exists(dest):
            raise MigrationError(f"{dest} exists, where the overlay of the seed {slug} goes: move it, commit, and update again")
        tree.write(dest, f"---\n{_front({'extends': f'{rig_seeds.SOURCE}/{slug}@{version}', **ov})}---\n")

    # 5. The choices, the lock, and shipped.json goes.
    tree.write(rig_config.SEED_CHOICES, rig_seeds.choices_text(choices))
    rig_seeds.set_lock(raw, {"source": rig_seeds.SOURCE, "version": version, "include": include, "stack": stack,
                             "sha256": rig_seeds.hash_of(files), "new": "review"})
    crlf = b"\r\n" in (tree.read_bytes("rig.config.json") or b"")
    tree.write("rig.config.json", (json.dumps(raw, indent=2) + "\n").replace("\n", "\r\n" if crlf else "\n"))
    tree.remove(SHIPPED)
    waiting = len(choices["proposed"])
    if waiting:
        notes.append(f"{waiting} seed(s) new since the project was set up wait for review: rig seeds review")
    # What the list of paths does not say: nothing planted here leaves force by being moved.
    in_force = sorted(s for s in seed_rules if s not in choices["proposed"] and s not in choices["declined"])
    written = sorted(s for s in overlays if s not in out_of_force)
    kept_templates = [r for r in tree.files(TEMPLATES) if r in shipped]
    summary = [f"RULES STAY IN FORCE: {len(in_force)} seed rule(s) are in force after the move, read from {folder}/rules/ "
               f"instead of {rules_dir}/practice/ and {rules_dir}/craft/; a seed is out of force only where "
               f"rig/seed-choices.json says so ({len(choices['declined'])} declined, {waiting} proposed)"]
    if written:
        summary.append(f"each {rules_dir}/<name>.md written ({len(written)}) is an overlay: the project's own data on one "
                       "seed rule (hook enforcement, strikes), not a separate rule")
    summary.append(f"templates: the seeds' copies in {folder}/templates/ are used; "
                   + (f"the project's changed ones in {TEMPLATES}/ are kept and read first" if kept_templates
                      else f"{TEMPLATES}/ held only IntelliRig's, unchanged, so it goes"))
    summary.append(f"{SHIPPED} goes: it held the hashes of what 0.11.0 planted, which only this migration reads, to tell "
                   "the project's changes from IntelliRig's; the seed lock in rig.config.json takes its place, and git "
                   "keeps the old copy")
    return summary + notes
