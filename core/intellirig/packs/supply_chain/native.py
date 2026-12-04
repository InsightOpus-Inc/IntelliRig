# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Native code in an image that no package manager installed.

A vulnerability scanner inventories what package managers recorded. A library
compiled from source in a Dockerfile, or a binary copied in, is in no package
database, so no scanner reports on it and no advisory can ever match it. This
finds those files, and the release scan stops on any that is not declared.

What counts: an ELF file in the image's exported filesystem that is not listed
by dpkg, by apk, in a Python `*.dist-info/RECORD`, or inside an npm package
directory that has its `package.json`; and that the image's BASE does not
already carry. The comparison is with the base, never with the live image: a
component that is already live would compare to nothing and pass unseen.

Only the first four bytes of each file are read. Nothing in the image runs.

A project declares each such component in `rig/unpackaged-components.json`:

    {"components": [{
       "name": "libexample", "images": ["worker"], "paths": ["/usr/local/lib/libexample.so*"],
       "upstream": "https://example.org/libexample", "commit": "<full commit>",
       "pin": {"dockerfile": "Dockerfile.worker", "arg": "LIBEXAMPLE_COMMIT"}}]}

`pin` ties the declaration to the build: the Dockerfile's `ARG` must equal the
declared commit, so the declaration cannot describe a build that is not the
one that shipped.

    python -m intellirig.packs.supply_chain.native --service worker --image proj-worker:2.4.0
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import posixpath
import re
import subprocess
import sys
import tarfile
from pathlib import Path

from . import settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "library", "fires": ["release", "on-demand"],
    "reads": ["images", "dockerfiles", "unpackaged-components"],
    "summary": "inventory of native files no package manager installed, against the declared components",
}

ELF_MAGIC = b"\x7fELF"
_FROM = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?\s*$", re.I)


# ------------------------------------------------------------------ dockerfile

def base_image(dockerfile_text: str) -> str | None:
    """The final stage's base image, following stage aliases. Parsed line by
    line, never searched as a substring."""
    stages: dict[str, str] = {}
    last = None
    for line in dockerfile_text.splitlines():
        m = _FROM.match(line)
        if not m:
            continue
        resolved = stages.get(m.group(1).lower(), m.group(1))
        if m.group(2):
            stages[m.group(2).lower()] = resolved
        last = resolved
    return last


def arg_values(dockerfile_text: str, name: str) -> list[str]:
    """The value of every `ARG <name>=<value>` line. A comment or a RUN string
    that mentions the name is not an ARG line."""
    rx = re.compile(rf"^\s*ARG\s+{re.escape(name)}=(\S+)\s*$", re.I)
    return [m.group(1).strip("\"'") for m in map(rx.match, dockerfile_text.splitlines()) if m]


# ------------------------------------------------------------------- inventory

def _canon(path: str, links: dict[str, str]) -> str:
    """Resolve directory symlinks component by component (`/lib` -> `/usr/lib`
    on a merged-/usr system), so a package database's `/lib/x/libc.so.6`
    matches the archive's `/usr/lib/x/libc.so.6`."""
    parts = [p for p in path.split("/") if p]
    for _ in range(40):                                   # bound symlink loops
        acc = "/"
        for i, p in enumerate(parts[:-1]):                # directories only; the leaf is the file
            nxt = posixpath.join(acc, p)
            tgt = links.get(nxt)
            if tgt is not None:
                base = tgt if tgt.startswith("/") else posixpath.join(acc, tgt)
                parts = [x for x in posixpath.normpath(base).split("/") if x] + parts[i + 1:]
                break
            acc = nxt
        else:
            break
    return "/" + "/".join(parts)


def _npm_candidates(path: str) -> list[str]:
    """Package roots a path under node_modules could belong to, innermost first."""
    out, parts = [], path.split("/")
    for i, p in enumerate(parts):
        if p == "node_modules" and i + 1 < len(parts):
            n = 2 if parts[i + 1].startswith("@") and i + 2 < len(parts) else 1
            out.append("/".join(parts[: i + 1 + n]))
    return list(reversed(out))


def inventory_tar(stream) -> list[str]:
    """ELF files in an exported image filesystem that no package manager owns."""
    owned: set[str] = set()
    npm_roots: set[str] = set()
    links: dict[str, str] = {}
    elf: list[str] = []
    with tarfile.open(fileobj=stream, mode="r|") as tf:
        for m in tf:
            name = m.name[2:] if m.name.startswith("./") else m.name
            path = posixpath.normpath("/" + name.lstrip("/"))
            if m.issym():
                links[path] = m.linkname
                continue
            if not m.isfile():
                continue
            fh = tf.extractfile(m)
            if fh is None:
                continue
            if path.startswith("/var/lib/dpkg/info/") and path.endswith(".list"):
                owned.update(ln.strip() for ln in fh.read().decode("utf-8", "replace").splitlines() if ln.strip())
            elif path == "/lib/apk/db/installed":
                folder = ""
                for ln in fh.read().decode("utf-8", "replace").splitlines():
                    if ln.startswith("F:"):
                        folder = ln[2:]
                    elif ln.startswith("R:"):
                        owned.add("/" + posixpath.join(folder, ln[2:]).lstrip("/"))
            elif path.endswith(".dist-info/RECORD"):
                site = posixpath.dirname(posixpath.dirname(path))
                for ln in fh.read().decode("utf-8", "replace").splitlines():
                    rel = ln.split(",", 1)[0].strip()
                    if rel:
                        owned.add(posixpath.normpath(posixpath.join(site, rel)))
            elif path.endswith("/package.json") and "/node_modules/" in path:
                npm_roots.add(posixpath.dirname(path))
            elif m.size >= 4 and fh.read(4) == ELF_MAGIC:
                elf.append(path)
    owned_c = {_canon(p, links) for p in owned}
    return sorted(p for p in elf if _canon(p, links) not in owned_c
                  and not any(r in npm_roots for r in _npm_candidates(p)))


def image_inventory(engine: str, ref: str) -> list[str] | None:
    """`inventory_tar` over an export of a created, never started, container.
    None when any step fails: an inventory that did not run is never an empty one."""
    try:
        c = subprocess.run([engine, "create", ref], capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    except OSError:
        return None
    if c.returncode != 0:
        return None
    cid = c.stdout.strip()
    try:
        p = subprocess.Popen([engine, "export", cid], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL)
        try:
            got = inventory_tar(p.stdout)
        except (tarfile.TarError, OSError):
            got = None
        finally:
            p.stdout.close()
        return got if p.wait() == 0 else None
    finally:
        subprocess.run([engine, "rm", cid], capture_output=True, stdin=subprocess.DEVNULL)


# ---------------------------------------------------------------- declarations

def load_declarations(path: Path) -> list[dict] | None:
    """The declared components; [] when the file does not exist; None when it
    exists and cannot be read as declarations."""
    if not path.is_file():
        return []
    try:
        comps = json.loads(path.read_text(encoding="utf-8"))["components"]
    except (ValueError, KeyError, TypeError):
        return None
    ok = isinstance(comps, list) and all(isinstance(c, dict) and c.get("name") and isinstance(c.get("paths"), list)
                                         for c in comps)
    return comps if ok else None


def classify(files: list[str], service: str, comps: list[dict]) -> tuple[dict, list[str], list[str]]:
    """({component: [files]}, undeclared files, stale component names) for one image."""
    mine = [c for c in comps if service in (c.get("images") or [])]
    matched: dict[str, list[str]] = {c["name"]: [] for c in mine}
    undeclared = []
    for f in files:
        hit = next((c for c in mine if any(fnmatch.fnmatchcase(f, g) for g in c["paths"])), None)
        if hit:
            matched[hit["name"]].append(f)
        else:
            undeclared.append(f)
    return {n: fs for n, fs in matched.items() if fs}, undeclared, [n for n, fs in matched.items() if not fs]


def pin_problems(comp: dict, root: Path) -> list[str]:
    """The Dockerfile's ARG must equal the declared commit."""
    pin = comp.get("pin") or {}
    if not pin:
        return []
    try:
        vals = arg_values((root / pin.get("dockerfile", "")).read_text(encoding="utf-8"), pin.get("arg", ""))
    except OSError:
        return [f"{comp['name']}: pin file {pin.get('dockerfile')} is not readable"]
    if not vals:
        return [f"{comp['name']}: no `ARG {pin.get('arg')}=` line in {pin.get('dockerfile')}"]
    return [f"{comp['name']}: {pin.get('dockerfile')} has `ARG {pin.get('arg')}={b}` but the declaration says "
            f"{comp.get('commit')}" for b in sorted({v for v in vals if v != comp.get("commit")})]


def unpackaged(engine: str, ref: str, base: str, cache: dict | None = None) -> list[str] | None:
    """Unowned native files in `ref` that `base` does not carry. None when
    either inventory could not be taken."""
    cache = {} if cache is None else cache
    if base not in cache:
        cache[base] = image_inventory(engine, base)
    inv = image_inventory(engine, ref)
    if inv is None or cache[base] is None:
        return None
    return sorted(set(inv) - set(cache[base]))


def assess(root: Path, cfg: dict, service: str, files: list[str]) -> dict | None:
    """What the release scan needs for one image, or None when the
    declarations cannot be read."""
    comps = load_declarations(root / cfg["native"]["declarations"])
    if comps is None:
        return None
    matched, undeclared, stale = classify(files, service, comps)
    pins = [p for c in comps if c["name"] in matched for p in pin_problems(c, root)]
    return {"files": len(files), "matched": matched, "undeclared": undeclared, "stale": stale, "pin_problems": pins}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="intellirig.packs.supply_chain.native", description=__doc__.splitlines()[0])
    ap.add_argument("--service", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--base", help="the base image; default: read from the service's Dockerfile")
    a = ap.parse_args(argv)
    try:
        root, cfg = sc_settings.load()
    except Exception as e:
        print(f"native: {e}")
        return 3
    base = a.base
    if not base:
        try:
            base = base_image((root / cfg["native"]["dockerfiles"][a.service]).read_text(encoding="utf-8"))
        except (KeyError, OSError):
            base = None
    files = unpackaged(cfg["engine"], a.image, base) if base else None
    got = assess(root, cfg, a.service, files) if files is not None else None
    if got is None:
        print("NOT SCANNED: the image, its base, the export or the declarations could not be read")
        return 3
    for f in got["undeclared"]:
        print(f"  UNDECLARED {f}")
    for p in got["pin_problems"]:
        print(f"  PIN {p}")
    for n in got["stale"]:
        print(f"  stale declaration: {n} (none of its paths is in the image)")
    print(f"native: {got['files']} unowned file(s) beyond the base, {len(got['undeclared'])} undeclared, "
          f"{len(got['pin_problems'])} pin problem(s)")
    return 2 if got["undeclared"] or got["pin_problems"] else 0


if __name__ == "__main__":
    sys.exit(main())
