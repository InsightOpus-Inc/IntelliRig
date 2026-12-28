# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Bring a project's harness up to the running IntelliRig, without touching what the project decided.

    rig update --dry-run                 # what would change
    rig update                           # change it
    rig update --to 0.12.0               # the same, saying which version is meant (it must be the one running)
    rig update --add-pack supply-chain   # switch on a pack the package holds: configuration, no code

Install the new version first (the project's dev requirements, with the
requirement raised, or `uv tool install intellirig==<version>`), then run
this. It changes only the project's data:

  requirement  `requires` in rig.config.json and the requirement line in the
               project's manifest name the running version.
  gates        gates this version has and the project lacks are added. The
               project's own gate lines, and any gate it switched off, stay.
  seeds        `rig seeds update` to the running version: the imported copy in
               rig/seeds/ and its lock are replaced with the chosen groups of
               this version. New seeds arrive proposed, changed guard entries
               are held, and nothing the project wrote (overlays, its own
               rules, its choices) is changed. It stops on a seed that would
               take a project rule's name or leave an overlay without its seed.
  refreshed    the declared surface, the agents' hook settings, the harness
               section of the instruction file.
  never        the constitution, the change log, the harness log but for this
               update's own entry, the plans, the project's own rules and
               overlays, rig/guard-rules.json, every recorded strike, and
               the keys of rig.config.json the dry run does not name.

  migrations   a version that moved where a project's harness files live
               ships a migration (intellirig.migrations). Every one between
               the project's version (its pinned requirement) and the running
               one runs first, in version order, planned all together before
               anything is written: one that cannot run stops the update with
               nothing written. They need the harness's own files committed,
               so git undoes them. 0.12.0's moves a project laid out before
               seeds (H-12, Amendment 5).

The update is recorded: an entry in the harness log, and a line in the
bootstrap record, each naming the migrations run. It is a harness change, committed on its own. Where plans
are required it needs one, and a draft is written for the owner to approve.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from . import __version__, command, config, init as inst, migrations, requirement, seeds as rig_seeds, shipped
from . import update_journal

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "reads": ["config", "seeds"], "writes": ["config", "seeds", "surface", "harness-log"],
    "summary": "brings a project's harness up to the running package: requirement, gates, seeds, hook settings",
}

RECORD = "rig/BOOTSTRAP-RECORD.md"
OLD_LAYOUT = ("rig/rules/practice", "rig/rules/craft")


class UpdateError(Exception):
    pass


def recorded(target: Path) -> tuple[dict, str | None]:
    """(the answers the project was set up with, the package version it is at)."""
    path = target / RECORD
    if not path.is_file():
        raise UpdateError(f"{RECORD} is missing: this does not look like a project set up by rig init")
    text = path.read_text(encoding="utf-8")
    m = re.search(r"## Answers\s+```json\n(.*?)\n```", text, re.S)
    if not m:
        raise UpdateError(f"{RECORD} holds no recorded answers")
    versions = re.findall(r"^- (?:source|updated: .*? to) intellirig ([0-9][\w.+-]*)", text, re.M)
    return json.loads(m.group(1)), (versions[-1] if versions else None)


def old_layout(target: Path) -> list[str]:
    return [rel for rel in OLD_LAYOUT if (target / rel).is_dir()]


# ------------------------------------------------------------- the gates manifest

# H-25, decision 5 (D-H-4-3): the role-skills gate is offered to a project that has not got it, never added silently.
OFFERED_GATES = config.OFFERED_GATES
SKILLS_GATE = OFFERED_GATES["skills_gate"]
# H-27, decision 12: the script gate is offered the same way; `scripts.enforce` stays the project's to set.
SCRIPTS_GATE = OFFERED_GATES["scripts_gate"]


def version_manifest(answers: dict, current: str, taken=()) -> str:
    """The version's gates manifest for a project whose own is `current`: an offered gate the project has not got
    is left out unless its offer is among `taken`."""
    wanted = inst.manifest_lines({**answers, "script_gate": True})
    for offer, cmd in OFFERED_GATES.items():
        if offer not in taken and not has_gate(current, cmd):
            wanted = without_gate(wanted, cmd)
    return wanted


def has_gate(text: str, cmd: str) -> bool:
    return any(ln.strip().removeprefix("# off:").split("#", 1)[0].strip() == cmd for ln in text.splitlines())


def without_gate(wanted: str, cmd: str) -> str:
    """The version's manifest without one gate and the comment block just above it."""
    lines, out, pending = wanted.splitlines(), [], []
    for ln in lines:
        s = ln.strip()
        if s.startswith("#") and not s.startswith("# off:"):
            pending.append(ln)
            continue
        if s.split("#", 1)[0].strip() == cmd:
            pending = []
            continue
        out += pending + [ln]
        pending = []
    return "\n".join(out + pending) + "\n"


def merge_manifest(current: str, wanted: str) -> tuple[str, list[str]]:
    """The project's gates file with the version's missing gates added. Nothing of the project's is removed or
    reordered, and a gate it switched off stays off."""
    def command(line: str) -> str | None:
        s = line.strip()
        if s.startswith("# off:"):
            return s[6:].split("#", 1)[0].strip()
        return None if not s or s.startswith("#") else s.split("#", 1)[0].strip()

    lines = current.splitlines()
    have = {command(ln) for ln in lines} - {None}
    added, pending = [], []
    last = -1                                              # where the previous version gate sits in the project's file
    for ln in wanted.splitlines():
        cmd = command(ln)
        if cmd is None:
            pending = pending + [ln] if ln.strip() else []
            continue
        if cmd in have:
            last = next(i for i, x in enumerate(lines) if command(x) == cmd)
        else:
            block = pending + [ln]
            lines[last + 1:last + 1] = block
            last += len(block)
            added.append(cmd)
        pending = []
    return "\n".join(lines) + "\n", added


def raise_requirement(cfg: dict, answers: dict) -> dict:
    """rig.config.json with the requirement raised to the running version and the packs switched on. Every other
    key is the project's and is kept."""
    out = json.loads(json.dumps(cfg))
    reqs = out.get("requires", [])
    reqs = [reqs] if isinstance(reqs, str) else list(reqs or [])
    from . import requirement
    out["requires"] = [inst.requirement(), *(r for r in reqs if not requirement.is_package_requirement(r))]
    packs = sorted(set(out.get("packs") or []) | set(answers["packs"]))
    if packs:
        out["packs"] = packs
    return out


# ---------------------------------------------------------------------- the plan

def plan_update(target: Path, add_pack: str | None = None) -> dict:
    """Everything the update would do, decided without writing (but for the local resemblance report)."""
    gone = old_layout(target)
    if gone:
        raise UpdateError(f"this project was set up before IntelliRig 0.12.0: its rules are planted in "
                          f"{' and '.join(gone)}, and seeds now live apart from them, in rig/seeds/. Its "
                          "requirement names no version before 0.12.0, so no migration applies: set the project "
                          "up again. 1. Move these out of the project (they are the "
                          "old harness): rig.config.json, .githooks/fast-gates.txt, rig/BOOTSTRAP-RECORD.md, "
                          "rig/guard-rules.json, rig/surface.json, rig/supply-chain.json, rig/records/shipped.json, "
                          "rig/rules/practice/ and rig/rules/craft/, and docs/templates/ if IntelliRig wrote it. "
                          "2. Leave what is the project's own where it is: rig/constitution.md, rig/rules/local/, "
                          "the rest of rig/records/ (the rule manifest is append-only history), and the logs and "
                          "plans under docs/. 3. Run rig init, giving the answers recorded in the BOOTSTRAP-RECORD.md you "
                          "moved; the constitution is kept, and the harness and setup sections of the instruction "
                          "files and README take this version's text. 4. A strike the project recorded in a moved "
                          "rule is recorded again in that rule's overlay, rig/rules/<name>.md. Nothing was written")
    answers, version = recorded(target)
    try:
        chosen = json.loads((target / "rig/supply-chain.json").read_text(encoding="utf-8")).get("sweep", {}).get("method")
    except (OSError, ValueError):
        chosen = None
    if chosen:
        answers["dependency_scan"] = chosen                 # the project's standing choice, made after the install
    answers.pop("python", None)
    answers.pop("rules", None)                              # an answer of the layout before seeds
    answers = inst.load_answers_dict({**answers})
    if add_pack:
        if add_pack not in inst.PACKS:
            raise UpdateError(f"no pack named {add_pack!r} in this package; known: {', '.join(inst.PACKS)}")
        answers["packs"] = sorted(set(answers["packs"]) | {add_pack})
    raw = json.loads((target / "rig.config.json").read_text(encoding="utf-8"))
    version = migrations.project_version(raw.get("requires")) or version      # the pin says what the project is at
    cfg = config.merged(raw)
    lock = rig_seeds.lock_of(raw)
    seeds = None
    if lock and not lock.get("dev"):
        seeds = rig_seeds.plan(target, cfg, list(lock.get("include") or []), list(lock.get("stack") or []), inst.SEEDS)
        if seeds["new_rules"]:
            seeds["likely"] = rig_seeds.resemblance_report(target, cfg, seeds["new_rules"])
    manifest_path = target / cfg["paths"]["gates_manifest"]
    current = manifest_path.read_text(encoding="utf-8") if manifest_path.is_file() else ""
    merged, gates = merge_manifest(current, version_manifest(answers, current))
    return {"target": target, "answers": answers, "from_version": version, "to": __version__, "raw": raw, "cfg": cfg,
            "seeds": seeds, "manifest": merged, "manifest_rel": cfg["paths"]["gates_manifest"], "gates": gates,
            "add_pack": add_pack, "new": (lock or {}).get("new", "review"),
            "offers": offers(cfg, target, answers, current), "accepted": []}


def offers(cfg: dict, target: Path | None = None, answers: dict | None = None,
           manifest: str | None = None) -> list[dict]:
    """What this version turns on for a new project and an existing one has not: each asked, never switched on silently.

    H-17, decision 3 (D-H-4-3): the unit check of decision 1 and each default release run the project lacks."""
    out = []
    mine = config.personal(cfg)                 # H-20: no unit check, and no file the team shares to change
    if not cfg["commit_msg"].get("unit") and not mine:
        out.append({"id": "unit", "question": "Refuse a commit whose subject does not begin with its unit "
                                              "(commit_msg.unit; merges and reverts are exempt)?"})
    # H-18, decision 14.
    if not cfg["grammar"].get("lookup_from"):
        out.append({"id": "lookup_from", "question": "From today, require each change-log entry's audit record to "
                                                     "carry the do-not-repeat lookup `rig lookup --write` writes, "
                                                     "every rule it surfaces answered (grammar.lookup_from)?"})
    if not cfg["compiler"].get("resolve_refs"):
        out.append({"id": "resolve_refs", "question": "Check that each of the project's rules names a test, guard "
                                                      "entry, gate or oracle that exists, plans a prose rule at its "
                                                      "second strike, and says how to apply it (compiler.resolve_refs)?"})
    # H-19, decision 11: the data-classification template, offered to a project that has not taken it.
    taken = target is not None and (target / cfg["classification"]["file"]).exists()
    if not cfg["classification"].get("enforce") and not taken:
        out.append({"id": "classification", "question": "Take the data-classification template: each store the "
                                                        "project keeps in one bin, a store nobody classified refused "
                                                        "until the owner decides (rig classify --adopt)?"})
    # H-19, Amendment 1, decision 7: what an earlier install wrote into shared files that one machine's path breaks.
    if target is not None and not mine:
        edits = inst.without_shared_wheel_folder(target, (answers or {}).get("find_links"))
        if edits:
            out.append({"id": "shared_wheel_folder", "edits": edits,
                        "question": f"Take out of {' and '.join(r for r, _ in edits)} what the install wrote there "
                                    "that only works on one machine (the wheel folder line), and declare IntelliRig in "
                                    "the `harness` dependency group, so CI and container builds install without it?"})
    # H-20, decision 18: the tested-commit article, offered to a project whose constitution lacks it; written into a
    # draft, shown for a person to ratify when the constitution is ratified, never written into it.
    article = tested_article_offer(target, cfg) if target is not None else None
    if article:
        out.append(article)
    # H-20, decisions 10 and 12: the check on the server, offered to a project set up before it existed.
    from . import workflow
    if target is not None and not mine and not (target / workflow.PATH).exists():
        out.append({"id": "workflow", "question": f"Write the CI workflow {workflow.PATH}, which runs rig gates --ci on "
                                                  "every pull request, review of one, merge group and push to the "
                                                  "default branch "
                                                  "(the check the branch protection can require)?"})
    if manifest is not None and not has_gate(manifest, SKILLS_GATE):
        out.append({"id": "skills_gate", "question": "Add the role-skills gate (rig skills --check): a commit is "
                                                     "refused while a role's compiled skill is stale; it passes while "
                                                     "no roles are declared?"})
    if manifest is not None and not has_gate(manifest, SCRIPTS_GATE):
        out.append({"id": "scripts_gate", "question": "Add the script gate (rig script_check --check): each shell or "
                                                      "PowerShell script a commit stages is linted, and the findings "
                                                      "are reported; the gate refuses a commit only once the project "
                                                      "sets scripts.enforce in rig.config.json?"})
    have = {r.get("label") for r in cfg["release"]["level2"] if isinstance(r, dict)}
    for run in inst.default_release_runs(cfg):
        if run["label"] not in have:
            out.append({"id": run["label"], "run": run, "list": "level2",
                        "question": f"Add the release run '{run['label']}' ({run['cmd']})"
                                    + (f", waived only by {run['waiver']}=1 with the owner's words?"
                                       if run.get("waiver") else "?")})
    have = {r.get("label") for r in cfg["release"]["harness_runs"] if isinstance(r, dict)}
    for run in inst.default_harness_runs(cfg):
        if run["label"] not in have:
            out.append({"id": f"harness: {run['label']}", "run": run, "list": "harness_runs",
                        "question": f"Run '{run['label']}' ({run['cmd']}) on a commit that stages the harness log?"})
    return out


TESTED_TITLE = "Every commit that reaches the shared branch is a tested commit"


def tested_article(cfg: dict, n: int) -> str:
    """The article as the shipped constitution template carries it, numbered `n`."""
    text = shipped.path("seeds/templates/constitution.md").read_text(encoding="utf-8")
    m = re.search(r"^## Article \d+: " + re.escape(TESTED_TITLE) + r"\n.*?(?=^## )", text, re.M | re.S)
    if not m:
        raise ValueError("the constitution template has no tested-commit article")
    return re.sub(r"^## Article \d+:", f"## Article {n}:", m.group(0).strip(), count=1, flags=re.M)


def tested_article_offer(target: Path, cfg: dict) -> dict | None:
    from . import constitution
    try:
        st = constitution.state(target, cfg)
    except (OSError, ValueError):
        return None
    if st["state"] == constitution.NONE or any(TESTED_TITLE.lower() in (a.get("title") or "").lower()
                                               for a in st["articles"]):
        return None
    ratified = st["state"] != constitution.DRAFT
    return {"id": "tested_article", "ratified": ratified,
            "question": "Add the article 'every commit that reaches the shared branch is a tested commit' "
                        + ("(the constitution is ratified: it is shown for a person to amend and ratify, never "
                           "written into it)?" if ratified else "to the draft constitution?")}


def apply_tested_article(target: Path, cfg: dict, say=print, shown: int = 0) -> None:
    """`shown`: the articles this run printed and did not write, numbered before this one (H-30, decision 15)."""
    from . import constitution
    st = constitution.state(target, cfg)
    article = tested_article(cfg, len(st["articles"]) + 1 + shown)
    if st["state"] == constitution.DRAFT:
        path = constitution.path_of(target, cfg)
        path.write_text(path.read_text(encoding="utf-8").rstrip("\n") + "\n\n" + article + "\n", encoding="utf-8",
                        newline="\n")
        say(f"update: added the tested-commit article to the draft constitution ({cfg['paths']['constitution']}); "
            "it binds nothing until a person ratifies it")
        return
    say("update: the constitution is ratified, so only a person changes it. The article to add, for the person who "
        "owns the project to read, change and ratify:\n\n" + article)


def take_offers(raw: dict, accepted: list[dict]) -> dict:
    """The config with each accepted offer applied, and nothing else changed."""
    new = json.loads(json.dumps(raw))
    for o in accepted:
        if o["id"] == "unit":
            new.setdefault("commit_msg", {})["unit"] = True
        elif o["id"] == "lookup_from":
            new.setdefault("grammar", {})["lookup_from"] = inst.utc_today()
        elif o["id"] == "resolve_refs":
            new.setdefault("compiler", {})["resolve_refs"] = True
        elif o["id"] in ("classification", "shared_wheel_folder", "workflow", "tested_article", *OFFERED_GATES):
            pass                                           # applied to the project's files in apply
        else:
            new.setdefault("release", {}).setdefault(o["list"], []).append(o["run"])
    return new


def sweep_keys(raw: dict) -> dict:
    """H-20, Amendment 1, items 7 and 10: the documentation sweep is owed from the update day, so no unit already in
    progress is refused for a section its audit could not have had; the map of which document describes which code
    is added empty where none is, and an existing one is kept. H-28, decision 14: so is the list of files a document
    must describe, which checks nothing while it is empty."""
    release = raw.setdefault("release", {})
    release.setdefault("docs_sweep_from", inst.utc_today())
    release.setdefault("docs_describe", {})
    release.setdefault("docs_cover", [])
    return raw


def ask_offers(u: dict, ask, say=print) -> list[dict]:
    """Ask each offer yes or no. With no one to ask, accept nothing and say what was offered."""
    if not u["offers"]:
        return []
    if ask is None:
        say("update: offered, not added (no terminal to answer; run rig update in a terminal to answer):")
        for o in u["offers"]:
            say(f"  {o['question']}")
        return []
    accepted = []
    for o in u["offers"]:
        try:
            answer = ask(f"update: {o['question']} [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() in ("y", "yes"):
            accepted.append(o)
    return accepted


def migrations_due(target: Path) -> list:
    """The migrations this project runs to reach the running version, in order (intellirig.migrations)."""
    raw = json.loads((target / "rig.config.json").read_text(encoding="utf-8"))
    return migrations.pending(migrations.project_version(raw.get("requires")), __version__, migrations.REGISTRY)


def context(target: Path) -> dict:
    answers = recorded(target)[0] if (target / RECORD).is_file() else {}
    return {"running": __version__, "answers": answers, "who": rig_seeds.who(target), "at": rig_seeds.utc_now()}


def seeds_change(u: dict) -> bool:
    s = u.get("seeds")
    return bool(s and (s.get("added") or s.get("changed") or s.get("removed")))


def nothing_to_update(u: dict) -> bool:
    """H-30, decision 4: the project is at the running version and the update would add nothing."""
    return (u["from_version"] == u["to"] and not u["gates"] and not seeds_change(u) and not u["add_pack"]
            and not u.get("accepted") and not u.get("migrations"))


def headline_of(u: dict, old: str, new: str) -> str:
    """The log entry's and the draft's title: what was taken, at the same version, when only offers were taken."""
    taken = [o["id"] for o in u.get("accepted") or []]
    if (u["from_version"] == u["to"] and taken and not u["gates"] and not seeds_change(u) and not u["add_pack"]
            and not u.get("migrations")):
        return f"Harness at {new}: took {', '.join(taken)}"
    return f"Harness updated from {old} to {new}"


def _from(u: dict) -> str:
    return f"intellirig {u['from_version']}" if u["from_version"] else "an unrecorded version"


def render(u: dict) -> str:
    out = [f"update: {_from(u)} -> intellirig {u['to']}",
           f"agents: {', '.join(u['answers']['agents']) or 'none'}; packs: {', '.join(u['answers']['packs']) or 'none'}"
           + (f" (switching on {u['add_pack']})" if u["add_pack"] else "")]
    if u.get("migrations_text"):
        out += ["", u["migrations_text"]]
    out += ["", f"gates added ({len(u['gates'])}):"] + [f"  {g}" for g in u["gates"]]
    out += [""] + (rig_seeds.render(u["seeds"], False).splitlines() if u["seeds"] else ["seeds: none imported"])
    if u.get("offers"):
        out += ["", f"offered, each asked yes or no ({len(u['offers'])}):"] + [f"  {o['question']}" for o in u["offers"]]
    out += ["", f"the requirement: {inst.requirement()}, in rig.config.json's requires and the project's manifest",
            "never touched: rig/constitution.md (but for an offered article added to a draft), both logs (but for this update's "
            "entry in the harness log), the plans, the project's rules and overlays, "
            "rig/guard-rules.json, rig/seed-choices.json but for new seeds, recorded strikes, and every "
            "rig.config.json key but requires, packs, the seed lock, a release key the documentation sweep reads "
            "where the project has none (set empty, or to today), the supply-chain pack's files under "
            "separation.harness where the pack is on, and what an offer was answered yes to",
            "also refreshed: the declared surface, each agent's hook settings, the harness section of the instruction file"]
    return "\n".join(out)


def _replace_section(path: Path, section: str) -> bool:
    """Swap the harness section of an instruction file for the current one. The rest of the file is the project's."""
    if not path.is_file() or inst.MARK not in path.read_text(encoding="utf-8"):
        return inst.append_block(path, section)
    text = path.read_text(encoding="utf-8")
    new = inst.swap_marked(text, inst.MARK, section)
    if new == text:
        return False
    path.write_text(new, encoding="utf-8", newline="\n")
    return True


def _replace_setup(path: Path, block: str) -> None:
    """The Development setup section: replaced when present, added when not."""
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if inst.SETUP_MARK not in text:
        path.write_text((text.rstrip("\n") + "\n\n" if text.strip() else "") + block, encoding="utf-8", newline="\n")
        return
    path.write_text(inst.swap_marked(text, inst.SETUP_MARK, block), encoding="utf-8", newline="\n")


PLAN_DRAFT = """---
name: {name}
approved:
  by: null
  at: null
  message: null
---
# {number}: {headline}

## Deferrals taken: NONE

## Context

The harness in this project was brought up to {new} by `rig update`. Its
requirement, gates, agents' hook settings and imported seeds were brought up
to that version. {waiting} The constitution,
the change log, the plans, the project's own rules and overlays and every
recorded strike were not touched, and the harness log gained one entry. The
list of what changed is in that entry
and in `rig/BOOTSTRAP-RECORD.md`.

## Do-not-repeat lookup

Not applicable to the content: the changed files are the harness's own data
and the seeds as published.

## Deferrals on the path: NONE

## Forbidden actions

- Do not change product code in this commit: `commit-only-the-work-units-files`
- Do not commit past a failing gate: `never-bypass-a-gate`

## A: Take the update

Already applied to the working tree by `rig update`. Review it with
`git status` and `git diff --stat`. After the approval, run `rig regen`
(approving edits this plan, and the stores are rebuilt after the last
document edit), then `rig update --stage`, and commit it on its own.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| L1 | local | {l1} | repo root | `rig verify` | `0 missing` | {l1_evidence} |
| L2 | local | OPEN | repo root | after the approval: `rig regen`, `rig update --stage`, then commit the update | every gate prints `ok` | |

## Post-implementation audit

{audit}

## Release runbook: NONE

## Deferred: NONE
"""


def unfinished_update(target: Path, paths: dict) -> str | None:
    """An earlier update that was applied and never committed: running another on top would record it twice."""
    r = subprocess.run(["git", "-C", str(target), "diff", "HEAD", "--", paths["harness_log"]], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    m = re.search(r"^\+- \*\*[\d-]+\*\* ((?:H-\d+: )?Harness (?:updated from .+? to \S+|at \S+ \S+: took .+))",
                  r.stdout, re.M)
    return m.group(1) if m else None


def _rewrite_answers(target: Path, answers: dict) -> None:
    record = target / RECORD
    text = record.read_text(encoding="utf-8")
    new = re.sub(r"(## Answers\s+```json\n)(.*?)(\n```)", lambda m: m.group(1) + json.dumps(answers, indent=2) + m.group(3),
                 text, count=1, flags=re.S)
    record.write_text(new, encoding="utf-8", newline="\n")


def apply(u: dict, say=print) -> int:
    from . import surface as rig_surface

    target, answers, raw = u["target"], u["answers"], u["raw"]
    paths = u["cfg"]["paths"]
    if u["seeds"] and u["seeds"]["stops"]:
        say(render(u))
        say("\nSTOPPED: nothing was written. Settle each STOP with the owner, then update again.")
        return 1
    pending = unfinished_update(target, paths)
    if pending:
        say(f"update: an earlier update is applied here and not committed ({pending}). Commit it, or take it back "
            "with  rig update --undo  (where the version that applied it kept a journal), then update again. "
            "Nothing was written")
        return 1
    taken = {o["id"] for o in u.get("accepted") or []} & set(OFFERED_GATES)
    if taken:
        u["manifest"], added = merge_manifest(u["manifest"], version_manifest(answers, u["manifest"], taken))
        u["gates"] = u["gates"] + added
    inst.write(target, u["manifest_rel"], u["manifest"])
    new_raw = sweep_keys(take_offers(raise_requirement(raw, answers), u.get("accepted") or []))
    if "supply-chain" in answers["packs"]:
        sep = new_raw.setdefault("separation", {})
        sep["harness"] = sorted(set(sep.get("harness") or []) | {"rig/supply-chain.json", "rig/scanner-pins.json",
                                                                 "rig/unpackaged-components.json"})
        if not (target / "rig/supply-chain.json").is_file():
            inst.write(target, "rig/supply-chain.json", inst.sweep_settings(answers))
    if new_raw != raw:
        inst.write(target, "rig.config.json", json.dumps(new_raw, indent=2) + "\n")
    if u["seeds"]:
        rig_seeds.apply_plan(target, u["seeds"], u["new"])
    cfg = config.merged(json.loads((target / "rig.config.json").read_text(encoding="utf-8")))
    shown = 0                                   # H-30, decision 15: articles printed, not written, numbered in turn
    if any(o["id"] == "classification" for o in u.get("accepted") or []):
        from . import classification, constitution
        classification.adopt(target, cfg, say, shown=shown)
        cfg = config.merged(json.loads((target / "rig.config.json").read_text(encoding="utf-8")))
        shown += int(constitution.state(target, cfg)["state"] != constitution.DRAFT)    # printed, not written
    if any(o["id"] == "tested_article" for o in u.get("accepted") or []):
        apply_tested_article(target, cfg, say, shown=shown)

    mine = answers.get("mode") == "personal"
    from . import personal
    existing = inst.read_json(target / paths["surface"])
    merged = (personal.surface(answers["agents"], ours_mcp=not personal.tracked(target, personal.MCP_FILE)) if mine
              else rig_surface.merge(existing, inst.surface_for(answers)))

    from . import workflow
    wants_workflow = not mine and ((target / workflow.PATH).is_file()
                                   or any(o["id"] == "workflow" for o in u.get("accepted") or []))
    if wants_workflow:
        merged = workflow.declare(merged)

    def canon(x):                                          # the order of a list in the surface file carries no meaning
        return {k: canon(v) for k, v in x.items()} if isinstance(x, dict) else sorted(map(str, x)) if isinstance(x, list) else x
    surface_changed = canon(merged) != canon(existing)
    if surface_changed:
        inst.write(target, paths["surface"], json.dumps(merged, indent=2) + "\n")

    if "claude-code" in answers["agents"] and mine:
        personal.merge_settings(target, inst.guard_settings(), cfg["memory"]["retention_days"])
    elif "claude-code" in answers["agents"]:
        inst.merge_claude_settings(target)
    for agent, rel in (("codex", ".codex/hooks.json"), ("cursor", ".cursor/hooks.json")):
        if agent in answers["agents"]:
            inst.write(target, rel, shipped.path(f"adapters/{agent}/hooks.example.json").read_text(encoding="utf-8"))
    if answers["agents"] and not (target / inst.GUARD_RULES).is_file():
        inst.write(target, inst.GUARD_RULES, json.dumps(inst.OWN_GUARD, indent=2) + "\n")

    how = "none" if mine else inst.resolved_how(target, answers)
    # H-39, decision 12: the file is written whole, so what it held and the new one does not is read first, and said.
    workflow_gone = workflow.replaced(target, inst.resolved_how(target, answers)) if wants_workflow else []
    workflow_changed = wants_workflow and workflow.write(target, inst.resolved_how(target, answers))
    if workflow_changed:
        say(f"wrote {workflow.PATH} for {u['to']}: rig gates --ci, IntelliRig pinned")
        if workflow_gone:
            say(workflow.replaced_note(workflow_gone))
    for name in inst.instruction_files(answers):
        _replace_section(target / name, inst.instruction_section(cfg, find_links=answers["find_links"],
                                                                 imports=name in inst.IMPORTING, personal=mine))
        if name not in inst.IMPORTING:                     # the memory index is copied in between its markers
            path = target / name
            text = path.read_text(encoding="utf-8")
            if inst.index_block().splitlines()[0] not in text:
                path.write_text(text.rstrip("\n") + "\n\n" + inst.index_block(), encoding="utf-8", newline="\n")
        if not mine and how != "readme":
            _replace_setup(target / name, inst.setup_block(how, answers["find_links"]))
    if mine:
        pass                               # H-20: personal mode changes no file the team shares
    elif how == "readme":                    # the section is replaced when present, added when not; the rest is kept
        rel = "CONTRIBUTING.md" if (target / "CONTRIBUTING.md").is_file() else "README.md"
        _replace_setup(target / rel, inst.setup_block("readme", answers["find_links"]))
    else:
        for rel, text in inst.requirement_edits(target, answers["requirement"], answers["find_links"]):
            inst.write_keeping_endings(target, rel, text)
    if not mine and any(o["id"] == "shared_wheel_folder" for o in u.get("accepted") or []):
        for rel, text in inst.without_shared_wheel_folder(target, answers.get("find_links")):
            inst.write_keeping_endings(target, rel, text)
            say(f"took the one-machine wheel folder line out of {rel}, and declared IntelliRig in its `harness` group")

    old, new = _from(u), f"intellirig {u['to']}"
    headline = headline_of(u, old, new)
    today = inst.utc_today()                              # dates on the record are UTC
    s = u["seeds"]
    ran = u.get("migrations") or []
    from . import units
    number = units.next_numbers(target, cfg)["next_harness"]          # the harness's own sequence: H-1 was the bootstrap
    plan_rel = f"{paths['plans']}/{units.plan_name(number)}"
    cite = f" plan:{plan_rel}" if cfg["plan"]["enforce"] else ""
    waiting = rig_seeds.waiting(target)
    # A guarded file a migration changed is named in the entry, as the surface gate asks of any change to it.
    named = sorted(set(merged.get("record_required_for") or []) & set(u.get("migrated_paths") or []))
    # H-17: the commit of this update is judged by the manifest-change gate and by `ratchet`, which ask that a
    # changed gates manifest, and a grown instruction file, be named by the entry the commit stages.
    from .ratchet import instruction_files
    watched = [u["manifest_rel"], *instruction_files()]
    diff = subprocess.run(["git", "-C", str(target), "diff", "HEAD", "--name-only", "--", *watched], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    harness_files = [ln.strip() for ln in diff.stdout.splitlines() if ln.strip()] if diff.returncode == 0 else []
    entry = (f"- **{today}** {number}: {headline}" + "".join(f"; {m.SUMMARY}" for m, _ in ran) + "\n"
             f"  **Trigger:** [cause:planned{cite}] the harness was brought up to {new}, a development requirement "
             f"of this project"
             + (f"; migrations run: {', '.join(f'{m.ID} (to {m.TARGET})' for m, _ in ran)}" if ran else "")
             + f": {len(u['gates'])} gate(s) added"
             + (f" ({', '.join(u['gates'])})" if u["gates"] else "")
             + (f"; the seeds in rig/seeds/intellirig/ replaced with {u['to']}'s: {len(s['added'])} file(s) added, "
                f"{len(s['changed'])} changed, {len(s['removed'])} removed" if s else "")
             + (f"; {waiting} seed(s) wait for review (rig seeds review)" if waiting else "")
             + (f"; the pack {u['add_pack']} switched on" if u["add_pack"] else "")
             + (f". What the harness's own files may consist of changed in `{paths['surface']}`" if surface_changed else "")
             + (f". The migrations changed {', '.join(f'`{p}`' for p in named)}" if named else "")
             + (f". Changed with it: {', '.join(f'`{p}`' for p in harness_files)}" if harness_files else "")
             + (f". The CI workflow `{workflow.PATH}` runs {new}" if workflow_changed else "")
             + "\n")
    inst.write_log(target / paths["harness_log"], "# Harness log\n\n", entry)

    if u["add_pack"]:
        _rewrite_answers(target, {**answers})
    code, joined = inst.run_tool(target, "join")
    code, verify = inst.run_tool(target, "verify")

    record = target / RECORD
    text = record.read_text(encoding="utf-8").rstrip("\n")
    if "## Updates" not in text:
        text += "\n\n## Updates\n"
    record.write_text(text + f"\n- updated: {today} from {old} to {inst.source_label()}"
                      + (f"; migrations: {', '.join(m.ID for m, _ in ran)}" if ran else "") + "\n",
                      encoding="utf-8", newline="\n")

    if cfg["plan"]["enforce"]:
        ok = code == 0
        # The draft says what this update did, and nothing it did not (H-12, audit finding 26).
        waiting_text = (f"{waiting} seed(s) wait until the {cfg['owner_role']} reviews them (`rig seeds review`)."
                        if waiting else "Nothing waits for review: `rig/seed-choices.json` holds no proposed seed and "
                                        "no held guard entry.")
        audit = [f"`rig update` ran the migration {m.ID} ({m.SUMMARY}); what it changed is listed in the harness log "
                 "entry." for m, _ in ran]
        if s:
            audit.append(f"The imported seeds are {u['to']}'s: {len(s['added'])} file(s) added, {len(s['changed'])} "
                         f"changed, {len(s['removed'])} removed.")
        if s and s["new_rules"]:
            audit.append(f"The seeds this version adds are compared with the project's rules in `{rig_seeds.REPORT}`.")
        audit.append("`rig verify` was run after the update" + (": 0 missing." if ok else ", and reported something missing."))
        inst.write(target, plan_rel, PLAN_DRAFT.format(name=Path(plan_rel).stem, old=old, new=new, number=number, headline=headline,
                                                       waiting=waiting_text, audit="\n".join(audit),
                                                       l1="PASS" if ok else "OPEN",
                                                       l1_evidence=f"rig update, {today}: 0 missing" if ok else ""))
    # H-30, decision 16: every generated store is rebuilt once, after the last file the update writes, the document
    # catalogue last of all, as `rig regen` does; a store rebuilt before the record and the draft is stale at commit.
    rebuilt, regen_out = inst.run_tool(target, "regen")
    if rebuilt:
        say(f"FAILED rig regen:\n{regen_out}")
        return 1
    say(render(u))
    say("")
    say(joined)
    say("")
    say(verify)
    say("")
    if code:
        say("verify reports something missing: fix what it names before committing")
        return 1
    say("Updated. Next:")
    if mine:
        # H-20, decision 7: nothing of a personal setup is committed, so git holds no earlier copy to go back to.
        steps = ["Nothing to commit: this is a personal setup, and its files are excluded in this clone. That also "
                 "means git cannot undo this update: git status does not see the files it changed",
                 "Start a new agent session NOW: the servers in this one still run the code from before the update"]
        for i, step in enumerate(steps, 1):
            say(f"  {i}. {step}")
        return 0
    steps = ["Look at what changed:  git status  and  git diff --stat"]
    if s and s["new_rules"]:
        steps.append(f"Read {rig_seeds.REPORT}: judge each new seed against the project's rules for meaning, not words, "
                     f"and put every likely repeat to the {cfg['owner_role']} with its three choices (keep both linked, "
                     "adopt, or decline). Nothing changes until they choose")
    if waiting:
        steps.append(f"{waiting} seed(s) wait for review: run  rig seeds review --list,  put each to the "
                     f"{cfg['owner_role']} in plain words, and record only what they answer")
    from . import harvest
    note = harvest.setup_note(target)
    if note:
        steps.append(note)
    if cfg["plan"]["enforce"]:
        steps.append(f"Plans are required here, and this is a change to the harness. A plan was drafted at {plan_rel}: "
                     f"present it to the {cfg['owner_role']}, and record their approval in it in their own words")
        steps.append("After the approval, run  rig regen: approving edits the plan, and the stores and the document "
                     "catalogue are rebuilt after the last edit to a document, or the commit's gates find them stale")
    if stale_lock(target):
        steps.append("uv.lock no longer matches pyproject.toml, which this update changed: run  uv lock  and commit "
                     "the lock on its own, apart from the update, because the separation gate counts a lock file as "
                     "the product's")
    steps += [f"Commit it on its own, as a harness change: run  rig update --stage, which stages exactly the files "
              f"the update wrote (not git add -A, which would stage your own work too), then  "
              f"git commit -m \"{number}: Update the harness\"",
              f"Tell each teammate: close every editor and agent session open on a project that uses IntelliRig "
              f"(on Windows the install otherwise fails with \"Access is denied\"), install rig for their user "
              f"again at {inst.requirement()} (uv tool install --force, with the line in the Development setup "
              "section), then run  rig join",
              "Tell the person to start a new agent session NOW, before any more work. The rig's servers in this "
              "session are still running the code from before the update: they will report themselves broken "
              "(SERVER CODE OUTDATED) and refuse to answer until the session, or each server, is restarted"]
    if u.get("set_aside"):
        steps.append("After the update's commit, bring back the work you set aside:  rig update --restore")
    for i, step in enumerate(steps, 1):
        say(f"  {i}. {step}")
    return 0


def stale_lock(target: Path) -> bool:
    """H-30, decision 17: the update changed pyproject.toml and the project tracks a uv.lock, which then no longer
    matches it. The update runs no package manager; it says so."""
    def git(*args: str) -> str:
        r = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True, encoding="utf-8",
                           errors="replace", stdin=subprocess.DEVNULL)
        return r.stdout.strip() if r.returncode == 0 else ""
    return bool(git("ls-files", "--", "uv.lock")) and bool(git("diff", "HEAD", "--name-only", "--", "pyproject.toml"))


def _terminal_ask():
    """input, when a person is at a terminal to answer; None otherwise."""
    return input if sys.stdin is not None and sys.stdin.isatty() else None


NOTHING = (f"This project is at intellirig {__version__}, the version running, and the update would add nothing: no "
           "gate, no seed change, no pack, no offer taken. `rig update --refresh` would still rewrite the agents' hook "
           "settings and the harness sections of the instruction files.")

UNDO_HINT = ("The update stopped after it began to write. rig update --undo puts back the tree it found"
             " (and the work set aside, if any); or fix what it names and run the step again")


def generated_stores(target: Path) -> set[str]:
    """The files `rig regen` writes, which a conflict on restore settles by the committed copy (decision 11)."""
    try:
        cfg = config.merged(json.loads((target / "rig.config.json").read_text(encoding="utf-8")))
    except (OSError, ValueError, config.ConfigError):
        return set()
    p = cfg["paths"]
    return {p["causal_graph"], p["moves"], p["registry"], p["doc_catalog"], cfg["memory"]["index"]}


def _running_from() -> str:
    return str(Path(sys.executable).parent)


def newer_rigs(found: list[tuple[Path, str]]) -> list[tuple[Path, str]]:
    return [(p, v) for p, v in found if requirement.newer(v, __version__)]


def _personal(target: Path) -> bool:
    try:
        return recorded(target)[0].get("mode") == "personal"
    except UpdateError:
        return False


def preflight(target: Path, a, asker, say=print) -> tuple[int | None, bool]:
    """H-30, section A: every check that can stop the update, before anything is written. (a code to stop with,
    or None; whether the person set their work aside)."""
    try:
        update_journal.settle_if_done(target)
        doc = update_journal.load(target)
    except update_journal.JournalError:
        doc = None                                          # not a git clone: there is nothing to journal in
    if doc is not None:
        say(f"update: an update from {doc.get('from')} to {doc.get('to')}, applied {doc.get('at')}, is not settled "
            f"here. Next: {update_journal.pending_step(doc, target)}. Nothing was written")
        return 1, False
    newer = newer_rigs(command.installed())
    if newer:
        say(f"update: IntelliRig {__version__} is running (from {_running_from()}), and this machine holds a newer "
            "one:" + "".join(f"\n  {v} at {p}" for p, v in newer)
            + "\nA copy in an active virtual environment answers first. Run the newer one by its path, as "
            f"{newer[0][0]} update --to {newer[0][1]}, or leave the environment. Nothing was written")
        return 1, False
    if _personal(target):
        return None, False
    try:
        dirty = update_journal.uncommitted(target)
    except update_journal.JournalError:
        dirty = []                                          # not a git clone: the migrations' own check speaks
    if not dirty:
        return None, False
    shown = "".join(f"\n  {p}" for p in dirty[:10]) + (f"\n  ... and {len(dirty) - 10} more" if len(dirty) > 10 else "")
    said = (f"update: {len(dirty)} path(s) here have changes not committed:{shown}\nThe update's commit is judged "
            "with the working tree as it stands, so a gate that reads the tree may refuse it while this work is "
            "in place.")
    if a.dry_run:
        say(said + "\nA real run asks whether to set this work aside (git stash, new files included) until the "
            "update is committed, and with no terminal it stops.")
        return None, False
    if asker is None:
        say(said + "\nNo terminal to answer, and setting a person's work aside is theirs to decide: a person runs "
            "rig update in a terminal, or commits or stashes the work first. Nothing was written")
        return 1, False
    say(said)

    def yes(question: str) -> bool:
        try:
            return asker(question).strip().lower() in ("y", "yes")
        except EOFError:
            return False

    if yes("Set this work aside until the update is committed (git stash, new files included)? "
           "`rig update --restore` brings it back. [y/N] "):
        return None, True
    if yes("Go on with this work in place? A gate that reads the working tree may refuse the update's commit "
           "until the work is set aside. [y/N] "):
        return None, False
    say("update: stopped. Nothing was written")
    return 1, False


def main(argv: list[str] | None = None, say=print, ask="terminal") -> int:
    ap = argparse.ArgumentParser(prog="rig update", description=__doc__.splitlines()[0])
    ap.add_argument("--target", help="the project (default: the one the current folder is in)")
    ap.add_argument("--dry-run", action="store_true", help="print what would change and write nothing")
    ap.add_argument("--to", help="the version meant; it must be the one running")
    ap.add_argument("--add-pack", help="switch on a pack this package holds")
    ap.add_argument("--refresh", action="store_true",
                    help="at the version running, rewrite the hook settings and harness sections anyway")
    ap.add_argument("--stage", action="store_true", help="stage exactly the files the update wrote")
    ap.add_argument("--undo", action="store_true", help="put back the tree the update found, and the work set aside")
    ap.add_argument("--restore", action="store_true", help="after the update's commit, bring back the work set aside")
    ap.add_argument("--done", action="store_true", help="with --restore: a conflict was settled by hand")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.target:
        target = Path(a.target).resolve()
    else:                                       # found upward from here, as every other tool finds its project
        try:
            target = config.find_root()
        except config.ConfigError:
            target = Path.cwd().resolve()
    asker = _terminal_ask() if ask == "terminal" else ask
    if a.stage or a.undo or a.restore:
        try:
            if a.stage:
                return update_journal.stage(target, say)
            if a.undo:
                return update_journal.undo(target, generated_stores(target), asker, say)
            return update_journal.restore(target, generated_stores(target), a.done, say)
        except update_journal.JournalError as e:
            say(f"update: {e}")
            return 1
    if a.to and a.to.lstrip("=v") != __version__:
        others = command.installed()
        say(f"update: IntelliRig {__version__} is running (from {_running_from()}), not {a.to}. "
            + ("This machine holds:" + "".join(f"\n  {v} at {p}" for p, v in others) + "\nRun the one you mean by "
               "its path. " if others else "")
            + f"Or install it first (pip install \"intellirig=={a.to.lstrip('=v')}\", or raise the project's "
              "requirement and install the dev requirements), then run rig update again")
        return 1
    errors = (UpdateError, inst.InstallError, rig_seeds.SeedError, config.ConfigError, migrations.MigrationError,
              OSError, json.JSONDecodeError)
    code, set_aside = preflight(target, a, asker, say)
    if code is not None:
        return code
    began = False

    def begin() -> None:
        nonlocal began
        if not _personal(target):
            try:
                pinned = migrations.project_version(json.loads((target / "rig.config.json").read_text(
                    encoding="utf-8")).get("requires"))
                update_journal.begin(target, pinned, __version__, set_aside)
                began = True
            except update_journal.JournalError as e:
                raise UpdateError(f"{e}. Nothing was written") from None

    def settle() -> None:
        if began:
            try:
                update_journal.finish(target)
            except update_journal.JournalError as e:
                say(f"update: the journal could not record what was written ({e})")

    try:
        chain = migrations_due(target)
        if chain:
            tree, done = migrations.plan_all(target, chain, context(target))
            text = migrations.render(tree, done)
            if a.dry_run:
                pinned = migrations.project_version(json.loads((target / "rig.config.json").read_text(encoding="utf-8"))
                                                    .get("requires"))
                say(f"update: {_from({'from_version': pinned or recorded(target)[1]})} -> intellirig {__version__}")
                say("")
                say(text)
                say("")
                say("Then, once they are written, the update itself: the requirement, the gates, the seeds' lock, "
                    "the hook settings and the harness sections are brought up to this version, as for any update "
                    "(run rig update --dry-run again after the migrations to see it in full).")
                say("\nDry run: nothing was written.")
                return 0
            dirty = [] if set_aside else migrations.uncommitted(target)
            if dirty:
                say("update: the harness's own files have changes not committed, and a migration is due. Commit them, "
                    "or set them aside (git stash), so the update's changes are the update alone and git can undo "
                    "them. Nothing was written. Uncommitted:\n" + "\n".join(f"  {p}" for p in dirty))
                return 1
            pending = unfinished_update(target, config.merged(json.loads(
                (target / "rig.config.json").read_text(encoding="utf-8")))["paths"])
            if pending:
                say(f"update: an earlier update is applied here and not committed ({pending}). Commit it, or take it "
                    "back with  rig update --undo  (where the version that applied it kept a journal). Nothing was "
                    "written")
                return 1
            begin()
            tree.write_out()
        u = plan_update(target, a.add_pack)
    except errors as e:
        settle()
        say(f"update: {e}")
        if began:
            say(UNDO_HINT)
        return 1
    if chain:
        u["migrations"], u["migrations_text"], u["migrated_paths"] = done, text, sorted(tree.ops)
    stopped = bool(u["seeds"] and u["seeds"]["stops"])
    if a.dry_run or stopped:
        say(render(u))
        if a.dry_run and not stopped and nothing_to_update(u) and not a.refresh:
            say(f"\n{NOTHING}")
        elif a.dry_run and not stopped:
            # H-39, decision 12: the dry run names what a real run would replace in the workflow. Not where the
            # update stops or has nothing to do: there the file is not written.
            from . import workflow
            gone = ([] if u["answers"].get("mode") == "personal"
                    else workflow.replaced(target, inst.resolved_how(target, u["answers"])))
            if gone:
                say("\n" + workflow.replaced_note(gone, would=True))
        say("\nDry run: nothing was written." if not stopped else
            "\nSTOPPED: nothing more was written. Settle each STOP with the owner, then update again.")
        if stopped and began:
            settle()
            say(UNDO_HINT)
        return 1 if stopped else 0
    u["accepted"] = ask_offers(u, asker, say)
    if nothing_to_update(u) and not a.refresh:
        say(f"update: {NOTHING} Nothing was written.")
        return 0
    u["set_aside"] = set_aside
    if not began:                                 # decision 1: every check that can stop it runs before the first write
        pending = unfinished_update(target, u["cfg"]["paths"])
        if pending:
            say(f"update: an earlier update is applied here and not committed ({pending}). Commit it, or take it "
                "back with  rig update --undo  (where the version that applied it kept a journal). Nothing was "
                "written")
            return 1
    try:
        if not began:
            begin()
        code = apply(u, say)
    except Exception:
        settle()
        say(UNDO_HINT)
        raise
    settle()
    if code and began:
        say(UNDO_HINT)
    return code


if __name__ == "__main__":
    sys.exit(main())
