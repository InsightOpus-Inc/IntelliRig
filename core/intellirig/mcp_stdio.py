# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""A minimal MCP stdio client, so the harness can ask a server directly.

A coding agent reaches local MCP servers over stdio. To check that a server
works, independently of whether the current session is connected to it, the
harness starts it the same way, from the declaration in rig.config.json, and
speaks the protocol: newline-delimited JSON-RPC 2.0 (initialize,
notifications/initialized, tools/list, tools/call).

Deliberately small and dependency-free: a client library would be one more
thing to pin for four calls.

Every failure is a distinct exception, so a caller can say exactly what is
wrong: the server will not start, it does not answer the handshake, or a call
errors.
"""
from __future__ import annotations

import json
import queue
import subprocess
import sys
import threading
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "a minimal MCP stdio client: start a declared server, handshake, list tools, call one",
}

PROTOCOL = "2024-11-05"


class WillNotStart(RuntimeError):
    pass


class NoHandshake(RuntimeError):
    pass


class CallFailed(RuntimeError):
    pass


def resolve(p: str, repo: Path) -> str:
    """A declared command or argument for this machine: {REPO} is the project, {PYTHON} the interpreter that has
    the package, as `rig join` writes them."""
    return p.replace("{REPO}", str(repo)).replace("{PARENT}", str(repo.parent)).replace("{PYTHON}", sys.executable)


def server_spec(name: str, repo: Path, servers: dict) -> tuple[str, list[str]]:
    """(command, args) for a server declared in config `mcp_servers`."""
    srv = servers.get(name)
    if srv is None:
        raise WillNotStart(f"{name} is not declared in rig.config.json mcp_servers")
    return resolve(srv["command"], repo), [resolve(a, repo) for a in srv.get("args", [])]


class Session:
    """One server process for the length of a `with` block."""

    def __init__(self, name: str, repo: Path, servers: dict, timeout: float = 60.0):
        self.name, self.repo, self.servers, self.timeout = name, repo, servers, timeout
        self._id = 0
        self._lines: "queue.Queue[str | None]" = queue.Queue()
        self.proc: subprocess.Popen | None = None

    def __enter__(self) -> "Session":
        cmd, args = server_spec(self.name, self.repo, self.servers)
        try:
            self.proc = subprocess.Popen([cmd, *args], cwd=self.repo, stdin=subprocess.PIPE,
                                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        except OSError as e:
            raise WillNotStart(f"{self.name} will not start ({cmd}: {e.strerror or e})") from None
        threading.Thread(target=self._pump, daemon=True).start()
        try:
            self._request("initialize", {"protocolVersion": PROTOCOL, "capabilities": {},
                                         "clientInfo": {"name": "rig", "version": "1"}})
        except CallFailed as e:
            self.close()
            raise NoHandshake(f"{self.name} did not complete the handshake ({e})") from None
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def close(self) -> None:
        if self.proc and self.proc.poll() is None:
            try:
                self.proc.stdin.close()
            except OSError:
                pass
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    def _pump(self) -> None:
        for raw in self.proc.stdout:
            self._lines.put(raw.decode("utf-8", "replace"))
        self._lines.put(None)

    def _send(self, msg: dict) -> None:
        try:
            self.proc.stdin.write((json.dumps(msg) + "\n").encode("utf-8"))
            self.proc.stdin.flush()
        except OSError as e:
            raise CallFailed(f"the process closed its input ({e})") from None

    def _request(self, method: str, params: dict) -> dict:
        self._id += 1
        rid = self._id
        self._send({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
        while True:
            try:
                line = self._lines.get(timeout=self.timeout)
            except queue.Empty:
                raise CallFailed(f"no answer to {method} within {self.timeout:.0f}s") from None
            if line is None:
                raise CallFailed(f"the process exited during {method} (exit {self.proc.poll()})")
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue                       # a stray log line on stdout is not a reply
            if not isinstance(msg, dict) or msg.get("id") != rid:
                continue                       # a notification, or a reply to something else
            if "error" in msg:
                err = msg["error"]
                raise CallFailed(f"{method} returned an error: "
                                 f"{err.get('message', err) if isinstance(err, dict) else err}")
            return msg.get("result") or {}

    def tools(self) -> list[str]:
        return sorted(t["name"] for t in self._request("tools/list", {}).get("tools", []))

    def call(self, tool: str, arguments: dict | None = None) -> str:
        result = self._request("tools/call", {"name": tool, "arguments": arguments or {}})
        text = "\n".join(c.get("text", "") for c in result.get("content", []) if c.get("type") == "text")
        if result.get("isError"):
            raise CallFailed(f"{tool} failed: {text[:200]}")
        return text
