# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The tools that judge a release are themselves pinned and checked.

Every container the release path runs to judge an image (a vulnerability
scanner, a lockfile scanner, and the verifier that checks the others'
signatures) is pulled by DIGEST from the pin file, never by tag. A tag is a
pointer that anyone holding the registry credentials can move. Scanners often
run with the container engine's socket mounted, so a substituted scanner image
would control the host's engine, not merely its own verdict.

    python -m intellirig.packs.supply_chain.pins --check              # the pin file is well formed (a commit gate)
    python -m intellirig.packs.supply_chain.pins --propose            # newer releases and their age
    python -m intellirig.packs.supply_chain.pins --pin trivy 0.75.0   # move a pin (the owner's decision)
    python -m intellirig.packs.supply_chain.pins --add trivy aquasec/trivy aquasecurity/trivy 0.74.0 \\
        --unsigned "vendor publishes no signature for this image"

A pin moves only to a version that (1) has a published release on the vendor's
own release page, (2) is at least `min_release_age_days` old, because a
malicious artifact is usually found and removed within hours or days, and
(3) where the vendor signs, verifies with the identity on record, using the
pinned verifier image. The version tag is resolved to its digest on the
registry, and the digest is what gets written.

A broken pin is never papered over with a tag: `scanner_ref` raises, and the
release scan reports NOT SCANNED.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

from . import settings as sc_settings

RIG = {
    "scope": "harness", "block": "supply-chain", "role": "gate", "fires": ["commit-l1", "release"],
    "reads": ["pins"], "writes": ["pins"],
    "network": "reads release metadata for the pinned scanners from the public registry; sends nothing of the project's",
    "summary": "the scanners that judge a release are pinned by digest, past a release-age floor",
}

DIGEST_RX = re.compile(r"^sha256:[0-9a-f]{64}$")
SIGNATURE_KINDS = ("cosign-keyless", "unsigned-by-vendor")
GITHUB_API = "https://api.github.com/repos"
VERIFIER = "cosign"


class PinError(Exception):
    """The pin file cannot give a reference for this tool."""


# ------------------------------------------------------------------ reading

def load(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise PinError(f"{path.name} unreadable: {e}") from e


def _entry(name: str, doc: dict) -> dict:
    for t in doc.get("tools") or []:
        if t.get("name") == name:
            return t
    raise PinError(f"no pin for '{name}' in the pin file")


def scanner_ref(name: str, path: Path) -> str:
    """`image@sha256:<digest>` for a pinned tool. Raises PinError; never falls back."""
    t = _entry(name, load(path))
    if not DIGEST_RX.match(t.get("digest") or ""):
        raise PinError(f"pin for '{name}' has no well-formed sha256 digest")
    if not t.get("image") or ":" in t["image"].rsplit("/", 1)[-1]:
        raise PinError(f"pin for '{name}' names no bare image (a tag belongs in image_tag)")
    return f"{t['image']}@{t['digest']}"


def tools_line(names: list[str], path: Path) -> str:
    """`trivy=0.74.0@sha256:... osv-scanner=...` for the scan record."""
    doc = load(path)
    return " ".join(f"{n}={_entry(n, doc)['version']}@{_entry(n, doc)['digest']}" for n in names)


# ------------------------------------------------------------------- checking

def _day(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def check(path: Path) -> list[str]:
    """Problems with the pin file as committed. Empty list = clean."""
    try:
        doc = load(path)
    except PinError as e:
        return [str(e)]
    min_age = doc.get("min_release_age_days")
    if not isinstance(min_age, int) or isinstance(min_age, bool) or min_age < 1:
        return ["min_release_age_days must be a positive whole number of days"]
    out, seen = [], set()
    for t in doc.get("tools") or []:
        n = t.get("name") or "?"
        if n in seen:
            out.append(f"{n}: pinned twice")
        seen.add(n)
        try:
            scanner_ref(n, path)
        except PinError as e:
            out.append(str(e))
        rel = t.get("release") or {}
        if not (rel.get("repo") and rel.get("tag") and rel.get("published_at")):
            out.append(f"{n}: no vendor release recorded (repo, tag, published_at)")
            continue
        try:
            age = (_day(t["pinned_on"]) - _day(rel["published_at"])).days
        except (KeyError, ValueError):
            out.append(f"{n}: pinned_on / published_at are not dates")
            continue
        if age < min_age:
            out.append(f"{n}: pinned {age} day(s) after its release; the floor is {min_age}")
        sig = t.get("signature") or {}
        if sig.get("kind") not in SIGNATURE_KINDS:
            out.append(f"{n}: signature.kind must be one of {', '.join(SIGNATURE_KINDS)}")
        elif sig["kind"] == "cosign-keyless" and not (
                (sig.get("identity") or sig.get("identity_regexp")) and sig.get("issuer")):
            out.append(f"{n}: a cosign-keyless pin needs its identity and issuer on record")
        if not sig.get("source"):
            out.append(f"{n}: signature.source must say where the signing claim comes from")
    if not out and not doc.get("tools"):
        out.append("no tools pinned")
    return out


def refusals(tool: dict, release: dict | None, today: dt.date, min_age: int,
             signature_ok: bool | None) -> list[str]:
    """Why a candidate pin is refused. `signature_ok` None = the vendor does not sign."""
    label = f"{tool['name']} {tool['version']}"
    if not release or release.get("draft") or not release.get("published_at"):
        return [f"{label}: no published vendor release "
                f"({tool['release']['repo']}@{tool['release']['tag']}); an image with no "
                "release behind it is how a substituted scanner arrives"]
    out = []
    if release.get("prerelease"):
        out.append(f"{label}: a pre-release")
    age = (today - _day(release["published_at"])).days
    if age < min_age:
        out.append(f"{label}: released {age} day(s) ago; the floor is {min_age}")
    if signature_ok is False:
        out.append(f"{label}: the digest does not verify with the identity on record")
    return out


# -------------------------------------------------------------------- network

def github_release(repo: str, tag: str) -> dict | None:
    req = urllib.request.Request(f"{GITHUB_API}/{repo}/releases/tags/{tag}",
                                 headers={"Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def github_releases(repo: str) -> list[dict] | None:
    req = urllib.request.Request(f"{GITHUB_API}/{repo}/releases?per_page=10",
                                 headers={"Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception:
        return None


def registry_digest(image: str, tag: str, engine: str = "docker") -> str | None:
    try:
        r = subprocess.run([engine, "buildx", "imagetools", "inspect", f"{image}:{tag}",
                            "--format", "{{json .Manifest.Digest}}"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    except OSError:
        return None
    d = r.stdout.strip().strip('"') if r.returncode == 0 else ""
    return d if DIGEST_RX.match(d) else None


def verify(ref: str, sig: dict, path: Path, engine: str = "docker") -> bool:
    """Keyless signature verification of `ref`, run from the PINNED verifier image."""
    cmd = [engine, "run", "--rm", scanner_ref(VERIFIER, path), "verify", ref,
           "--certificate-oidc-issuer", sig["issuer"], "-o", "text"]
    cmd += (["--certificate-identity", sig["identity"]] if sig.get("identity")
            else ["--certificate-identity-regexp", sig["identity_regexp"]])
    try:
        return subprocess.run(cmd, capture_output=True, stdin=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


# ------------------------------------------------------------------- changing

def _tag_for(shape: str, version: str) -> str:
    """The new tag in the same shape as the old one (`v0.74.0` stays `v...`)."""
    return ("v" if shape.startswith("v") else "") + version


def _commit(candidate: dict, doc: dict, path: Path, today: dt.date, engine: str) -> list[str]:
    """Resolve, check and write one candidate pin. Returns the refusals."""
    name, version = candidate["name"], candidate["version"]
    release = github_release(candidate["release"]["repo"], candidate["release"]["tag"])
    digest = registry_digest(candidate["image"], candidate["image_tag"], engine)
    if not digest:
        return [f"{name} {version}: {candidate['image']}:{candidate['image_tag']} not found on the registry"]
    sig = candidate.get("signature") or {}
    try:
        ok = (verify(f"{candidate['image']}@{digest}", sig, path, engine)
              if sig.get("kind") == "cosign-keyless" else None)
    except PinError as e:
        return [f"{name} {version}: cannot verify the signature ({e}); pin the verifier first"]
    why = refusals(candidate, release, today, doc["min_release_age_days"], ok)
    if why:
        return why
    candidate.update(digest=digest, pinned_on=today.isoformat(),
                     release={**candidate["release"], "published_at": release["published_at"]})
    if ok:
        candidate["signature"] = {**sig, "verified_on": today.isoformat()}
    others = [x for x in doc.get("tools") or [] if x.get("name") != name]
    doc["tools"] = sorted(others + [candidate], key=lambda x: x["name"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
    print(f"pinned {name} {version} @ {digest}. Record why in the same commit.")
    return []


def pin(name: str, version: str, path: Path, today: dt.date | None = None,
        engine: str = "docker") -> list[str]:
    doc = load(path)
    t = dict(_entry(name, doc))
    version = version.removeprefix("v")             # `v0.75.0` and `0.75.0` name one release
    cand = {**t, "version": version, "image_tag": _tag_for(t["image_tag"], version),
            "release": {**t["release"], "tag": _tag_for(t["release"]["tag"], version)}}
    return _commit(cand, doc, path, today or dt.date.today(), engine)


def add(name: str, image: str, repo: str, version: str, signature: dict, path: Path,
        today: dt.date | None = None, engine: str = "docker", min_age: int = 7,
        image_tag: str | None = None) -> list[str]:
    """The first pin for a tool. The same checks as a move."""
    try:
        doc = load(path)
    except PinError:
        doc = {"_about": "Every container the release path runs to judge an image is pulled by digest "
                         "from here, never by tag. A pin moves only by the owner's decision, through "
                         "python -m intellirig.packs.supply_chain.pins --pin <name> <version>.",
               "min_release_age_days": min_age, "tools": []}
    if any(t.get("name") == name for t in doc.get("tools") or []):
        return [f"{name} is already pinned; use --pin to move it"]
    tag = version if version.startswith("v") else f"v{version}"
    version = version.removeprefix("v")
    cand = {"name": name, "image": image, "version": version, "image_tag": image_tag or version,
            "release": {"repo": repo, "tag": tag}, "signature": signature}
    return _commit(cand, doc, path, today or dt.date.today(), engine)


def propose(path: Path, today: dt.date | None = None) -> list[str]:
    doc = load(path)
    today = today or dt.date.today()
    lines = []
    for t in doc["tools"]:
        rels = github_releases(t["release"]["repo"])
        if rels is None:
            lines.append(f"{t['name']}: release list unavailable; nothing can be said about newer versions")
            continue
        lines.append(f"{t['name']}: pinned {t['version']} (released {t['release']['published_at'][:10]})")
        for r in rels:
            if r.get("draft") or r.get("prerelease") or not r.get("published_at"):
                continue
            if r["tag_name"] == t["release"]["tag"]:
                break
            age = (today - _day(r["published_at"])).days
            flag = "eligible" if age >= doc["min_release_age_days"] else "too new"
            lines.append(f"    {r['tag_name']:<14} {age:>3} day(s)  {flag}")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--propose", action="store_true")
    ap.add_argument("--pin", nargs=2, metavar=("NAME", "VERSION"))
    ap.add_argument("--add", nargs=4, metavar=("NAME", "IMAGE", "RELEASE_REPO", "VERSION"))
    ap.add_argument("--unsigned", metavar="SOURCE", help="with --add: the vendor does not sign; say where that is stated")
    ap.add_argument("--identity", help="with --add: the signing identity")
    ap.add_argument("--identity-regexp", help="with --add: a pattern for the signing identity")
    ap.add_argument("--issuer", help="with --add: the signing certificate's issuer")
    ap.add_argument("--source", help="with --add: where the signing claim comes from")
    ap.add_argument("--image-tag", help="with --add: the image's tag for this version, when it differs "
                                        "from the bare version (for example v2.1.0)")
    args = ap.parse_args(argv)
    try:
        root, cfg = sc_settings.load()
    except Exception as e:
        print(f"scanner pins: {e}")
        return 1
    path, engine = root / cfg["pins"], cfg["engine"]
    try:
        if args.pin:
            why = pin(*args.pin, path=path, engine=engine)
        elif args.add:
            if args.unsigned:
                sig = {"kind": "unsigned-by-vendor", "source": args.unsigned}
            else:
                sig = {"kind": "cosign-keyless", "issuer": args.issuer, "source": args.source}
                sig.update({"identity": args.identity} if args.identity
                           else {"identity_regexp": args.identity_regexp})
                if not (sig.get("issuer") and sig.get("source")
                        and (sig.get("identity") or sig.get("identity_regexp"))):
                    print("REFUSED  --add needs --unsigned SOURCE, or --issuer, --source and an identity")
                    return 1
            why = add(*args.add, signature=sig, path=path, engine=engine, image_tag=args.image_tag)
        elif args.propose:
            print("\n".join(propose(path)))
            return 0
        else:
            problems = check(path)
            for p in problems:
                print(f"scanner pins: {p}")
            if not problems:
                print(f"scanner pins: {len(load(path)['tools'])} tool(s) pinned by digest, "
                      "each past its release-age floor")
            return 1 if problems else 0
    except PinError as e:
        print(f"REFUSED  {e}")
        return 1
    for w in why:
        print(f"REFUSED  {w}")
    return 1 if why else 0


if __name__ == "__main__":
    sys.exit(main())
