# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Record an approval, and seal what was approved.

An approval names a text. Without a seal it names whatever the plan says
later: a requirement added during the build would ride in under an approval
given before it existed. So the record carries a fingerprint of the plan as
approved, and the plan gate refuses a plan that no longer matches it.

A requirement added after approval is an AMENDMENT. It goes in a section of
its own, `## Amendment N: <title>`, and gets a ruling of its own: the owner
approves it, or defers it to a later unit. Until it has one, nothing is
committed under the plan.

    rig approve <plan> --message "<the owner's words>"
    rig approve <plan> --amendment 2 --message "<the owner's words>"
    rig approve <plan> --amendment 2 --defer D-<slug>-<n> --message "<the owner's words>"
    rig approve <plan> --show          what is sealed, and what has changed since; exit 1 when it
                                       prints a PROBLEM line, 0 otherwise

`--message` is the owner's message, verbatim. `--at` is that message's own UTC
time when it is known; otherwise now. The record is written into the plan's
frontmatter. Once committed it does not change: the gate compares it with the
first sealed version in git history, so a plan cannot be changed and sealed
again.

What the seal covers: every section except the amendments and the sections
that are filled in as the work goes (config `plan.free_sections`: the
acceptance table, the audit, the deferral sections, the appendix). An
amendment's own section is sealed by its own ruling.

What the owner left. `## Deferrals on the path` is filled in as the work
goes, so it is outside the fingerprint; but a row there reading
`leave (owner)` is the owner's ruling, and an agent cannot make one. So each
ruling also records `left`: the deferrals the plan marks `leave (owner)` when
the ruling is recorded. The plan gate counts a deferral as left only when a
ruling records it. A row added later counts once an amendment is approved
with the row there.

What the owner required. Each acceptance row is a requirement as well as a
verdict: its id, kind, workspace, steps and expected result say what must be
shown before the unit is done. Its status and evidence are written as the work
goes and stay free. So each ruling also records `acceptance`: for each row, by
id, a short fingerprint of each requirement column. The table is held to the
latest ruling's record: a row added, removed or changed after it is refused
until an amendment is approved with the table as it then reads. An approval
recorded before rulings carried `acceptance` has its table read as before.

See spec/plans.md.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "artifacts", "role": "tool", "fires": ["on-demand"],
    "reads": ["plans"], "writes": ["plans"],
    "summary": "record the owner's approval of a plan or an amendment, sealed to the text that was approved",
}

_FRONT = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.S)
_SECTION = re.compile(r"^##[ \t]+(.+?)[ \t]*$", re.M)
_AMENDMENT = re.compile(r"^Amendment\s+(\d+[a-z]?)\b", re.I)
_IOU = re.compile(r"^D-[A-Za-z0-9.-]+-\d+$")
FIELDS = ("by", "at", "message", "fingerprint", "kind", "iou", "left", "acceptance")
REQUIRED = ("kind", "workspace", "steps", "expected")      # what an acceptance row requires; status and evidence are free


def split(text: str) -> tuple[dict, str]:
    """(frontmatter mapping, body)."""
    m = _FRONT.match(text)
    if not m:
        return {}, text
    try:
        front = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        front = {}
    return (front if isinstance(front, dict) else {}), text[m.end():]


def sections(body: str) -> list[tuple[str, str]]:
    """[(heading, text including the heading line)]; the part before the first `##` has heading ''."""
    marks = list(_SECTION.finditer(body))
    out = [("", body[:marks[0].start()] if marks else body)]
    for i, m in enumerate(marks):
        out.append((m.group(1), body[m.start():marks[i + 1].start() if i + 1 < len(marks) else len(body)]))
    return out


def amendment_id(heading: str) -> str | None:
    m = _AMENDMENT.match(heading)
    return m.group(1).lower() if m else None


def _is_free(heading: str, free: list[str]) -> bool:
    h = heading.lower()
    return any(h == f.lower() or h.startswith(f.lower() + " ") or h.startswith(f.lower() + ":") for f in free)


def _digest(text: str) -> str:
    # Trailing space, blank lines and line endings are not part of what was approved.
    lines = [ln.rstrip() for ln in text.replace("\r\n", "\n").split("\n")]
    return hashlib.sha256("\n".join(ln for ln in lines if ln).encode("utf-8")).hexdigest()[:32]


def fingerprints(text: str, cfg: dict) -> tuple[str, dict[str, str]]:
    """(the fingerprint of the plan as approved, {amendment id: its section's fingerprint})."""
    _, body = split(text)
    from .memory import strip_refresh
    body = strip_refresh(body)        # the recall refresh, its markers alone on their lines, is written after approval
    base, amendments = [], {}
    for heading, chunk in sections(body):
        aid = amendment_id(heading)
        if aid is not None:
            amendments[aid] = _digest(chunk)
        elif not _is_free(heading, cfg["plan"]["free_sections"]):
            base.append(chunk)
    return _digest("\n".join(base)), amendments


def tables_in_amendments(text: str) -> list[str]:
    """Amendments that carry acceptance rows of their own. The rows belong in the plan's one table: a table
    in an amendment is sealed with it, so its rows could never be settled, and it is not the table the gate reads."""
    from . import acceptance_table as at
    _, body = split(text)
    return [amendment_id(h) for h, chunk in sections(body) if amendment_id(h) is not None and at.find_table(chunk)]


def acceptance_record(text: str) -> dict[str, str]:
    """For each acceptance row, by id: a short fingerprint of each requirement column, `kind.workspace.steps.expected`,
    so a change can be named by the column it is in."""
    from . import acceptance_table as at
    out = {}
    for r in at.rows(text):
        rid = r["id"].strip()
        if rid:
            out[rid] = ".".join(hashlib.sha256(" ".join(r[c].split()).encode("utf-8")).hexdigest()[:6] for c in REQUIRED)
    return out


def held_to(front: dict) -> tuple[str, dict[str, str]] | None:
    """(which ruling, its acceptance record) for the latest ruling that carries one, or None when none does."""
    rulings = [("the approval", front.get("approved"))] + [(f"Amendment {aid}", a) for aid, a in amendment_records(front).items()]
    found = [(str(r.get("at") or ""), i, name, r["acceptance"]) for i, (name, r) in enumerate(rulings)
             if isinstance(r, dict) and isinstance(r.get("acceptance"), dict)]
    if not found:
        return None
    _, _, name, rec = max(found)
    return name, {str(k): str(v) for k, v in rec.items()}


def acceptance_problems(text: str, front: dict, owner: str) -> list[str]:
    """Each acceptance row added, removed or changed since the latest ruling."""
    got = held_to(front)
    if got is None:
        return []
    name, was = got
    now = acceptance_record(text)
    fix = (f"Restore it, or put the change under `## Amendment N: <title>`, mark the row (Amendment N), and have the "
           f"{owner} rule on it: an acceptance row is a requirement")
    out = [f"acceptance row {rid} was added after the last ruling ({name}). {fix}" for rid in now if rid not in was]
    out += [f"acceptance row {rid} was removed after the last ruling ({name}). {fix}" for rid in was if rid not in now]
    for rid in now:
        if rid in was and now[rid] != was[rid]:
            cols = [c for c, a, b in zip(REQUIRED, now[rid].split("."), was[rid].split(".")) if a != b] or ["its requirement"]
            out.append(f"acceptance row {rid} changed after the last ruling: {', '.join(cols)} ({name}). {fix}")
    return out


def amendment_records(front: dict) -> dict[str, dict]:
    raw = front.get("amendments")
    return {str(k).lower(): v for k, v in raw.items() if isinstance(v, dict)} if isinstance(raw, dict) else {}


def _same(a: dict | None, b: dict | None) -> bool:
    return all(str((a or {}).get(k) or "") == str((b or {}).get(k) or "") for k in FIELDS)


def first_sealed(root: Path, rel: str) -> tuple[dict | None, dict[str, dict]]:
    """The approval and each amendment ruling as FIRST committed with a seal."""
    r = subprocess.run(["git", "-C", str(root), "log", "--reverse", "--format=%H", "--", rel], capture_output=True,
                       text=True, stdin=subprocess.DEVNULL)
    approval, rulings = None, {}
    for commit in r.stdout.split() if r.returncode == 0 else []:
        shown = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{rel}"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        if shown.returncode != 0:
            continue
        front, _ = split(shown.stdout)
        rec = front.get("approved")
        if approval is None and isinstance(rec, dict) and rec.get("fingerprint"):
            approval = rec
        for aid, a in amendment_records(front).items():
            if aid not in rulings and a.get("fingerprint"):
                rulings[aid] = a
    return approval, rulings


def problems(text: str, root: Path, rel: str, cfg: dict, identity: str) -> list[str]:
    """What is wrong between a plan and its seals. Called by the plan gate once the approval record is complete."""
    front, body = split(text)
    rec = front.get("approved") if isinstance(front.get("approved"), dict) else {}
    base, found = fingerprints(text, cfg)
    owner = cfg["owner_role"]
    out = []
    sealed_from = cfg["plan"]["sealed_from"]
    if rec.get("fingerprint"):
        if rec["fingerprint"] != base:
            out.append(f"the plan changed after it was approved. A requirement added after approval is an amendment: "
                       f"restore the approved text, put the addition under `## Amendment N: <title>`, and have the "
                       f"{owner} approve or defer it (rig approve --show {rel} says what is sealed)")
    elif sealed_from and str(rec.get("at") or "")[:10] >= str(sealed_from):
        out.append(f"the approval is not sealed to the text that was approved. Record it with: "
                   f"rig approve {rel} --message \"<the {owner}'s words>\"")
    out += [f"Amendment {aid} has an acceptance table of its own. Move its rows into the table under `## Acceptance`, "
            f"marked (Amendment {aid}), and leave only their ids in the amendment: the amendment is sealed when the "
            f"{owner} rules on it, so rows inside it could never be settled, and the gate reads the one table"
            for aid in tables_in_amendments(text)]
    records = amendment_records(front)
    for aid, digest in found.items():
        a = records.get(aid)
        if a is None:
            out.append(f"Amendment {aid} has no ruling. The {owner} approves it (rig approve {rel} --amendment {aid} "
                       f"--message \"<their words>\") or defers it (--defer D-<slug>-<n>); nothing is committed "
                       "under this plan until then")
            continue
        missing = [k for k in ("by", "at", "message", "fingerprint") if not str(a.get(k) or "").strip()]
        if missing:
            out.append(f"Amendment {aid}: its ruling lacks {', '.join(missing)}")
        elif a["fingerprint"] != digest:
            out.append(f"Amendment {aid} changed after the {owner} ruled on it. Restore it, and put the change in a "
                       "new amendment")
        elif os.environ.get("RIG_CI") != "1" and str(a["by"]).strip() != identity.strip():
            # Judged by `rig gates --ci` there is no person at the terminal to compare (H-33 Amendment 1).
            out.append(f"Amendment {aid}: its ruling is by {a['by']!r}, but the repository's git identity is {identity!r}")
        if a.get("kind") not in (None, "approval", "deferred"):
            out.append(f"Amendment {aid}: kind {a.get('kind')!r} is not `approval` or `deferred`")
        if a.get("kind") == "deferred" and not _IOU.match(str(a.get("iou") or "")):
            out.append(f"Amendment {aid} is deferred and names no deferral (`iou: D-<slug>-<n>`)")
    out += [f"the frontmatter rules on Amendment {aid}, and the plan has no such section" for aid in records if aid not in found]
    out += acceptance_problems(text, front, owner)
    was, were = first_sealed(root, rel)
    if was is not None and not _same(was, rec):
        out.append("the approval record differs from the one first committed. An approval is not edited or made "
                   "again: a change to the plan is an amendment")
    out += [f"Amendment {aid}: its ruling differs from the one first committed" for aid, a in were.items()
            if aid in records and not _same(a, records[aid])]
    return out


def rulings(text: str) -> list[dict]:
    """Every complete amendment ruling in a plan, for the bench."""
    front, _ = split(text)
    return [{"id": aid, **a} for aid, a in amendment_records(front).items()
            if all(str(a.get(k) or "").strip() for k in ("by", "at", "message"))]


# ------------------------------------------------------------------ recording

def _write(path: Path, front: dict, body: str) -> None:
    dumped = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, default_flow_style=False, width=1000)
    path.write_text(f"---\n{dumped}---\n{body}", encoding="utf-8", newline="\n")


def record(path: Path, root: Path, cfg: dict, message: str, at: str | None = None, amendment: str | None = None,
           defer: str | None = None, identity: str = "") -> str:
    """Write the ruling into the plan. Returns what was recorded; raises ValueError with what stops it."""
    text = path.read_text(encoding="utf-8")
    front, body = split(text)
    if not _FRONT.match(text):
        raise ValueError("the plan has no frontmatter; start from the plan template (docs/templates/plan.md, or the "
                         "seeds' rig/seeds/intellirig/templates/plan.md), or open it with `approved: {by: null, at: null, "
                         "message: null}` between two --- lines")
    if not message.strip():
        raise ValueError("--message is the owner's own words and cannot be empty")
    at = at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        datetime.strptime(at, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise ValueError("--at is UTC to the second: YYYY-MM-DDTHH:MM:SSZ") from None
    base, found = fingerprints(text, cfg)
    from . import plan_gate                       # plan_gate imports this module
    left = sorted(plan_gate.left_ids(text, cfg))  # what the owner leaves by this ruling
    proposed = sorted(plan_gate.proposed_ids(text, cfg))   # and proposes for a unit of its own (H-18, decision 5)
    required = acceptance_record(text)             # what the owner requires by this ruling
    # A ruling seals what the file holds (D-H-12-3): rows the gate cannot read, and acceptance ids the table lacks,
    # are refused before anything is written.
    if amendment is None:
        scope = body
    else:
        m = re.search(rf"^##\s+Amendment\s+{re.escape(str(amendment))}\b[^\n]*\n(.*?)(?=^##\s|\Z)", body, re.S | re.M | re.I)
        scope = m.group(0) if m else ""
    refused = plan_gate.path_row_problems(text, cfg) + plan_gate.acceptance_ref_problems(text, scope)
    if refused:
        raise ValueError("nothing was recorded, because the ruling would seal what the gate cannot read: "
                         + "; ".join(refused))
    ruling = {"by": identity, "at": at, "message": message.strip()}
    rel = path.resolve().relative_to(root.resolve()).as_posix()
    if amendment is None:
        if defer:
            raise ValueError("--defer is for an amendment; a whole plan is deferred with kind: plan_deferral")
        old = front.get("approved") if isinstance(front.get("approved"), dict) else {}
        if old.get("fingerprint") or first_sealed(root, rel)[0]:
            raise ValueError("this plan is already approved and sealed. A change to it is an amendment: add "
                             "`## Amendment N: <title>` and approve that")
        front["approved"] = {**ruling, "fingerprint": base, "left": left, "proposed": proposed,
                             "acceptance": required}
        said = f"approved, sealed to {base[:12]}"
    else:
        aid = str(amendment).lower()
        if not (isinstance(front.get("approved"), dict) and front["approved"].get("at")):
            raise ValueError("the plan itself is not approved yet; an amendment amends an approved plan")
        if aid not in found:
            raise ValueError(f"the plan has no `## Amendment {aid}: <title>` section")
        records = front.get("amendments") if isinstance(front.get("amendments"), dict) else {}
        if any(str(k).lower() == aid for k in records):
            raise ValueError(f"Amendment {aid} already has a ruling. To change it, write a new amendment")
        if aid in tables_in_amendments(text):
            raise ValueError(f"Amendment {aid} has an acceptance table of its own. Move its rows into the table under "
                             "`## Acceptance` first; a ruling would seal them where they can never be settled")
        if defer and not _IOU.match(defer):
            raise ValueError("--defer names the deferral the amendment is owed under: D-<slug>-<n>")
        ruling["fingerprint"] = found[aid]
        ruling["left"] = left
        ruling["proposed"] = proposed
        ruling["acceptance"] = required
        if defer:
            ruling.update(kind="deferred", iou=defer)
        front["amendments"] = {**records, aid: ruling}
        said = f"Amendment {aid} " + (f"deferred under {defer}" if defer else "approved") + f", sealed to {found[aid][:12]}"
    _write(path, front, body)
    return said


def show(text: str, root: Path, rel: str, cfg: dict, identity: str) -> str:
    front, body = split(text)
    rec = front.get("approved") if isinstance(front.get("approved"), dict) else {}
    base, found = fingerprints(text, cfg)
    free = cfg["plan"]["free_sections"]
    lines = [f"{rel}: " + (f"approved {rec.get('at')} by {rec.get('by')}" if rec.get("at") else "not approved")
             + ("" if not rec.get("at") else ", sealed" if rec.get("fingerprint") else ", NOT sealed")
             + (f"; left: {', '.join(rec['left']) or 'none'}" if isinstance(rec.get("left"), list) else "")]
    held = held_to(front)
    if held:
        lines.append(f"  acceptance: {len(held[1])} row(s) held to the ruling of {held[0]}")
    for heading, _ in sections(body):
        aid = amendment_id(heading)
        a = amendment_records(front).get(aid or "")
        state = ("free: filled in as the work goes" if _is_free(heading, free) else "sealed by the approval") if aid is None \
            else "NO RULING" if not a else f"{'deferred under ' + str(a.get('iou')) if a.get('kind') == 'deferred' else 'approved'} {a.get('at')}"
        lines.append(f"  {'## ' + heading if heading else '(title and preamble)':<44} {state}")
    lines += [f"  PROBLEM: {p}" for p in shown_problems(text, root, rel, cfg, identity)]
    return "\n".join(lines)


def shown_problems(text: str, root: Path, rel: str, cfg: dict, identity: str) -> list[str]:
    """The problems `--show` prints, which is also what its exit code answers by (H-40, decision 4): those of a plan
    that holds an approval. `main` asks this and never searches the printed text, where a plan's own heading may
    hold the word."""
    front, _ = split(text)
    rec = front.get("approved") if isinstance(front.get("approved"), dict) else {}
    return problems(text, root, rel, cfg, identity) if rec.get("at") else []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("plan")
    ap.add_argument("--message", help="the owner's message, verbatim")
    ap.add_argument("--at", help="that message's UTC time, YYYY-MM-DDTHH:MM:SSZ; default now")
    ap.add_argument("--amendment", help="rule on this amendment instead of the plan")
    ap.add_argument("--defer", help="defer the amendment under this deferral id")
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"rig approve: {e}")
        return 1
    from . import plan_gate
    path = Path(a.plan) if Path(a.plan).is_absolute() else Path.cwd() / a.plan
    if not path.is_file():
        path = root / a.plan
    if not path.is_file():
        print(f"rig approve: no plan at {a.plan}")
        return 1
    rel = path.resolve().relative_to(root.resolve()).as_posix()
    identity = plan_gate.git_identity(root)
    if a.show:
        text = path.read_text(encoding="utf-8")
        print(show(text, root, rel, cfg, identity))
        return 1 if shown_problems(text, root, rel, cfg, identity) else 0
    if not a.message:
        print("rig approve: --message is required: the owner's own words, verbatim")
        return 2
    try:
        said = record(path, root, cfg, a.message, a.at, a.amendment, a.defer, identity)
    except ValueError as e:
        print(f"rig approve: {e}")
        return 1
    print(f"{rel}: {said}, by {identity}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
