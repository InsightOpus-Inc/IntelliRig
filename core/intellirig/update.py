# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Bring a project's harness up to the running IntelliRig, without touching what the project decided.

    rig update --dry-run                 # what would change
    rig update                           # change it
    rig update --to 0.12.0               # the same, saying which version is meant (it must be the one running)
    rig update --add-pack supply-chain   # switch on a pack the package holds: configuration, no code
    rig update --source <clone>          # where to read the files a project was set up from, when it is not here

Install the new version first (the project's dev requirements, with the
requirement raised, or `uv tool install intellirig==<version>`), then run
this. It changes only the project's data:

  requirement  `requires` in rig.config.json and the requirement line in the
               project's manifest name the running version.
  added        gates, rules and templates this version has and the project
               lacks. The project's own gate lines, and any gate it switched
               off, stay as they are.
  reconciled   a shipped rule or template that both sides have. If the project
               never changed it (its hash is the one in rig/records/shipped.json,
               or its text is the one at the commit it was set up from), it
               takes the new text. If the project changed it, it is kept and
               listed.
  refreshed    the declared surface, the agents' hook settings, the guard's
               entries (the project's own are kept), the harness section of the
               instruction file.
  never        the constitution, both logs, the plans, the project's own rules,
               every recorded strike, and every other key of rig.config.json.

A project set up before IntelliRig was a package holds copies of its code:
`rig/tools/`, the hook scripts in `.githooks/`, the guard scripts under
`.claude/hooks/`, `.codex/hooks/` and `.cursor/hooks/`. The update removes
them, after checking each is exactly as it was shipped, from the commit named
in `rig/BOOTSTRAP-RECORD.md`. If any was changed in the project, or cannot be
checked, nothing is changed and the files are listed. Then it runs `rig join`,
which writes this clone's git hooks.

The update is recorded: an entry in the harness log, and a line in the
bootstrap record. It is a harness change, committed on its own. Where plans
are required it needs one, and a draft is written for the owner to approve.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__, config, init as inst, shipped

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["on-demand"],
    "reads": ["config", "shipped"], "writes": ["config", "rules", "surface", "harness-log", "shipped"],
    "summary": "brings a project's harness up to the running package; moves an old copied-code project to the package",
}

SOURCE = inst.SOURCE
RECONCILED = inst.RECONCILED
RECORD = "rig/BOOTSTRAP-RECORD.md"
AGENT_HOOK_DIRS = (".claude/hooks", ".codex/hooks", ".cursor/hooks")
# Where each file an older install copied came from, in the IntelliRig repository at that commit.
LEGACY = (("rig/tools/rig/", "core/rig/"), ("rig/tools/intellirig/", "core/intellirig/"),
          ("rig/tools/rig_supply_chain/", "packs/supply-chain/rig_supply_chain/"),
          ("rig/tools/LICENSE", "LICENSE"), ("rig/tools/NOTICE", "NOTICE"),
          (".githooks/pre-commit", "core/hooks/pre-commit"), (".githooks/commit-msg", "core/hooks/commit-msg"))
GUARD_SOURCES = {"rig_guard.py": "adapters/claude-code/rig_guard.py", "guard_lint.py": "adapters/claude-code/guard_lint.py",
                 "transcripts.py": "adapters/claude-code/transcripts.py", "codex_guard.py": "adapters/codex/codex_guard.py",
                 "cursor_guard.py": "adapters/cursor/cursor_guard.py"}
LOCAL_LITTER = {"__pycache__", ".trace"}


class UpdateError(Exception):
    pass


def _norm(text: str | None) -> str | None:
    return None if text is None else text.replace("\r\n", "\n")


def _sha(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def recorded(target: Path) -> tuple[dict, str | None, str | None]:
    """(the answers the project was set up with, the source commit, the package version it is at)."""
    path = target / RECORD
    if not path.is_file():
        raise UpdateError(f"{RECORD} is missing: this does not look like a project set up by rig init. "
                          "See Updating in BOOTSTRAP.md for doing it by hand")
    text = path.read_text(encoding="utf-8")
    m = re.search(r"## Answers\s+```json\n(.*?)\n```", text, re.S)
    if not m:
        raise UpdateError(f"{RECORD} holds no recorded answers")
    answers = json.loads(m.group(1))
    commits = re.findall(r"^- (?:source: intellirig (?:[\w.+-]+ )?@ |updated: .*? to (?:intellirig [\w.+-]+ @ )?)"
                         r"([0-9a-f]{7,40})\b", text, re.M)
    versions = re.findall(r"^- (?:source|updated: .*? to) intellirig ([0-9][\w.+-]*)", text, re.M)
    return answers, (commits[-1] if commits else None), (versions[-1] if versions else None)


def source_clone(given: str | None) -> Path | None:
    """A clone of the IntelliRig repository to read old shipped files from: given, or this one."""
    if given:
        return Path(given).resolve()
    return shipped.CLONE if shipped.from_clone() else None


def resolvable(clone: Path | None, commit: str | None) -> bool:
    return bool(clone and commit) and subprocess.run(
        ["git", "-C", str(clone), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True,
        stdin=subprocess.DEVNULL).returncode == 0


def old_text(clone: Path | None, commit: str | None, rel: str) -> str | None:
    """A file of the IntelliRig repository as it was at a commit, or None when that cannot be known."""
    if not clone or not commit:
        return None
    r = subprocess.run(["git", "-C", str(clone), "show", f"{commit}:{rel}"], capture_output=True, text=True,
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
    """(add | same | replace | keep, why) for one shipped rule or template."""
    current, new, old = _norm(current), _norm(new), _norm(old)
    if current is None:
        return "add", "new in this version"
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
    if old is not None and current == old:
        return "replace", "unchanged here since it was installed"
    return "keep", ("changed in this project" if old is not None else
                    "differs from this version, and what it was when installed cannot be determined")


# ------------------------------------------------------------- the gates manifest

def modern_line(line: str) -> str:
    """A gates-manifest line written for copied code, as the package runs it."""
    line = re.sub(r"-m rig_supply_chain\.", "-m intellirig.packs.supply_chain.", line)
    line = re.sub(r"-m rig\.", "-m intellirig.", line)
    return re.sub(r"python3? \.(?:claude|codex|cursor)/hooks/guard_lint\.py", "python -m intellirig.guard lint", line)


def merge_manifest(current: str, wanted: str) -> tuple[str, list[str]]:
    """The project's gates file with the version's missing gates added. Nothing of the project's is removed or
    reordered, and a gate it switched off stays off. A line for copied code is rewritten for the package."""
    def command(line: str) -> str | None:
        s = line.strip()
        if s.startswith("# off:"):
            return s[6:].split("#", 1)[0].strip()
        return None if not s or s.startswith("#") else s.split("#", 1)[0].strip()

    current = "".join(modern_line(ln) + "\n" for ln in current.splitlines())
    seen: set = set()
    kept = []
    for ln in current.splitlines():                       # three agents' lint lines become one
        cmd = command(ln)
        if cmd and cmd in seen:
            continue
        seen.add(cmd)
        kept.append(ln)
    have = {command(ln) for ln in kept} - {None}
    lines, added, pending = kept, [], []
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


# --------------------------------------------------------------- the old layout

def legacy_files(target: Path) -> list[str]:
    """Every file an older install copied as code into the project's tree."""
    out = []
    tools = target / "rig" / "tools"
    if tools.is_dir():
        out += [p.relative_to(target).as_posix() for p in tools.rglob("*") if p.is_file()]
    out += [f".githooks/{n}" for n in ("pre-commit", "commit-msg") if (target / ".githooks" / n).is_file()]
    for d in AGENT_HOOK_DIRS:
        if (target / d).is_dir():
            out += [p.relative_to(target).as_posix() for p in (target / d).rglob("*") if p.is_file()]
    return sorted(out)


def legacy_source(rel: str) -> str | None:
    """Where an old copied file came from in the IntelliRig repository, or None when it was not IntelliRig's."""
    for here, there in LEGACY:
        if rel == here or (here.endswith("/") and rel.startswith(here)):
            return there + rel[len(here):] if here.endswith("/") else there
    for d in AGENT_HOOK_DIRS:
        if rel.startswith(d + "/") and rel.count("/") == d.count("/") + 1:
            return GUARD_SOURCES.get(rel.rsplit("/", 1)[1])
    return None


def _litter(rel: str) -> bool:
    return any(part in LOCAL_LITTER or part.endswith(".pyc") for part in rel.split("/"))


def check_legacy(target: Path, clone: Path | None, commit: str | None) -> tuple[list[str], list[str], list[str]]:
    """(files to remove, guard registries to fold into rig/guard-rules.json, problems that stop the update)."""
    remove, registries, problems = [], [], []
    can = resolvable(clone, commit)
    for rel in legacy_files(target):
        if _litter(rel):
            remove.append(rel)
            continue
        if rel.endswith("/guard-rules.json") and rel.startswith(AGENT_HOOK_DIRS):
            registries.append(rel)
            remove.append(rel)
            continue
        src = legacy_source(rel)
        if src is None:
            problems.append(f"{rel}: not a file IntelliRig shipped. Move it out of that folder first")
            continue
        if not can:
            problems.append(f"{rel}: cannot be checked against what was shipped"
                            + ("" if commit else " (the bootstrap record names no source commit)"))
            continue
        was = old_text(clone, commit, src)
        now = (target / rel).read_text(encoding="utf-8", errors="replace")
        if was is None:
            problems.append(f"{rel}: {src} is not in the commit {commit[:12]} it was set up from")
        elif _norm(was) != _norm(now):
            problems.append(f"{rel}: changed in this project since it was shipped")
        else:
            remove.append(rel)
    if problems and not can:
        problems.append("Point the update at a clone of the IntelliRig repository that holds the commit "
                        f"{commit[:12] if commit else 'it was set up from'}:  rig update --source <path to the clone>")
    return remove, registries, problems


def guard_registry(target: Path, registries: list[str]) -> str:
    """rig/guard-rules.json: this version's entries, plus every entry the project added to any of its copies."""
    fresh = json.loads(shipped.path("adapters/claude-code/guard-rules.json").read_text(encoding="utf-8"))
    extra: dict = {}
    for rel in [inst.GUARD_RULES, *registries]:
        mine = inst.read_json(target / rel) if (target / rel).is_file() else {}
        extra.update({k: v for k, v in (mine.get("rules") or {}).items() if k not in fresh["rules"]})
    fresh["rules"] = {**fresh["rules"], **extra}
    return json.dumps(fresh, indent=2, ensure_ascii=False) + "\n"


def migrate_surface(surface: dict) -> dict:
    """An old surface without what declared copied code: the hook scripts, the agents' hook folders and commands."""
    out = json.loads(json.dumps(surface))
    out.pop("git_hooks_path", None)
    dirs = out.get("directories") or {}
    if ".githooks" in dirs:
        dirs[".githooks"] = [n for n in dirs[".githooks"] if n not in ("pre-commit", "commit-msg")]
    for d in AGENT_HOOK_DIRS:
        dirs.pop(d, None)
        top = d.split("/")[0]
        if top in dirs:
            dirs[top] = [n for n in dirs[top] if n != "hooks"]
    for rules in (out.get("settings_files") or {}).values():
        if isinstance(rules, dict) and "allowed_commands" in rules:
            rules["allowed_commands"] = [c for c in rules["allowed_commands"] if "_guard.py" not in str(c)]
    return out


def migrate_config(cfg: dict, answers: dict) -> dict:
    """rig.config.json with the keys that located copied code pointed at the package, and the requirement raised.
    Every other key is the project's and is kept."""
    out = json.loads(json.dumps(cfg))
    reqs = out.get("requires", [])
    reqs = [reqs] if isinstance(reqs, str) else list(reqs or [])
    from . import requirement
    reqs = [r for r in reqs if not requirement.is_package_requirement(r)]
    for r in reqs:
        if isinstance(r, dict) and isinstance(r.get("check"), str):
            r["check"] = modern_line(r["check"])
    out["requires"] = [inst.requirement(), *reqs]
    reg = out.get("registry")
    if isinstance(reg, dict):
        for key in ("scope", "tools_dir"):
            reg.pop(key, None)
        if str(reg.get("guard_rules", "")).startswith(AGENT_HOOK_DIRS):
            reg.pop("guard_rules")
        if not reg:
            out.pop("registry")
    servers = out.get("mcp_servers")
    if isinstance(servers, dict):
        fresh = inst.mcp_servers()
        for name, srv in servers.items():
            args = " ".join(map(str, (srv or {}).get("args", [])))
            if name in fresh and re.search(r"rig/tools/|-m rig\.", args):
                servers[name] = {**srv, "command": fresh[name]["command"], "args": fresh[name]["args"]}
    packs = sorted(set(out.get("packs") or []) | set(answers["packs"]))
    if packs:
        out["packs"] = packs
    return out


# ---------------------------------------------------------------------- the plan

def plan_update(target: Path, clone_arg: str | None = None, add_pack: str | None = None) -> dict:
    """Everything the update would do, decided without writing."""
    answers, commit, version = recorded(target)
    # The sweep method is the project's standing choice, and may have been made after the install.
    try:
        chosen = json.loads((target / "rig/supply-chain.json").read_text(encoding="utf-8")).get("sweep", {}).get("method")
    except (OSError, ValueError):
        chosen = None
    if chosen:
        answers["dependency_scan"] = chosen
    answers.pop("python", None)
    answers = inst.load_answers_dict({**answers})
    if add_pack:
        if add_pack not in inst.PACKS:
            raise UpdateError(f"no pack named {add_pack!r} in this package; known: {', '.join(inst.PACKS)}")
        answers["packs"] = sorted(set(answers["packs"]) | {add_pack})
    plan = inst.Plan(target, answers, updating=True)
    guard = json.loads(shipped.path("adapters/claude-code/guard-rules.json").read_text(encoding="utf-8"))["rules"] \
        if answers["agents"] else {}
    clone = source_clone(clone_arg)
    can = resolvable(clone, commit)
    hashes = (inst.read_json(target / inst.SHIPPED_RECORD).get("files") or {}) if (target / inst.SHIPPED_RECORD).is_file() else {}
    actions = []
    for rel, src in plan.files:
        if not rel.startswith(RECONCILED) or rel.endswith(".gitkeep"):
            continue
        new = src.read_text(encoding="utf-8") if isinstance(src, Path) else src
        cur = (target / rel).read_text(encoding="utf-8") if (target / rel).is_file() else None
        if cur is not None and hashes.get(rel) == _sha(cur):
            old = cur                                     # as IntelliRig wrote it: never changed here
        else:
            old = old_text(clone if can else None, commit, src.resolve().relative_to(SOURCE).as_posix()) \
                if isinstance(src, Path) else None
        block = ""
        cur, block = split_class(cur)
        verdict, why = decide(rel, cur, new, old, guard)
        if verdict != "same":
            actions.append({"rel": rel, "do": verdict, "why": why, "src": with_class(new, block) if block else src})
    remove, registries, problems = check_legacy(target, clone, commit)
    manifest_path = target / ".githooks/fast-gates.txt"
    merged, gates = merge_manifest(manifest_path.read_text(encoding="utf-8") if manifest_path.is_file() else "",
                                   inst.manifest_lines(answers))
    return {"answers": answers, "plan": plan, "from": commit, "from_version": version, "to": __version__,
            "resolvable": can, "actions": actions, "remove": remove, "registries": registries, "problems": problems,
            "manifest": merged, "gates": gates, "guard": guard, "overlaps": overlaps(target, actions),
            "add_pack": add_pack}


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
    from . import rules as rig_rules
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


def _from(u: dict) -> str:
    if u["from_version"]:
        return f"intellirig {u['from_version']}"
    return u["from"][:12] if u["from"] else "an unrecorded commit"


def render(u: dict) -> str:
    by = {k: [a for a in u["actions"] if a["do"] == k] for k in ("add", "replace", "keep")}

    def group(rows):
        out: dict[str, int] = {}
        for a in rows:
            key = "/".join(a["rel"].split("/")[:3]) if a["rel"].startswith(("rig/", "docs/")) else a["rel"].rsplit("/", 1)[0]
            out[key] = out.get(key, 0) + 1
        return [f"  {k}  ({n})" for k, n in sorted(out.items())]

    out = [f"update: {_from(u)} -> intellirig {u['to']}",
           f"agents: {', '.join(u['answers']['agents']) or 'none'}; packs: {', '.join(u['answers']['packs']) or 'none'}"
           + (f" (switching on {u['add_pack']})" if u["add_pack"] else "")]
    if u["problems"]:
        out += ["", "STOPPED: this project holds copies of IntelliRig's code from before it was a package, and these "
                "cannot be removed safely. Nothing will be changed:"] + [f"  {p}" for p in u["problems"]]
        return "\n".join(out)
    if u["remove"]:
        out += ["", f"removed: the copied code of an older install, each file checked against what was shipped "
                f"({len(u['remove'])}):"] + group([{"rel": r} for r in u["remove"]])
        out += ["  then: rig join writes this clone's git hooks; core.hooksPath stops pointing at .githooks"]
    out += ["", f"rules and templates updated ({len(by['replace'])}):"] + group(by["replace"])
    out += ["", f"added ({len(by['add'])}):"] + [f"  {a['rel']}" for a in by["add"]]
    out += ["", f"gates added ({len(u['gates'])}):"] + [f"  {g}" for g in u["gates"]]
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
    out += ["", f"the requirement: {inst.requirement()}, in rig.config.json's requires and the project's manifest",
            "never touched: rig/constitution.md, both logs, the plans, rig/rules/local, recorded strikes, and every "
            "rig.config.json key but requires, packs and those that located copied code",
            "also refreshed: the declared surface, each agent's hook settings, the guard's entries, the harness section "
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


def _replace_setup(path: Path, block: str) -> None:
    """The Development setup section: replaced when present, added when not."""
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    if inst.SETUP_MARK not in text:
        path.write_text((text.rstrip("\n") + "\n\n" if text.strip() else "") + block, encoding="utf-8", newline="\n")
        return
    start = text.index(inst.SETUP_MARK)
    after = text[start + len(inst.SETUP_MARK):]
    first = after.find("\n## ")
    nxt = re.search(r"\n(?:## |<!-- )", after[first + 4:]) if first >= 0 else None
    end = start + len(inst.SETUP_MARK) + first + 4 + nxt.start() if nxt else len(text)
    path.write_text(text[:start] + block.rstrip("\n") + "\n" + (("\n" + text[end:].lstrip("\n")) if end < len(text) else ""),
                    encoding="utf-8", newline="\n")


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

The harness in this project was brought up to {new} by `rig update`. Its
requirement, gates, guard entries, agents' hook settings and shipped rules and
templates were brought up to that version; files the project had changed were
kept. The constitution, both logs, the plans, the project's own rules and
every recorded strike were not touched. The list of what changed is in the
harness log entry and in `rig/BOOTSTRAP-RECORD.md`.

## Do-not-repeat lookup

Not applicable to the content: the changed files are the harness's own data,
reconciled with the version it came from.

## Deferrals on the path: NONE

## Forbidden actions

- Do not change product code in this commit: `commit-only-the-work-units-files`
- Do not commit past a failing gate: `never-bypass-a-gate`

## A: Take the update

Already applied to the working tree by `rig update`. Review it with
`git status` and `git diff --stat`, then commit it on its own.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| L1 | local | {l1} | repo root | `rig verify` | `0 missing` | {l1_evidence} |
| L2 | local | OPEN | repo root | commit the update | every gate prints `ok` | |

## Post-implementation audit

`rig update` reconciled each shipped file against the project's copy and kept
what the project had changed; those files are listed in the harness log entry.

## Release runbook: NONE

## Deferred: NONE
"""


def unfinished_update(target: Path, paths: dict) -> str | None:
    """An earlier update that was applied and never committed: running another on top would record it twice."""
    r = subprocess.run(["git", "-C", str(target), "diff", "HEAD", "--", paths["harness_log"]], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    m = re.search(r"^\+- \*\*[\d-]+\*\* ((?:H-\d+: )?Harness updated from .+? to \S+)", r.stdout, re.M)
    return m.group(1) if m else None


def _remove(target: Path, rels: list[str]) -> None:
    for rel in rels:
        p = target / rel
        if p.is_file():
            p.unlink()
    for d in ("rig/tools", *AGENT_HOOK_DIRS):                # folders the copied code leaves empty
        p = target / d
        if p.is_dir():
            for sub in sorted((x for x in p.rglob("*") if x.is_dir()), key=lambda x: -len(x.parts)):
                if sub.name == "__pycache__":
                    shutil.rmtree(sub, ignore_errors=True)
                elif not any(sub.iterdir()):
                    sub.rmdir()
            if not any(p.iterdir()):
                p.rmdir()


def _rewrite_answers(target: Path, answers: dict) -> None:
    record = target / RECORD
    text = record.read_text(encoding="utf-8")
    new = re.sub(r"(## Answers\s+```json\n)(.*?)(\n```)", lambda m: m.group(1) + json.dumps(answers, indent=2) + m.group(3),
                 text, count=1, flags=re.S)
    record.write_text(new, encoding="utf-8", newline="\n")


def apply(u: dict, say=print) -> int:
    from . import config as rig_config, surface as rig_surface

    target, answers, plan = u["plan"].target, u["answers"], u["plan"]
    if u["problems"]:
        say(render(u))
        return 1
    raw = json.loads((target / "rig.config.json").read_text(encoding="utf-8"))
    cfg = rig_config._merge(rig_config.DEFAULTS, raw)
    paths = cfg["paths"]
    pending = unfinished_update(target, paths)
    if pending:
        say(f"update: an earlier update is applied here and not committed ({pending}). Commit it, or discard it "
            "(git checkout -- . and delete its drafted plan), then update again")
        return 1
    for a in u["actions"]:
        if a["do"] in ("add", "replace"):
            inst.write(target, a["rel"], a["src"])
    if answers["agents"] or (target / inst.GUARD_RULES).is_file() or u["registries"]:
        inst.write(target, inst.GUARD_RULES, guard_registry(target, u["registries"]))
    _remove(target, u["remove"])
    inst.write(target, ".githooks/fast-gates.txt", u["manifest"])
    new_raw = migrate_config(raw, answers)
    if "supply-chain" in answers["packs"]:
        sep = new_raw.setdefault("separation", {})
        sep["harness"] = sorted(set(sep.get("harness") or []) | {"rig/supply-chain.json", "rig/scanner-pins.json",
                                                                 "rig/unpackaged-components.json"})
        if not (target / "rig/supply-chain.json").is_file():
            inst.write(target, "rig/supply-chain.json", inst.sweep_settings(answers))
    if new_raw != raw:
        inst.write(target, "rig.config.json", json.dumps(new_raw, indent=2) + "\n")
    cfg = rig_config._merge(rig_config.DEFAULTS, new_raw)

    existing = inst.read_json(target / paths["surface"])
    merged = rig_surface.merge(migrate_surface(existing), inst.surface_for(answers))

    def canon(x):                                          # the order of a list in the surface file carries no meaning
        return {k: canon(v) for k, v in x.items()} if isinstance(x, dict) else sorted(map(str, x)) if isinstance(x, list) else x
    surface_changed = canon(merged) != canon(existing)
    if surface_changed:
        inst.write(target, paths["surface"], json.dumps(merged, indent=2) + "\n")

    if "claude-code" in answers["agents"]:
        inst.merge_claude_settings(target)
    for agent, rel in (("codex", ".codex/hooks.json"), ("cursor", ".cursor/hooks.json")):
        if agent in answers["agents"]:
            inst.write(target, rel, shipped.path(f"adapters/{agent}/hooks.example.json").read_text(encoding="utf-8"))
    if answers["agents"]:
        inst.promote_guarded_rules(target, target / inst.GUARD_RULES)

    section = inst.instruction_section(cfg, find_links=answers["find_links"])
    how = inst.resolved_how(target, answers)
    for name in sorted({inst.INSTRUCTION_FILE[x] for x in answers["agents"]} or {"AGENTS.md"}):
        _replace_section(target / name, section)
        if how != "readme":
            _replace_setup(target / name, inst.setup_block(how, answers["find_links"]))
    if how == "readme":                    # the section is replaced when present, added when not; the rest is kept
        rel = "CONTRIBUTING.md" if (target / "CONTRIBUTING.md").is_file() else "README.md"
        _replace_setup(target / rel, inst.setup_block("readme", answers["find_links"]))
    else:
        for rel, text in inst.requirement_edits(target, answers["requirement"], answers["find_links"]):
            inst.write_keeping_endings(target, rel, text)

    old, new = _from(u), f"intellirig {u['to']}"
    today = inst.utc_today()                              # dates on the record are UTC
    kept = [a["rel"] for a in u["actions"] if a["do"] == "keep"]
    counts = {k: sum(1 for a in u["actions"] if a["do"] == k) for k in ("add", "replace")}
    from . import units
    number = units.next_numbers(target, cfg)["next_harness"]          # the harness's own sequence: H-1 was the bootstrap
    plan_rel = f"{paths['plans']}/{units.plan_name(number)}"
    cite = f" plan:{plan_rel}" if cfg["plan"]["enforce"] else ""
    entry = (f"- **{today}** {number}: Harness updated from {old} to {new}\n"
             f"  **Trigger:** [cause:planned{cite}] the harness was brought up to {new}, a development requirement "
             f"of this project: {counts['replace']} rule(s) and template(s) updated, {counts['add']} added, "
             f"{len(u['gates'])} gate(s) added"
             + (f" ({', '.join(u['gates'])})" if u["gates"] else "")
             + (f"; the pack {u['add_pack']} switched on" if u["add_pack"] else "")
             + (f"; {len(u['remove'])} file(s) of copied code removed, the harness now runs from the installed package"
                if u["remove"] else "")
             + (f"; the session guard's entries are in `{inst.GUARD_RULES}`" if (target / inst.GUARD_RULES).is_file() else "")
             + (f". What the harness's own files may consist of changed in `{paths['surface']}`" if surface_changed else "")
             + (f". Kept as this project has them: {', '.join(kept)}" if kept else "") + "\n")
    inst.write_log(target / paths["harness_log"], "# Harness log\n\n", entry)

    if u["add_pack"]:
        _rewrite_answers(target, {**answers})
    for module in ("memory", "causal_graph", "registry"):
        code, out = inst.run_tool(target, module, "--write")
        if code:
            say(f"FAILED {module} --write:\n{out}")
            return 1
    # Recorded: every shipped file that now holds this version's text (added, replaced, or already the same).
    # A kept file is not: its text is the project's, and recording it would let the next update overwrite it.
    kept = {a["rel"] for a in u["actions"] if a["do"] == "keep"}
    inst.record_shipped(target, [rel for rel, _ in u["plan"].files if rel.startswith(RECONCILED)
                                 and not rel.endswith(".gitkeep") and rel not in kept])
    code, joined = inst.run_tool(target, "join")
    code, verify = inst.run_tool(target, "verify")

    record = target / RECORD
    text = record.read_text(encoding="utf-8").rstrip("\n")
    if "## Updates" not in text:
        text += "\n\n## Updates\n"
    record.write_text(text + f"\n- updated: {today} from {old} to {inst.source_label()}\n", encoding="utf-8", newline="\n")

    if cfg["plan"]["enforce"]:
        ok = code == 0
        inst.write(target, plan_rel, PLAN_DRAFT.format(name=Path(plan_rel).stem, old=old, new=new, number=number,
                                                       l1="PASS" if ok else "OPEN",
                                                       l1_evidence=f"rig update, {today}: 0 missing" if ok else ""))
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
    steps = ["Look at what changed:  git status  and  git diff --stat"]
    if cfg["plan"]["enforce"]:
        steps.append(f"Plans are required here, and this is a change to the harness. A plan was drafted at {plan_rel}: "
                     f"present it to the {cfg['owner_role']}, and record their approval in it in their own words")
    steps += [f"Commit it on its own, as a harness change:  git add -A  then  git commit -m \"{number}: Update the harness\"",
              f"Tell each teammate: install the development requirements again (they now name {inst.requirement()}), "
              "then run  rig join",
              "Tell the person to start a new agent session NOW, before any more work. The rig's servers in this "
              "session are still running the code from before the update: they will report themselves broken "
              "(SERVER CODE OUTDATED) and refuse to answer until the session, or each server, is restarted"]
    if kept:
        steps.append("Files kept as this project has them are listed above. Compare each with the shipped one if you want "
                     "the newer text; your strikes and your wording were not overwritten")
    for i, s in enumerate(steps, 1):
        say(f"  {i}. {s}")
    return 0


def main(argv: list[str] | None = None, say=print) -> int:
    ap = argparse.ArgumentParser(prog="rig update", description=__doc__.splitlines()[0])
    ap.add_argument("--target", help="the project (default: the one the current folder is in)")
    ap.add_argument("--dry-run", action="store_true", help="print what would change and write nothing")
    ap.add_argument("--to", help="the version meant; it must be the one running")
    ap.add_argument("--add-pack", help="switch on a pack this package holds")
    ap.add_argument("--source", help="a clone of the IntelliRig repository holding the commit the project was set up from")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    if a.target:
        target = Path(a.target).resolve()
    else:                                       # found upward from here, as every other tool finds its project
        try:
            target = config.find_root()
        except config.ConfigError:
            target = Path.cwd().resolve()
    if a.to and a.to.lstrip("=v") != __version__:
        say(f"update: IntelliRig {__version__} is running, not {a.to}. Install it first "
            f"(pip install \"intellirig=={a.to.lstrip('=v')}\", or raise the project's requirement and install the dev "
            "requirements), then run rig update again")
        return 1
    try:
        u = plan_update(target, a.source, a.add_pack)
    except (UpdateError, inst.InstallError, OSError, json.JSONDecodeError) as e:
        say(f"update: {e}")
        return 1
    if a.dry_run or u["problems"]:
        say(render(u))
        if not u["problems"]:
            say("\nDry run: nothing was written.")
        return 1 if u["problems"] else 0
    return apply(u, say)


if __name__ == "__main__":
    sys.exit(main())
