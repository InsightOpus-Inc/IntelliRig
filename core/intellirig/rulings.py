# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The owner's rulings and open questions: one store, written with the owner's words.

    rig rule <id> --question "..." --words "<the owner's exact words>" --at <UTC>
                  [--closes <question or consent id>] [--supersedes <ruling id>] [--standing]
    rig rule --ask <id> "<question>"      record a question as open
    rig rule --list                       open questions, standing rulings, the newest rulings
    rig rule --show <id>                  one ruling or question

A ruling is the owner's words, never the agent's paraphrase. The words must be
in one user turn of this project's session transcripts at the time given, as
for a plan's approval (`rig approve`); where no transcript can be read, the
ruling is recorded `unproven`, and says so. A ruling is never edited or
removed: a later ruling supersedes it. A settled ruling is never raised again.

The store is `paths.rulings` (`rig/records/rulings.json`):

    {"rulings":   [{id, date, ruling, words, question, at, by, proof,
                    closes?, supersedes?, standing?, claims?, evidence?}],
     "questions": [{id, asked, question, by}]}

`date` and `ruling` are what the store's other readers have always read
(`settlement` for `consent=`, the librarian, memory, receipts); `ruling` holds
the owner's words.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "intellirig"

from . import config as rig_config  # noqa: E402

RIG = {
    "scope": "harness", "block": "memory", "role": "tool", "fires": ["on-demand"],
    "reads": ["rulings", "transcripts"], "writes": ["rulings"],
    "summary": "record the owner's ruling in their own words, proven from the transcript; open questions; never re-asked",
}

_ID = re.compile(r"^[a-z0-9][a-z0-9:._-]*$")
_AT = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
_ABOUT = ("The owner's rulings and open questions. Append-only: written by `rig rule`, never edited. "
          "A ruling is superseded by a later one, never removed.")


class RulingError(ValueError):
    pass


# ------------------------------------------------------------------ the store

def store_path(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["rulings"]


def load(root: Path, cfg: dict) -> dict:
    path = store_path(root, cfg)
    if not path.is_file():
        return {"rulings": [], "questions": []}
    doc = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(doc, list):                       # the oldest form: a bare list of rulings
        doc = {"rulings": doc}
    doc.setdefault("rulings", [])
    doc.setdefault("questions", [])
    return doc


def save(root: Path, cfg: dict, doc: dict) -> None:
    path = store_path(root, cfg)
    path.parent.mkdir(parents=True, exist_ok=True)
    out = {"_about": _ABOUT, "rulings": doc.get("rulings", []), "questions": doc.get("questions", [])}
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def superseded(doc: dict) -> set[str]:
    return {str(r["supersedes"]) for r in doc["rulings"] if isinstance(r, dict) and r.get("supersedes")}


def in_force(doc: dict) -> list[dict]:
    """Rulings no later ruling supersedes, oldest first."""
    gone = superseded(doc)
    return [r for r in doc["rulings"] if isinstance(r, dict) and str(r.get("id")) not in gone]


def standing(doc: dict) -> list[dict]:
    return [r for r in in_force(doc) if r.get("standing")]


def closed(doc: dict) -> dict[str, dict]:
    """Question id -> the ruling in force that closed it."""
    return {str(r["closes"]): r for r in in_force(doc) if r.get("closes")}


def open_questions(doc: dict) -> list[dict]:
    done = closed(doc)
    return [q for q in doc["questions"] if isinstance(q, dict) and str(q.get("id")) not in done]


def ids(doc: dict) -> set[str]:
    return {str(r.get("id")) for r in doc["rulings"] if isinstance(r, dict)}


# ------------------------------------------------------------------ proof

def transcript_dir(root: Path) -> Path:
    """Where Claude Code keeps this project's session transcripts. INTELLIRIG_TRANSCRIPTS overrides it (tests)."""
    env = os.environ.get("INTELLIRIG_TRANSCRIPTS")
    if env:
        return Path(env)
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(root.resolve()))


def _transcripts_module():
    from . import shipped
    folder = shipped.path("adapters/claude-code")
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))
    import transcripts                              # the adapter's reader: one user turn, its own time
    return transcripts


def prove(root: Path, words: str, at: str, what: str = "the ruling's words") -> tuple[str, str]:
    """('transcript', where) when the words are in a user turn at `at`; ('unproven', why) when no
    transcript can be read here. Raises when transcripts exist and the words are not in a user turn then, in the
    reader's own sentence, which names a message queued while the agent worked (H-39, decision 10). `what` is the
    name that sentence gives the words."""
    folder = transcript_dir(root)
    if not folder.is_dir() or not any(folder.glob("*.jsonl")):
        return "unproven", f"no session transcripts for this project at {folder}"
    ok, where = _transcripts_module().find_approval(folder, words, at, what)
    if not ok:
        raise RulingError(where)
    return "transcript", where


# ------------------------------------------------------------------ writing

def _who(root: Path) -> str:
    from .plan_gate import git_identity
    return git_identity(root)


def _check_id(rid: str, what: str) -> None:
    if not _ID.match(rid or ""):
        raise RulingError(f"{what} id {rid!r}: lower case letters, digits and . _ : - only")


def record(root: Path, cfg: dict, rid: str, question: str, words: str, at: str, closes: str | None = None,
           supersedes: str | None = None, is_standing: bool = False, claims: list[str] | None = None,
           evidence: list[str] | None = None) -> dict:
    _check_id(rid, "a ruling's")
    if not question.strip():
        raise RulingError("a ruling names the question it answers (--question)")
    if not words.strip():
        raise RulingError("a ruling carries the owner's exact words (--words)")
    if not _AT.match(at or ""):
        raise RulingError(f"--at {at!r}: the turn's own time, UTC to the second, as 2026-12-08T19:03:24Z")
    doc = load(root, cfg)
    if rid in ids(doc):
        raise RulingError(f"ruling {rid} is already recorded; a later ruling supersedes it (--supersedes {rid})")
    if supersedes and supersedes not in ids(doc):
        raise RulingError(f"--supersedes {supersedes}: no ruling with that id")
    proof, where = prove(root, words, at)
    row = {"id": rid, "date": at[:10], "ruling": words, "words": words, "question": question.strip(), "at": at,
           "by": _who(root), "proof": proof, "proof_detail": where}
    if closes:
        row["closes"] = closes
    if supersedes:
        row["supersedes"] = supersedes
    if is_standing:
        row["standing"] = True
    if claims:
        row["claims"] = claims
    if evidence:
        row["evidence"] = evidence
    doc["rulings"].append(row)
    save(root, cfg, doc)
    return row


def ask(root: Path, cfg: dict, qid: str, question: str, now: str | None = None) -> dict:
    _check_id(qid, "a question's")
    if not question.strip():
        raise RulingError("an open question needs its text")
    doc = load(root, cfg)
    if qid in {str(q.get("id")) for q in doc["questions"]}:
        raise RulingError(f"question {qid} is already recorded")
    row = {"id": qid, "asked": (now or datetime.now(timezone.utc).strftime("%Y-%m-%d")), "question": question.strip(),
           "by": _who(root)}
    doc["questions"].append(row)
    save(root, cfg, doc)
    return row


def append_plain(root: Path, cfg: dict, rid: str, text: str, by: str, date: str) -> None:
    """A ruling a tool records on the owner's behalf from a command they ran (a seed retired by adoption):
    the old `{id, date, ruling, by}` form, with no words to prove."""
    doc = load(root, cfg)
    doc["rulings"].append({"id": rid, "date": date, "ruling": text, "by": by})
    save(root, cfg, doc)


# ------------------------------------------------------------------ reading

def line(r: dict) -> str:
    words = r.get("words") or r.get("ruling") or ""
    proof = r.get("proof", "transcript")
    tail = (" (a GitHub review by " + str(r.get("by")) + ")" if proof == "github-review"   # H-25, decision 9
            else "" if proof == "transcript" or "proof" not in r else " (unproven)")
    return f"{r.get('date', '?')} {r.get('id')}: \"{words}\"" + tail


def render_list(doc: dict, newest: int = 10) -> str:
    out = []
    qs = open_questions(doc)
    out.append(f"Open questions ({len(qs)}):" if qs else "Open questions: none")
    out += [f"  {q['id']}: {q.get('question', '')} (asked {q.get('asked', '?')})" for q in qs]
    st = standing(doc)
    out.append(f"Standing rulings ({len(st)}):" if st else "Standing rulings: none")
    out += [f"  {line(r)}" for r in st]
    rest = [r for r in in_force(doc) if not r.get("standing")][-newest:]
    out.append(f"Newest rulings ({len(rest)} shown):" if rest else "Other rulings: none")
    out += [f"  {line(r)}" + (f"  [closes {r['closes']}]" if r.get("closes") else "") for r in reversed(rest)]
    gone = superseded(doc)
    if gone:
        out.append(f"Superseded, kept on record: {', '.join(sorted(gone))}")
    return "\n".join(out)


def show(doc: dict, rid: str) -> str:
    for r in doc["rulings"]:
        if str(r.get("id")) == rid:
            state = " (superseded)" if rid in superseded(doc) else ""
            return json.dumps(r, indent=1, ensure_ascii=False) + state
    for q in doc["questions"]:
        if str(q.get("id")) == rid:
            by = closed(doc).get(rid)
            return json.dumps(q, indent=1, ensure_ascii=False) + (f"\nclosed by {by['id']}" if by else "\nopen")
    raise RulingError(f"no ruling or question {rid}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig rule", description=__doc__.split("\n\n")[0])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--question")
    ap.add_argument("--words")
    ap.add_argument("--at")
    ap.add_argument("--closes")
    ap.add_argument("--supersedes")
    ap.add_argument("--standing", action="store_true")
    ap.add_argument("--ask", nargs=2, metavar=("ID", "QUESTION"))
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--show")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"rig rule: {e}")
        return 1
    try:
        if a.list or not (a.id or a.ask or a.show):
            print(render_list(load(root, cfg)))
            return 0
        if a.show:
            print(show(load(root, cfg), a.show))
            return 0
        if a.ask:
            q = ask(root, cfg, a.ask[0], a.ask[1])
            print(f"open question {q['id']} recorded. Stage {cfg['paths']['rulings']} and run `rig regen`")
            return 0
        row = record(root, cfg, a.id, a.question or "", a.words or "", a.at or "", a.closes, a.supersedes, a.standing)
    except RulingError as e:
        print(f"rig rule: {e}")
        return 1
    print(f"ruling {row['id']} recorded ({row['proof']}: {row['proof_detail']}). "
          f"Stage {cfg['paths']['rulings']} and run `rig regen`")
    return 0


if __name__ == "__main__":
    sys.exit(main())
