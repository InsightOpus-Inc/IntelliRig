# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Leased enforcers: gates supplied by an outside authority, run under a recorded delegation.

    rig enforcers                                  # each leased enforcer and its state
    rig enforcers --delegate <descriptor.json> --class <decision class> --reason "<why>"
    rig enforcers --revoke <name> --reason "<why>"
    rig enforcers --check                          # the commit gate

A project does not have to build every check it runs. A security scanner, a
licence checker, a compliance engine can come from an authority the project
trusts, as a black box: the project does not read its code, and the agents
cannot argue with it. The vendor supplies the engine. **The project owns the
policy** the engine applies, and the decision to trust it.

That decision is a delegation, and it is a file in the repository
(`rig/enforcers/<name>.json`): who supplies the engine, what it may judge,
which decision class that falls under, who delegated the authority and when,
and the exact engine and policy that were trusted. The gate holds every run
to it.

  * No delegation, no run. An incomplete record fails closed.
  * The engine is pinned, by the version it reports and, when the descriptor
    names its file, by that file's hash. If the engine on this machine is not
    the one that was trusted, the commit is refused: a vendor update is a change to the
    project's judgment, and someone accountable delegates again.
  * The policy is the project's file, and its hash is in the record. A policy
    changed without delegating again is refused.
  * Revoking is one command. A revoked enforcer is not run and is shown as
    revoked. Nothing is deleted.
  * A missing engine fails closed with how to install it. There is no fallback.

The plug-in contract an engine meets (any executable, any language):

  input    the command in the descriptor, with {ROOT}, {POLICY} and {STAGED}
           replaced. {STAGED} is a file listing the staged paths, one a line.
           The same three are in the environment as RIG_ROOT, RIG_POLICY,
           RIG_STAGED.
  verdict  exit 0 allow, 1 deny, 2 escalate (a person must rule). Any other
           exit, or a timeout, is an engine failure and blocks the commit.
  reason   the last line it prints.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from . import config as rig_config, plan_gate

RIG = {
    "scope": "harness", "block": "integrity", "role": "gate", "fires": ["commit-l1", "commit-l2"],
    "reads": ["enforcer-delegations", "enforcer-policies"], "writes": ["run-log"],
    "summary": "runs each leased enforcer under its recorded delegation: engine pinned, policy owned, revocable",
}

ALLOW, DENY, ESCALATE = 0, 1, 2
FIRES = ("commit", "release")
DESCRIPTOR_KEYS = ("name", "authority", "scope", "engine")
ENGINE_KEYS = ("run", "version")


def folder(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["enforcers"]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load(root: Path, cfg: dict) -> list[tuple[str, dict | None, str]]:
    """[(name, record or None, why it could not be read)] for every delegation file."""
    out = []
    d = folder(root, cfg)
    for path in sorted(d.glob("*.json")) if d.is_dir() else []:
        if "." in path.stem:                  # <name>.policy.json and the like: a policy, not a delegation
            continue
        try:
            rec = json.loads(path.read_text(encoding="utf-8"))
            out.append((path.stem, rec if isinstance(rec, dict) else None, "" if isinstance(rec, dict) else "not a JSON object"))
        except ValueError as e:
            out.append((path.stem, None, f"not valid JSON ({e})"))
    return out


def engine_version(rec: dict, root: Path) -> tuple[str | None, str]:
    """(what the engine on this machine says it is, or None; why not)."""
    argv = [str(a).replace("{ROOT}", str(root)) for a in rec["engine"]["version"]]
    if not shutil.which(argv[0]) and not Path(argv[0]).is_file() and not (root / argv[0]).is_file():
        return None, f"the engine is not installed here ({argv[0]}). {rec['engine'].get('install') or 'Install it as its authority directs.'}"
    try:
        r = subprocess.run(argv, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e:
        return None, f"the engine could not report its version: {e}"
    text = (r.stdout or r.stderr).strip()
    return (text.splitlines()[0].strip() if text else None), ("" if text else "the engine printed no version")


def engine_file(rec: dict, root: Path) -> Path | None:
    """The engine's own file, when the descriptor names one (`engine.file`): pinned by content, not by what it says."""
    name = rec["engine"].get("file")
    if not name:
        return None
    name = str(name).replace("{ROOT}", str(root))
    found = shutil.which(name)
    for p in (Path(name), root / name, Path(found) if found else None):
        if p and p.is_file():
            return p
    return None


def record_problems(name: str, rec: dict | None, why: str, cfg: dict) -> list[str]:
    """Is the delegation itself complete? Checked before anything is run."""
    if rec is None:
        return [why]
    out = [f"`{k}` is missing" for k in DESCRIPTOR_KEYS if not rec.get(k)]
    eng = rec.get("engine") if isinstance(rec.get("engine"), dict) else {}
    out += [f"`engine.{k}` must be a list of command words" for k in ENGINE_KEYS
            if not (isinstance(eng.get(k), list) and eng.get(k))]
    if rec.get("name") and rec["name"] != name:
        out.append(f"`name` is {rec['name']!r} and the file is {name}.json")
    if rec.get("class") not in cfg["grammar"]["defer_cats"]:
        out.append(f"`class` {rec.get('class')!r} is not a decision class ({', '.join(cfg['grammar']['defer_cats'])})")
    if rec.get("fires", "commit") not in FIRES:
        out.append(f"`fires` must be one of {', '.join(FIRES)}")
    d = rec.get("delegated") if isinstance(rec.get("delegated"), dict) else {}
    out += [f"`delegated.{k}` is empty: an enforcer runs only under a recorded delegation" for k in ("by", "at", "reason")
            if not str(d.get(k) or "").strip()]
    if not out and not str(d.get("engine_version") or "").strip():
        out.append("`delegated.engine_version` is empty: the engine that was trusted is not pinned")
    return out


def state(name: str, rec: dict | None, why: str, root: Path, cfg: dict) -> dict:
    """Everything that can be known without running the engine."""
    base = {"name": name, "authority": (rec or {}).get("authority", ""), "scope": (rec or {}).get("scope", ""),
            "class": (rec or {}).get("class", ""), "fires": (rec or {}).get("fires", "commit"),
            "delegated_by": ((rec or {}).get("delegated") or {}).get("by", ""),
            "delegated_at": ((rec or {}).get("delegated") or {}).get("at", "")}
    problems = record_problems(name, rec, why, cfg)
    if problems:
        return {**base, "state": "invalid", "detail": "; ".join(problems)}
    rev = rec.get("revoked")
    if isinstance(rev, dict) and rev.get("at"):
        return {**base, "state": "revoked", "detail": f"revoked by {rev.get('by')} at {rev.get('at')}: {rev.get('reason')}"}
    d = rec["delegated"]
    if rec.get("policy"):
        policy = root / rec["policy"]
        if not policy.is_file():
            return {**base, "state": "refused", "detail": f"the policy file {rec['policy']} is missing"}
        if sha256(policy) != d.get("policy_sha256"):
            return {**base, "state": "refused", "detail": f"{rec['policy']} has changed since it was delegated. The policy is "
                    f"this project's to change: delegate again to record who changed it (rig enforcers --delegate {name})"}
    now, problem = engine_version(rec, root)
    if now is None:
        return {**base, "state": "unavailable", "detail": problem}
    if now != d["engine_version"]:
        return {**base, "state": "refused", "detail": f"the engine here is {now!r}; the one delegated was {d['engine_version']!r}. "
                "An update from its authority is a change to this project's judgment: review it and delegate again "
                f"(rig enforcers --delegate {name}), or install the delegated version"}
    if rec["engine"].get("file"):
        f = engine_file(rec, root)
        if f is None or hashlib.sha256(f.read_bytes()).hexdigest() != d.get("engine_sha256"):
            return {**base, "state": "refused", "detail": f"the engine file {rec['engine']['file']} is not the one that was "
                    f"delegated, though it reports the same version. Review it and delegate again (rig enforcers --delegate {name})"}
    return {**base, "state": "active", "detail": f"engine {now}" + (f", policy {rec['policy']}" if rec.get("policy") else "")}


def states(root: Path, cfg: dict) -> list[dict]:
    return [state(name, rec, why, root, cfg) for name, rec, why in load(root, cfg)]


def run_engine(rec: dict, root: Path, staged: list[str], timeout: int) -> tuple[str, str]:
    """(allow | deny | escalate | failed, the engine's last line)."""
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8", newline="\n") as f:
        f.write("\n".join(staged) + ("\n" if staged else ""))
    policy = str(root / rec["policy"]) if rec.get("policy") else ""
    fill = {"{ROOT}": str(root), "{POLICY}": policy, "{STAGED}": f.name}
    argv = [str(a) for a in rec["engine"]["run"]]
    for k, v in fill.items():
        argv = [a.replace(k, v) for a in argv]
    env = {**os.environ, "RIG_ROOT": str(root), "RIG_POLICY": policy, "RIG_STAGED": f.name}
    try:
        r = subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=timeout)
    except subprocess.TimeoutExpired:
        return "failed", f"the engine did not answer within {timeout}s"
    except OSError as e:
        return "failed", f"the engine could not start: {e}"
    finally:
        try:
            os.unlink(f.name)
        except OSError:
            pass
    lines = [ln for ln in (r.stdout + "\n" + r.stderr).splitlines() if ln.strip()]
    last = lines[-1].strip() if lines else "the engine gave no reason"
    verdict = {ALLOW: "allow", DENY: "deny", ESCALATE: "escalate"}.get(r.returncode, "failed")
    return verdict, last if verdict != "failed" else f"the engine exited {r.returncode}, which is not a verdict: {last}"


def is_release(root: Path, cfg: dict, staged: list[str]) -> bool:
    rel = cfg["release"]
    return any(p in staged for p in rel["trigger_paths"]) or os.environ.get(rel["force_env"]) == "1"


def check(root: Path, cfg: dict, staged: list[str], say=print) -> int:
    """The gate. Every enforcer is run and every refusal reported; the last line is the status."""
    rows, bad = states(root, cfg), 0
    release = is_release(root, cfg, staged)
    for s, (name, rec, _) in zip(rows, load(root, cfg)):
        who = f"{name} ({s['authority'] or 'no authority named'})"
        if s["state"] == "revoked":
            say(f"enforcer {who}: not run. {s['detail']}")
        elif s["state"] != "active":
            bad += 1
            say(f"enforcer {who}: {s['state'].upper()}. {s['detail']}")
        elif s["fires"] == "release" and not release:
            say(f"enforcer {who}: runs on a release")
        else:
            verdict, reason = run_engine(rec, root, staged, cfg["enforcers"]["timeout_seconds"])
            if verdict == "allow":
                say(f"enforcer {who}: allow. {reason}")
                continue
            bad += 1
            if verdict == "escalate":
                say(f"enforcer {who}: ESCALATE. {reason}\n  It cannot decide this under the authority it was given. "
                    f"A person who can rule on `{s['class']}` decides (rig bench --class {s['class']}), and changes the "
                    "policy or the work.")
            else:
                say(f"enforcer {who}: {verdict.upper()}. {reason}")
    say(f"enforcers: {bad} refusal(s) from {len(rows)} leased enforcer(s)" if bad
        else f"enforcers: {len(rows)} leased, none refused" if rows else "enforcers: none leased")
    return 1 if bad else 0


# ---------------------------------------------------------- delegate and revoke

def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def delegate(root: Path, cfg: dict, source: str, cls: str | None, reason: str, fires: str | None, say=print) -> int:
    """Record a delegation from a vendor's descriptor, or renew one already here by name."""
    d = folder(root, cfg)
    path = Path(source)
    existing = d / f"{source}.json"
    if not path.is_file() and existing.is_file():
        path = existing
    if not path.is_file():
        say(f"no descriptor at {source}, and no enforcer named {source} under {cfg['paths']['enforcers']}")
        return 1
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        say(f"{path} is not valid JSON: {e}")
        return 1
    missing = [k for k in DESCRIPTOR_KEYS if not rec.get(k)] if isinstance(rec, dict) else list(DESCRIPTOR_KEYS)
    if missing:
        say(f"{path} is not an enforcer descriptor: it lacks {', '.join(missing)}")
        return 1
    name = str(rec["name"])
    rec["class"] = cls or rec.get("class")
    rec["fires"] = fires or rec.get("fires") or "commit"
    if not reason.strip():
        say("a delegation records why: --reason \"<what was reviewed, and why this authority is trusted with it>\"")
        return 1
    if rec.get("policy"):
        policy = root / rec["policy"]
        if not policy.is_file():
            # The vendor may ship a starting policy beside the descriptor. From here on it is the project's.
            shipped = path.parent / Path(rec["policy"]).name
            if path.parent != d and shipped.is_file():
                policy.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(shipped, policy)
                say(f"copied the authority's starting policy to {rec['policy']}. It is this project's now: read it and edit it")
            else:
                say(f"the policy file {rec['policy']} does not exist. Write it first: the policy is this project's")
                return 1
    version, problem = engine_version(rec, root)
    if version is None:
        say(f"cannot delegate to an engine that is not here to pin: {problem}")
        return 1
    rec["delegated"] = {"by": plan_gate.git_identity(root), "at": _now(), "reason": reason.strip(), "engine_version": version,
                        **({"policy_sha256": sha256(root / rec["policy"])} if rec.get("policy") else {})}
    if rec["engine"].get("file"):
        f = engine_file(rec, root)
        if f is None:
            say(f"the descriptor names the engine file {rec['engine']['file']}, and it is not here to pin")
            return 1
        rec["delegated"]["engine_sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
    rec.pop("revoked", None)
    bad = record_problems(name, rec, "", cfg)
    if bad:
        say(f"not delegated: {'; '.join(bad)}")
        return 1
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8", newline="\n")
    say(f"delegated: {name} from {rec['authority']} may judge `{rec['scope']}` (class {rec['class']}, on {rec['fires']}), "
        f"engine pinned at {version!r}")
    say(f"record: {cfg['paths']['enforcers']}/{name}.json. Commit it with an entry in the harness log: it is a ruling of yours")
    return 0


def revoke(root: Path, cfg: dict, name: str, reason: str, say=print) -> int:
    path = folder(root, cfg) / f"{name}.json"
    if not path.is_file():
        say(f"no enforcer named {name}")
        return 1
    if not reason.strip():
        say("a revocation records why: --reason \"<why>\"")
        return 1
    rec = json.loads(path.read_text(encoding="utf-8"))
    rec["revoked"] = {"by": plan_gate.git_identity(root), "at": _now(), "reason": reason.strip()}
    path.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8", newline="\n")
    say(f"revoked: {name} is no longer run. The record is kept. Delegate again to restore it")
    return 0


def render(rows: list[dict]) -> str:
    if not rows:
        return ("no enforcers are leased. To lease one, get its descriptor from the authority and run:\n"
                "  rig enforcers --delegate <descriptor.json> --class <decision class> --reason \"<why>\"")
    out = []
    for s in rows:
        out += [f"{s['name']}  [{s['state']}]  from {s['authority'] or '?'}",
                f"  may judge: {s['scope'] or '?'}  (class {s['class'] or '?'}, on {s['fires']})",
                f"  delegated: {s['delegated_by'] or 'nobody'} {s['delegated_at']}", f"  {s['detail']}"]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig enforcers", description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="the commit gate: run every active enforcer")
    ap.add_argument("--delegate", metavar="DESCRIPTOR_OR_NAME", help="record a delegation, or renew one by name")
    ap.add_argument("--revoke", metavar="NAME")
    ap.add_argument("--class", dest="cls", help="the decision class this enforcer rules in")
    ap.add_argument("--fires", choices=FIRES)
    ap.add_argument("--reason", default="")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.enforcers: {e}")
        return 1
    if a.delegate:
        return delegate(root, cfg, a.delegate, a.cls, a.reason, a.fires)
    if a.revoke:
        return revoke(root, cfg, a.revoke, a.reason)
    if a.check:
        r = subprocess.run(["git", "-C", str(root), "diff", "--cached", "--name-only"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
        return check(root, cfg, [ln.strip() for ln in r.stdout.splitlines() if ln.strip()])
    rows = states(root, cfg)
    print(json.dumps(rows, indent=2) if a.json else render(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
