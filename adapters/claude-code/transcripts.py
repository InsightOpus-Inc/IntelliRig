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


def find_approval(transcript_dir: Path, message: str, at: str) -> tuple[bool, str]:
    """Is `message` in a user turn timestamped `at`, in any transcript of the project?"""
    needle = " ".join(message.split())
    pre = prefilter(message)
    elsewhere = False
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
                    elsewhere = True
    if elsewhere:
        return False, f"the approval message appears in the transcripts, but not in a user turn timestamped {at}"
    return False, ("the approval message is in no user turn of this project's transcripts. Claude Code deletes "
                   "transcripts older than cleanupPeriodDays (30 by default): if the approval is older than that, "
                   "raise the setting in .claude/settings.json and ask for the approval again")
