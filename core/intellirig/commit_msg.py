# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The commit-msg gate: a person certifies each commit, and the words of a waiver are on the record.

Run by the `commit-msg` hook with the path of the message git is about to record:

    python -m intellirig.commit_msg .git/COMMIT_EDITMSG

Three checks, each a switch in config `commit_msg`, all off by default: a
project chooses its own contribution policy (`rig init` turns `unit` on).

    sign_off       the message carries `Signed-off-by: <name> <email>` naming the
                   committer: the Developer Certificate of Origin, by which the
                   person who commits certifies their right to contribute it,
                   whoever or whatever wrote it. `git commit -s` adds the line.
    waiver_words   a commit made with the plan gate's waiver variable set
                   (config `plan.allow_unverified_env`) carries a `Waived-by:`
                   line with the owner's words in quotes. Without it the waiver
                   is kept only in this machine's run log.
    unit           the subject starts with the commit's unit, `H-7: ` or the
                   product's `Phase 3.2: ` (H-17, decision 1), records-only
                   commits included; merges and reverts are exempt. With
                   `RIG_NO_UNIT=1` the commit goes through and the gate writes
                   `Unit-waived: yes` into the message, so the escape is on
                   the record.

Like every gate, it judges by the config committed before the commit (H-5),
and a committed config that cannot be read is judged with every switch on.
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
from . import gates, units

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-msg"],
    "reads": ["config"], "writes": ["run-log"],
    "summary": "the commit-msg gate: a Signed-off-by naming the committer, a waiver's words, and the unit in the subject",
}

LABEL = "commit-msg"
SWITCHES = ("sign_off", "waiver_words", "unit")
SIGNED = re.compile(r"^Signed-off-by:\s*(.*?)\s*<([^<>\s]+)>\s*$", re.M | re.I)
WAIVED = re.compile(r'^Waived-by:\s*\S.*"[^"]*\S[^"]*"', re.M | re.I)
NO_UNIT_ENV = "RIG_NO_UNIT"
UNIT_WAIVED = "Unit-waived: yes"


def subject(message: str) -> str:
    return next((ln for ln in message_lines(message).split("\n") if ln.strip()), "")


def exempt(subj: str, root: Path | None = None) -> bool:
    """A merge or a revert names the commits it joins or undoes, not a unit."""
    if subj.startswith(("Merge ", 'Revert "')):
        return True
    if root is not None:
        r = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "MERGE_HEAD"], capture_output=True,
                           text=True, stdin=subprocess.DEVNULL)
        head = Path(r.stdout.strip()) if r.returncode == 0 else None
        if head is not None and (head if head.is_absolute() else root / head).is_file():
            return True
    return False


def message_lines(text: str) -> str:
    """The message as git records it: the comment lines git strips are not part of it."""
    return "\n".join(ln for ln in text.replace("\r\n", "\n").split("\n") if not ln.startswith("#"))


def committer(root: Path) -> tuple[str, str]:
    """(name, email) of the person committing, as git will record them."""
    r = subprocess.run(["git", "-C", str(root), "var", "GIT_COMMITTER_IDENT"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    m = re.match(r"^(.*?)\s*<([^>]*)>", r.stdout.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", "")


def unit_problem(message: str, cfg: dict, root: Path | None = None, escaped: bool = False) -> str | None:
    subj = subject(message)
    # H-20, decision 16: in personal mode a member's commits keep the subjects the team writes.
    if not cfg["commit_msg"]["unit"] or rig_config.personal(cfg) or escaped or exempt(subj, root) \
            or units.subject_unit(subj, cfg):
        return None
    # H-20, decision 15.3: a dependency bot writes its own subjects; its change to manifests is judged by the
    # supply-chain checks, and anything else it changes is refused by the plan gate.
    from .plan_gate import dependency_bot_change
    if root is not None and dependency_bot_change(root):
        return None
    return (f"the subject does not start with its unit: `{subj[:60]}`. Every commit names the unit of work it "
            f"belongs to, `H-<n>: ...` or `{units.label(cfg, (1, 2))}: ...`, records-only commits included "
            f"(commit-names-its-work-unit). Rename it, or commit with {NO_UNIT_ENV}=1, which records "
            f"`{UNIT_WAIVED}` in the message")


def problems(message: str, cfg: dict, who: tuple[str, str], waived: bool, root: Path | None = None,
             escaped: bool = False) -> list[str]:
    msg, c, out = message_lines(message), cfg["commit_msg"], []
    no_unit = unit_problem(message, cfg, root, escaped)
    if no_unit:
        out.append(no_unit)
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


def _staged(root: Path, rel: str) -> str | None:
    r = subprocess.run(["git", "-C", str(root), "show", f":{rel}"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else None


def annotation_problems(message: str, root: Path, cfg: dict, today: tuple[str, ...]) -> list[str]:
    """A standalone `[cause:...]` in the message is a record the causal graph reads (H-18, decision 9): it is
    checked with the grammar the logs use, and a `pattern:` strike in it is recorded in the rule file staged with
    the commit, under the commit's date (`today`: the dates the commit may carry, local and UTC)."""
    from . import causal_graph, changelog, moves, rules as rig_rules
    from .causal_grammar import Grammar
    m = causal_graph._STANDALONE.search(message_lines(message))
    if not m:
        return []
    text = m.group(0).strip()
    grammar = Grammar(cfg["grammar"])
    grammar.moves = moves.current(root, cfg)
    known_ids = {d["id"] for e in changelog.read_all(root, cfg) for d in grammar.parse_deferrals(e["text"])}
    folders = rig_config.rule_folders(root, cfg)
    rules = rig_rules.load_all(folders, everything=True)
    out = [f"the annotation in the message, `{text[:80]}`: {p}"
           for p in grammar.check_entry(today[0], text, known_ids, set(rules), root)]
    if grammar.parse_annotation(text) is None:
        out.append(f"the annotation in the message, `{text[:80]}`, has no cause: the graph cannot read it")
    for pat in (grammar.parse_annotation(text) or {}).get("pattern", []):
        path = rig_rules.find(folders, pat)
        if path is None:
            continue                                         # check_entry has named it
        rel = Path(path).resolve().relative_to(root.resolve()).as_posix()
        body = _staged(root, rel)
        body = body if body is not None else Path(path).read_text(encoding="utf-8")
        try:
            meta, _ = rig_rules.parse(body, rel)
        except rig_rules.RuleError as e:
            out.append(str(e))
            continue
        dates = {str(d)[:10] for d in meta.get("occurrences") or []}
        if not dates & set(today):
            out.append(f"the message strikes pattern:{pat}, and {rel} as staged does not record the strike: add "
                       f"\"{today[0]}\" to its occurrences and stage it with this commit")
    return out


def _today() -> tuple[str, ...]:
    from datetime import datetime, timezone
    local, utc = datetime.now().astimezone().date().isoformat(), datetime.now(timezone.utc).date().isoformat()
    return (local,) if local == utc else (local, utc)


def add_trailer(root: Path, message_file: Path, trailer: str) -> None:
    """Add `trailer` to the message's trailer block, beside the trailers already there (`Signed-off-by` from
    `git commit -s`, `Unit-waived`): git reads trailers only from a message's last paragraph, so a line appended as
    a paragraph of its own pushes them out of it. Appended as a paragraph only if git cannot do it."""
    added = subprocess.run(["git", "-C", str(root), "interpret-trailers", "--in-place", "--if-exists", "doNothing",
                            "--trailer", trailer, str(message_file)], capture_output=True, stdin=subprocess.DEVNULL)
    text = message_file.read_text(encoding="utf-8", errors="replace")
    if added.returncode or trailer not in text:
        message_file.write_text(text.rstrip("\n") + "\n\n" + trailer + "\n", encoding="utf-8")


def mark_checkpoint(root: Path, cfg: dict, message_file: Path, say=print) -> bool:
    """H-20, decision 18: a commit made without a passing release run over what it stages is a checkpoint, and its
    message says so (`Rig-Tested: no (checkpoint)`), so `rig gates --ci --landing` can refuse it on the shared branch
    unless it was squashed into a tested commit. Personal mode leaves the team's messages as they are; a merge is
    judged by its parents; CI judges commits already made."""
    from . import test_runs
    if rig_config.personal(cfg) or os.environ.get("RIG_CI") == "1":
        return False
    merge_head = subprocess.run(["git", "-C", str(root), "rev-parse", "--git-path", "MERGE_HEAD"], capture_output=True,
                                text=True, stdin=subprocess.DEVNULL).stdout.strip()
    if merge_head and (root / merge_head).exists():
        return False
    try:
        message = message_file.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return False
    if test_runs.CHECKPOINT in message or test_runs.staged_change_tested(root, cfg):
        return False
    add_trailer(root, message_file, test_runs.CHECKPOINT)
    say(f"rig commit-msg: no release run passed over this change, so it is a checkpoint: `{test_runs.CHECKPOINT}` "
        "is in the message. Squash it into a tested commit before it reaches the shared branch")
    return True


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
        escaped = os.environ.get(NO_UNIT_ENV) == "1"
        found = problems(message, cfg, committer(root), os.environ.get(cfg["plan"]["allow_unverified_env"]) == "1",
                         root, escaped)
        try:
            found += annotation_problems(message, root, cfg, _today())
        except (rig_config.ConfigError, ValueError) as e:     # a rule or log the gate cannot read is a finding
            found.append(f"the annotation in the message cannot be checked: {e}")
        if not found and escaped and cfg["commit_msg"]["unit"] and unit_problem(message, cfg, root) \
                and UNIT_WAIVED not in message:
            add_trailer(root, Path(argv[0]), UNIT_WAIVED)
            print(f"rig commit-msg: {NO_UNIT_ENV}=1: the subject names no unit; `{UNIT_WAIVED}` is in the message")
        if not found:
            mark_checkpoint(root, cfg, Path(argv[0]))
        # H-17, decision 5: with several plans open, the plan gate judges the change against the plan the subject
        # names, which only this gate can read. With one, pre-commit has judged it and this returns at once.
        from . import plan_gate
        if plan_gate.main(["--subject", subject(message)]) != 0:
            found.append("the plan gate refused this change against the plan its subject names (above)")
    detail = found[-1] if found else "signed off" if cfg["commit_msg"]["sign_off"] else "no check switched on"
    gates.Runner(root, cfg).record(LABEL, "fail" if found else "pass", time.time() - t0, detail, "host", gates.host_runtime())
    if found:
        print("\n".join(f"rig commit-msg: {p}" for p in found) + "\ncommit blocked: fix the message (do not --no-verify past it)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
