# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The commit-msg gate: a person certifies each commit, and the words of a waiver are on the record.

Run by the `commit-msg` hook with the path of the message git is about to record:

    python -m intellirig.commit_msg .git/COMMIT_EDITMSG

Two checks, each a switch in config `commit_msg`, both off by default: a
project chooses its own contribution policy.

    sign_off       the message carries `Signed-off-by: <name> <email>` naming the
                   committer: the Developer Certificate of Origin, by which the
                   person who commits certifies their right to contribute it,
                   whoever or whatever wrote it. `git commit -s` adds the line.
    waiver_words   a commit made with the plan gate's waiver variable set
                   (config `plan.allow_unverified_env`) carries a `Waived-by:`
                   line with the owner's words in quotes. Without it the waiver
                   is kept only in this machine's run log.

Like every gate, it judges by the config committed before the commit (H-5),
and a committed config that cannot be read is judged with both switches on.
It writes one record to the run log, under the label `commit-msg`.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from pathlib import Path

from . import config as rig_config
from . import gates

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-msg"],
    "reads": ["config"], "writes": ["run-log"],
    "summary": "the commit-msg gate: a Signed-off-by naming the committer, and a waiver's words in the message",
}

LABEL = "commit-msg"
SWITCHES = ("sign_off", "waiver_words")
SIGNED = re.compile(r"^Signed-off-by:\s*(.*?)\s*<([^<>\s]+)>\s*$", re.M | re.I)
WAIVED = re.compile(r'^Waived-by:\s*\S.*"[^"]*\S[^"]*"', re.M | re.I)


def message_lines(text: str) -> str:
    """The message as git records it: the comment lines git strips are not part of it."""
    return "\n".join(ln for ln in text.replace("\r\n", "\n").split("\n") if not ln.startswith("#"))


def committer(root: Path) -> tuple[str, str]:
    """(name, email) of the person committing, as git will record them."""
    r = subprocess.run(["git", "-C", str(root), "var", "GIT_COMMITTER_IDENT"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    m = re.match(r"^(.*?)\s*<([^>]*)>", r.stdout.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", "")


def problems(message: str, cfg: dict, who: tuple[str, str], waived: bool) -> list[str]:
    msg, c, out = message_lines(message), cfg["commit_msg"], []
    if c["sign_off"]:
        signed = SIGNED.findall(msg)
        if not signed:
            out.append("the message has no Signed-off-by line. Each commit is certified by the person who makes it, "
                       "under the Developer Certificate of Origin: commit with `git commit -s`, which adds "
                       f"`Signed-off-by: {who[0]} <{who[1]}>`")
        elif not any(email.lower() == who[1].lower() for _, email in signed):
            out.append(f"the Signed-off-by line names {', '.join(f'{n} <{e}>' for n, e in signed)}, not the committer "
                       f"{who[0]} <{who[1]}>. The person who commits signs off: `git commit -s`")
    if c["waiver_words"] and waived and not WAIVED.search(msg):
        out.append(f"this commit is made under a waiver ({cfg['plan']['allow_unverified_env']}=1), and the message does "
                   "not say so. Add the owner's words, so the waiver is on the record: "
                   "`Waived-by: <name> <email>: \"<the owner's words>\"`")
    return out


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("usage: python -m intellirig.commit_msg <message file>")
        return 2
    os.environ[rig_config.JUDGE_ENV] = "1"
    try:
        root = rig_config.find_root()
        got = rig_config.committed(root)
        cfg = got[0] if got else rig_config.working(root)
    except (OSError, rig_config.ConfigError) as e:
        print(f"rig commit-msg: {e}\ncommit blocked: repair rig.config.json")
        return 1
    if got and got[1] != "committed":
        cfg = {**cfg, "commit_msg": {**cfg["commit_msg"], **{k: True for k in SWITCHES}}}
        print(f"rig commit-msg: judged by the {got[1]}")
    t0 = time.time()
    try:
        message = Path(argv[0]).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        message, found = "", [f"the message file cannot be read: {e}"]
    else:
        found = problems(message, cfg, committer(root), os.environ.get(cfg["plan"]["allow_unverified_env"]) == "1")
    detail = found[-1] if found else "signed off" if cfg["commit_msg"]["sign_off"] else "no check switched on"
    gates.Runner(root, cfg).record(LABEL, "fail" if found else "pass", time.time() - t0, detail, "host", gates.host_runtime())
    if found:
        print("\n".join(f"rig commit-msg: {p}" for p in found) + "\ncommit blocked: fix the message (do not --no-verify past it)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
