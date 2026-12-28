# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Proof that an approval was typed by a person: the message, in a user turn,
at the recorded time, in this project's session transcripts.

An approval record in a plan says who approved, when, and in which words. A
commit gate can check that the record is complete. Only the session's own
transcript can show that the words were typed by the user and not written into
the plan by the agent. Provenance means all three hold against the record of
the conversation: the message is in one USER turn (never an assistant turn,
never a tool result), and `at` is that turn's own timestamp.

Claude Code writes each session as a file of JSON lines in the project's
transcript directory, so an approval given in one session stays checkable in
the next. The record layout read here (a `type` of "user", `message.content` as
a string or a list of text parts, a `timestamp`, and `isMeta` on injected
records) is the one observed in the originating practice. If Claude Code
changes it, this check fails closed: the approval cannot be found, and code
edits are refused until this file is updated.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

RIG = {
    "scope": "harness", "block": "session", "role": "library", "reads": ["transcripts"],
    "summary": "finds an approval message in a user turn at its recorded time, across the project's transcripts",
}


def user_texts(rec: dict) -> list[str]:
    """Text a USER typed in this record: never a tool result, never an injected record."""
    if rec.get("type") != "user" or rec.get("isMeta"):
        return []
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, str):
        return [content]
    return [c.get("text", "") for c in (content or []) if isinstance(c, dict) and c.get("type") == "text"]


def second(ts: str) -> str:
    return (ts or "")[:19] + "Z" if ts else ""


def prefilter(message: str) -> str:
    """The longest run a JSON encoder leaves untouched: a cheap filter per line."""
    runs = re.findall(r"[A-Za-z0-9 ,.:;()-]+", message)
    return max(runs, key=len) if runs else ""


# A message a person sends while the agent is working is kept as an attachment or a queue operation, never as their
# turn, so its words cannot be proven (D-H-16-1). The reader says so itself, in one sentence for every caller (H-39,
# decision 10). `{what}` is the sentence's object, so any name for what is being proven reads as English.
QUEUED = ("a message queued while the agent was working holds {what}, and the transcript does not keep such a "
          "message as the person's turn, so it cannot be proven (D-H-16-1). Send the words again as an ordinary "
          "message, and give that message's time")


def queued_texts(rec: dict) -> list[str]:
    """The text of a message the person queued while the agent worked, when this record is one."""
    att = rec.get("attachment") if isinstance(rec.get("attachment"), dict) else {}
    if att.get("type") == "queued_command":
        prompt = att.get("prompt")
        return [prompt] if isinstance(prompt, str) else [p.get("text", "") for p in prompt or [] if isinstance(p, dict)]
    if rec.get("type") == "queue-operation" and isinstance(rec.get("content"), str):
        return [rec["content"]]
    return []


def queued(folder: Path, words: str) -> bool:
    """Are the words in a message the person queued while the agent worked?"""
    needle = " ".join(words.split())
    if not needle or not folder.is_dir():
        return False
    for f in folder.glob("*.jsonl"):
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for ln in lines:
            if "queue" not in ln:
                continue
            try:
                rec = json.loads(ln)
            except ValueError:
                continue
            if isinstance(rec, dict) and any(needle in " ".join(t.split()) for t in queued_texts(rec)):
                return True
    return False


def find_approval(transcript_dir: Path, message: str, at: str, what: str = "the approval message") -> tuple[bool, str]:
    """Is `message` in a user turn timestamped `at`, in any transcript of the project? `what` names what is being
    proven, for the sentence that says why not."""
    needle = " ".join(message.split())
    pre = prefilter(message)
    elsewhere = another_turn = False
    try:
        files = sorted(transcript_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
    except OSError:
        files = []
    for f in files:
        try:
            fh = f.open(encoding="utf-8", errors="replace")
        except OSError:
            continue
        with fh:
            for line in fh:
                if pre and pre not in line:
                    continue
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                texts = user_texts(rec) if isinstance(rec, dict) else []
                if not texts:
                    if needle in " ".join(line.split()):
                        elsewhere = True
                    continue
                if any(needle in " ".join(t.split()) for t in texts):
                    if second(rec.get("timestamp", "")) == at:
                        return True, f"user turn at {at} in {f.name}"
                    another_turn = True
    # A person's turn at another time is the nearer answer: the time is what to correct. Then a queued message, read
    # with no filter on the line, as `queued` always read it.
    if not another_turn and queued(transcript_dir, message):
        return False, QUEUED.format(what=what)
    if elsewhere or another_turn:
        return False, f"the transcripts hold {what}, but not in a user turn timestamped {at}"
    return False, (f"no user turn of this project's transcripts holds {what}. Claude Code deletes transcripts older "
                   "than cleanupPeriodDays (30 by default): if the words are older than that, raise the setting in "
                   ".claude/settings.json and ask for them again")
