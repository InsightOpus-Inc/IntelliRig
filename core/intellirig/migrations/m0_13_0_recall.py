# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""0.13.0: every session holds what the owner ruled and what the rules say (H-16, decision 16).

What the update itself brings, as for any update: the instruction section with its new duties and the memory
index's `@` line (or the markers its copy goes between, for an agent that cannot import), the `Stop` hook in
the Claude Code settings and the declared surface, the naming gate in the gates manifest, and the index itself,
which `memory --write` writes.

What this migration adds, which no update step writes:
- an empty rulings store, where there is none, in the form `rig rule` writes;
- where the project requires plans (`plan.enforce`), `memory.refresh_from` and `plan.standing_from` set to the
  day of the update, so a plan approved from then on carries the recall refresh and its standing rulings;
- the project's own rules filed under "This project's rules" in the index (Amendment 1), as `rig regen` does,
  so the update's own commit passes `memory --check`.

Nothing a project left off is switched on (D-H-4-3): `memory.enforce`, `librarian.enforce` and `plan.enforce`
keep their values, and a project without plans required gets neither date.
"""
from __future__ import annotations

import json

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "migration to 0.13.0: an empty rulings store, and the refresh and standing-ruling dates where plans are on",
}

ID = "0.13.0-recall"
TARGET = "0.13.0"
SUMMARY = "the owner's rulings are recorded and every session loads the memory index"

DEFAULT_RULINGS = "rig/records/rulings.json"


def plan(tree, ctx) -> list[str]:
    from .. import rulings
    text = tree.read_text("rig.config.json")
    raw = json.loads(text)
    crlf = "\r\n" in text
    notes = []
    store = ((raw.get("paths") or {}).get("rulings") or DEFAULT_RULINGS)
    if not tree.exists(store):
        doc = {"_about": rulings._ABOUT, "rulings": [], "questions": []}
        tree.write(store, json.dumps(doc, indent=1) + "\n")
        notes.append(f"added an empty rulings store, {store}: record the owner's decisions there with `rig rule`")
    if (raw.get("plan") or {}).get("enforce"):
        day = str(ctx["at"])[:10]
        changed = []
        for block, key in (("memory", "refresh_from"), ("plan", "standing_from")):
            sect = raw.setdefault(block, {})
            if sect.get(key) is None:
                sect[key] = day
                changed.append(f"{block}.{key}")
        if changed:
            tree.write("rig.config.json", (json.dumps(raw, indent=2) + "\n").replace("\n", "\r\n" if crlf else "\n"))
            notes.append(f"plans are required here, so {' and '.join(changed)} are set to {day}: a plan approved from "
                         "today carries `## Standing rulings` and, before code, the recall refresh "
                         "(`rig memory --refresh <plan>`)")
    else:
        notes.append("plans are not required here (plan.enforce is off): the recall refresh and the standing-rulings "
                     "section are not switched on")
    filed = file_own_rules(tree, (raw.get("paths") or {}).get("rules") or "rig/rules")
    if filed:
        notes.append(f"filed the project's own rules under \"This project's rules\" in the memory index: "
                     f"{', '.join(filed)}; move any to another section with its `index:` line")
    return notes


def file_own_rules(tree, folder: str) -> list[str]:
    """H-16 Amendment 1: what `rig regen` does, so the update's own commit passes `memory --check`. An overlay
    (`extends:`) is a seed's, and a seed is never written to."""
    from .. import memory, rules as rig_rules
    own = []
    for rel in sorted(tree.files(folder.rstrip("/") + "/")):
        name = rel.rsplit("/", 1)[-1]
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        text = tree.read_text(rel)
        try:
            meta, _ = rig_rules.parse(text, rel)
        except rig_rules.RuleError:                        # the rule lint names a broken rule; not ours to fix
            continue
        own.append((name[:-3], rel, text, meta))
    order = memory.next_own_order(meta for *_, meta in own)
    done = []
    for slug, rel, text, meta in sorted(own):
        if meta.get("extends") or isinstance(meta.get("index"), dict):
            continue
        new = memory.file_text(text, order)
        if new is None:
            continue
        tree.write(rel, new)
        done.append(slug)
        order += 1
    return done
