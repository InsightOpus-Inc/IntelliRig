# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""People's roles: who rules on which files, and the merge held to their ruling (H-25).

    rig roles --list                         the declared roles, their holders and paths
    rig roles --add <role> [--leads-with "a; b"] [--checks "a; b"]
                                             declare a role (product, marketing and design have defaults)
    rig roles --ci <base> <head> <pull request>
                                             CI: refuse while a role whose files the pull request changes
                                             has no approval from a holder on what would be merged
    rig roles --record <pull request>        import each role's ruling, given as a GitHub review, into the
                                             rulings store

A project declares its roles in `rig.config.json` (`roles`): each role's
`holders` (the GitHub logins whose review is the role's ruling), `paths` (the
files it rules on), `leads_with` (what an answer for the role leads with) and
`checks` (what such an answer flags). `rig skills` compiles a skill per role
from these and the committed record.

A role is satisfied on a pull request when one of its holders' standing
reviews is an approval given on a commit after which nothing under the role's
paths changed, and no holder's standing review asks for changes. A holder's
standing review is their latest approval or request for changes that was not
dismissed; a comment-only review leaves it as it was, as on GitHub. A review
by anyone else is reported and never counts.

GitHub is reached with a token: `GITHUB_TOKEN` (CI), `GH_TOKEN`, or the one
`gh auth token` gives. The token is never printed. Only the pull request's
reviews, its base and head and, for the status page, the files of recently
merged pull requests are read; nothing of the project's record is sent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "intellirig"

from . import config as rig_config  # noqa: E402
from . import rulings as rig_rulings  # noqa: E402
from .testmap import matches  # noqa: E402

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool", "fires": ["push", "on-demand"],
    "reads": ["config", "rulings"], "writes": ["config", "rulings"],
    "network": "api.github.com, with the job's or the person's GitHub token: reads a pull request's reviews, base "
               "and head, and the files of merged pull requests; sends nothing of the project's record",
    "summary": "roles: declare one; hold a pull request's merge to each role's ruling; import rulings given as reviews",
}

# The defaults `rig roles --add` writes (H-25, decision 2). Grounded in published practice for each role:
# the plan's Appendix B names the sources.
TEMPLATES: dict[str, dict] = {
    "product": {
        "leads_with": [
            "a one-line summary and overall status",
            "what shipped and what it changed",
            "what was decided, by whom, and why",
            "what is blocked or waiting, and on whom",
            "what risks are open and how each is handled",
            "what is the asker's to decide",
            "what is next",
        ],
        "checks": [
            "every ruling names who gave it and when",
            "every deferral names what unblocks it",
            "an ask names what is to be decided",
        ],
    },
    "marketing": {
        "leads_with": [
            "which claims can be made, and what backs each one",
            "claims waiting for a ruling",
            "what changed that can be talked about, and what is still provisional",
            "claims that compare with a competitor, or concern the environment, or quote an endorsement",
            "whether the copy keeps the project's terms and voice",
        ],
        "checks": [
            "a claim with no ruling or source on record is flagged",
            "a superlative (\"best\", \"fastest\", \"only\") is flagged",
            "a comparative, environmental or endorsement claim is flagged for the role's review, never judged",
            "a claim about an unshipped or deferred feature is flagged",
            "findings are rated high, medium or low",
        ],
    },
    "design": {
        "leads_with": [
            "what changed for users",
            "design decisions made, and what is waiting on design",
            "which tokens and components are settled, provisional or deprecated",
            "accessibility of what changed",
            "consistency with the design system",
        ],
        "checks": [
            "a deprecated token still in use is flagged",
            "a provisional token is never presented as settled",
            "a change to something users see names its accessibility check (contrast, keyboard, focus) "
            "or says it has none on record",
            "feedback says what works before what does not",
        ],
    },
}

API = "https://api.github.com"
PROOF = "github-review"
STANDING_STATES = ("APPROVED", "CHANGES_REQUESTED")


class RoleError(ValueError):
    pass


# ------------------------------------------------------------------ declaring

def declared(cfg: dict) -> dict[str, dict]:
    return dict(cfg.get("roles") or {})


def split_list(text: str | None) -> list[str]:
    return [x.strip() for x in (text or "").split(";") if x.strip()]


def add(root: Path, name: str, leads_with: list[str] | None = None, checks: list[str] | None = None) -> dict:
    """Declare a role in rig.config.json, with no holders and no paths for the project to fill."""
    from . import seeds as rig_seeds
    if not rig_config._ROLE_NAME.match(name or ""):
        raise RoleError(f"{name!r}: a role's name is lower-case letters and hyphens")
    raw = rig_seeds.read_config(root)
    roles = raw.setdefault("roles", {})
    if name in roles:
        raise RoleError(f"the role {name!r} is already declared in {rig_config.CONFIG_NAME}")
    base = TEMPLATES.get(name, {})
    lw = leads_with or list(base.get("leads_with") or [])
    if not lw:
        raise RoleError(f"{name!r} has no default: give what an answer for it leads with (--leads-with \"a; b\")")
    entry = {"holders": [], "paths": [], "leads_with": lw, "checks": checks or list(base.get("checks") or [])}
    roles[name] = entry
    rig_seeds.write_config(root, raw)
    return entry


# ------------------------------------------------------------------ judging

def changed(root: Path, base: str, head: str) -> list[str]:
    r = subprocess.run(["git", "-C", str(root), "diff", "--name-only", f"{base}..{head}"], capture_output=True,
                       text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        raise RoleError(f"git cannot compare {base}..{head}: {r.stderr.strip() or 'unknown commit'} "
                        "(fetch the pull request's commits)")
    return sorted(ln.strip() for ln in r.stdout.splitlines() if ln.strip())


def under(files: list[str], globs: list[str]) -> list[str]:
    return [f for f in files if any(matches(f, g) for g in globs or [])]


def ruling_id(role: str, pr: int | str, review_id: int | str) -> str:
    """The id `--record` writes a ruling under, and the one the status page looks it up by."""
    return f"{role}-pr{pr}-{review_id}"


def _login(review: dict) -> str:
    return str((review.get("user") or {}).get("login") or "")


def standing(reviews: list[dict], holders: list[str]) -> dict[str, dict]:
    """Each holder's standing review: their latest approval or request for changes not dismissed."""
    want = {h.lower(): h for h in holders}
    out: dict[str, dict] = {}
    for r in sorted(reviews, key=lambda r: (str(r.get("submitted_at") or ""), int(r.get("id") or 0))):
        who = _login(r).lower()
        if who not in want:
            continue
        # GitHub marks a dismissed review DISMISSED in place, so it is simply not a standing state.
        if str(r.get("state") or "").upper() in STANDING_STATES:
            out[who] = r
    return out


def judge_role(root: Path, name: str, spec: dict, reviews: list[dict], head: str, files: list[str],
               diff=changed) -> tuple[bool, list[str], dict | None]:
    """(satisfied, lines, the approval that satisfies it) for one role whose paths the pull request changes."""
    paths = spec.get("paths") or []
    holders = spec.get("holders") or []
    touched = under(files, paths)
    lines = [f"{name}: the pull request changes {', '.join(touched)}"]
    others = sorted({_login(r) for r in reviews if _login(r) and _login(r).lower() not in {h.lower() for h in holders}
                     and str(r.get("state") or "").upper() in STANDING_STATES})
    if others:
        lines.append(f"  not a {name} holder, so not counted: {', '.join(others)}")
    std = standing(reviews, holders)
    blocking = [r for r in std.values() if str(r.get("state")).upper() == "CHANGES_REQUESTED"]
    if blocking:
        lines.append(f"  refused: {', '.join(_login(r) for r in blocking)} asked for changes")
        return False, lines, None
    stale = []
    for r in sorted((r for r in std.values() if str(r.get("state")).upper() == "APPROVED"),
                    key=lambda r: str(r.get("submitted_at") or ""), reverse=True):
        commit = str(r.get("commit_id") or "")
        after = under(diff(root, commit, head), paths) if commit and commit != head else []
        if not after:
            lines.append(f"  satisfied: {_login(r)} approved {commit[:12]}")
            return True, lines, r
        stale.append(f"{_login(r)} approved {commit[:12]}, and {', '.join(after)} changed after it")
    if stale:
        lines.append("  refused: the approval no longer covers what would be merged: " + "; ".join(stale))
    else:
        lines.append(f"  refused: no approval from a holder ({', '.join(holders)})")
    return False, lines, None


def judge(root: Path, cfg: dict, base: str, head: str, reviews: list[dict],
          diff=changed) -> tuple[bool, list[str], dict[str, dict]]:
    """(merge allowed, lines, role -> the approval satisfying it)."""
    roles = {n: s for n, s in declared(cfg).items() if s.get("holders") and s.get("paths")}
    if not declared(cfg):
        return True, ["roles: no roles are declared"], {}
    files = diff(root, base, head)
    ok, lines, sat = True, [], {}
    for name, spec in sorted(roles.items()):
        if not under(files, spec.get("paths") or []):
            continue
        good, got, review = judge_role(root, name, spec, reviews, head, files, diff)
        ok &= good
        lines += got
        if review is not None:
            sat[name] = review
    if not lines:
        lines.append("roles: the pull request changes no role's files")
    return ok, lines, sat


# ------------------------------------------------------------------ GitHub

def token(root: Path) -> str | None:
    """The GitHub token: GITHUB_TOKEN, GH_TOKEN, or `gh auth token`. Never printed."""
    for var in ("GITHUB_TOKEN", "GH_TOKEN"):
        if os.environ.get(var):
            return os.environ[var]
    try:
        r = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, cwd=root,
                           stdin=subprocess.DEVNULL, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return (r.stdout.strip() or None) if r.returncode == 0 else None


_REMOTE = re.compile(r"github\.com[:/]+([^/\s]+)/([^/\s]+?)(?:\.git)?/?$")


def repo_slug(root: Path) -> str | None:
    """owner/name: GITHUB_REPOSITORY, or the `origin` remote when it is on GitHub."""
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    r = subprocess.run(["git", "-C", str(root), "remote", "get-url", "origin"], capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    m = _REMOTE.search(r.stdout.strip()) if r.returncode == 0 else None
    return f"{m.group(1)}/{m.group(2)}" if m else None


def http_fetch(tok: str):
    """A fetch(path) -> parsed JSON reading api.github.com with the token."""
    import urllib.request

    def fetch(path: str):
        req = urllib.request.Request(API + path, headers={
            "Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "intellirig"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    return fetch


def paged(fetch, path: str, limit: int = 1000) -> list:
    out, page = [], 1
    sep = "&" if "?" in path else "?"
    while len(out) < limit:
        got = fetch(f"{path}{sep}per_page=100&page={page}")
        if not isinstance(got, list):
            raise RoleError(f"GitHub returned no list for {path}")
        out += got
        if len(got) < 100:
            break
        page += 1
    return out[:limit]


def reviews_of(fetch, slug: str, pr: int | str) -> list[dict]:
    return paged(fetch, f"/repos/{slug}/pulls/{pr}/reviews")


# ------------------------------------------------------------------ recording

def paths_digest(root: Path, commit: str, files: list[str]) -> str:
    """SHA-256 over each file's path and its content at the commit (absent: marked so)."""
    h = hashlib.sha256()
    for f in sorted(files):
        r = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{f}"], capture_output=True,
                           stdin=subprocess.DEVNULL)
        h.update(f.encode("utf-8") + b"\0" + (r.stdout if r.returncode == 0 else b"\0absent\0") + b"\0")
    return h.hexdigest()


def record(root: Path, cfg: dict, pr: int, fetch, slug: str, diff=changed) -> tuple[list[dict], list[str]]:
    """(rulings written, lines). One ruling per role satisfied on the pull request, from its approving review."""
    info = fetch(f"/repos/{slug}/pulls/{pr}")
    base, head = info["base"]["sha"], info["head"]["sha"]
    reviews = reviews_of(fetch, slug, pr)
    files = diff(root, base, head)
    doc = rig_rulings.load(root, cfg)
    have = rig_rulings.ids(doc)
    written, lines = [], []
    holders_any = {h.lower() for s in declared(cfg).values() for h in s.get("holders") or []}
    for r in reviews:
        if str(r.get("state")).upper() == "APPROVED" and _login(r).lower() not in holders_any:
            lines.append(f"refused: {_login(r)} approved #{pr} and holds no role; not recorded")
    for name, spec in sorted(declared(cfg).items()):
        touched = under(files, spec.get("paths") or [])
        if not touched or not spec.get("holders"):
            continue
        ok, _, review = judge_role(root, name, spec, reviews, head, files, diff)
        if not ok or review is None:
            lines.append(f"{name}: no ruling to record on #{pr} (run `rig roles --ci` to see why)")
            continue
        rid = ruling_id(name, pr, review["id"])
        if rid in have:
            lines.append(f"{name}: {rid} is already recorded")
            continue
        at = str(review.get("submitted_at") or "")
        words = str(review.get("body") or "").strip() or "(approved, with no words)"
        row = {"id": rid, "date": at[:10], "ruling": words, "words": words,
               "question": f"{name}: may pull request #{pr} be merged?", "at": at, "by": _login(review),
               "role": name, "pull_request": int(pr), "commit": review.get("commit_id"),
               "paths": touched, "paths_sha256": paths_digest(root, str(review.get("commit_id")), touched),
               "proof": PROOF, "proof_detail": str(review.get("html_url") or "")}
        doc["rulings"].append(row)
        have.add(rid)
        written.append(row)
        lines.append(f"{name}: recorded {rid} ({_login(review)}, {at})")
    if written:
        rig_rulings.save(root, cfg, doc)
    return written, lines


def of_role(doc: dict, role: str) -> list[dict]:
    """The role's recorded rulings, newest first."""
    return sorted((r for r in doc.get("rulings") or [] if r.get("role") == role),
                  key=lambda r: str(r.get("at") or r.get("date") or ""), reverse=True)


def owed(root: Path, cfg: dict, fetch, slug: str, now: datetime | None = None,
         days: int = 30) -> dict[str, list[int]]:
    """Role -> merged pull requests of the last `days` that changed its paths and have no ruling recorded."""
    now = now or datetime.now(timezone.utc)
    since = (now - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    pulls = [p for p in paged(fetch, f"/repos/{slug}/pulls?state=closed&sort=updated&direction=desc", limit=100)
             if p.get("merged_at") and str(p["merged_at"]) >= since]
    doc = rig_rulings.load(root, cfg)
    ruled = {(r.get("role"), r.get("pull_request")) for r in doc.get("rulings") or []}
    roles = {n: s for n, s in declared(cfg).items() if s.get("paths")}
    out: dict[str, list[int]] = {n: [] for n in roles}
    for p in pulls:
        files = [str(f.get("filename")) for f in paged(fetch, f"/repos/{slug}/pulls/{p['number']}/files")]
        for name, spec in roles.items():
            if under(files, spec["paths"]) and (name, int(p["number"])) not in ruled:
                out[name].append(int(p["number"]))
    return {n: sorted(v) for n, v in out.items()}


# ------------------------------------------------------------------ command line

def _connect(root: Path):
    tok = token(root)
    slug = repo_slug(root)
    if not tok:
        raise RoleError("no GitHub token: set GH_TOKEN, or sign in with `gh auth login`")
    if not slug:
        raise RoleError("the repository is not on GitHub: the `origin` remote names no github.com repository")
    return http_fetch(tok), slug


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig roles", description="People's roles and their rulings (H-25).")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--add", metavar="ROLE")
    g.add_argument("--ci", nargs=3, metavar=("BASE", "HEAD", "PR"))
    g.add_argument("--record", type=int, metavar="PR")
    ap.add_argument("--leads-with")
    ap.add_argument("--checks")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"rig roles: {e}", file=sys.stderr)
        return 2
    try:
        if a.add:
            entry = add(root, a.add, split_list(a.leads_with), split_list(a.checks))
            print(f"declared {a.add} in {rig_config.CONFIG_NAME}: list its holders (GitHub logins) and paths, "
                  f"then run `rig skills --write` ({len(entry['leads_with'])} questions, {len(entry['checks'])} checks)")
            return 0
        if a.list:
            roles = declared(cfg)
            if not roles:
                print("no roles are declared (rig roles --add <role>)")
            for name, s in sorted(roles.items()):
                print(f"{name}: holders {', '.join(s.get('holders') or []) or '(none)'}; "
                      f"paths {', '.join(s.get('paths') or []) or '(none: reads, never rules)'}")
            return 0
        if a.ci:
            base, head, pr = a.ci
            if not declared(cfg):
                print("roles: no roles are declared")
                return 0
            fetch, slug = _connect(root)
            ok, lines, _ = judge(root, cfg, base, head, reviews_of(fetch, slug, pr))
            print("\n".join(lines))
            return 0 if ok else 1
        fetch, slug = _connect(root)
        written, lines = record(root, cfg, a.record, fetch, slug)
        print("\n".join(lines) or f"#{a.record}: nothing to record")
        if written:
            print(f"stage {cfg['paths']['rulings']}; `rig regen` puts the rulings in the role skills")
        return 1 if any(ln.startswith("refused:") for ln in lines) else 0
    except RoleError as e:
        print(f"rig roles: {e}", file=sys.stderr)
        return 2
    except OSError as e:                                  # a connection that failed is not an answer
        print(f"rig roles: GitHub could not be read: {e.__class__.__name__}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
