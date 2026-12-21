# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Data classification: what the project stores, whose it is, and who decides when nobody knows.

    rig classify                    # the stores, their bins, and what the gate would say
    rig classify --adopt            # take the template: the file, the guide, and the constitution article
    rig classify --check            # the commit gate; inert until classification.enforce

A project that takes it lists its stores in `rig/classification.json`, each in
exactly one bin: `institution`, `shared-by-consent`, `personal`,
`never-transferable`, or `unclassified`. The bins are the paper's six classes,
grouped (seeds/templates/classification.json maps them). A determinism claim
needs this term as much as the judgment term: an action is allowed only where
it is possible, judged right, and permitted for the class of data it touches.

The gate refuses, while `classification.enforce` is on:

- a store in a bin the file does not declare;
- a store in `unclassified`, naming the owner role: deciding it is theirs
  (Escalate), never a default to `institution`;
- a tracked file that `inventory` says holds stored data and no store claims;
- a tracked file two stores claim;
- a store whose bin differs from the committed one, unless its entry names
  `ruled: <id>` and that ruling is in the rulings store: moving data between
  bins changes whose it is, which is a constitutional change, not a fix.

Taking it is the project's choice (`rig init` asks, `rig update` offers). An
agent may adopt it; only a person ratifies the constitution article it adds.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import subprocess
import sys
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1", "on-demand"],
    "reads": ["config", "classification", "rulings"], "writes": ["classification", "constitution", "config"],
    "summary": "every declared store is in one bin, none unclassified, no data file unclaimed or claimed twice, and a "
               "bin changes only by ruling",
}

UNCLASSIFIED = "unclassified"
GUIDE = "rig/data-ownership.md"
TEMPLATES = ("classification.json", "data-ownership.md", "classification-article.md")


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                          stdin=subprocess.DEVNULL)


def path_of(root: Path, cfg: dict) -> Path:
    return root / cfg["classification"]["file"]


def read(text: str) -> dict:
    doc = json.loads(text)
    if not isinstance(doc, dict):
        raise ValueError("it must hold a JSON object")
    doc.setdefault("bins", {})
    doc.setdefault("inventory", [])
    doc.setdefault("stores", {})
    return doc


def committed(root: Path, cfg: dict) -> dict | None:
    """The file as the last commit holds it, or None (nothing committed yet, or not readable)."""
    r = _git(root, "show", f"HEAD:{cfg['classification']['file']}")
    if r.returncode != 0:
        return None
    try:
        return read(r.stdout)
    except ValueError:
        return None


def tracked(root: Path) -> list[str]:
    """Every file git tracks or has staged, with forward slashes."""
    r = _git(root, "ls-files", "-z")
    return [p for p in r.stdout.split("\0") if p] if r.returncode == 0 else []


def _claims(store: dict, path: str) -> bool:
    return any(fnmatch.fnmatch(path, g) for g in store.get("paths") or [])


def problems(root: Path, cfg: dict, doc: dict, before: dict | None, ruling_ids: set[str],
             files: list[str]) -> list[str]:
    """What the gate refuses. Empty when the classification holds."""
    rel = cfg["classification"]["file"]
    owner = str(doc.get("owner") or cfg.get("owner_role") or "owner")
    bins, stores = doc["bins"], doc["stores"]
    out = []
    if UNCLASSIFIED not in bins:
        out.append(f"{rel} declares no `{UNCLASSIFIED}` bin: a store nobody has classified needs somewhere to be")
    for name, s in sorted(stores.items()):
        b = s.get("bin") if isinstance(s, dict) else None
        if not isinstance(s, dict) or not b:
            out.append(f"store {name} has no bin: put it in `{UNCLASSIFIED}` and ask the {owner}")
        elif b not in bins:
            out.append(f"store {name} is in bin `{b}`, which {rel} does not declare ({', '.join(sorted(bins))})")
        elif b == UNCLASSIFIED:
            out.append(f"store {name} is unclassified: which bin it belongs in is the {owner}'s call (Escalate). Ask "
                       f"them, record it, and set its bin. Never default it to `institution`")
    claimed: dict[str, list[str]] = {}
    for path in files:
        who = [n for n, s in sorted(stores.items()) if isinstance(s, dict) and _claims(s, path)]
        if len(who) > 1:
            out.append(f"{path} is claimed by stores {' and '.join(who)}: a file is in one store, so its data has one "
                       "owner")
        if who:
            claimed[path] = who
        elif any(fnmatch.fnmatch(path, g) for g in doc["inventory"]):
            out.append(f"{path} holds stored data (inventory) and no store claims it: add it to a store, "
                       f"`{UNCLASSIFIED}` until the {owner} decides")
    for name, s in sorted(((before or {}).get("stores") or {}).items()):
        now = stores.get(name)
        if not (isinstance(s, dict) and isinstance(now, dict)) or not s.get("bin") or s.get("bin") == now.get("bin"):
            continue
        if s.get("bin") == UNCLASSIFIED:
            continue                                         # classifying an unclassified store is the point
        ruled = str(now.get("ruled") or "").strip()
        if not ruled:
            out.append(f"store {name} moved from `{s['bin']}` to `{now.get('bin')}` with no ruling: moving data "
                       f"between bins changes whose it is, a constitutional change. The {owner} rules on it "
                       "(rig rule), and the store names it in `ruled`")
        elif ruled not in ruling_ids:
            out.append(f"store {name} moved bin citing ruling {ruled}, which is not in the rulings store")
    return out


def check(root: Path, cfg: dict) -> tuple[list[str], str]:
    """(problems, what passed) for the gate."""
    if not cfg["classification"]["enforce"]:
        return [], "off (rig classify --adopt to take it)"
    path = path_of(root, cfg)
    if not path.is_file():
        return [f"classification.enforce is on and {cfg['classification']['file']} does not exist: "
                "rig classify --adopt"], ""
    try:
        doc = read(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        return [f"{cfg['classification']['file']} is not readable: {e}"], ""
    from . import rulings
    ids = rulings.ids(rulings.load(root, cfg))
    bad = problems(root, cfg, doc, committed(root, cfg), ids, tracked(root))
    return bad, f"{len(doc['stores'])} store(s), each in one bin"


# ------------------------------------------------------------------ adopting the template

def template(root: Path, cfg: dict, name: str) -> Path:
    """A template: the project's imported seeds' copy, else the one this package ships."""
    for s in cfg.get("seeds") or []:
        p = root / rig_config.seed_dir(s) / "templates" / name
        if p.is_file():
            return p
    from . import shipped
    return shipped.path(f"seeds/templates/{name}")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def adopt(root: Path, cfg: dict, say=print, shown: int = 0) -> int:
    """Write the classification file and the guide, switch the gate on, and add the article to a draft
    constitution. A ratified constitution is not touched: the article is printed for a person to add and sign.
    `shown` counts the articles the same run printed and did not write, so each is numbered after them (H-30,
    decision 15)."""
    from . import constitution
    path = path_of(root, cfg)
    if path.exists():
        say(f"{cfg['classification']['file']} already exists: nothing was written")
        return 1
    doc = json.loads(template(root, cfg, "classification.json").read_text(encoding="utf-8"))
    doc["owner"] = cfg.get("owner_role") or "owner"
    _write(path, json.dumps(doc, indent=2) + "\n")
    guide = root / GUIDE
    if not guide.exists():
        _write(guide, template(root, cfg, "data-ownership.md").read_text(encoding="utf-8"))
    cfg_path = root / rig_config.CONFIG_NAME
    raw = json.loads(cfg_path.read_text(encoding="utf-8"))
    raw.setdefault("classification", {})["enforce"] = True
    _write(cfg_path, json.dumps(raw, indent=2) + "\n")
    say(f"wrote {cfg['classification']['file']} and {GUIDE}, and switched the gate on (classification.enforce). "
        f"List each store the project keeps, in `{UNCLASSIFIED}` until the {doc['owner']} decides its bin")
    st = constitution.state(root, cfg)
    article = template(root, cfg, "classification-article.md").read_text(encoding="utf-8")
    article = article.replace("{n}", str(len(st["articles"]) + 1 + shown))
    if st["state"] == constitution.DRAFT:
        cpath = constitution.path_of(root, cfg)
        text = cpath.read_text(encoding="utf-8").rstrip("\n")
        _write(cpath, text + "\n\n" + article.strip() + "\n")
        say(f"added the article to the draft constitution ({cfg['paths']['constitution']}). It binds nothing until "
            "a person ratifies it")
    else:
        why = ("there is no constitution yet" if st["state"] == constitution.NONE
               else "the constitution is ratified, so only a person changes it")
        say(f"the constitution was not touched: {why}. The article to add, for the person who owns the project to "
            "read, change and ratify:\n\n" + article.strip())
    return 0


def render(root: Path, cfg: dict) -> str:
    path = path_of(root, cfg)
    if not path.is_file():
        return ("This project does not classify its data. To take the template (a file of stores and bins, a guide, "
                "and a constitution article): rig classify --adopt")
    doc = read(path.read_text(encoding="utf-8"))
    lines = [f"classification: {cfg['classification']['file']} "
             f"({'enforced' if cfg['classification']['enforce'] else 'not enforced'})"]
    for name, s in sorted(doc["stores"].items()):
        lines.append(f"  {name:<30} {s.get('bin') if isinstance(s, dict) else '?'}")
    if not doc["stores"]:
        lines.append("  no stores listed yet")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig classify", description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="the commit gate")
    ap.add_argument("--adopt", action="store_true", help="take the template")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.classification: {e}")
        return 1
    if a.adopt:
        return adopt(root, cfg)
    if a.check:
        bad, ok = check(root, cfg)
        for b in bad:
            print(f"classification: {b}")
        print(f"classification: {len(bad)} problem(s)" if bad else f"classification: {ok}")
        return 1 if bad else 0
    print(render(root, cfg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
