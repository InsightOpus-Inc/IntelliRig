# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The one reader of rule files.

A rule is one markdown file: YAML frontmatter (the typed metadata a tool reads)
and a prose body (what the agent reasons over). The metadata may sit at the top
level of the frontmatter or under a `metadata:` key, so a corpus written for an
agent runtime that owns the top-level keys loads unchanged.

A file whose frontmatter does not parse is an ERROR, never a skipped file: a
reader that drops what it cannot parse stays green while rules go missing.
"""
from __future__ import annotations

import copy
import datetime
import re
import subprocess
from pathlib import Path
from typing import NamedTuple

import yaml

RIG = {
    "scope": "harness", "block": "memory", "role": "library", "reads": ["rules"],
    "summary": "the one reader of rule files: frontmatter to typed metadata",
}

TRANSFER = ("practice", "craft", "ecosystem", "codebase")
ORIGIN = ("induced", "ruled", "adopted", "contained")
ENFORCEMENT_KINDS = ("prose", "gate", "hook", "oracle", "test")
RELATION_KINDS = ("sibling", "supersedes", "specializes", "see-also")


class RuleError(Exception):
    pass


def parse(text: str, name: str = "<rule>") -> tuple[dict, str]:
    """(metadata, body) of one rule file."""
    if not text.startswith("---"):
        raise RuleError(f"{name}: no frontmatter")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise RuleError(f"{name}: frontmatter is not closed")
    try:
        front = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as e:
        raise RuleError(f"{name}: frontmatter is not valid YAML: {e}") from e
    if not isinstance(front, dict):
        raise RuleError(f"{name}: frontmatter must be a mapping")
    nested = front.get("metadata")
    meta = {**front, **nested} if isinstance(nested, dict) else dict(front)
    meta.pop("metadata", None)
    return meta, parts[2].lstrip("\n")


ROLE_NAME = re.compile(r"^[a-z][a-z-]*$")


def roles_problems(slug: str, roles, declared=None) -> list[str]:
    """The optional `roles: [name, ...]`: the roles a rule concerns (H-25, decision 3). With `declared`, the
    project's declared roles, a role it does not declare is refused."""
    if roles is None:
        return []
    if not isinstance(roles, list) or not all(isinstance(r, str) and ROLE_NAME.match(r) for r in roles):
        return [f"{slug}: roles is a list of role names (lower-case letters and hyphens)"]
    if declared is None:
        return []
    return [f"{slug}: names the role {r!r}, which rig.config.json does not declare (roles)"
            for r in roles if r not in declared]


def check(slug: str, meta: dict, declared=None) -> list[str]:
    """Problems with one rule's metadata. Empty = well formed. `declared`: the project's roles, when known."""
    out = roles_problems(slug, meta.get("roles"), declared)
    if not str(meta.get("description") or "").strip():
        out.append(f"{slug}: no description (the one line that decides whether the rule is recalled)")
    if meta.get("transfer") not in TRANSFER:
        out.append(f"{slug}: transfer must be one of {', '.join(TRANSFER)}")
    if meta.get("origin") not in ORIGIN:
        out.append(f"{slug}: origin must be one of {', '.join(ORIGIN)}")
    if meta.get("origin") == "adopted":
        if meta.get("transfer") not in ("practice", "craft"):
            out.append(f"{slug}: only practice and craft rules can be adopted; nobody outside "
                       "a system holds the evidence for its codebase or ecosystem rules")
        if not str(meta.get("evidence") or "").strip():
            out.append(f"{slug}: an adopted rule records its external evidence")
    enf = meta.get("enforcement")
    if not isinstance(enf, dict) or enf.get("kind") not in ENFORCEMENT_KINDS:
        out.append(f"{slug}: enforcement.kind must be one of {', '.join(ENFORCEMENT_KINDS)}")
    elif not str(enf.get("ref") or "").strip():
        out.append(f"{slug}: enforcement.ref names the check, or says why the rule is prose")
    for rel in meta.get("relates") or []:
        if not isinstance(rel, dict) or not rel.get("to") or rel.get("kind") not in RELATION_KINDS:
            out.append(f"{slug}: a relates item is {{to, kind}} with kind in {', '.join(RELATION_KINDS)}")
    occ = meta.get("occurrences") or []
    if not isinstance(occ, list):
        out.append(f"{slug}: occurrences must be a list of dates")
    else:
        out += date_problems(slug, "occurrences", occ)
    out += refused_problems(slug, meta.get("refused"), occ if isinstance(occ, list) else [])
    out += index_problems(slug, meta.get("index"))
    return out


_DAY = re.compile(r"\d{4}-\d{2}-\d{2}")


def day(item) -> str | None:
    """One strike as `YYYY-MM-DD`, or None when the item is not a date (H-40, decision 5). A YAML date or timestamp
    gives its day; text gives its first ten characters when they are a date. A mapping, a number or other text is
    no date: up to 0.25.6 each reader took the first ten characters of whatever was there."""
    if isinstance(item, datetime.date):                   # a datetime is a date too
        return item.isoformat()[:10]
    if not isinstance(item, str) or not _DAY.fullmatch(item[:10]):
        return None
    try:
        datetime.date.fromisoformat(item[:10])
    except ValueError:                                    # the form of a date and no day of the calendar
        return None
    return item[:10]


def dates(items) -> list[str]:
    """A list's dates as `YYYY-MM-DD` text, in the order listed (H-40, decision 6): the one reader of a rule's
    `occurrences` and `refused`. An item that is not a date is left out, and `check` refuses the rule that holds
    it; a reader may meet such a rule first, in a working tree the check has not seen."""
    return [d for d in (day(x) for x in (items if isinstance(items, list) else [])) if d]


def date_problems(slug: str, field: str, items: list) -> list[str]:
    """One problem per item of `occurrences` or `refused` that is not a date, naming rule, field and item. A long
    item is shown by its start."""
    def shown(x) -> str:
        text = repr(x)
        return text if len(text) <= 80 else text[:77] + "..."
    return [f"{slug}: {field} holds {shown(x)}, which is not a date: each item is the date of one strike, "
            "written YYYY-MM-DD" for x in items if day(x) is None]


def refused_problems(slug: str, refused, occurrences: list) -> list[str]:
    """The optional `refused: [date, ...]` (H-28, decision 30): the strikes the rule's check refused, so nothing
    went wrong. Each is one of the rule's strikes: a date listed here more often than in `occurrences` names a
    strike the rule does not have."""
    if refused is None:
        return []
    if not isinstance(refused, list):
        return [f"{slug}: refused must be a list of dates, each one of the rule's occurrences"]
    left = dates(occurrences)
    out = date_problems(slug, "refused", refused)
    for d in dates(refused):
        if d in left:
            left.remove(d)
        else:
            out.append(f"{slug}: refused names {d}, which is not among the rule's occurrences: a refused strike is "
                       "a strike, listed in both")
    return out


INDEX_HOOK_MAX = 240


def index_problems(slug: str, idx) -> list[str]:
    """The optional `index: {section, order, hook}`: where the rule's one line sits in the memory index (H-16)."""
    if idx is None:
        return []
    if not isinstance(idx, dict) or set(idx) - {"section", "order", "hook"}:
        return [f"{slug}: index is {{section, order, hook}}"]
    out = []
    if not isinstance(idx.get("section"), str) or not idx["section"].strip() or "\n" in idx["section"]:
        out.append(f"{slug}: index.section names the index section, on one line")
    if not isinstance(idx.get("order"), int) or isinstance(idx.get("order"), bool):
        out.append(f"{slug}: index.order is a whole number")
    hook = idx.get("hook")
    if hook is not None and (not isinstance(hook, str) or not hook.strip() or "\n" in hook
                             or len(hook) > INDEX_HOOK_MAX):
        out.append(f"{slug}: index.hook is the rule's key line: one line, at most {INDEX_HOOK_MAX} characters "
                   "(omit it to use the description)")
    return out


# ------------------------------------------------------------------ seeds and overlays (H-12)
#
# Rules come from two kinds of folder. A seed folder holds what a seed source published, never edited by the
# project. The project's own folder (`paths.rules`) holds its own rules and its overlays: an overlay is a file
# with `extends: <source>/<slug>@<version>` that adds the project's data to one seed rule, and only that. The
# reader returns one rule for a seed and its overlay, marked `source: overlay`; the files stay apart.

class Folder(NamedTuple):
    """A folder rules are read from. `kind` is "own" or "seed"; a seed folder names its source and version.
    `path` is relative to `base` (the project root) when there is one: a rule file is then named by its path
    from the root, the same in the working tree, at a commit, and on any machine."""
    path: Path
    kind: str = "own"
    source: str | None = None
    version: str | None = None
    base: Path | None = None
    hidden: frozenset = frozenset()        # seed rules out of force here: declined, or not yet accepted

    @property
    def dir(self) -> Path:
        """Where the folder is on disk."""
        return Path(self.base) / self.path if self.base is not None else Path(self.path)


# What an overlay may set: the project's own data about a seed rule (H-12, decision 4).
OVERLAY_FIELDS = ("extends", "occurrences", "enforcement", "decided", "trigger", "relates", "retired", "index",
                  "roles", "refused")
JOINED = ("trigger", "relates")                     # lists the project adds to
IN_THIS_PROJECT = "## In this project"
_EXTENDS = re.compile(r"^([\w.-]+)/([\w.-]+)@([\w.+-]+)$")


def folders(rules_dirs) -> list[Folder]:
    """One folder or a list of them, each a Folder; a bare path is the project's own folder."""
    items = [rules_dirs] if isinstance(rules_dirs, (str, Path, Folder)) else list(rules_dirs)
    return [d if isinstance(d, Folder) else Folder(Path(d)) for d in items]


def files(rules_dirs) -> list[Path]:
    """Every rule file under one folder or a list of them (`config.rule_folders`), recursively, folder by folder.
    README.md files are documentation, not rules. A folder that is not there holds none."""
    return [p for d in folders(rules_dirs) for p in sorted(d.dir.rglob("*.md")) if p.name.lower() != "readme.md"]


def _as_list(v) -> list:
    return [] if v is None else list(v) if isinstance(v, (list, tuple)) else [v]


def merge(seed: dict, overlay: dict) -> dict:
    """A seed rule's metadata with an overlay's on top. Lists the project adds to are joined; strikes are added
    to the seed's (which a published seed leaves empty); enforcement keys the overlay sets win."""
    out = copy.deepcopy(seed)
    for k, v in overlay.items():
        if k == "extends":
            continue
        if k in ("occurrences", "refused"):         # H-28: the strikes its check refused are added like the strikes
            out[k] = _as_list(out.get(k)) + _as_list(v)
        elif k in JOINED:
            have = _as_list(out.get(k))
            out[k] = have + [x for x in _as_list(v) if x not in have]
        elif k == "enforcement":
            out[k] = {**(out.get(k) or {}), **(v or {})}
        elif k == "decided":
            out["enforcement"] = {**(out.get("enforcement") or {}), "decided": v}
        else:
            out[k] = copy.deepcopy(v)
    return out


class Resolved(NamedTuple):
    rules: dict            # {slug: rule}
    problems: list         # what stops the rules being read as one set
    unreadable: int        # files skipped when reading tolerantly


def resolve(items, tolerant: bool = False, everything: bool = False) -> Resolved:
    """Rules from (where, Folder, text) items.

    A rule is {"meta", "body", "text", "source": own|seed|overlay, "seed": "<source>@<version>" or None,
    "files": [where, ...], "paths": [the files on disk], "seed_meta": the seed's own metadata}. Its `meta` carries `source`, and for a seed rule `seed`, and for an overlaid one
    `overlay` (where the project's file is). A file that does not parse, two rules of one name, a project rule
    that shares a seed rule's name, and an overlay that names no imported seed or sets a field an overlay may not
    are problems. Tolerant (reading history), a file that does not parse is skipped and counted, not a problem.

    A seed rule its folder hides (declined, or not yet accepted), and a rule its overlay or its own file retires,
    is not in force: it is left out, or with `everything` kept and marked `in_force: False`. A hidden seed's
    overlay is kept as history, even once the seed has left, and a project rule may take its name (a detached
    rule)."""
    seeds: dict[str, tuple] = {}
    own: dict[str, tuple] = {}
    overlays: dict[str, tuple] = {}
    problems: list[str] = []
    unreadable = 0
    for where, folder, text in items:
        slug = str(where).replace("\\", "/").rsplit("/", 1)[-1][:-3]
        try:
            meta, body = parse(text, str(where))
        except RuleError as e:
            if tolerant:
                unreadable += 1
            else:
                problems.append(str(e))
            continue
        bucket = seeds if folder.kind == "seed" else overlays if "extends" in meta else own
        if slug in bucket:
            problems.append(f"two rules are named {slug} ({bucket[slug][3]} and {where}); "
                            "a pattern: tag could not tell them apart")
            continue
        bucket[slug] = (meta, body, text, str(where), folder)
    for slug, entry in own.items():
        if slug in seeds and slug in seeds[slug][4].hidden:
            del seeds[slug]                     # detached or declined: the project's own rule has the name
            overlays.pop(slug, None)
        elif slug in seeds:
            problems.append(f"{entry[3]}: a project rule may not share the name of the seed rule {seeds[slug][3]}. "
                            "Adopt the seed, or rename the project's rule")
        elif slug in overlays:
            problems.append(f"two rules are named {slug} ({entry[3]} and {overlays[slug][3]}); "
                            "a pattern: tag could not tell them apart")
    out: dict[str, dict] = {}
    for slug, (meta, body, text, where, folder) in seeds.items():
        ref = f"{folder.source}@{folder.version}"
        out[slug] = {"meta": {**meta, "source": "seed", "seed": ref}, "body": body, "text": text, "source": "seed",
                     "seed": ref, "files": [where], "paths": [_on_disk(folder, where)], "seed_meta": meta}
    for slug, (meta, body, text, where, folder) in own.items():
        if slug not in out:
            out[slug] = {"meta": {**meta, "source": "own"}, "body": body, "text": text, "source": "own", "seed": None,
                         "files": [where], "paths": [_on_disk(folder, where)], "seed_meta": None}
    for slug, (meta, body, text, where, folder) in overlays.items():
        m = _EXTENDS.match(str(meta.get("extends") or "").strip())
        bad = sorted(set(meta) - set(OVERLAY_FIELDS))
        if not m:
            problems.append(f"{where}: extends must read <source>/<slug>@<version>, not {meta.get('extends')!r}")
            continue
        src, name, _ = m.groups()
        if name != slug:
            problems.append(f"{where}: an overlay is named for the seed rule it extends ({name}.md), not {slug}.md")
            continue
        if slug not in seeds and slug in folder.hidden and slug not in out:
            # The overlay of a seed the project declined, which a later version removed: kept as history.
            if everything:
                out[slug] = {"meta": {**meta, "source": "overlay", "overlay": where, "in_force": False}, "body": body,
                             "text": text, "source": "overlay", "seed": None, "files": [where],
                             "paths": [_on_disk(folder, where)], "seed_meta": None}
            continue
        if slug not in seeds or seeds[slug][4].source != src:
            problems.append(f"{where}: extends {meta['extends']}, which is not an imported seed rule")
            continue
        if bad:
            problems.append(f"{where}: an overlay sets only the project's own fields ({', '.join(OVERLAY_FIELDS[1:])}); "
                            f"it sets {', '.join(bad)}. The seed's text stays the seed's")
            continue
        seed = out[slug]
        merged = {**merge({k: v for k, v in seed["meta"].items() if k not in ("source",)}, meta),
                  "source": "overlay", "overlay": where, "extends": meta["extends"]}
        joined = seed["body"].rstrip("\n") + (f"\n\n{IN_THIS_PROJECT}\n\n{body.strip()}\n" if body.strip() else "\n")
        out[slug] = {"meta": merged, "body": joined, "text": seed["text"].rstrip("\n") + f"\n\n<!-- overlay: {where} -->\n" + text,
                     "source": "overlay", "seed": seed["seed"], "files": seed["files"] + [where],
                     "paths": seed["paths"] + [_on_disk(folder, where)], "seed_meta": seed["seed_meta"]}
    for slug, rule in list(out.items()):
        if rule["source"] != "own" and slug not in seeds:
            continue                                # a declined seed's overlay, kept above as history
        # A seed the project declined or has not accepted; a rule its overlay or its own file retires (an adopted
        # seed retires the project rule it replaced, which stays as history).
        hidden = bool(rule["meta"].get("retired")) or (rule["source"] != "own" and slug in seeds[slug][4].hidden)
        if not hidden:
            continue
        if everything:
            rule["meta"]["in_force"] = False
        else:
            del out[slug]
    return Resolved(out, problems, unreadable)


def former_names(rules: dict) -> dict[str, str]:
    """{a former name: the rule's name now}, from each rule's `formerly` list (a rule renamed by
    `rig seeds rename-local`). Rules here are {slug: meta} or {slug: rule}."""
    out = {}
    for slug, r in rules.items():
        meta = r.get("meta", r) if isinstance(r, dict) else {}
        for old in meta.get("formerly") or []:
            if str(old) not in rules:
                out[str(old)] = slug
    return out


def _on_disk(folder: Folder, where: str) -> Path:
    return Path(folder.base) / where if folder.base is not None else Path(where)


def read(rules_dirs) -> list[tuple[str, Folder, str]]:
    """(path, folder, text) for every rule file under the folders, as the working tree has them. The path is
    from the project root when the folder has one."""
    # Bytes, then CRLF to LF: a text-mode read would also turn a lone CR into a line break, and change a hash.
    return [((Path(d.path) / p.relative_to(d.dir)).as_posix(), d, p.read_bytes().decode("utf-8").replace("\r\n", "\n"))
            for d in folders(rules_dirs) for p in sorted(d.dir.rglob("*.md")) if p.name.lower() != "readme.md"]


def read_at(root: Path, rules_dirs, ref: str) -> list[tuple[str, Folder, str]]:
    """(path, folder, text) for every rule file under the folders (relative to root) as committed at `ref`, read
    in one git process. A text that is not UTF-8 is passed on as it decodes, for the reader to refuse."""
    dirs = folders(rules_dirs)
    pathspecs = [Path(d.path).as_posix() for d in dirs]
    r = subprocess.run(["git", "-C", str(root), "ls-tree", "-r", ref, "--", *pathspecs], capture_output=True,
                       stdin=subprocess.DEVNULL)
    wanted = []                                     # (blob, path, folder)
    for line in r.stdout.decode("utf-8", "replace").splitlines():
        head, _, path = line.partition("\t")
        name = path.rsplit("/", 1)[-1]
        if not name.endswith(".md") or name.lower() == "readme.md":
            continue
        # The deepest folder that holds the file says what it is, so a seed folder inside the own one is a seed.
        owner = max((d for d, spec in zip(dirs, pathspecs) if path.startswith(spec.rstrip("/") + "/")),
                    key=lambda d: len(Path(d.path).as_posix()), default=None)
        if owner is not None:
            wanted.append((head.split()[2], path, owner))
    if not wanted:
        return []
    r = subprocess.run(["git", "-C", str(root), "cat-file", "--batch"], capture_output=True,
                       input=("\n".join(b for b, _, _ in wanted) + "\n").encode())
    out, data, i = [], r.stdout, 0
    for _, path, owner in wanted:
        nl = data.index(b"\n", i)
        size = int(data[i:nl].decode().split()[2])
        body = data[nl + 1: nl + 1 + size]
        i = nl + 2 + size
        out.append((path, owner, body.decode("utf-8", "replace").replace("\r\n", "\n")))
    return out


def load(rules_dirs, everything: bool = False) -> dict[str, dict]:
    """{slug: rule} (see `resolve`) for every rule in force under one folder or a list of them; with
    `everything`, the seed rules out of force too, marked. Any problem is an error naming the files, because a
    reader that drops what it cannot place stays green while rules go missing."""
    out, problems, _ = resolve(read(rules_dirs), everything=everything)
    if problems:
        raise RuleError("; ".join(problems))
    return out


def load_all(rules_dirs, everything: bool = False) -> dict[str, dict]:
    """{slug: metadata} for every rule in force under one folder or a list of them (with `everything`, every
    rule): a seed rule with its overlay's data on top, marked by `source` (own, seed or overlay)."""
    return {slug: r["meta"] for slug, r in load(rules_dirs, everything).items()}


def find(rules_dirs, slug: str) -> Path | None:
    """The file of the rule named slug, or None. For an overlaid seed rule, the project's overlay: that is where
    the project writes."""
    rule = load(rules_dirs, everything=True).get(slug)
    return rule["paths"][-1] if rule else None


def lint(rules_dirs) -> list[str]:
    """Every problem with the rule folders, without stopping at the first: the reader's problems, and a seed that
    holds a project's strikes or rulings, which belong in an overlay (H-12, decisions 4 and 5)."""
    out, problems, _ = resolve(read(rules_dirs), everything=True)
    for slug, r in out.items():
        if r["source"] == "own":
            continue
        seed_meta = r["seed_meta"]
        held = [k for k in ("occurrences", "retired") if seed_meta.get(k)] + \
               (["enforcement.decided"] if (seed_meta.get("enforcement") or {}).get("decided") else [])
        if held:
            problems.append(f"{r['files'][0]}: a seed holds no project's {', '.join(held)}; write them to an overlay "
                            f"(`extends: {r['seed'].split('@')[0]}/{slug}@{r['seed'].split('@')[1]}`) in the project's "
                            "own rules folder")
    return problems
