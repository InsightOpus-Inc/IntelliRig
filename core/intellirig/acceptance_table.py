# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The acceptance table, defined once and read exactly.

A plan lists its acceptance cases in one table:

    | id | kind | status | workspace | steps | expected | evidence |

- `status` is the verdict ALONE: one of STATUSES. Everything else (when, who,
  what was seen, why it was reopened) goes in `evidence`. A reader that searches
  the status cell for a verdict word reads `OPEN (the first half PASS)` as
  settled; this one compares the whole cell.
- `kind` is one of KINDS.
- ids are a letter and a number, grouped by letter in the order A, L, P, M
  (others after, alphabetically), numbers ascending, no duplicates.

    python -m intellirig.acceptance_table PATH --check
    python -m intellirig.acceptance_table PATH --set M4 PASS --evidence "owner, 2026-03-14: saw the banner"
    python -m intellirig.acceptance_table PATH --add M9 manual --workspace "..." --steps "..." --expected "..."

Edit rows with the tool, not by hand: `--set` writes the verdict and appends the
evidence, `--add` inserts the row in its place as OPEN, and both refuse a status
outside the list and a `|` inside a cell. A row is a requirement: on a plan
whose ruling records its rows (approve.py), a row added is refused by the plan
gate until the owner approves an amendment with it, and `--add` says so.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "artifacts", "role": "library", "fires": ["on-demand"],
    "reads": ["plans"], "writes": ["plans"],
    "summary": "defines the acceptance table: seven columns, an exact verdict in the status cell, ordered ids",
}

COLUMNS = ("id", "kind", "status", "workspace", "steps", "expected", "evidence")
KINDS = ("auto", "auto-post-release", "local", "probe", "manual", "manual-post-release", "prod")
STATUSES = ("PASS", "FAIL", "OPEN", "N/A", "SKIP", "WAIVED")
SETTLED = ("PASS", "N/A", "SKIP", "WAIVED")
LETTER_ORDER = ("A", "L", "P", "M")

_ID = re.compile(r"^([A-Z])(\d+)([a-z]?)$")
_ROW = re.compile(r"^\|(?P<cells>.*)\|\s*$")


def is_settled(status: str) -> bool:
    """The whole cell is one of SETTLED. Never a search inside prose."""
    return (status or "").strip() in SETTLED


def _cells(line: str) -> list[str] | None:
    m = _ROW.match(line.strip())
    return [c.strip() for c in m.group("cells").split("|")] if m else None


def _is_sep(cells: list[str]) -> bool:
    return bool(cells) and all(c and set(c) <= set("-: ") for c in cells)


def find_table(doc: str) -> tuple[int, int] | None:
    """(first data line, end exclusive) of the table under the seven-column
    header, as indexes into doc.splitlines(); None when there is no such header."""
    lines = doc.splitlines()
    # A plan's table is the one under its Acceptance heading. A table that sits
    # earlier in the document must not stand in for it: its rows would be the
    # only ones the gate saw.
    start = next((i for i, ln in enumerate(lines) if re.match(r"^##\s+Acceptance\b", ln, re.I)), 0)
    for i, ln in enumerate(lines):
        if i < start:
            continue
        c = _cells(ln)
        if c and [x.lower() for x in c] == list(COLUMNS):
            j = i + 1
            if j < len(lines) and _is_sep(_cells(lines[j]) or []):
                j += 1
            k = j
            while k < len(lines) and _cells(lines[k]) is not None:
                k += 1
            return j, k
    return None


def rows(doc: str) -> list[dict]:
    span = find_table(doc)
    if not span:
        return []
    out = []
    for ln in doc.splitlines()[span[0]:span[1]]:
        c = _cells(ln) or []
        r = {k: (c[i] if i < len(c) else "") for i, k in enumerate(COLUMNS)}
        r["_n"] = len(c)
        out.append(r)
    return out


def _id_key(rid: str) -> tuple | None:
    m = _ID.match(rid.strip())
    if not m:
        return None
    letter, num, suffix = m.group(1), int(m.group(2)), m.group(3)
    rank = LETTER_ORDER.index(letter) if letter in LETTER_ORDER else len(LETTER_ORDER)
    return rank, letter, num, suffix


def problems(doc: str, where: str = "") -> list[str]:
    """Every way the table departs from the definition, each naming its row."""
    pre = f"{where}: " if where else ""
    if not find_table(doc):
        return [f"{pre}no acceptance table with the header `| {' | '.join(COLUMNS)} |`"]
    out, seen, prev = [], set(), None
    for r in rows(doc):
        rid = r["id"].strip("* ").strip()
        if r["_n"] != len(COLUMNS):
            out.append(f"{pre}{rid or '?'}: {r['_n']} cells, the table has {len(COLUMNS)} "
                       "(a `|` inside a cell splits it; reword it)")
        key = _id_key(rid)
        if key is None:
            out.append(f"{pre}{rid or '?'}: not a case id (a letter and a number, such as M4)")
            continue
        if rid in seen:
            out.append(f"{pre}{rid}: duplicate id")
        seen.add(rid)
        if prev is not None and key < prev[1]:
            out.append(f"{pre}{rid}: out of order after {prev[0]} (A, L, P, M; numbers ascending)")
        prev = (rid, key)
        if r["kind"].strip() not in KINDS:
            out.append(f"{pre}{rid}: kind `{r['kind']}` is not one of {', '.join(KINDS)}")
        if r["status"].strip() not in STATUSES:
            out.append(f"{pre}{rid}: status `{r['status'][:60]}` is not exactly one of "
                       f"{', '.join(STATUSES)}; the status cell is the verdict alone, and notes go in evidence")
    return out


def unsettled(doc: str, kinds: tuple | list) -> list[str]:
    """ids of the rows of the given kinds whose verdict is not settled."""
    return [r["id"].strip("* ").strip() for r in rows(doc)
            if r["kind"].strip() in kinds and not is_settled(r["status"])]


def unsettled_except(doc: str, after_kinds: tuple | list) -> list[tuple[str, str, str]]:
    """(id, kind, status) of every row whose verdict is not settled, whatever its kind, except the kinds that can
    only be checked after the commit leaves the machine. What a release must have settled (Article 19)."""
    return [(r["id"].strip("* ").strip(), r["kind"].strip(), r["status"].strip()) for r in rows(doc)
            if r["kind"].strip() not in after_kinds and not is_settled(r["status"])]


# -- editing -------------------------------------------------------------------

def _fmt(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _join(lines: list[str], like: str) -> str:
    return "\n".join(lines) + ("\n" if like.endswith("\n") else "")


def set_status(doc: str, rid: str, status: str, evidence: str | None = None) -> str:
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}")
    if evidence and "|" in evidence:
        raise ValueError("evidence may not contain `|`")
    span = find_table(doc)
    if not span:
        raise ValueError("no acceptance table")
    lines = doc.splitlines()
    for i in range(*span):
        c = _cells(lines[i]) or []
        if c and c[0].strip("* ").strip() == rid:
            if len(c) != len(COLUMNS):
                raise ValueError(f"{rid} has {len(c)} cells, expected {len(COLUMNS)}")
            c[2] = status
            if evidence:
                c[6] = f"{c[6]} {evidence}".strip()
            lines[i] = _fmt(c)
            return _join(lines, doc)
    raise ValueError(f"no row {rid}")


def add_row(doc: str, rid: str, kind: str, workspace: str, steps: str, expected: str) -> str:
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {', '.join(KINDS)}")
    key = _id_key(rid)
    if key is None:
        raise ValueError("id must be a letter and a number, such as M4")
    new = [rid, kind, "OPEN", workspace, steps, expected, ""]
    if any("|" in x for x in new):
        raise ValueError("a cell may not contain `|`")
    span = find_table(doc)
    if not span:
        raise ValueError("no acceptance table")
    lines = doc.splitlines()
    at = span[1]
    for i in range(*span):
        c = _cells(lines[i]) or []
        cid = c[0].strip("* ").strip() if c else ""
        if cid == rid:
            raise ValueError(f"{rid} already exists")
        other = _id_key(cid)
        if other is not None and other > key:
            at = i
            break
    lines.insert(at, _fmt(new))
    return _join(lines, doc)


def _ruled(doc: str) -> bool:
    """Whether a ruling of the plan records its acceptance rows (approve.py)."""
    from . import approve
    return approve.held_to(approve.split(doc)[0]) is not None


def settle_row(plan: Path, rid: str, words: str, at: str) -> int:
    """A manual row settled by its person: their words proven, a line in the test-run log, the row citing it."""
    from . import config as rig_config, test_runs
    try:
        root, cfg = rig_config.load()
        rel = plan.resolve().relative_to(root.resolve()).as_posix()
        line = test_runs.settle(root, cfg, rel, rid, words, at)
        doc = set_status(plan.read_text(encoding="utf-8"), rid, "PASS",
                         f"{line['by']['name']}, {at}: \"{' '.join(words.split())}\" (test-runs: {line['run']})")
    except (OSError, ValueError, rig_config.ConfigError) as e:
        print(f"refused: {e}")
        return 2
    plan.write_text(doc, encoding="utf-8", newline="\n")
    proof = line.get("proof", "")
    print(f"{rid} settled by {line['by']['name']}: recorded in {cfg['paths']['test_runs']} as {line['run']}"
          + (f" ({proof})" if proof.startswith("unproven") else f", proven by the {proof}"))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Check or edit a plan's acceptance table.")
    ap.add_argument("path")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--set", nargs=2, metavar=("ID", "STATUS"))
    g.add_argument("--add", nargs=2, metavar=("ID", "KIND"))
    g.add_argument("--settle", metavar="ID", help="settle a manual row by the person's own words, proven against "
                   "the session transcript and recorded in the test-run log (H-20, decision 17)")
    ap.add_argument("--message", help="with --settle: the person's words, verbatim")
    ap.add_argument("--at", help="with --settle: the UTC time of their message, YYYY-MM-DDTHH:MM:SSZ")
    ap.add_argument("--evidence")
    ap.add_argument("--workspace", default="")
    ap.add_argument("--steps", default="")
    ap.add_argument("--expected", default="")
    a = ap.parse_args(argv)
    p = Path(a.path)
    doc = p.read_text(encoding="utf-8")
    if a.settle:
        return settle_row(p, a.settle, a.message or "", a.at or "")
    if not a.check:
        try:
            doc = (set_status(doc, a.set[0], a.set[1], a.evidence) if a.set
                   else add_row(doc, a.add[0], a.add[1], a.workspace, a.steps, a.expected))
        except ValueError as e:
            print(f"refused: {e}")
            return 2
        p.write_text(doc, encoding="utf-8", newline="\n")
        if a.add and _ruled(doc):
            print(f"{a.add[0]} is a requirement added after approval: the plan gate refuses it until the owner approves "
                  "an amendment with the row there (`## Amendment N: <title>`, the row marked (Amendment N), "
                  "then rig approve --amendment N)")
    found = problems(doc, p.as_posix())
    for f in found:
        print(f)
    print(f"acceptance table: {len(rows(doc))} row(s), {len(found)} problem(s)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
