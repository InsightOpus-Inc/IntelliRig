# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Offer one of this project's rules to the harness it was bootstrapped from.

    rig contribute <rule>              # write the draft and say what to check
    rig contribute <rule> --name <n>   # the name it will ship under
    rig contribute --list              # which of this project's rules qualify

A rule compiled here was paid for by a failure here. When it would hold in
other projects, it can be shipped to them, and their strikes then add to its
evidence. This tool does the mechanical half of that: it checks the rule
qualifies, rewrites it into the form an adopting project receives, and lists
everything in it that may identify this project.

It writes to the reports folder, which is gitignored, and sends nothing
anywhere. A person reads the draft, fills in the evidence line, and opens the
pull request. The scan reports what it can see and never says a draft is
clean: a name it does not know is one it cannot find.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

import yaml

from . import compiler, config as rig_config
from . import rules as rig_rules

RIG = {
    "scope": "harness", "block": "compiler", "role": "tool", "fires": ["learn", "on-demand"],
    "reads": ["rules"], "writes": ["contribution-drafts"],
    "summary": "offer a local rule upstream: checks it qualifies, rewrites it to the adopted form, lists what may identify the project",
}

ADOPTABLE = ("practice", "craft")
EVIDENCE_TODO = "TODO: what kept happening, and in what kind of system. No names."
# The order a shipped rule's metadata is written in.
ORDER = ("name", "description", "transfer", "origin", "evidence", "enforcement", "trigger", "relates")
# Dropped from the draft: they describe this project, not the rule.
LOCAL_KEYS = ("occurrences", "refused", "recall", "pattern", "metadata")

_CHECKS = (
    ("an email address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("a URL", re.compile(r"https?://\S+")),
    ("a deferral or roadmap id from this project", re.compile(r"\b[DR]-[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*-\d+\b")),
    ("a ticket-style id", re.compile(r"\b[A-Z]{2,10}-\d{2,}\b")),
    ("a date (an incident is described by its shape, not its day)", re.compile(r"\b20\d{2}-\d{2}-\d{2}\b")),
    ("a commit id", re.compile(r"\b(?=[0-9a-f]*\d)(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}\b")),
)
_PATHISH = re.compile(r"[\w.-]+(?:/[\w.-]+)+")


def _git(root: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL)
    except OSError:
        return ""
    return r.stdout.strip() if r.returncode == 0 else ""


def find(root: Path, cfg: dict, slug: str) -> Path | None:
    return rig_rules.find(rig_config.rule_folders(root, cfg), slug)


def qualifies(meta: dict, cfg: dict) -> list[str]:
    """Why this rule cannot be offered. Empty = it can."""
    out = []
    if meta.get("transfer") not in ADOPTABLE:
        out.append(f"its transfer scope is {meta.get('transfer')!r}. Only practice and craft rules can be adopted: "
                   "nobody outside this project holds the evidence for a rule about its codebase or its vendors")
    if meta.get("origin") == "adopted":
        out.append("it was adopted, so it is already shipped. What this project can add is its strikes: "
                   "report them on the upstream rule")
    strikes = len(compiler.Compiler(cfg).strikes(meta))
    if meta.get("origin") == "induced" and strikes < 1:
        out.append("it has no recorded strike. An induced rule is offered on the evidence of a failure")
    return out


def private_terms(root: Path, cfg: dict) -> dict[str, str]:
    """Words that identify this project, and what each one is."""
    terms = {root.name: "this repository's folder name"}
    for key, what in (("user.name", "the git author name"), ("user.email", "the git author email")):
        v = _git(root, "config", key)
        if v:
            terms[v] = what
    for url in _git(root, "remote", "-v").split():
        m = re.search(r"[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?$", url)
        if m:
            terms[m.group(1)] = "the remote's owner"
            terms[m.group(2)] = "the remote's repository name"
    for t in cfg["contribute"]["private_terms"]:
        terms[str(t)] = "listed in config contribute.private_terms"
    return {t: w for t, w in terms.items() if len(t) >= 3}


def scan(text: str, root: Path, cfg: dict) -> list[dict]:
    """Everything in the draft a person must look at before it leaves, by line."""
    terms, out = private_terms(root, cfg), []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for term, what in terms.items():
            if term.lower() in low:
                out.append({"line": n, "what": f"{what} ({term})", "text": line.strip()})
        for what, rx in _CHECKS:
            if rx.search(line):
                out.append({"line": n, "what": what, "text": line.strip()})
        for m in _PATHISH.finditer(line):
            if (root / m.group(0)).exists():
                out.append({"line": n, "what": f"a path in this repository ({m.group(0)})", "text": line.strip()})
        if EVIDENCE_TODO in line:
            out.append({"line": n, "what": "the evidence line is not written yet", "text": line.strip()})
    return out


def draft(slug: str, meta: dict, body: str, cfg: dict, name: str | None = None) -> tuple[str, list[str]]:
    """(the rule as an adopting project would receive it, notes on what was changed)."""
    name = name or slug
    strikes = len(compiler.Compiler(cfg).strikes(meta))
    notes = [f"origin {meta.get('origin')} -> adopted: every project that takes it receives it written in advance",
             f"occurrences emptied: the {strikes} strike(s) stay with this project, and are counted in the evidence line"]
    out = {k: v for k, v in meta.items() if k not in LOCAL_KEYS}
    out.update({"name": name, "origin": "adopted", "evidence": f"{strikes} strike(s) in the contributing project. {EVIDENCE_TODO}"
                if strikes else EVIDENCE_TODO})
    if meta.get("origin") == "ruled":
        out["evidence"] = f"Ruled by the contributing project's owner. {EVIDENCE_TODO}"
    for k in LOCAL_KEYS:
        if meta.get(k) and k not in ("occurrences", "refused"):   # the strikes, and which of them the check refused
            notes.append(f"{k} removed: it routes the rule inside this project")
    enf = dict(meta.get("enforcement") or {})
    if enf.get("kind") != "prose":
        notes.append(f"enforcement is {enf.get('kind')} ({enf.get('ref')}): say in the pull request whether the check ships too. "
                     "If it does not, restate the enforcement as prose with the reason")
    for k in ("decided", "planned"):
        if enf.pop(k, None):
            notes.append(f"enforcement.{k} removed: it is this project's ruling")
    out["enforcement"] = enf
    if meta.get("relates"):
        notes.append("relates kept: remove any link to a rule that is not shipped")
    ordered = {k: out[k] for k in ORDER if k in out} | {k: v for k, v in out.items() if k not in ORDER}
    front = yaml.safe_dump(ordered, sort_keys=False, allow_unicode=True, width=1000, default_flow_style=False)
    return f"---\n{front}---\n{body}", notes


def submission(name: str, meta: dict, notes: list[str], found: list[dict], cfg: dict) -> str:
    upstream = cfg["contribute"]["upstream"] or "the IntelliRig repository this project was bootstrapped from"
    L = [f"# Offering the rule `{name}`", "",
         f"Send to: {upstream}", "",
         "## Steps", "",
         f"1. Read `{name}.md` beside this file. Write its `evidence` line: what kept happening, in what kind of system.",
         "2. Clear every item under \"Check before it leaves\", by rewording the rule or by deciding the item is harmless.",
         f"3. In a fork of the upstream repository, add the file as `seeds/rules/{meta.get('transfer')}/{name}.md`.",
         "4. Run its tests (`python -m pytest core -q`) and open a pull request with the text under \"Pull request\".", "",
         "## What was changed from your rule", ""] + [f"- {n}" for n in notes] + ["",
         "## Check before it leaves", "",
         "The scan lists what it can recognise. It cannot know your customers', vendors' or colleagues' names: read the",
         "draft once for those. Add names to config `contribute.private_terms` and they are found next time.", ""]
    L += [f"- line {f['line']}: {f['what']}\n  `{f['text'][:160]}`" for f in found] or ["- nothing recognised. Read it anyway."]
    L += ["", "## Pull request", "", f"**Rule:** `{name}` ({meta.get('transfer')})", "",
          f"**What it says:** {meta.get('description')}", "",
          "**Evidence:** <the evidence line>", "",
          f"**Enforcement:** {(meta.get('enforcement') or {}).get('kind')}", "",
          "- [ ] It names no company, product, customer, vendor, person, internal path or ticket.",
          "- [ ] It states one fact: the rule, why it exists, how to apply it.",
          "- [ ] `occurrences` is empty and `origin` is `adopted`.", ""]
    return "\n".join(L)


def out_dir(root: Path, cfg: dict, name: str) -> Path:
    return (root / cfg["paths"]["run_log"]).parent / "contributions" / name


def candidates(root: Path, cfg: dict) -> list[tuple[str, int, list[str]]]:
    files = rig_rules.load_all(rig_config.rule_folders(root, cfg))
    comp = compiler.Compiler(cfg)
    return [(slug, len(comp.strikes(m)), qualifies(m, cfg)) for slug, m in sorted(files.items()) if m.get("origin") != "adopted"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig contribute", description=__doc__.split("\n\n")[0])
    ap.add_argument("rule", nargs="?", help="the rule's name (its file name without .md)")
    ap.add_argument("--name", help="the name the rule ships under, when this project's name for it is too local")
    ap.add_argument("--list", action="store_true", help="list this project's own rules and whether each qualifies")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.contribute: {e}")
        return 1
    if a.list or not a.rule:
        rows = candidates(root, cfg)
        if not rows:
            print("this project has compiled no rules of its own yet")
        for slug, strikes, why in rows:
            print(f"{'can be offered' if not why else 'cannot':<15} {slug}  ({strikes} strike(s))" + (f"\n{'':<15} {why[0]}" if why else ""))
        return 0
    path = find(root, cfg, a.rule)
    if not path:
        print(f"no rule named {a.rule} under {', '.join(rig_config.rule_paths(cfg))}. List them: rig contribute --list")
        return 1
    meta, body = rig_rules.parse(path.read_text(encoding="utf-8"), str(path))
    why = qualifies(meta, cfg)
    if why:
        print(f"{a.rule} cannot be offered:\n" + "\n".join(f"  - {w}" for w in why))
        return 1
    name = a.name or a.rule
    text, notes = draft(a.rule, meta, body, cfg, name)
    bad = rig_rules.check(name, rig_rules.parse(text, name)[0])
    found = scan(text, root, cfg)
    dest = out_dir(root, cfg, name)
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"{name}.md").write_text(text, encoding="utf-8", newline="\n")
    (dest / "SUBMISSION.md").write_text(submission(name, meta, notes, found, cfg), encoding="utf-8", newline="\n")
    print(f"draft written: {dest.relative_to(root).as_posix()}/{name}.md")
    print(f"what to do:    {dest.relative_to(root).as_posix()}/SUBMISSION.md")
    for b in bad:
        print(f"  format: {b}")
    print(f"{len(found)} thing(s) to check before it leaves this project:")
    for f in found:
        print(f"  line {f['line']}: {f['what']}")
    print("Nothing has been sent. Your own rule is unchanged.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
