# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Tier 2, live GitHub (H-13 section C, decision 5, Amendment 1).

    python tests/live/live.py run --wheel <wheel> --report <file>   # sweep, check, play, clean up, check
    python tests/live/live.py cleanup                                # what this run made (E2E_RUN_ID)
    python tests/live/live.py inventory                              # what is in the organization now

Tokens are read by name from the environment: E2E_ADMIN_TOKEN, E2E_APP_TOKEN
(made in the workflow from the App's id and key), E2E_FORK_TOKEN. None is
ever printed.

The organization ends as it began:
- a sweep at the start removes what an earlier run left (repositories with
  the prefix, the fork account's forks of them, the organization's rulesets
  with the prefix), except repositories kept after a failure that are within
  their limit;
- cleanup always runs, here in a `finally` and again as the workflow's last
  step, so a cancelled run is cleaned up too;
- a check at both ends lists what is there and fails the run on anything that
  should not be;
- a failed scenario's repository is kept, private, marked with the kept topic
  and the date it is kept until; a successful run deletes every kept one.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scenarios"))

from github_api import ApiError, Client, Fence, settings as load_settings  # noqa: E402
from github_backend import GitHubBackend, Session  # noqa: E402
import runner  # noqa: E402

KEPT_UNTIL = "kept until "


def today() -> dt.date:
    return dt.datetime.now(dt.timezone.utc).date()


def kept_until(repo: dict, cfg: dict) -> dt.date | None:
    """The date a kept repository is kept until, or None when it is not marked as kept."""
    if cfg["kept_topic"] not in (repo.get("topics") or []):
        return None
    desc = repo.get("description") or ""
    i = desc.find(KEPT_UNTIL)
    try:
        return dt.date.fromisoformat(desc[i + len(KEPT_UNTIL):][:10]) if i >= 0 else None
    except ValueError:
        return None


def classify(repos: list[dict], cfg: dict, on: dt.date, run_id: str | None = None,
             succeeded: bool = False) -> dict:
    """Sort the organization's repositories: `keep` (kept and within the limit, unless a successful run is
    clearing them), `delete` (the runner's, to go), `foreign` (not the runner's: never touched, and fails the
    check)."""
    out = {"keep": [], "delete": [], "foreign": []}
    for r in repos:
        name = r["name"]
        if not name.startswith(cfg["prefix"]):
            out["foreign"].append(r["full_name"])
            continue
        until = kept_until(r, cfg)
        if until and until >= on and not succeeded:
            out["keep"].append(r["full_name"])
        else:
            out["delete"].append(r["full_name"])
    return out


class Org:
    def __init__(self, cfg: dict, admin: Fence, fork: Fence | None):
        self.cfg, self.admin, self.fork = cfg, admin, fork
        self.org = cfg["organization"]

    def repos(self) -> list[dict]:
        return self.admin.pages(f"/orgs/{self.org}/repos?type=all")

    def forks(self) -> list[dict]:
        if not self.fork:
            return []
        return [r for r in self.fork.pages("/user/repos?affiliation=owner")
                if r.get("fork") and r["name"].startswith(self.cfg["prefix"])]

    def rulesets(self) -> list[dict]:
        try:
            got = self.admin.get(f"/orgs/{self.org}/rulesets")
        except ApiError as e:
            if e.status in (403, 404):
                return []
            raise
        return [r for r in got if r["name"].startswith(self.cfg["prefix"])]

    def outside_collaborators(self) -> list[str]:
        try:
            return [u["login"] for u in self.admin.pages(f"/orgs/{self.org}/outside_collaborators")]
        except ApiError as e:
            if e.status in (403, 404):
                return []
            raise

    def inventory(self) -> dict:
        repos = self.repos()
        return {"repositories": sorted(r["full_name"] for r in repos),
                "kept": {r["full_name"]: str(kept_until(r, self.cfg)) for r in repos if kept_until(r, self.cfg)},
                "forks": sorted(r["full_name"] for r in self.forks()),
                "rulesets": sorted(r["name"] for r in self.rulesets()),
                "outside_collaborators": self.outside_collaborators()}

    def unexpected(self, inv: dict, on: dt.date) -> list[str]:
        """What should not be there: anything but repositories kept within their limit."""
        bad = [f"repository {n}" for n in inv["repositories"] if n not in inv["kept"]]
        bad += [f"repository {n}, kept past {d}" for n, d in inv["kept"].items() if dt.date.fromisoformat(d) < on]
        bad += [f"fork {n}" for n in inv["forks"]] + [f"organization ruleset {n}" for n in inv["rulesets"]]
        bad += [f"outside collaborator {u}" for u in inv["outside_collaborators"]]
        return bad

    def delete_repo(self, full: str) -> None:
        try:
            self.admin.write("DELETE", f"/repos/{full}")
        except ApiError as e:
            if e.status != 404:
                raise

    def sweep(self, on: dt.date, succeeded: bool = False, only_run: str | None = None) -> list[str]:
        """Remove what the runner left. With `only_run`, only that run's repositories (cleanup after a run)."""
        done = []
        sorted_ = classify(self.repos(), self.cfg, on, succeeded=succeeded)
        for full in sorted_["delete"]:
            if only_run and not full.split("/", 1)[1].startswith(f"{self.cfg['prefix']}{only_run}-"):
                continue
            self.delete_repo(full)
            done.append(f"deleted {full}")
        for f in self.forks():
            try:
                self.fork.write("DELETE", f"/repos/{f['full_name']}")
                done.append(f"deleted fork {f['full_name']}")
            except Exception as e:                       # a fork whose parent is gone: the fence refuses; reported
                done.append(f"left fork {f['full_name']}: {e}")
        for r in self.rulesets():
            self.admin.write("DELETE", f"/orgs/{self.org}/rulesets/{r['id']}")
            done.append(f"deleted organization ruleset {r['name']}")
        account = self.cfg.get("fork_account")
        if account:
            for full in sorted_["keep"]:
                try:
                    self.admin.write("DELETE", f"/repos/{full}/collaborators/{account}")
                except ApiError:
                    pass
        return done

    def keep(self, full: str, run_id: str, on: dt.date) -> None:
        until = on + dt.timedelta(days=int(self.cfg["keep_days"]))
        self.admin.write("PATCH", f"/repos/{full}", {"description": f"IntelliRig e2e run {run_id}: failed, "
                                                                    f"{KEPT_UNTIL}{until.isoformat()}",
                                                     "private": True})
        self.admin.write("PUT", f"/repos/{full}/topics", {"names": [self.cfg["kept_topic"]]})
        account = self.cfg.get("fork_account")
        if account:
            try:
                self.admin.write("DELETE", f"/repos/{full}/collaborators/{account}")
            except ApiError:
                pass


def clients(cfg: dict):
    admin = Client.from_env("E2E_ADMIN_TOKEN")
    app = Client(os.environ["E2E_APP_TOKEN"]) if os.environ.get("E2E_APP_TOKEN") else None
    fork = Client(os.environ["E2E_FORK_TOKEN"]) if os.environ.get("E2E_FORK_TOKEN") else None
    tokens = {k: os.environ[v] for k, v in (("admin", "E2E_ADMIN_TOKEN"), ("app", "E2E_APP_TOKEN"),
                                            ("fork", "E2E_FORK_TOKEN")) if os.environ.get(v)}
    return admin, app, fork, tokens


def run_id() -> str:
    return os.environ.get("E2E_RUN_ID") or dt.datetime.now(dt.timezone.utc).strftime("local%Y%m%d%H%M%S")


def commit_sha() -> str:
    r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=HERE, capture_output=True, text=True)
    return r.stdout.strip()


def cmd_run(args, cfg) -> int:
    admin, app, fork, tokens = clients(cfg)
    rid = run_id()
    session = Session(cfg, rid, admin, app, fork, Path(args.wheel).resolve(), tokens)
    org = Org(cfg, session.admin, session.fork)
    on = today()
    started = time.time()
    report = {"tier": 2, "commit": commit_sha(), "run_id": rid, "organization": cfg["organization"],
              "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "scenarios": []}
    report["swept"] = org.sweep(on)
    report["inventory_start"] = inv = org.inventory()
    report["unexpected_start"] = org.unexpected(inv, on)
    scenarios = json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))["scenarios"]
    if args.only:
        scenarios = [s for s in scenarios if s["id"] in args.only]
    failed_repos: list[str] = []
    try:
        if not report["unexpected_start"]:
            for sc in scenarios:
                with tempfile.TemporaryDirectory(prefix="e2e-") as where:
                    backend = GitHubBackend(Path(where), session, sc["id"])
                    t0 = time.time()
                    try:
                        rep = runner.play(sc, backend)
                        entry = {**rep.as_dict(), "seconds": round(time.time() - t0)}
                    except Exception as e:                # the scenario's own failure, never the whole run's
                        entry = {"scenario": sc["id"], "backend": "github", "status": "failed",
                                 "error": f"{type(e).__name__}: {e}", "seconds": round(time.time() - t0)}
                        rep = None
                    report["scenarios"].append(entry)
                    print(rep.explain() if rep else f"{sc['id']}: {entry['error']}", flush=True)
                    if entry["status"] in ("failed", "skipped") and backend.repo in session.created:
                        failed_repos.append(backend.repo)
    finally:
        succeeded = not failed_repos and not report["unexpected_start"] and all(
            e["status"] in ("passed", "waiting") for e in report["scenarios"])
        for full in failed_repos:
            org.keep(full, rid, on)
        report["cleanup"] = org.sweep(on, succeeded=succeeded, only_run=None if succeeded else rid)
        report["inventory_end"] = inv = org.inventory()
        report["unexpected_end"] = org.unexpected(inv, on)
        report["kept"] = failed_repos
        report["seconds"] = round(time.time() - started)
        report["status"] = "passed" if succeeded and not report["unexpected_end"] else "failed"
        Path(args.report).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"tier 2: {report['status']}; report written to {args.report}")
    for line in report["unexpected_start"] + report["unexpected_end"]:
        print(f"  unexpected: {line}")
    return 0 if report["status"] == "passed" else 1


def cmd_cleanup(args, cfg) -> int:
    admin, _, fork, _ = clients(cfg)
    org = Org(cfg, Fence(admin, cfg["organization"], cfg.get("fork_account")),
              Fence(fork, cfg["organization"], cfg.get("fork_account")) if fork else None)
    for line in org.sweep(today(), only_run=run_id()):
        print(line)
    bad = org.unexpected(org.inventory(), today())
    for line in bad:
        print(f"unexpected: {line}")
    return 0


def cmd_inventory(args, cfg) -> int:
    admin, _, fork, _ = clients(cfg)
    org = Org(cfg, Fence(admin, cfg["organization"], cfg.get("fork_account")),
              Fence(fork, cfg["organization"], cfg.get("fork_account")) if fork else None)
    inv = org.inventory()
    print(json.dumps(inv, indent=1))
    return 1 if org.unexpected(inv, today()) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="H-13 tier 2: IntelliRig on live GitHub")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--wheel", required=True)
    r.add_argument("--report", default="live-report.json")
    r.add_argument("--only", nargs="*", help="scenario ids to play")
    sub.add_parser("cleanup")
    sub.add_parser("inventory")
    a = ap.parse_args(argv)
    cfg = load_settings()
    return {"run": cmd_run, "cleanup": cmd_cleanup, "inventory": cmd_inventory}[a.cmd](a, cfg)


if __name__ == "__main__":
    sys.exit(main())
