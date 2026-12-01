# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""A minimal MCP server over stdio, with no dependency beyond the standard library.

The harness's servers offer a handful of read-mostly tools. That needs four
methods of the protocol (initialize, ping, tools/list, tools/call) and
newline-delimited JSON-RPC 2.0 on stdin and stdout. Implementing those directly
keeps the servers importable wherever the gates run, and free of a client
library whose programming interface changes between major versions.

A tool is a dict: {"name", "description", "inputSchema"}. The dispatch function
takes (name, arguments) and returns the text of the reply. Raising ToolError
returns the message to the caller as a failed call; any other exception is
reported the same way, with its type, and the server keeps serving.

stdout is the protocol channel. While a tool runs, `sys.stdout` points at
stderr, so a stray print cannot corrupt a reply.
"""
from __future__ import annotations

import json
import sys
from typing import Callable

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "a minimal dependency-free MCP stdio server: initialize, ping, tools/list, tools/call",
}

# Protocol revisions this server can speak. It answers with the client's
# revision when it knows it, and with its newest otherwise.
PROTOCOLS = ("2024-11-05", "2025-03-26", "2025-06-18")


class ToolError(Exception):
    pass


class StdioServer:
    def __init__(self, name: str, version: str, tools: list[dict],
                 dispatch: Callable[[str, dict], str]):
        self.name, self.version, self.tools, self.dispatch = name, version, tools, dispatch
        self._names = {t["name"] for t in tools}

    # ------------------------------------------------------------ one message

    def handle(self, msg: dict) -> dict | None:
        """The reply to one message, or None for a notification."""
        if not isinstance(msg, dict) or "method" not in msg:
            return None                                   # a response or noise: not ours to answer
        rid, method, params = msg.get("id"), msg["method"], msg.get("params") or {}
        if rid is None:
            return None                                   # notifications get no reply

        def ok(result: dict) -> dict:
            return {"jsonrpc": "2.0", "id": rid, "result": result}

        def err(code: int, message: str) -> dict:
            return {"jsonrpc": "2.0", "id": rid, "error": {"code": code, "message": message}}

        if method == "initialize":
            asked = params.get("protocolVersion")
            return ok({"protocolVersion": asked if asked in PROTOCOLS else PROTOCOLS[-1],
                       "capabilities": {"tools": {}},
                       "serverInfo": {"name": self.name, "version": self.version}})
        if method == "ping":
            return ok({})
        if method == "tools/list":
            return ok({"tools": self.tools})
        if method == "tools/call":
            name, args = params.get("name"), params.get("arguments") or {}
            if name not in self._names:
                return err(-32602, f"unknown tool: {name}")
            real_stdout, sys.stdout = sys.stdout, sys.stderr
            try:
                text, failed = self.dispatch(name, args), False
            except ToolError as e:
                text, failed = str(e), True
            except Exception as e:                        # the server outlives a failing tool
                text, failed = f"{type(e).__name__}: {e}", True
            finally:
                sys.stdout = real_stdout
            return ok({"content": [{"type": "text", "text": text}], "isError": failed})
        return err(-32601, f"method not found: {method}")

    # ------------------------------------------------------------------ loop

    def serve(self, stdin=None, stdout=None) -> None:
        stdin = stdin or sys.stdin.buffer
        stdout = stdout or sys.stdout.buffer
        for raw in stdin:
            line = raw.decode("utf-8", "replace").strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                reply = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}
            else:
                reply = self.handle(msg)
            if reply is not None:
                stdout.write((json.dumps(reply, ensure_ascii=False) + "\n").encode("utf-8"))
                stdout.flush()


def schema(properties: dict | None = None, required: tuple = ()) -> dict:
    return {"type": "object", "properties": properties or {}, "required": list(required)}
