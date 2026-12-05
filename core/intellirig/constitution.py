# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The constitution: the few things this project holds whatever else changes, and who may change them.

    rig constitution                      # the articles, what holds each, and whether it is ratified
    rig constitution --init               # write a draft from the template, when there is none
    rig constitution --ratify --reason "<why>"   # a person signs the text as it stands
    rig constitution --check              # the commit gate

Rules are compiled from what went wrong. A constitution is different: it is
written first, it is short, and it changes rarely. It says what the project
will not do however a task is worded, who owns what, and when an agent must
stop and ask. Every rule, every ruling and every instruction given in a
session ranks below it.

An agent writes most of a project's code and reads none of its owner's mind.
Without a constitution the only limits on it are the ones somebody remembered
to state in a prompt.

It is a file (`rig/constitution.md`), read before any work:

    ## Article 3: A person's data is theirs
    What the project commits to, in a sentence or two.
    **Held by:** rule:no-secret-values-in-the-transcript, test:tests/test_export.py

`Held by` says what makes the article true: a `rule:`, a `gate:` (a line of
the gates file), a `test:` or `file:` path, or `judgment: <why nothing can
check it yet>`. An article held by judgment alone is reported as such.

Changing it is the one change that needs a signature. The text is ratified by
a person (`--ratify`), the signature is a row in an append-only record keyed
to the text's hash, and once a constitution has been ratified the gate
refuses any commit in which the text is not the text that was signed. With
config `constitution.quorum` at 2, two different people must sign. An agent
may propose an amendment; it never ratifies one.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config as rig_config, gates, plan_gate
from . import rules as rig_rules

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["plan", "commit-l1"],
    "reads": ["constitution", "constitution-ratifications"], "writes": ["constitution-ratifications"],
    "summary": "the constitution is well formed, each article is held by something, and the text is the text that was ratified",
}

ARTICLE = re.compile(r"^##\s+Article\s+(\d+)\s*[:.]\s*(.+?)\s*$", re.M)
HELD = re.compile(r"^\*\*Held by:\*\*\s*(.+?)\s*$", re.M)
KINDS = ("rule", "gate", "test", "file", "judgment")
NONE, DRAFT, RATIFIED, CHANGED = "none", "draft", "ratified", "changed"
# The template's own notes to the owner. A text that still carries the first is not finished;
# one that still carries the second has nothing of the owner's in its last section.
DRAFT_NOTE = re.compile(r"\*\*This is a draft")
OWNER_PROMPT = re.compile(r"^>\s*Write this section yourself", re.M)
_MAIL = re.compile(r"<([^<>]+)>\s*$")


def path_of(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["constitution"]


def digest(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").strip().encode("utf-8")).hexdigest()


def parse(text: str) -> list[dict]:
    """[{n, title, body, held: [(kind, ref)]}] in file order."""
    marks = list(ARTICLE.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        nxt = re.search(r"^##\s+(?!Article\b)", text[m.end():end], re.M)       # a later non-article section ends it
        body = text[m.end():m.end() + nxt.start() if nxt else end].strip()
        held = []
        for line in HELD.findall(body):
            # `judgment:` is prose and may hold commas: it takes the rest of the line.
            refs, _, prose = re.match(r"(.*?)(\bjudgment\s*:\s*)(.*)$", line).group(1, 2, 3) if "judgment" in line else (line, "", "")
            for part in (p.strip() for p in refs.split(",") if p.strip()):
                kind, _, ref = part.partition(":")
                held.append((kind.strip().strip("`"), ref.strip().strip("`")))
            if prose or "judgment" in line:
                held.append(("judgment", prose.strip()))
        out.append({"n": int(m.group(1)), "title": m.group(2), "held": held,
                    "body": HELD.sub("", body).strip()})
    return out


def article_problems(articles: list[dict], root: Path, cfg: dict) -> list[str]:
    out = []
    if not articles:
        return ["it has no articles (`## Article 1: <title>`)"]
    if [a["n"] for a in articles] != list(range(1, len(articles) + 1)):
        out.append("articles are not numbered 1, 2, 3 in order: a number is how an amendment and a rule refer to one")
    rule_names = set(rig_rules.load_all(rig_config.rule_folders(root, cfg)))
    manifest = " \n".join(label for label, _ in gates.read_manifest(root / cfg["paths"]["gates_manifest"]))
    for a in articles:
        where = f"Article {a['n']}"
        if not a["body"]:
            out.append(f"{where} says nothing")
        if not a["held"]:
            out.append(f"{where} has no `**Held by:**` line: say what makes it true, or `judgment: <why nothing checks it yet>`")
        for kind, ref in a["held"]:
            if kind not in KINDS:
                out.append(f"{where}: held by `{kind}:` is not one of {', '.join(KINDS)}")
            elif not ref:
                out.append(f"{where}: `{kind}:` names nothing")
            elif kind == "rule" and ref not in rule_names:
                out.append(f"{where}: no rule named {ref}")
            elif kind == "gate" and ref not in manifest:
                out.append(f"{where}: the gates file has no line containing `{ref}`")
            elif kind in ("test", "file") and not (root / ref.split("::")[0]).exists():
                out.append(f"{where}: {ref.split('::')[0]} does not exist")
    return out


ENFORCED, WRITTEN, PEOPLE = "enforced", "written rule", "kept by people"


def strength(held: list[tuple[str, str]], root: Path, cfg: dict, rules: dict | None = None) -> str:
    """How firmly an article is held, by the strongest thing that holds it.

    enforced        a gate or a test, or a rule that a hook, gate, test or oracle enforces: breaking it is refused
    written rule    only rules an agent reads and is expected to follow: nothing stops a breach
    kept by people  no rule or check at all: a promise"""
    if rules is None:
        rules = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    best = PEOPLE
    for kind, ref in held:
        if kind in ("gate", "test"):
            return ENFORCED
        if kind == "rule":
            how = ((rules.get(ref) or {}).get("enforcement") or {}).get("kind")
            if how and how != "prose":
                return ENFORCED
            best = WRITTEN
    return best


def ratifications(root: Path, cfg: dict) -> list[dict]:
    p = root / cfg["paths"]["constitution_ratifications"]
    try:
        rows = json.loads(p.read_text(encoding="utf-8")).get("ratifications", []) if p.is_file() else []
    except (ValueError, AttributeError):
        return [{"unreadable": True}]
    return [r for r in rows if isinstance(r, dict)]


def _committed(root: Path, rel: str) -> str | None:
    r = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{rel}"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else None


def signer(by: str) -> str:
    m = _MAIL.search(by or "")
    return (m.group(1) if m else by or "").strip().lower()


def state(root: Path, cfg: dict) -> dict:
    """Everything the gate, the status page and the command show."""
    path, quorum = path_of(root, cfg), cfg["constitution"]["quorum"]
    rel = cfg["paths"]["constitution"]
    if not path.is_file():
        return {"state": NONE, "path": rel, "articles": [], "problems": [], "quorum": quorum, "signers": [], "judgment_only": []}
    text = path.read_text(encoding="utf-8")
    articles, rows, now = parse(text), ratifications(root, cfg), digest(text)
    rules = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    problems = article_problems(articles, root, cfg)
    if any(r.get("unreadable") for r in rows):
        problems.append(f"{cfg['paths']['constitution_ratifications']} is not readable: the record of who ratified is damaged")
        rows = []
    # The record of signatures only grows. A committed row that has gone or changed is a rewritten vote.
    old = _committed(root, cfg["paths"]["constitution_ratifications"])
    if old:
        try:
            was = json.loads(old).get("ratifications", [])
            if rows[:len(was)] != was:
                problems.append("a ratification already committed has been removed or changed: the record of signatures only grows")
        except ValueError:
            pass
    signers = sorted({signer(r.get("by", "")) for r in rows if r.get("sha256") == now and signer(r.get("by", ""))})
    ever = bool(rows)
    st = DRAFT if not ever else RATIFIED if len(signers) >= quorum else CHANGED
    return {"state": st, "path": rel, "sha256": now, "quorum": quorum, "signers": signers, "problems": problems,
            "articles": [{"n": a["n"], "title": a["title"], "held": [f"{k}:{r}" for k, r in a["held"]],
                          "strength": strength(a["held"], root, cfg, rules),
                          "judgment_only": bool(a["held"]) and all(k == "judgment" for k, _ in a["held"])} for a in articles],
            "judgment_only": [a["n"] for a in articles if a["held"] and all(k == "judgment" for k, _ in a["held"])],
            "last": rows[-1] if rows else None}


def problems(root: Path, cfg: dict, st: dict | None = None) -> list[str]:
    """What fails a commit. A draft never fails unless the project requires a constitution."""
    st = st or state(root, cfg)
    need = cfg["constitution"]["enforce"]
    if st["state"] == NONE:
        return [f"there is no constitution ({st['path']}). Write one: rig constitution --init"] if need else []
    if st["state"] == DRAFT:
        return ([f"the constitution is a draft: nobody has ratified it (rig constitution --ratify --reason \"...\")"]
                + st["problems"]) if need else []
    out = list(st["problems"])
    if st["state"] == CHANGED:
        have = len(st["signers"])
        out.append(f"{st['path']} is not the text that was ratified"
                   + (f" ({have} of {st['quorum']} signatures on this text)" if have else "")
                   + ". An amendment takes effect when a person ratifies it: rig constitution --ratify --reason \"<why>\"."
                   " An agent proposes an amendment and never ratifies one")
    return out


def without_draft_note(text: str) -> str:
    """The text with the quoted block that marks it as a draft removed. Nothing else is touched."""
    lines = text.replace("\r\n", "\n").split("\n")
    hit = next((i for i, ln in enumerate(lines) if DRAFT_NOTE.search(ln)), None)
    if hit is None:
        return text
    quoted = lambda i: lines[i].lstrip().startswith(">")          # noqa: E731
    start = end = hit
    while start > 0 and quoted(start - 1):
        start -= 1
    while end + 1 < len(lines) and quoted(end + 1):
        end += 1
    if end + 1 < len(lines) and not lines[end + 1].strip():      # the blank line that followed the note
        end += 1
    return "\n".join(lines[:start] + lines[end + 1:])


def ratify(root: Path, cfg: dict, reason: str, say=print) -> int:
    st = state(root, cfg)
    if st["state"] == NONE:
        say(f"there is no constitution to ratify ({st['path']}). Start one: rig constitution --init")
        return 1
    if st["problems"]:
        say("not ratified: the text has problems\n" + "\n".join(f"  - {p}" for p in st["problems"]))
        return 1
    if not reason.strip():
        say("a ratification records why: --reason \"<what was decided, or what this amendment changes>\"")
        return 1
    text = path_of(root, cfg).read_text(encoding="utf-8")
    if DRAFT_NOTE.search(text):
        # Signing is what ends the draft, so signing removes the note that says it is one. The signature
        # then covers the text without it.
        text = without_draft_note(text)
        path_of(root, cfg).write_text(text, encoding="utf-8", newline="\n")
        say(f"removed the draft note from {st['path']}: ratifying it is what makes it no longer a draft")
        st = state(root, cfg)
    if OWNER_PROMPT.search(text):
        say("note: the section \"What this project will never do\" still holds the template's prompt and nothing of yours. "
            "You can ratify without it and amend later; it is the part only you can write")
    by = plan_gate.git_identity(root)
    if signer(by) in st["signers"]:
        say(f"{by} has already ratified this text" + (f"; it needs {st['quorum'] - len(st['signers'])} more signature(s) from "
            "someone else" if len(st["signers"]) < st["quorum"] else ""))
        return 0
    rows = ratifications(root, cfg)
    rows.append({"sha256": st["sha256"], "by": by, "at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "reason": reason.strip(), "articles": len(st["articles"])})
    p = root / cfg["paths"]["constitution_ratifications"]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"_about": "Who ratified which text of the constitution. Append-only: written by "
                                       "`rig constitution --ratify`, never edited.", "ratifications": rows}, indent=2) + "\n",
                 encoding="utf-8", newline="\n")
    have = len(st["signers"]) + 1
    say(f"ratified by {by}: {len(st['articles'])} article(s), text {st['sha256'][:12]}"
        + (f". {st['quorum'] - have} more signature(s) needed from someone else" if have < st["quorum"] else ". It is in force"))
    say(f"commit {st['path']} and {cfg['paths']['constitution_ratifications']} together, with an entry in the harness log")
    return 0


# The draft written when the project has no constitution template, its own or a seed's (H-12, decision 9): the
# form, and nothing a project would have to unlearn. Program output, not seed text.
SKELETON = """# Constitution of <project>

**This is a draft.** It binds nothing until the person who owns the project
ratifies it (`rig constitution --ratify --reason "<why>"`). An agent may propose
an article or an amendment; it never ratifies one.

Each article says what the project holds whatever a task says, in a sentence or
two, and a `**Held by:**` line says what makes it true: a `rule:`, a `gate:`, a
`test:` or `file:` path, or `judgment: <why nothing checks it yet>`.

## Article 1: <what this project holds whatever a task says>

<A sentence or two: what the project commits to.>

**Held by:** judgment: nothing checks this yet

## What this project will never do

> Write this section yourself: the few things this project will not do, however
> a task is worded. Only the owner can write it.
"""


def template_for(root: Path, cfg: dict) -> Path | None:
    """The constitution template: the project's own (docs/templates/), else its seeds' (imported or read in place)."""
    own = [root / "docs/templates/constitution.md"]
    seeded = [root / rig_config.seed_dir(s) / "templates" / "constitution.md" for s in cfg.get("seeds") or []]
    return next((p for p in own + seeded if p.is_file()), None)


def draft(name: str, template: Path | None) -> str:
    text = template.read_text(encoding="utf-8") if template else SKELETON
    return text.replace("\\<project>", name).replace("<project>", name)


def init(root: Path, cfg: dict, template: Path | None, say=print) -> int:
    path = path_of(root, cfg)
    if path.exists():
        say(f"{cfg['paths']['constitution']} already exists and was not touched")
        return 0
    source = template or template_for(root, cfg)
    if template and not template.is_file():
        say(f"no template at {template}")
        return 1
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(draft(root.name, source), encoding="utf-8", newline="\n")
    say(f"wrote a draft to {cfg['paths']['constitution']}"
        + ("" if source else ", the bare form: no template, the project's own or a seed's, was found")
        + ". It is a starting point, not this project's constitution yet:\n"
        "read it with the person who owns the project, change it until it is true of this project, and they ratify it")
    return 0


def render(st: dict) -> str:
    if st["state"] == NONE:
        return ("This project has no constitution.\n\n"
                "A constitution is the short list of things the project holds whatever a task says: what it will never do,\n"
                "who owns what, when an agent must stop and ask, and who may change these. Rules are learned from\n"
                "failures; the constitution is written first, and everything else ranks below it.\n\n"
                "Start one: rig constitution --init")
    head = {DRAFT: "DRAFT: nobody has ratified it. It binds nothing until a person does.",
            RATIFIED: f"RATIFIED by {', '.join(st['signers'])}" + (f" ({st['last']['at']})" if st.get("last") else ""),
            CHANGED: f"CHANGED SINCE IT WAS RATIFIED: {len(st['signers'])} of {st['quorum']} signature(s) on this text."}[st["state"]]
    out = [f"constitution: {st['path']}", head, ""]
    for a in st["articles"]:
        out.append(f"  Article {a['n']}: {a['title']}")
        out.append(f"      held by: {', '.join(a['held']) or 'NOTHING'}" + f"   [{a['strength']}]")
    out += ["", "  enforced: a gate, a test or an enforced rule refuses a breach. written rule: agents read it; nothing stops a",
            "  breach. kept by people: a promise, with no rule or check behind it yet."]
    out += [""] + [f"  problem: {p}" for p in st["problems"]]
    return "\n".join(out).rstrip()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig constitution", description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="the commit gate")
    ap.add_argument("--init", action="store_true", help="write a draft from the template")
    ap.add_argument("--template", help="the template to start from (default: docs/templates/constitution.md, then the seeds' "
                                         "templates/constitution.md, else the bare form)")
    ap.add_argument("--ratify", action="store_true", help="sign the text as it stands, as the person at this terminal")
    ap.add_argument("--reason", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.constitution: {e}")
        return 1
    if a.init:
        return init(root, cfg, Path(a.template) if a.template else None)
    if a.ratify:
        return ratify(root, cfg, a.reason)
    st = state(root, cfg)
    if a.check:
        bad = problems(root, cfg, st)
        for b in bad:
            print(f"constitution: {b}")
        notes = {NONE: "none written yet (rig constitution --init)", DRAFT: "a draft, not ratified: it binds nothing yet",
                 RATIFIED: f"{len(st['articles'])} article(s), ratified by {', '.join(st['signers'])}", CHANGED: "changed since it was ratified"}
        print(f"constitution: {len(bad)} problem(s)" if bad else f"constitution: {notes[st['state']]}")
        return 1 if bad else 0
    print(json.dumps(st, indent=2) if a.json else render(st))
    return 0


if __name__ == "__main__":
    sys.exit(main())
