# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Bring an installed harness up to this source, without touching what the project decided.

    python install.py --target <repository> --update --dry-run     # what would change
    python install.py --target <repository> --update               # change it

A project that bootstrapped from an older commit takes the newer tools, hooks,
gates, guard and shipped rules. It keeps everything that is its own judgment.

  replaced     the harness's machinery: the tools, the commit hook, each
               agent's guard. These are not a project's to edit; a local
               change to one is reported when it is replaced.
  added        gates, rules and templates this source has and the project
               lacks. The project's own gate lines, and any gate it switched
               off, stay as they are.
  reconciled   a shipped rule or template that both sides have. If the project
               never changed it, it takes the new text. If the project changed
               it (a strike recorded, a wording of its own), it is kept and
               listed. Which it is, is known only when this source is a git
               checkout that still holds the commit the project installed
               from; otherwise every differing file is kept and listed.
  never        rig.config.json, the constitution, both logs, the plans, the
               project's own rules, and every recorded strike.

The update is recorded: an entry in the harness log, and a line in the
bootstrap record naming the commit it came from and went to. It is a harness
change, committed on its own. Where plans are required it needs one, and a
draft is written for the owner to approve.
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import date
from pathlib import Path

import install as inst

SOURCE = inst.SOURCE
MACHINERY = ("rig/tools/", ".githooks/pre-commit", ".githooks/commit-msg", ".claude/hooks/", ".codex/hooks/", ".cursor/hooks/",
             ".codex/hooks.json", ".cursor/hooks.json")
RECONCILED = ("rig/rules/", "docs/templates/")
RECORD = "rig/BOOTSTRAP-RECORD.md"


def _norm(text: str | None) -> str | None:
    return None if text is None else text.replace("\r\n", "\n")


def recorded(target: Path) -> tuple[dict, str | None]:
    """(the answers the project was installed with, the source commit it is at)."""
    path = target / RECORD
    if not path.is_file():
        raise inst.InstallError(f"{RECORD} is missing: this does not look like a project bootstrapped by the installer. "
                                "See Updating in BOOTSTRAP.md for doing it by hand")
    text = path.read_text(encoding="utf-8")
    m = re.search(r"## Answers\s+```json\n(.*?)\n```", text, re.S)
    if not m:
        raise inst.InstallError(f"{RECORD} holds no recorded answers")
    answers = json.loads(m.group(1))
    commits = re.findall(r"^- (?:source: intellirig @|updated: .*? to) ([0-9a-f]{7,40})\b", text, re.M)
    return answers, (commits[-1] if commits else None)


def old_text(commit: str | None, src: Path) -> str | None:
    """A shipped file as it was at the commit the project installed from, or None when that cannot be known."""
    if not commit:
        return None
    try:
        rel = src.resolve().relative_to(SOURCE).as_posix()
    except ValueError:
        return None
    r = subprocess.run(["git", "-C", str(SOURCE), "show", f"{commit}:{rel}"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    return r.stdout if r.returncode == 0 else None


def promoted(text: str | None, rule: str, guard: dict) -> str | None:
    """A shipped rule as the installer leaves it: recorded as hook-enforced when a guard entry enforces it."""
    if text is None:
        return None
    for rid, entry in guard.items():
        if entry.get("rule") == rule:
            return re.sub(r"^enforcement:\n(?:[ \t]+.*\n)+", f'enforcement:\n  kind: hook\n  ref: "guard:{rid}"\n',
                          text, count=1, flags=re.M)
    return text


_CLASS = re.compile(r"^librarian:[ \t]*\n(?:[ \t]+.*\n)+", re.M)
_FRONT = re.compile(r"\A---\n(.*?\n)?---\n", re.S)


def split_class(text: str | None) -> tuple[str | None, str]:
    """(the text without the document class a project gave it, that class block).

    Classifying documents writes a `librarian:` block into each file's metadata. That is the project's
    record about the file, not a change to what the file says, so it is set aside before comparing and
    put back after."""
    if text is None:
        return None, ""
    text = text.replace("\r\n", "\n")
    front = _FRONT.match(text)
    if not front or not front.group(1):
        return text, ""
    found = _CLASS.search(front.group(1))
    if not found:
        return text, ""
    rest = front.group(1)[:found.start()] + front.group(1)[found.end():]
    body = text[front.end():]
    return (f"---\n{rest}---\n{body}" if rest.strip() else body), found.group(0)


def with_class(text: str, block: str) -> str:
    if not block:
        return text
    text = text.replace("\r\n", "\n")
    front = _FRONT.match(text)
    if front:
        return f"---\n{front.group(1) or ''}{block}---\n{text[front.end():]}"
    return f"---\n{block}---\n{text}"


def decide(rel: str, current: str | None, new: str, old: str | None, guard: dict) -> tuple[str, str]:
    """(add | same | replace | keep, why) for one file the source ships."""
    current, new, old = _norm(current), _norm(new), _norm(old)
    if current is None:
        return "add", "new in this source"
    if rel.startswith("rig/rules/"):
        name = Path(rel).stem
        # Two guard entries may enforce one rule, and an earlier installer recorded whichever came last.
        # The rule is unchanged if it matches the source as promoted under ANY of them.
        ids = [rid for rid, e in guard.items() if e.get("rule") == name]
        variants = [promoted(new, name, {rid: guard[rid]}) for rid in ids]
        if current in variants:
            return "same", ""
        was = [promoted(old, name, {rid: guard[rid]}) for rid in ids] if old is not None else []
        if current in was:
            return "replace", "unchanged here since it was installed"
        new, old = promoted(new, name, guard), promoted(old, name, guard)
    if current == new:
        return "same", ""
    if rel.startswith(MACHINERY) and not rel.endswith("guard-rules.json"):
        changed_here = old is not None and current != old
        return "replace", "it had been changed in this project; that change is gone" if changed_here else ""
    if old is not None and current == old:
        return "replace", "unchanged here since it was installed"
    return "keep", ("changed in this project" if old is not None else
                    "differs from the source, and what it was when installed cannot be determined")


def merge_manifest(current: str, wanted: str) -> tuple[str, list[str]]:
    """The project's gates file with the source's missing gates added. Nothing of the project's is removed or
    reordered, and a gate it switched off stays off."""
    def command(line: str) -> str | None:
        s = line.strip()
        if s.startswith("# off:"):
            return s[6:].split("#", 1)[0].strip()
        return None if not s or s.startswith("#") else s.split("#", 1)[0].strip()

    have = {command(ln) for ln in current.splitlines()} - {None}
    lines, added, pending = current.rstrip("\n").split("\n") if current.strip() else [], [], []
    last = -1                                              # where the previous source gate sits in the project's file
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


def plan_update(target: Path) -> dict:
    """Everything the update would do, decided without writing."""
    answers, commit = recorded(target)
    # The sweep method is the project's standing choice, and may have been made after the install.
    try:
        chosen = json.loads((target / "rig/supply-chain.json").read_text(encoding="utf-8")).get("sweep", {}).get("method")
    except (OSError, ValueError):
        chosen = None
    if chosen:
        answers["dependency_scan"] = chosen
    answers = inst.load_answers_dict(answers)
    plan = inst.Plan(target, answers, updating=True)
    guard = json.loads((SOURCE / "adapters" / "claude-code" / "guard-rules.json").read_text(encoding="utf-8"))["rules"] \
        if inst.guard_dir(answers) else {}
    now = inst.git(SOURCE, "rev-parse", "HEAD") or None
    resolvable = bool(commit) and subprocess.run(["git", "-C", str(SOURCE), "cat-file", "-e", f"{commit}^{{commit}}"],
                                                 capture_output=True, stdin=subprocess.DEVNULL).returncode == 0
    actions = []
    for rel, src in plan.files:
        if not rel.startswith(MACHINERY + RECONCILED) or rel.endswith((".gitkeep", "guard-rules.json")):
            continue
        new = src.read_text(encoding="utf-8") if isinstance(src, Path) else src
        cur = (target / rel).read_text(encoding="utf-8") if (target / rel).is_file() else None
        old = old_text(commit if resolvable else None, src) if isinstance(src, Path) else None
        block = ""
        if rel.startswith(RECONCILED):
            cur, block = split_class(cur)
        verdict, why = decide(rel, cur, new, old, guard)
        if verdict != "same":
            actions.append({"rel": rel, "do": verdict, "why": why, "src": with_class(new, block) if block else src})
    # A tool this source no longer has is removed, when it is known to have been the harness's own.
    shipped = {rel for rel, _ in plan.files}
    for path in sorted((target / "rig/tools/rig").glob("*.py")):
        rel = path.relative_to(target).as_posix()
        if rel not in shipped:
            was_ours = resolvable and old_text(commit, SOURCE / "core" / "rig" / path.name) is not None
            actions.append({"rel": rel, "do": "remove" if was_ours else "keep", "src": None,
                            "why": "no longer part of the harness" if was_ours else
                                   "not part of this source; whether the harness ever shipped it cannot be determined"})
    manifest_path = target / ".githooks/fast-gates.txt"
    merged, gates = merge_manifest(manifest_path.read_text(encoding="utf-8") if manifest_path.is_file() else "",
                                   inst.manifest_lines(answers))
    return {"answers": answers, "plan": plan, "from": commit, "to": now, "resolvable": resolvable, "actions": actions,
            "manifest": merged, "gates": gates, "guard": guard, "overlaps": overlaps(target, actions)}


_COMMON = set("""about after against already also another any anything because before being between both cannot could does
doing done each either every from have here into itself just kind like made make many more most must near never next none
only other over rather same should since some such than that their them then there these they thing this those through
under until very what when where which while with within without would your rule rules agent agents owner project""".split())


def _words(meta: dict, stem: str) -> set[str]:
    text = f"{stem.replace('-', ' ')} {meta.get('description') or ''} {' '.join(map(str, meta.get('trigger') or []))}"
    return {w[:7] for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in _COMMON}


def overlaps(target: Path, actions: list[dict], floor: float = 0.35, shared_min: int = 5) -> list[dict]:
    """A rule this update adds that says much the same as one the project wrote itself.
    Word overlap is a prompt for a person to look, not a finding: it can be wrong both ways."""
    from rig import rules as rig_rules
    local = {}
    for path in sorted((target / "rig/rules/local").glob("*.md")):
        try:
            local[path.stem] = _words(rig_rules.parse(path.read_text(encoding="utf-8"), path.name)[0], path.stem)
        except (rig_rules.RuleError, OSError):
            continue
    out = []
    for a in actions:
        if a["do"] != "add" or not a["rel"].startswith("rig/rules/") or a["rel"].startswith("rig/rules/local/"):
            continue
        src = a["src"]
        try:
            new = _words(rig_rules.parse(src.read_text(encoding="utf-8") if isinstance(src, Path) else str(src), a["rel"])[0],
                         Path(a["rel"]).stem)
        except (rig_rules.RuleError, OSError):
            continue
        for name, words in local.items():
            shared = new & words
            if len(shared) >= shared_min and len(shared) / max(1, min(len(new), len(words))) >= floor:
                out.append({"shipped": Path(a["rel"]).stem, "local": name, "shared": len(shared)})
    return out


def render(u: dict) -> str:
    by = {k: [a for a in u["actions"] if a["do"] == k] for k in ("add", "replace", "remove", "keep")}

    def group(rows):
        out: dict[str, int] = {}
        for a in rows:
            key = "/".join(a["rel"].split("/")[:3]) if a["rel"].startswith(("rig/", "docs/")) else a["rel"].rsplit("/", 1)[0]
            out[key] = out.get(key, 0) + 1
        return [f"  {k}  ({n})" for k, n in sorted(out.items())]

    out = [f"update: {u['from'][:12] if u['from'] else 'an unrecorded commit'} -> "
           f"{u['to'][:12] if u['to'] else 'this source (not a git checkout)'}",
           f"adapters: {', '.join(u['answers']['agents']) or 'none'}; packs: {', '.join(u['answers']['packs']) or 'none'}"]
    if not u["resolvable"]:
        out.append("The commit this project installed from is not in this source, so a file that differs cannot be told "
                   "apart from one the project changed: every such rule and template is kept and listed.")
    out += ["", f"replaced ({len(by['replace'])}):"] + group(by["replace"])
    out += [f"    {a['rel']}: {a['why']}" for a in by["replace"] if "gone" in a["why"]]
    out += ["", f"added ({len(by['add'])}):"] + [f"  {a['rel']}" for a in by["add"]]
    out += ["", f"gates added ({len(u['gates'])}):"] + [f"  {g}" for g in u["gates"]]
    if by["remove"]:
        out += ["", f"removed ({len(by['remove'])}):"] + [f"  {a['rel']}: {a['why']}" for a in by["remove"]]
    out += ["", f"kept as the project has them ({len(by['keep'])}):"] + [f"  {a['rel']}: {a['why']}" for a in by["keep"]]
    if u.get("overlaps"):
        out += ["", f"added rules that resemble one this project wrote ({len(u['overlaps'])}): the {u['plan'].config['owner_role']} decides"]
        out += [f"  {o['shipped']}  resembles local  {o['local']}" for o in u["overlaps"]]
        out += ["  For each pair, ask them which to do, and do not choose for them:",
                "    keep both (the usual answer): the local rule holds this project's strikes and any ruling of theirs. "
                "Add {to: <shipped rule>, kind: specializes} to the local rule's relates",
                "    retire the local rule: record a ruling with the id forgotten:<local rule> in the rulings file, then "
                "delete the file, in one commit (spec: memory, Retiring a rule)",
                "    neither: the resemblance is in the words only"]
    out += ["", "never touched: rig.config.json, rig/constitution.md, both logs, the plans, rig/rules/local, recorded strikes",
            "also refreshed: the declared surface, each agent's hook registration and guard entries, the harness section "
            "of the instruction file"]
    return "\n".join(out)


def _replace_section(path: Path, section: str) -> bool:
    """Swap the harness section of an instruction file for the current one. The rest of the file is the project's."""
    if not path.is_file() or inst.MARK not in path.read_text(encoding="utf-8"):
        return inst.append_block(path, section)
    text = path.read_text(encoding="utf-8")
    start = text.index(inst.MARK)
    after = text[start + len(inst.MARK):]
    first = after.find("\n## ")                                      # the section's own heading
    nxt = re.search(r"\n(?:## |<!-- )", after[first + 4:]) if first >= 0 else None
    end = start + len(inst.MARK) + first + 4 + nxt.start() if nxt else len(text)
    new = text[:start] + section.rstrip("\n") + "\n" + (("\n" + text[end:].lstrip("\n")) if end < len(text) else "")
    if new == text:
        return False
    path.write_text(new, encoding="utf-8", newline="\n")
    return True


PLAN_DRAFT = """---
name: {name}
approved:
  by: null
  at: null
  message: null
---
# {number}: Harness update, {old} to {new}

## Deferrals taken: NONE

## Context

The harness in this project was brought up to a newer commit of the source it
was bootstrapped from, by `python install.py --target . --update`. The tools,
the commit hook and each agent's guard were replaced; gates, rules and
templates the project lacked were added. `rig.config.json`, the constitution,
both logs, the plans, the project's own rules and every recorded strike were
not touched. The list of what changed is in the harness log entry and in
`rig/BOOTSTRAP-RECORD.md`.

## Do-not-repeat lookup

Not applicable to the content: the changed files are the harness's own
machinery, replaced whole from its source.

## Deferrals on the path: NONE

## Forbidden actions

- Do not change product code in this commit: `commit-only-the-work-units-files`
- Do not commit past a failing gate: `never-bypass-a-gate`

## A: Take the update

Already applied to the working tree by the installer. Review it with
`git status` and `git diff --stat`, then commit it on its own.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| L1 | local | {l1} | repo root | `rig verify` | `0 missing` | {l1_evidence} |
| L2 | local | OPEN | repo root | commit the update | every gate prints `ok` | |

## Post-implementation audit

The installer reconciled each shipped file against the project's copy and
kept what the project had changed; those files are listed in the harness log
entry.

## Release runbook: NONE

## Deferred: NONE
"""


def unfinished_update(target: Path, paths: dict) -> str | None:
    """An earlier update that was applied and never committed: running another on top would record it twice."""
    r = subprocess.run(["git", "-C", str(target), "diff", "HEAD", "--", paths["harness_log"]], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    m = re.search(r"^\+- \*\*[\d-]+\*\* ((?:H-\d+: )?Harness updated from \S+ to \S+)", r.stdout, re.M)
    return m.group(1) if m else None


def apply(u: dict, say=print) -> int:
    from rig import config as rig_config, surface as rig_surface

    target, answers, plan = u["plan"].target, u["answers"], u["plan"]
    cfg = rig_config.load(target)[1]
    paths = cfg["paths"]
    pending = unfinished_update(target, paths)
    if pending:
        say(f"update: an earlier update is applied here and not committed ({pending}). Commit it, or discard it "
            "(git checkout -- . and delete its drafted plan), then update again")
        return 1
    for a in u["actions"]:
        if a["do"] in ("add", "replace"):
            inst.write(target, a["rel"], a["src"])
        elif a["do"] == "remove":
            (target / a["rel"]).unlink()
    (target / ".githooks/fast-gates.txt").write_text(u["manifest"], encoding="utf-8", newline="\n")

    surface = json.loads((SOURCE / "core" / "surface.example.json").read_text(encoding="utf-8"))
    for frag in ([SOURCE / "adapters" / x / "surface.fragment.json" for x in answers["agents"]]
                 + [SOURCE / "packs" / x / "surface.fragment.json" for x in answers["packs"]]):
        surface = rig_surface.merge(surface, json.loads(frag.read_text(encoding="utf-8")))
    existing = inst.read_json(target / paths["surface"])
    merged = rig_surface.merge(existing, surface)

    def canon(x):                                          # the order of a list in the surface file carries no meaning
        return {k: canon(v) for k, v in x.items()} if isinstance(x, dict) else sorted(map(str, x)) if isinstance(x, list) else x
    surface_changed = canon(merged) != canon(existing)
    if surface_changed:
        inst.write(target, paths["surface"], json.dumps(merged, indent=2) + "\n")

    for agent in answers["agents"]:                                  # the guard's entries: the source's, plus the project's own
        path = target / inst.GUARD_DIR[agent] / "guard-rules.json"
        mine = inst.read_json(path)
        fresh = json.loads((SOURCE / "adapters" / "claude-code" / "guard-rules.json").read_text(encoding="utf-8"))
        extra = {k: v for k, v in (mine.get("rules") or {}).items() if k not in fresh["rules"]}
        fresh["rules"] = {**fresh["rules"], **extra}
        inst.write(target, f"{inst.GUARD_DIR[agent]}/guard-rules.json", json.dumps(fresh, indent=2, ensure_ascii=False) + "\n")
    if "claude-code" in answers["agents"]:
        path = target / ".claude/settings.json"
        settings = inst.read_json(path)
        ours = json.loads((SOURCE / "adapters" / "claude-code" / "settings.example.json").read_text(encoding="utf-8"))
        settings.setdefault("cleanupPeriodDays", ours["cleanupPeriodDays"])
        groups = settings.setdefault("hooks", {}).setdefault("PreToolUse", [])
        is_ours = lambda g: any("rig_guard.py" in str(h.get("command", "")) for h in g.get("hooks", []))   # noqa: E731
        settings["hooks"]["PreToolUse"] = [g for g in groups if not is_ours(g)] + ours["hooks"]["PreToolUse"]
        inst.write(target, ".claude/settings.json", json.dumps(settings, indent=2) + "\n")
    if inst.guard_dir(answers):
        inst.promote_guarded_rules(target, target / inst.guard_dir(answers) / "guard-rules.json")

    section = inst.instruction_section(cfg, answers["python"])
    for name in sorted({inst.INSTRUCTION_FILE[x] for x in answers["agents"]} or {"AGENTS.md"}):
        _replace_section(target / name, section)

    old, new = (u["from"] or "unrecorded")[:12], (u["to"] or "unversioned")[:12]
    today = inst.utc_today()                              # dates on the record are UTC
    kept = [a["rel"] for a in u["actions"] if a["do"] == "keep"]
    counts = {k: sum(1 for a in u["actions"] if a["do"] == k) for k in ("add", "replace", "remove")}
    from rig import units
    number = units.next_numbers(target, cfg)["next_harness"]          # the harness's own sequence: H-1 was the bootstrap
    plan_rel = f"{paths['plans']}/{units.plan_name(number)}"
    cite = f" plan:{plan_rel}" if cfg["plan"]["enforce"] else ""
    entry = (f"- **{today}** {number}: Harness updated from {old} to {new}\n"
             f"  **Trigger:** [cause:planned{cite}] the harness was brought up to a newer commit of its source: "
             f"{counts['replace']} file(s) replaced, {counts['add']} added, {counts['remove']} removed, "
             f"{len(u['gates'])} gate(s) added"
             + (f" ({', '.join(u['gates'])})" if u["gates"] else "")
             + (f". What the harness's own files may consist of was extended in `{paths['surface']}`" if surface_changed else "")
             + (f". Kept as this project has them: {', '.join(kept)}" if kept else "") + "\n")
    inst.write_log(target / paths["harness_log"], "# Harness log\n\n", entry)

    for module in ("memory", "causal_graph", "registry"):
        code, out = inst.run_tool(target, module, "--write")
        if code:
            say(f"FAILED {module} --write:\n{out}")
            return 1
    code, verify = inst.run_tool(target, "verify")

    record = target / RECORD
    text = record.read_text(encoding="utf-8").rstrip("\n")
    if "## Updates" not in text:
        text += "\n\n## Updates\n"
    record.write_text(text + f"\n- updated: {today} from {old} to {u['to'] or 'unversioned'}\n", encoding="utf-8", newline="\n")

    if cfg["plan"]["enforce"]:
        ok = code == 0
        inst.write(target, plan_rel, PLAN_DRAFT.format(name=Path(plan_rel).stem, old=old, new=new, number=number,
                                                       l1="PASS" if ok else "OPEN",
                                                       l1_evidence=f"installer, {today}: 0 missing" if ok else ""))
    say(render(u))
    say("")
    say(verify)
    say("")
    if code:
        say("verify reports something missing: fix what it names before committing")
        return 1
    say("Updated. Next:")
    steps = ["Look at what changed:  git status  and  git diff --stat"]
    if cfg["plan"]["enforce"]:
        steps.append(f"Plans are required here, and this is a change to code. A plan was drafted at {plan_rel}: present it "
                     f"to the {cfg['owner_role']}, and record their approval in it in their own words")
    steps += [f"Commit it on its own, as a harness change:  git add -A  then  git commit -m \"{number}: Update the harness\"",
              "Tell the person to start a new agent session NOW, before any more work. The rig's servers in this "
              "session are still running the code from before the update: they will report themselves broken "
              "(SERVER CODE OUTDATED) and refuse to answer until the session, or each server, is restarted"]
    if kept:
        steps.append("Files kept as this project has them are listed above. Compare each with the source if you want "
                     "the newer text; your strikes and your wording were not overwritten")
    for i, s in enumerate(steps, 1):
        say(f"  {i}. {s}")
    return 0


def main(target: Path, dry_run: bool, say=print) -> int:
    try:
        u = plan_update(target)
    except (inst.InstallError, OSError, json.JSONDecodeError) as e:
        say(f"update: {e}")
        return 1
    if dry_run:
        say(render(u))
        say("\nDry run: nothing was written.")
        return 0
    return apply(u, say)
