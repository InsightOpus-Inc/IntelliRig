# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""GitHub's REST API for the live tier (H-13 section C), standard library only.

Every write goes through `Fence`, which refuses before the request is sent
unless the repository it touches belongs to the test organization, or is a
fork in the fork account whose parent belongs to it (decision 4). Reads are
not fenced. A token is read from the environment by its name and never
printed; an error message carries the method, the path and GitHub's message.
"""
from __future__ import annotations

import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.github.com"
SETTINGS = Path(__file__).resolve().parent / "settings.json"


def settings() -> dict:
    return json.loads(SETTINGS.read_text(encoding="utf-8"))


class ApiError(Exception):
    def __init__(self, method: str, path: str, status: int, message: str):
        super().__init__(f"{method} {path}: {status} {message}")
        self.status, self.message = status, message


class OutsideTheOrganization(Exception):
    """A write the fence refused: the repository is not the test organization's."""


def urllib_transport(method: str, url: str, headers: dict, body: bytes | None) -> tuple[int, dict, bytes]:
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers or {}), e.read()


class Client:
    """One token's view of the API. `transport` is replaced in the offline tests."""

    def __init__(self, token: str, transport=urllib_transport):
        self.token, self.transport = token, transport

    @classmethod
    def from_env(cls, name: str) -> "Client":
        token = os.environ.get(name, "")
        if not token:
            raise SystemExit(f"the secret {name} is not set in this environment")
        return cls(token)

    def request(self, method: str, path: str, body=None, ok=(200, 201, 202, 204)) -> object:
        url = path if path.startswith("http") else API + path
        headers = {"Authorization": f"Bearer {self.token}", "Accept": "application/vnd.github+json",
                   "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "intellirig-e2e"}
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        status, _, raw = self.transport(method, url, headers, data)
        doc = json.loads(raw) if raw and raw.strip()[:1] in (b"{", b"[") else {}
        if status not in ok:
            msg = doc.get("message", "") if isinstance(doc, dict) else ""
            raise ApiError(method, path, status, msg)
        return doc

    def get(self, path: str, ok=(200,)):
        return self.request("GET", path, ok=ok)

    def pages(self, path: str) -> list:
        out, page = [], 1
        sep = "&" if "?" in path else "?"
        while True:
            got = self.get(f"{path}{sep}per_page=100&page={page}")
            items = got if isinstance(got, list) else next((v for v in got.values() if isinstance(v, list)), [])
            out += items
            if len(items) < 100:
                return out
            page += 1


REPO_PATH = re.compile(r"^/repos/([^/]+)/([^/]+)(?:/|$)")
ORG_PATH = re.compile(r"^/orgs/([^/]+)(?:/|$)")


class Fence:
    """Writes only inside the test organization (decision 4). A path names what it writes to; the fence looks
    the repository up before the first write to it and refuses anything not the organization's."""

    def __init__(self, client: Client, organization: str, fork_account: str | None = None):
        self.client, self.org, self.fork_account = client, organization, fork_account
        self.known: dict[str, bool] = {}

    def allowed_repo(self, owner: str, name: str) -> bool:
        key = f"{owner}/{name}".lower()
        if key not in self.known:
            if owner.lower() == self.org.lower():
                try:
                    repo = self.client.get(f"/repos/{owner}/{name}")
                    self.known[key] = repo["owner"]["login"].lower() == self.org.lower()
                except ApiError as e:
                    if e.status != 404:
                        raise
                    self.known[key] = True                # not made yet: creating it in the org is the write
            elif self.fork_account and owner.lower() == self.fork_account.lower():
                repo = self.client.get(f"/repos/{owner}/{name}")
                parent = (repo.get("parent") or {}).get("owner", {}).get("login", "")
                self.known[key] = bool(repo.get("fork")) and parent.lower() == self.org.lower()
            else:
                self.known[key] = False
        return self.known[key]

    def check(self, method: str, path: str) -> None:
        p = path.replace(API, "")
        if m := REPO_PATH.match(p):
            if not self.allowed_repo(m.group(1), m.group(2)):
                raise OutsideTheOrganization(f"refused {method} {p}: {m.group(1)}/{m.group(2)} is not a repository "
                                             f"of {self.org}, nor a fork of one in the fork account")
        elif m := ORG_PATH.match(p):
            if m.group(1).lower() != self.org.lower():
                raise OutsideTheOrganization(f"refused {method} {p}: {m.group(1)} is not {self.org}")
        elif not p.startswith("/user/repository_invitations/"):
            raise OutsideTheOrganization(f"refused {method} {p}: the fence does not know what this writes to")

    def write(self, method: str, path: str, body=None, ok=(200, 201, 202, 204)):
        self.check(method, path)
        return self.client.request(method, path, body, ok)

    def get(self, path: str, ok=(200,)):
        return self.client.get(path, ok)

    def pages(self, path: str) -> list:
        return self.client.pages(path)


def wait(what: str, probe, timeout: float, every: float):
    """Call `probe` until it returns something truthy, or raise TimeoutError naming `what`."""
    end = time.monotonic() + timeout
    while True:
        got = probe()
        if got:
            return got
        if time.monotonic() > end:
            raise TimeoutError(f"gave up waiting for {what} after {int(timeout)}s")
        time.sleep(every)
