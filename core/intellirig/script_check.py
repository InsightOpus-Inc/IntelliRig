# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""A script is checked before it runs and before it is committed (H-27).

    rig script_check <file>...      # a file's findings and their tiers; nothing of the file is run
    rig script_check --check        # the commit gate; reports only until scripts.enforce

A shell fails open: an empty variable expands to nothing, a failed `cd` does
not stop the script, and `rm -rf "$A/$B"` with both empty is `rm -rf /`.
PowerShell has the same failure in `Remove-Item "$a\\$b" -Recurse`. This module
reads a script as text and sorts what it finds by what the finding can cost:

    tier 1  refuse               a delete an empty variable aims at the root, a system folder by name, a `cd` with
                                 no exit before a destructive command, a parse error, a suppressed first-tier check
    tier 2  fix, then a person   a warning, or an unquoted variable, on the line of a destructive command
    tier 3  warn                 any other warning
            not shown            notes on style

Shell is read by ShellCheck, which a member installs (`pip install
"intellirig[shellcheck]"`), with three checks of this module's own beside it.
PowerShell is read by PowerShell's own parser through `ps_script_check.ps1`,
and gets the first tier only. The session guard calls `judge_call` and
`judge_write`; the commit gate calls `check`. One module, so a script gets one
verdict whoever asks.

It never runs what it judges. `start` is the one place a process starts, and
it accepts three shapes: ShellCheck with fixed flags reading standard input,
PowerShell with fixed flags and this module's helper, and `git` reading. The
code under judgment reaches the first two on standard input only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import sysconfig
import time
from dataclasses import dataclass, field
from pathlib import Path

# The check of the `scripts` block lives with the configuration's other checks, so that reading the
# configuration never imports this module before it is run.
from .config import (OFFERED_GATES, SCRIPTS_FIRST_TIER as FIRST_TIER, script_code as code_name,
                     scripts_problems as policy_problems)

RIG = {
    "scope": "harness", "block": "gates", "role": "gate", "fires": ["commit-l1", "tool-call", "on-demand"],
    "reads": ["config"],
    "summary": "a script is linted before it runs and before it is committed: a delete an empty variable could aim "
               "at the root is refused, other findings go to the agent to fix or to a person",
}

HELPER = Path(__file__).with_name("ps_script_check.ps1")
SHELL_EXT = (".sh", ".bash", ".ksh", ".zsh")
PS_EXT = (".ps1", ".psm1")
SHELLS = ("sh", "bash", "dash", "zsh", "ksh", "ash")
POWERSHELLS = ("powershell", "pwsh")
SC_DIALECTS = ("sh", "bash", "dash", "ksh", "busybox")
SC_FLAGS = ("--norc", "--format=json1")
PS_FLAGS = ("-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File")
GIT_READS = ("show", "diff", "cat-file", "rev-parse", "ls-files")
BUDGET_SECONDS = 7.0
MAX_BYTES = 1 << 20
SHOWN = 5
INSTALL = ('install ShellCheck: `python -m pip install "intellirig[shellcheck]"`, or with the system\'s package '
           "manager (`apt install shellcheck`, `brew install shellcheck`)")
PS_INSTALL = "install PowerShell 7 (`pwsh`): https://learn.microsoft.com/powershell/scripting/install/installing-powershell"
GATE = OFFERED_GATES["scripts_gate"]                        # the commit gate's line in a gates manifest

DEFAULTS = {
    "enforce": False,
    "seconds": BUDGET_SECONDS,
    "tiers": {},
    "quoting": ["SC2086"],
    "destructive": ["rm", "rmdir", "mv", "cp", "dd", "truncate", "shred", "chmod", "chown", "rsync", "find",
                    "git clean", "git reset"],
    "accepted": [],
}
MESSAGES = {
    "RIG-HEADER": "a recursive delete with a variable in its path runs without `set -eu` before it: start the script "
                  "with `set -euo pipefail`, so an unset variable stops it, and write the path as `${VAR:?}`",
    "RIG-FIND": "`find` deletes from a start path that is empty or `/` when its variable is empty: write `${VAR:?}`, "
                "or give the path a fixed part",
    "RIG-DIRECTIVE": "a `shellcheck disable` directive switches off a check that guards against destroyed data: such "
                     "a finding is fixed, never suppressed",
    "PS-PATH": "a recursive delete whose path is `\\`, the root of the drive, when its variables are empty: check "
               "each variable is non-empty first, or give the path a fixed part",
    "PS-HEADER": "a recursive delete with a variable in its path runs without `Set-StrictMode -Version Latest` and "
                 "`$ErrorActionPreference = 'Stop'` before it",
}


class ToolProblem(Exception):
    """A tool the check needs is absent, timed out, or printed what cannot be read."""


class NotAllowed(Exception):
    """The process asked for is not one of the three shapes this module starts."""


# --- the policy -------------------------------------------------------------------------------------------------------

def policy(cfg: dict | None) -> dict:
    """`scripts` from the configuration over the defaults, with the tier moves resolved to {code: tier}."""
    raw = dict(DEFAULTS)
    raw.update((cfg or {}).get("scripts") or {})
    moves = {}
    for code, to in (raw.get("tiers") or {}).items():
        tier = to.get("tier") if isinstance(to, dict) else to
        if isinstance(tier, int) and not isinstance(tier, bool) and 0 <= tier <= 3:
            moves[code_name(code)] = tier
    raw["_moves"] = moves
    raw["quoting"] = [code_name(c) for c in raw.get("quoting") or []]
    return raw


def accepted(rel: str, data: bytes, pol: dict) -> bool:
    """Is this file, by its repository-relative path and its bytes, one the project accepted?"""
    digest = hashlib.sha256(data).hexdigest()
    rel = rel.replace("\\", "/")
    return any(isinstance(a, dict) and str(a.get("path") or "").replace("\\", "/") == rel
               and a.get("sha256") == digest for a in pol.get("accepted") or [])


# --- the tools --------------------------------------------------------------------------------------------------------

class Budget:
    """The seconds every child process of one check shares. `setting` says they came from `scripts.seconds`,
    so a refusal for time can name the setting that gives a slow machine more (H-30, decisions 22 and 23)."""

    def __init__(self, seconds: float = BUDGET_SECONDS, setting: bool = False):
        self.seconds = seconds
        self.setting = setting
        self.end = time.monotonic() + seconds

    def left(self) -> float:
        return self.end - time.monotonic()

    def said(self) -> str:
        """The seconds allowed, and, where they came from the setting, how to give more."""
        return (f"{self.seconds:g} seconds"
                + (" (a slow machine is given more with `scripts.seconds` in rig.config.json)" if self.setting else ""))


def budget_of(pol: dict) -> Budget:
    """The budget of one judged call: the project's `scripts.seconds`, 7 when it sets none."""
    return Budget(float(pol.get("seconds", BUDGET_SECONDS)), setting=True)


def find_shellcheck() -> str | None:
    """ShellCheck on PATH, then beside the Python running this check."""
    found = shutil.which("shellcheck")
    if found:
        return found
    scripts = Path(sysconfig.get_path("scripts"))
    for name in ("shellcheck.exe", "shellcheck"):
        if (scripts / name).is_file():
            return str(scripts / name)
    return None


def shellcheck_absent() -> str:
    return (f"ShellCheck was not found on PATH or in `{sysconfig.get_path('scripts')}`, so the script was not "
            f"checked; {INSTALL}")


def find_powershells() -> list[str]:
    """Every PowerShell on this machine, PowerShell 7 first."""
    return [p for p in (shutil.which("pwsh"), shutil.which("powershell")) if p]


def advisories(languages, gate_on: bool = False) -> list[str]:
    """What this machine lacks for the script check: one line per absent tool, with how to install it.
    `languages` are those a guard entry in force names; `gate_on` says the commit gate refuses here."""
    out = []
    gate = ", and the commit gate fails on a staged script" if gate_on else ""
    if ("shell" in languages or gate_on) and find_shellcheck() is None:
        out.append(f"ShellCheck was not found on PATH or in `{sysconfig.get_path('scripts')}`: until it is there, a "
                   f"session is refused a script run or a recursive delete{gate}; {INSTALL}")
    if ("powershell" in languages or gate_on) and not find_powershells():
        out.append("PowerShell was not found on PATH: until it is there, a session is refused a PowerShell script "
                   f"run or recursive delete{gate}; {PS_INSTALL}")
    return out


def machine_advisories(root: Path, cfg: dict) -> list[str]:
    """`advisories` for this clone: the guard entries in force here, and the gate when its line is in the gates
    manifest and `scripts.enforce` is on. Reads; starts nothing."""
    from . import guard
    try:
        languages = {str(e.get("language")) for e in guard.entries(root).values()
                     if isinstance(e, dict) and e.get("kind") == "script_check"}
    except Exception:                                       # a registry that cannot be read is the guard's to report
        languages = set()
    try:
        manifest = (root / cfg["paths"]["gates_manifest"]).read_text(encoding="utf-8")
    except OSError:
        manifest = ""
    in_manifest = any(ln.split("#", 1)[0].strip() == GATE for ln in manifest.splitlines())
    return advisories(languages, bool(policy(cfg).get("enforce")) and in_manifest)


# PowerShell's documentation: it sends telemetry at startup unless POWERSHELL_TELEMETRY_OPTOUT is set before it
# starts (about_Telemetry), and checks for a newer version on every start unless POWERSHELL_UPDATECHECK is Off
# (about_Update_Notifications). The check needs neither (H-30, decision 24); this is not a diagnosis of a slow start.
PS_ENV = {"POWERSHELL_TELEMETRY_OPTOUT": "1", "POWERSHELL_UPDATECHECK": "Off"}


def child_env(args: list[str]) -> dict | None:
    """The environment a child process starts with: the caller's, with PS_ENV added for PowerShell; None (the
    caller's, unchanged) for every other program."""
    stem = Path(args[0]).name.lower()
    stem = stem[:-4] if stem.endswith(".exe") else stem
    return {**os.environ, **PS_ENV} if stem in POWERSHELLS else None


def _spawn(args: list[str], data: bytes | None, timeout: float) -> subprocess.CompletedProcess:
    return subprocess.run(args, input=data, stdin=None if data is not None else subprocess.DEVNULL,
                          capture_output=True, timeout=timeout, shell=False, check=False, env=child_env(args))


def allowed(args: list[str]) -> str:
    """Which of the three shapes an argument list is; raises NotAllowed for any other."""
    if not args or not all(isinstance(a, str) for a in args):
        raise NotAllowed("not an argument list")
    stem = Path(args[0]).name.lower()
    stem = stem[:-4] if stem.endswith(".exe") else stem
    rest = list(args[1:])
    if stem == "shellcheck":
        if rest == ["--version"]:
            return "shellcheck"
        if (len(rest) == 4 and tuple(rest[:2]) == SC_FLAGS and rest[3] == "-"
                and rest[2].startswith("--shell=") and rest[2][8:] in SC_DIALECTS):
            return "shellcheck"
        raise NotAllowed("ShellCheck is started with its fixed flags and reads standard input only")
    if stem in POWERSHELLS:
        if tuple(rest[:-1]) == PS_FLAGS and rest and Path(rest[-1]) == HELPER:
            return "powershell"
        raise NotAllowed("PowerShell is started with its fixed flags and this module's helper only")
    if stem == "git":
        if len(rest) >= 3 and rest[0] == "-C" and rest[2] in GIT_READS:
            return "git"
        raise NotAllowed("git is started to read only")
    raise NotAllowed(f"`{args[0]}` is not a program this check starts")


def start(args: list[str], data: bytes | None, budget: Budget) -> subprocess.CompletedProcess:
    """The one place a process starts. The code under judgment is `data`, on standard input."""
    kind = allowed(args)
    if kind == "git" and data is not None:
        raise NotAllowed("git is given nothing on standard input")
    left = budget.left()
    if left <= 0:
        raise ToolProblem(f"the check ran out of its {budget.said()} before `{Path(args[0]).name}` started")
    try:
        return _spawn(list(args), data, left)
    except subprocess.TimeoutExpired:
        raise ToolProblem(f"`{Path(args[0]).name}` did not answer within the check's {budget.said()}") from None
    except OSError as e:
        raise ToolProblem(f"`{args[0]}` could not be started: {e}") from None


# --- reading shell ----------------------------------------------------------------------------------------------------

@dataclass
class Command:
    words: list[str]
    line: int
    end_line: int
    op: str = ""                                            # the operator that ended it
    redirects: list = field(default_factory=list)           # (operator, target word)
    heredocs: list = field(default_factory=list)            # (tag, body, quoted)


def _close(text: str, i: int, open_: str, close: str) -> int:
    """The index of the bracket closing the one at `i`, quotes and escapes respected; the end when unclosed."""
    depth, j, n = 0, i, len(text)
    while j < n:
        c = text[j]
        if c == "\\":
            j += 2
            continue
        if c == "'":
            k = text.find("'", j + 1)
            j = n if k < 0 else k + 1
            continue
        if c == '"':
            j = _close_quote(text, j) + 1
            continue
        if c == open_:
            depth += 1
        elif c == close:
            depth -= 1
            if depth == 0:
                return j
        j += 1
    return n - 1


def _close_quote(text: str, i: int, subs: list | None = None, line: int = 0) -> int:
    """The index of the double quote closing the one at `i`. Substitutions inside go to `subs`."""
    j, n = i + 1, len(text)
    while j < n:
        c = text[j]
        if c == "\\":
            j += 2
            continue
        if c == '"':
            return j
        if c == "$" and text[j + 1:j + 2] == "(":
            k = _close(text, j + 1, "(", ")")
            if subs is not None:
                subs.append((text[j + 2:k], line + text.count("\n", i, j)))
            j = k + 1
            continue
        if c == "`":
            k = text.find("`", j + 1)
            k = n - 1 if k < 0 else k
            if subs is not None:
                subs.append((text[j + 1:k], line + text.count("\n", i, j)))
            j = k + 1
            continue
        j += 1
    return n - 1


def lex(text: str, ps: bool = False, _line: int = 1, _depth: int = 0) -> tuple[list[Command], list[tuple[int, str]]]:
    """A command line or a script as its simple commands, and its comments as (line, text).

    Quoted text stays inside its word, so a command quoted in prose is never a command. `ps` reads a PowerShell
    command line: a backslash is an ordinary character there, and a backtick escapes."""
    cmds: list[Command] = []
    comments: list[tuple[int, str]] = []
    subs: list[tuple[str, int]] = []
    pending: list = []
    state = {"word": [], "in": False, "words": [], "first": 0, "redir": None, "redirects": [], "heredocs": []}
    esc = "`" if ps else "\\"
    i, n, line = 0, len(text), _line

    def begin():
        if not state["in"]:
            state["in"] = True
            if not state["words"] and state["redir"] is None:
                state["first"] = line

    def end_word():
        if not state["in"]:
            return
        w = "".join(state["word"])
        state["word"], state["in"] = [], False
        if state["redir"] is not None:
            state["redirects"].append((state["redir"], w))
            state["redir"] = None
        else:
            state["words"].append(w)

    def end_cmd(op: str):
        end_word()
        if state["words"] or state["redirects"] or state["heredocs"]:
            cmds.append(Command(state["words"], state["first"] or line, line, op, state["redirects"],
                                state["heredocs"]))
        state["words"], state["redirects"], state["heredocs"], state["first"] = [], [], [], 0

    while i < n:
        ch = text[i]
        if ch == esc:
            if text[i + 1:i + 2] == "\n":
                i += 2
                line += 1
                continue
            begin()
            state["word"].append(text[i:i + 2])
            i += 2
            continue
        if ch == "'":
            k = text.find("'", i + 1)
            k = n - 1 if k < 0 else k
            begin()
            state["word"].append(text[i:k + 1])
            line += text.count("\n", i, k + 1)
            i = k + 1
            continue
        if ch == '"':
            k = _close_quote(text, i, subs, line)
            begin()
            state["word"].append(text[i:k + 1])
            line += text.count("\n", i, k + 1)
            i = k + 1
            continue
        if ch == "`" and not ps:
            k = text.find("`", i + 1)
            k = n - 1 if k < 0 else k
            subs.append((text[i + 1:k], line))
            begin()
            state["word"].append(text[i:k + 1])
            line += text.count("\n", i, k + 1)
            i = k + 1
            continue
        if ch == "$" and text[i + 1:i + 2] in ("(", "{"):
            pair = ("(", ")") if text[i + 1] == "(" else ("{", "}")
            k = _close(text, i + 1, *pair)
            if pair[0] == "(":
                subs.append((text[i + 2:k], line))
            begin()
            state["word"].append(text[i:k + 1])
            line += text.count("\n", i, k + 1)
            i = k + 1
            continue
        if ch == "#" and not state["in"]:
            k = text.find("\n", i)
            k = n if k < 0 else k
            comments.append((line, text[i:k].rstrip("\r")))
            i = k
            continue
        if ch in " \t\r":
            end_word()
            i += 1
            continue
        if ch == "\n":
            end_cmd("\n")
            line += 1
            i += 1
            for holder, tag, strip, quoted in pending:
                body = []
                while i < n:
                    k = text.find("\n", i)
                    k = n if k < 0 else k
                    row = text[i:k]
                    i = min(k + 1, n)
                    line += 1
                    if (row.lstrip("\t") if strip else row).rstrip("\r") == tag:
                        break
                    body.append(row)
                holder.append((tag, "".join(r + "\n" for r in body), quoted))
            pending = []
            continue
        if ch in ";&|()":
            if ch == "&" and text[i + 1:i + 2] == ">":
                end_word()
                state["redir"] = "&>"
                i += 3 if text[i + 2:i + 3] == ">" else 2
                continue
            two = text[i:i + 2]
            op = two if two in ("&&", "||", ";;", "|&") else ch
            end_cmd(op)
            i += len(op)
            continue
        if ch in "<>":
            if state["in"] and "".join(state["word"]).isdigit():
                state["word"], state["in"] = [], False        # the descriptor's number
            end_word()
            if text.startswith("<<", i) and not text.startswith("<<<", i):
                k = i + 2
                strip = text[k:k + 1] == "-"
                k += 1 if strip else 0
                while text[k:k + 1] in (" ", "\t"):
                    k += 1
                if text[k:k + 1] in ("'", '"'):
                    q = text.find(text[k], k + 1)
                    q = n - 1 if q < 0 else q
                    tag, quoted, k = text[k + 1:q], True, q + 1
                else:
                    m = re.match(r"[^\s;&|<>()]+", text[k:])
                    raw = m.group(0) if m else ""
                    tag, quoted, k = raw.replace("\\", ""), "\\" in raw, k + len(raw)
                if tag:
                    pending.append((state["heredocs"], tag, strip, quoted))
                i = k
                continue
            m = re.match(r"<<<|[<>]{1,2}[&|]?", text[i:])
            state["redir"] = m.group(0)
            i += len(m.group(0))
            continue
        begin()
        state["word"].append(ch)
        i += 1
    end_cmd("")
    if _depth < 4:
        for body, at in subs:
            inner, inner_comments = lex(body, ps, at, _depth + 1)
            cmds += inner
            comments += inner_comments
    return cmds, comments


def plain(word: str, ps: bool = False) -> str:
    """A word with its quoting removed and nothing expanded."""
    out, i, n = [], 0, len(word)
    esc = "`" if ps else "\\"
    while i < n:
        c = word[i]
        if c == "'":
            k = word.find("'", i + 1)
            k = n if k < 0 else k
            out.append(word[i + 1:k])
            i = k + 1
        elif c == '"':
            k = _close_quote(word, i)
            inner = word[i + 1:k] if word[k:k + 1] == '"' else word[i + 1:]
            out.append(re.sub(r"\\([\"$`\\])", r"\1", inner) if not ps else inner)
            i = k + 1
        elif c == esc and i + 1 < n:
            out.append(word[i + 1])
            i += 2
        else:
            out.append(c)
            i += 1
    return "".join(out)


def reduce_path(word: str) -> tuple[str, bool]:
    """A path with every expansion taken out, and whether it held one. An expansion guarded with `:?` or `?`
    cannot be empty, so it stays as a fixed part."""
    out, held, i, n, single = [], False, 0, len(word), False
    while i < n:
        c = word[i]
        if single:
            if c == "'":
                single = False
            else:
                out.append(c)
            i += 1
        elif c == "'":
            single = True
            i += 1
        elif c == '"':
            i += 1
        elif c == "\\" and i + 1 < n:
            out.append(word[i + 1])
            i += 2
        elif c == "`":
            k = word.find("`", i + 1)
            held, i = True, (n if k < 0 else k + 1)
        elif c == "$" and word[i + 1:i + 2] == "(":
            held, i = True, _close(word, i + 1, "(", ")") + 1
        elif c == "$" and word[i + 1:i + 2] == "{":
            k = _close(word, i + 1, "{", "}")
            held = True
            if re.match(r"[A-Za-z_][A-Za-z0-9_]*:?\?", word[i + 2:k]):
                out.append("X")
            i = k + 1
        elif c == "$":
            m = re.match(r"\$([A-Za-z_][A-Za-z0-9_]*|[0-9@*#?$!-])", word[i:])
            if m:
                held, i = True, i + len(m.group(0))
            else:
                out.append(c)
                i += 1
        else:
            out.append(c)
            i += 1
    return "".join(out), held


RESERVED = ("if", "then", "else", "elif", "do", "while", "until", "!", "{", "}", "fi", "done", "esac", "function")
PREFIXES = ("sudo", "doas", "command", "exec", "time", "nohup", "builtin", "env", "nice")
_ASSIGN = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")


def split_command(cmd: Command, ps: bool = False) -> tuple[str, list[str]]:
    """A command's name, with assignments, reserved words and prefixes such as `sudo` skipped, and its arguments."""
    ws, k = cmd.words, 0
    while k < len(ws):
        w = ws[k]
        if _ASSIGN.match(w):
            k += 1
            continue
        p = plain(w, ps)
        if p in RESERVED:
            k += 1
            continue
        if p in PREFIXES:
            k += 1
            while k < len(ws) and (ws[k].startswith("-") or (p == "env" and _ASSIGN.match(ws[k]))):
                k += 1
            continue
        return p, ws[k + 1:]
    return "", []


def base_name(name: str) -> str:
    b = name.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return b[:-4] if b.endswith(".exe") else b


def recursive_rm(args: list[str]) -> tuple[bool, list[str]]:
    """Whether `rm`'s options ask for recursion, in any spelling (`-r`, `-R`, `-fr`, `--recursive`), and its paths."""
    rec, paths, opts = False, [], True
    for a in args:
        p = plain(a)
        if opts and p == "--":
            opts = False
        elif opts and p.startswith("--"):
            rec = rec or p == "--recursive"
        elif opts and len(p) > 1 and p.startswith("-") and not reduce_path(a)[1]:
            rec = rec or bool(set(p[1:]) & {"r", "R"})
        else:
            paths.append(a)
    return rec, paths


def destructive_lines(cmds: list[Command], names: list[str]) -> set[int]:
    """The lines on which a destructive command stands in command position."""
    lines: set[int] = set()
    for c in cmds:
        name, args = split_command(c)
        base = base_name(name)
        first = plain(args[0]) if args else ""
        if base and (base in names or f"{base} {first}" in names):
            lines.update(range(c.line, c.end_line + 1))
    return lines


def shebang(data: bytes) -> tuple[str, str]:
    """The interpreter a file names on its first line, and the flags after it."""
    first = data.split(b"\n", 1)[0].decode("utf-8", "replace").rstrip("\r")
    if not first.startswith("#!"):
        return "", ""
    parts = first[2:].split()
    k = 0
    if parts and base_name(parts[0]) == "env":
        k = 1
        while k < len(parts) and (parts[k].startswith("-") or "=" in parts[k]):
            k += 1
    if k >= len(parts):
        return "", ""
    return base_name(parts[k]), " ".join(parts[k + 1:])


def language_of(name: str, data: bytes | None) -> str | None:
    """`shell`, `powershell`, or None for a file that is neither: by its extension, then its first line."""
    low = name.lower()
    if low.endswith(SHELL_EXT):
        return "shell"
    if low.endswith(PS_EXT):
        return "powershell"
    interpreter = shebang(data or b"")[0]
    if interpreter in SHELLS or interpreter == "busybox":
        return "shell"
    if interpreter in POWERSHELLS:
        return "powershell"
    return None


def dialect_of(name: str, data: bytes) -> str:
    interpreter = shebang(data)[0]
    if interpreter == "ash":
        return "dash"
    if interpreter in SC_DIALECTS:
        return interpreter
    return "ksh" if not interpreter and name.lower().endswith(".ksh") else "bash"


# --- the findings -----------------------------------------------------------------------------------------------------

@dataclass
class Finding:
    code: str
    line: int
    message: str
    level: str = "error"
    text: str = ""                                          # the line's text
    fix: str = ""                                           # the line as ShellCheck would rewrite it
    tier: int = 1

    def key(self) -> tuple[str, str]:
        return self.code, self.text.strip()


def _line(lines: list[str], n: int) -> str:
    return lines[n - 1].rstrip("\r") if 1 <= n <= len(lines) else ""


def _set_flags(cmds: list[Command], interpreter_flags: str) -> list[tuple[int, int, bool, bool]]:
    """(line, order, errexit, nounset) after the shebang's flags and after each `set`."""
    e = u = False
    for flag in interpreter_flags.split():
        if flag.startswith("-") and not flag.startswith("--"):
            e, u = e or "e" in flag[1:], u or "u" in flag[1:]
    states = [(0, -1, e, u)]
    for order, c in enumerate(cmds):
        name, args = split_command(c)
        if name != "set":
            continue
        k = 0
        while k < len(args):
            a = plain(args[k])
            if a in ("-o", "+o") and k + 1 < len(args):
                opt = plain(args[k + 1])
                e = (a == "-o") if opt == "errexit" else e
                u = (a == "-o") if opt == "nounset" else u
                k += 2
                continue
            if len(a) > 1 and a[0] in "-+" and a[1:].isalpha():
                e = (a[0] == "-") if "e" in a[1:] else e
                u = (a[0] == "-") if "u" in a[1:] else u
            k += 1
        states.append((c.line, order, e, u))
    return states


def own_shell_findings(text: str, is_file: bool, interpreter_flags: str = "") -> list[Finding]:
    """What ShellCheck does not say: a suppressed first-tier check, a variable-path delete with no `set -eu`
    before it (script files), and a `find` that deletes from a path an empty variable makes the root."""
    cmds, comments = lex(text)
    lines = text.split("\n")
    out: list[Finding] = []
    for at, comment in comments:
        m = re.match(r"#\s*shellcheck\s+(.*)", comment)
        if not m:
            continue
        for part in re.findall(r"disable=(\S+)", m.group(1)):
            if any(_covers_first(item) for item in part.split(",")):
                out.append(Finding("RIG-DIRECTIVE", at, MESSAGES["RIG-DIRECTIVE"], text=_line(lines, at)))
                break
    states = _set_flags(cmds, interpreter_flags)
    for order, c in enumerate(cmds):
        name, args = split_command(c)
        base = base_name(name)
        if base == "rm" and is_file:
            rec, paths = recursive_rm(args)
            if rec and any(reduce_path(p)[1] for p in paths):
                e = u = False
                for line, at, se, su in states:
                    if (line, at) <= (c.line, order):
                        e, u = se, su
                if not (e and u):
                    out.append(Finding("RIG-HEADER", c.line, MESSAGES["RIG-HEADER"], text=_line(lines, c.line)))
        if base == "find":
            starts, k = [], 0
            while k < len(args) and plain(args[k]) in ("-H", "-L", "-P"):
                k += 1
            while k < len(args) and not plain(args[k]).startswith(("-", "(", "!")) and plain(args[k]) != ")":
                starts.append(args[k])
                k += 1
            rest = [plain(a) for a in args[k:]]
            deletes = "-delete" in rest or any(
                r in ("-exec", "-execdir", "-ok", "-okdir") and base_name(rest[j + 1]) == "rm"
                for j, r in enumerate(rest[:-1]))
            if deletes:
                for s in starts:
                    reduced, held = reduce_path(s)
                    if held and reduced.strip("/") == "":
                        out.append(Finding("RIG-FIND", c.line, MESSAGES["RIG-FIND"], text=_line(lines, c.line)))
                        break
    return out


def _covers_first(item: str) -> bool:
    """Does one item of a `disable=` list (a code, a range, `all`) switch off a first-tier check?"""
    item = item.strip().upper()
    if item == "ALL":
        return True
    nums = [int(x) for x in re.findall(r"\d+", item)]
    if not nums:
        return False
    low, high = (nums[0], nums[-1]) if "-" in item and len(nums) > 1 else (nums[0], nums[0])
    return any(low <= n <= high for n in (2115, 2114, 2164)) or (low <= 1999 and high >= 1000)


def fixed_line(text: str, fix) -> str:
    """The finding's line as ShellCheck's fix would leave it, when the fix stays on that line."""
    reps = (fix or {}).get("replacements") if isinstance(fix, dict) else None
    if not reps or len({r.get("line") for r in reps} | {r.get("endLine") for r in reps}) != 1:
        return ""
    out = text
    for r in sorted(reps, key=lambda r: (-int(r.get("column", 0)), -int(r.get("precedence", 0)))):
        a, b = int(r.get("column", 1)) - 1, int(r.get("endColumn", 1)) - 1
        if not 0 <= a <= b <= len(out):
            return ""
        out = out[:a] + str(r.get("replacement", "")) + out[b:]
    return out if out != text else ""


def shellcheck_comments(code: bytes, dialect: str, budget: Budget) -> list[dict]:
    """ShellCheck's findings for code given on standard input, as bytes, exactly as it is."""
    program = find_shellcheck()
    if program is None:
        raise ToolProblem(shellcheck_absent())
    done = start([program, *SC_FLAGS, f"--shell={dialect}", "-"], code, budget)
    if done.returncode not in (0, 1):
        raise ToolProblem(f"ShellCheck (`{program}`) stopped with exit code {done.returncode}: "
                          + done.stderr.decode("utf-8", "replace").strip()[:300])
    try:
        comments = json.loads(done.stdout.decode("utf-8", "replace"))["comments"]
    except (ValueError, KeyError, TypeError):
        raise ToolProblem(f"ShellCheck (`{program}`) printed what cannot be read as its `json1` format; "
                          "version 0.7.0 or later is needed") from None
    return comments if isinstance(comments, list) else []


def judge_shell(code: bytes, *, is_file: bool, pol: dict, budget: Budget | None = None,
                dialect: str | None = None) -> list[Finding]:
    """A shell script's or command's findings of tiers 1 to 3. An inline command gets the first tier only."""
    budget = budget or budget_of(pol)
    text = code.decode("utf-8", "replace")
    lines = text.split("\n")
    interpreter, flags = shebang(code) if is_file else ("", "")
    cmds, _ = lex(text)
    hot = destructive_lines(cmds, pol["destructive"])
    found = own_shell_findings(text, is_file, flags)
    for c in shellcheck_comments(code, dialect or (dialect_of("", code) if is_file else "bash"), budget):
        try:
            number, at, level = int(c["code"]), int(c["line"]), str(c["level"])
        except (KeyError, TypeError, ValueError):
            continue
        line_text = _line(lines, at)
        found.append(Finding(f"SC{number}", at, str(c.get("message") or ""), level, line_text,
                             fixed_line(line_text, c.get("fix")), 0))
    out = []
    for f in found:
        number = int(f.code[2:]) if f.code.startswith("SC") and f.code[2:].isdigit() else 0
        if f.code in pol["_moves"]:
            tier = pol["_moves"][f.code]
        elif not number or f.code in ("SC2115", "SC2114"):
            tier = 1
        elif f.code == "SC2164":
            tier = 1 if hot else 3
        elif f.level == "error" and 1000 <= number < 2000:
            tier = 1
        elif (f.level in ("warning", "error") or f.code in pol["quoting"]) and f.line in hot:
            tier = 2
        elif f.level in ("warning", "error"):
            tier = 3
        else:
            tier = 0
        if tier and (is_file or tier == 1):
            f.tier = tier
            out.append(f)
    return sorted(out, key=lambda f: (f.tier, f.line, f.code))


def powershell_facts(code: bytes, budget: Budget, program: str | None = None) -> dict:
    """What the helper read in PowerShell code given on standard input: parse errors, recursive deletes, the header."""
    program = program or next(iter(find_powershells()), None)
    if program is None:
        raise ToolProblem(f"PowerShell was not found on PATH, so the script was not checked; {PS_INSTALL}")
    done = start([program, *PS_FLAGS, str(HELPER)], code, budget)
    try:
        facts = json.loads(done.stdout.decode("utf-8-sig", "replace"))
    except ValueError:
        facts = None
    if done.returncode != 0 or not isinstance(facts, dict) or "deletes" not in facts:
        raise ToolProblem(f"the PowerShell helper (`{program}`) stopped with exit code {done.returncode} and printed "
                          "what cannot be read: " + (done.stderr or done.stdout).decode("utf-8", "replace").strip()[:300])
    return facts


def judge_powershell(code: bytes, *, is_file: bool, pol: dict, budget: Budget | None = None,
                     program: str | None = None) -> list[Finding]:
    """A PowerShell script's or command's first-tier findings: a parse error, a delete whose path is the root
    when its variables are empty, and, in a script file, a variable-path delete before the fail-closed header."""
    facts = powershell_facts(code, budget or budget_of(pol), program)
    strict, stop = int(facts.get("strict") or 0), int(facts.get("stop") or 0)
    found = [Finding("PS-PARSE", int(e.get("line") or 0), "parse error: " + str(e.get("message") or ""),
                     text=str(e.get("text") or "")) for e in facts.get("errors") or []]
    for d in facts.get("deletes") or []:
        at, line_text = int(d.get("line") or 0), str(d.get("text") or "")
        if d.get("risk"):
            found.append(Finding("PS-PATH", at, MESSAGES["PS-PATH"] + f" ({d['risk']})", text=line_text))
        if is_file and d.get("variable") and not (0 < strict <= at and 0 < stop <= at):
            found.append(Finding("PS-HEADER", at, MESSAGES["PS-HEADER"], text=line_text))
    out = []
    for f in found:
        f.tier = pol["_moves"].get(f.code, 1)
        if f.tier and (is_file or f.tier == 1):
            out.append(f)
    return sorted(out, key=lambda f: (f.tier, f.line, f.code))


def judge(code: bytes, language: str, *, is_file: bool, pol: dict, budget: Budget | None = None,
          name: str = "", program: str | None = None) -> list[Finding]:
    if language == "powershell":
        return judge_powershell(code, is_file=is_file, pol=pol, budget=budget, program=program)
    return judge_shell(code, is_file=is_file, pol=pol, budget=budget,
                       dialect=dialect_of(name, code) if is_file else "bash")


def render(f: Finding, where: str = "") -> str:
    out = f"{where}line {f.line}: {f.code} (tier {f.tier}) {f.message}"
    if f.text.strip():
        out += f"\n      | {f.text.strip()[:200]}"
    if f.fix.strip():
        out += f"\n      fix: {f.fix.strip()[:200]}"
    return out


# --- what a shell call would run --------------------------------------------------------------------------------------

@dataclass
class Unit:
    what: str                                               # how a refusal names it
    language: str
    code: bytes
    is_file: bool
    path: Path | None = None


_DELETES = (r"(?:(?:^|[\s;&|(`'\"/\\])(?:rm|rmdir|find|Remove-Item|del|erase|rd|ri)(?:$|[\s;&|)'\"(])"
            r"|Directory\]::Delete)")
_PREFILTER = re.compile(
    r"(?i)" + _DELETES +
    r"|\.(?:sh|bash|ksh|zsh|ps1|psm1)\b|<<|\b(?:bash|sh|dash|zsh|ksh|source|curl|wget|iex|powershell|pwsh)\b"
    r"|(?:^|[\s;&|(])\.{0,2}/?[\w.-]+/[\w./-]+|(?:^|[\s;&|(])\.\s|(?:^|[\s;&|(])\.[\\/]")
_HAS_DELETE = re.compile(r"(?i)" + _DELETES)


def needs_check(command: str) -> bool:
    """A cheap look: could this command delete, run a script or feed a shell? A false yes costs a check only."""
    return bool(_PREFILTER.search(command))


def _file_argument(args: list[str], ps: bool) -> tuple[str | None, str | None]:
    """For `bash ...` and its kin: the script file argument, or the code given with `-c`."""
    k = 0
    while k < len(args):
        p = plain(args[k], ps)
        if p == "-c" and k + 1 < len(args):
            return None, plain(args[k + 1], ps)
        if p == "--" and k + 1 < len(args):
            return args[k + 1], None
        if p in ("-o", "-O", "+o", "+O", "--rcfile", "--init-file"):
            k += 2
            continue
        if p.startswith("-") or p.startswith("+"):
            k += 1
            continue
        return args[k], None
    return None, None


def _powershell_argument(args: list[str], ps: bool) -> tuple[str | None, str | None]:
    """For `powershell ...` and `pwsh ...`: the file given with -File, or the code given with -Command."""
    k = 0
    while k < len(args):
        p = plain(args[k], ps)
        low = p.lower()
        if low.startswith("-") and len(low) > 1:
            name = low[1:]
            if "file".startswith(name) and k + 1 < len(args):
                return args[k + 1], None
            if ("command".startswith(name) or name == "c") and k + 1 < len(args):
                return None, " ".join(plain(a, ps) for a in args[k + 1:])
            if name in ("executionpolicy", "ep", "ex", "workingdirectory", "wd", "configurationname", "windowstyle",
                        "w", "inputformat", "outputformat", "of", "if", "version", "psconsolefile", "settingsfile"):
                k += 2
                continue
            k += 1
            continue
        return (args[k], None) if p.lower().endswith(PS_EXT) else (None, " ".join(plain(a, ps) for a in args[k:]))
    return None, None


def read_call(command: str, tool: str, cwd: Path) -> tuple[list[Unit], list[str]]:
    """Everything a shell call would run that can be read before it runs, and why the rest cannot.

    The command itself is always a unit. Each script file the command runs directly, and each heredoc it feeds
    to a shell or writes to a file it then runs, is another."""
    ps = tool == "PowerShell"
    units = [Unit("the command", "powershell" if ps else "shell", command.encode("utf-8"), False)]
    refusals: list[str] = []
    cmds, _ = lex(command, ps)
    here = Path(cwd)
    literals: dict[str, str] = {}
    written: dict[Path, bytes | None] = {}                  # a file this call writes: its heredoc body, or None

    def resolve(word: str) -> Path | None:
        """The file a word names, or None when the word still holds an expansion."""
        text = word
        for name, value in literals.items():
            text = re.sub(r"\$\{" + name + r"\}|\$" + name + r"(?![A-Za-z0-9_])", value.replace("\\", "\\\\"), text)
        if reduce_path(text)[1] and not ps:
            return None
        if ps and re.search(r"\$[A-Za-z_({]", text):
            return None
        p = plain(text, ps)
        if p == "~" or p.startswith("~/") or p.startswith("~\\"):
            p = str(Path.home()) + p[1:]
        return (here / p) if not os.path.isabs(p) else Path(p)

    def add_file(word: str, forced: str | None = None):
        path = resolve(word)
        if path is None:
            refusals.append(f"the script `{plain(word, ps)}` cannot be read before it runs, because its path holds "
                            "a variable set elsewhere: run it by its plain path")
            return
        if os.sep == "/" and "\\" in str(path) and not path.is_file():
            # PowerShell takes either separator on every system: `.\x.ps1` names `./x.ps1` there too.
            other = Path(str(path).replace("\\", "/"))
            if ps or forced == "powershell" or other.suffix.lower() in PS_EXT:
                path = other
        key = _norm(path)
        if key in written:
            body = written[key]
            if body is None:
                refusals.append(f"the call changes `{path.name}` and runs it in one step, so it cannot be read "
                                "before it runs: save the script, then run the file in a separate call")
                return
            language = forced or language_of(path.name, body) or ("powershell" if ps else "shell")
            units.append(Unit(f"the script `{path.name}` this call writes", language, body, True, path))
            return
        if not path.is_file():
            return                                          # the shell fails on it
        named = forced or language_of(path.name, None)      # by what runs it, or by its extension
        try:
            with path.open("rb") as handle:
                head = handle.read(256)
            language = named or language_of(path.name, head)
            if language is None:
                return                                      # a binary, or another language's script: not judged
            if path.stat().st_size > MAX_BYTES:
                refusals.append(f"the script `{path.name}` is over 1 MiB and was not read, so it was not run: "
                                "split it, or accept it in `scripts.accepted` with a reason")
                return
            data = path.read_bytes()
        except OSError as e:
            if named:
                refusals.append(f"the script `{path.name}` could not be read before it runs "
                                f"({e.__class__.__name__}), so it was not run")
            return
        units.append(Unit(f"the script `{path.name}`", language, data, True, path))

    for index, c in enumerate(cmds):
        name, args = split_command(c, ps)
        base = base_name(name)
        if not name and c.words and all(_ASSIGN.match(w) for w in c.words):
            for w in c.words:
                var, _, value = w.partition("=")
                if not reduce_path(value)[1]:
                    literals[var.rstrip("+")] = plain(value)
        targets = [t for op, t in c.redirects if op.startswith(">") or op == "&>"]
        bodies = [body for _, body, _ in c.heredocs]
        for t in targets:
            path = resolve(t)
            if path is not None:
                written[_norm(path)] = bodies[0].encode("utf-8") if bodies else None
        if base == "cd" and args and not ps:
            target = resolve(args[0])
            if target is not None:
                here = target
        if base in ("sed", "perl") and any(plain(a).startswith("-i") or plain(a) == "--in-place" for a in args):
            for a in args:
                path = resolve(a)
                if path is not None and not plain(a).startswith("-"):
                    written[_norm(path)] = None
        if base in ("tee", "cp", "mv", "install") and args:
            path = resolve(args[-1])
            if path is not None:
                written[_norm(path)] = None
        if base in ("curl", "wget"):
            for j, a in enumerate(args[:-1]):
                if plain(a) in ("-o", "-O", "--output", "--output-document"):
                    path = resolve(args[j + 1])
                    if path is not None:
                        written[_norm(path)] = None
            follower = cmds[index + 1] if c.op in ("|", "|&") and index + 1 < len(cmds) else None
            if follower is not None and base_name(split_command(follower, ps)[0]) in SHELLS + (
                    "iex", "invoke-expression") + POWERSHELLS:
                refusals.append(f"`{base}` piped into a shell runs code that cannot be read first: save the script, "
                                "then run the file in a separate call")
        if base in SHELLS:
            file_word, inline = _file_argument(args, ps)
            if inline is not None:
                units.append(Unit("the code given to `-c`", "shell", inline.encode("utf-8"), False))
            elif file_word is not None:
                add_file(file_word, "shell")
            elif bodies:
                units.append(Unit("the heredoc fed to the shell", "shell", bodies[0].encode("utf-8"), False))
        elif base in POWERSHELLS:
            file_word, inline = _powershell_argument(args, ps)
            if file_word is not None:
                add_file(file_word, "powershell")
            elif inline:
                units.append(Unit("the code given to PowerShell", "powershell", inline.encode("utf-8"), False))
        elif base in ("source", ".") and args and name in ("source", "."):
            add_file(args[0], "powershell" if ps and plain(args[0], ps).lower().endswith(PS_EXT) else None)
        elif name and (("/" in name) or ("\\" in name and ps) or name.lower().endswith(SHELL_EXT + PS_EXT)):
            add_file(c.words[len(c.words) - len(args) - 1])
    return units, refusals


def _norm(path: Path) -> Path:
    try:
        return path.resolve()
    except OSError:
        return path


def _rel(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except (OSError, ValueError):
        return path.as_posix()


def judge_call(command: str, tool: str, cwd: Path, root: Path, cfg: dict, language: str,
               seen: list | None = None, budget: Budget | None = None) -> dict:
    """The verdict on a shell call for one language: `decision` is None, `warn`, `ask` or `deny`; `detail` says
    why; `refused` lists the second-tier findings refused now, for the session to remember."""
    verdict = {"decision": None, "detail": "", "refused": []}
    if not needs_check(command):
        return verdict
    pol = policy(cfg)
    budget = budget or budget_of(pol)
    units, refusals = read_call(command, tool, Path(cwd))
    native = "powershell" if tool == "PowerShell" else "shell"
    deny = [r for r in refusals] if language == native else []
    ask, warn, remember = [], [], []
    seen_keys = {tuple(k) for k in seen or []}
    for unit in units:
        if unit.language != language:
            continue
        if not unit.is_file and not _HAS_DELETE.search(unit.code.decode("utf-8", "replace")):
            continue                                        # an inline command gets the first tier only
        rel = _rel(unit.path, root) if unit.path else ""
        if unit.path and accepted(rel, unit.code, pol):
            continue
        try:
            found = judge(unit.code, language, is_file=unit.is_file, pol=pol, budget=budget,
                          name=unit.path.name if unit.path else "")
        except ToolProblem as e:
            deny.append(f"{unit.what} was not run: {e}")
            continue
        where = f"{rel}: " if rel else ""
        first = [f for f in found if f.tier == 1]
        second = [f for f in found if f.tier == 2]
        third = [f for f in found if f.tier == 3]
        if first:
            block = f"{unit.what} was not run:\n  " + "\n  ".join(render(f, where) for f in first)
            if unit.path:
                block += ("\n  a script the project cannot change is accepted in rig.config.json, `scripts.accepted`: "
                          + json.dumps({"path": rel, "sha256": hashlib.sha256(unit.code).hexdigest(),
                                        "reason": "<why>"}))
            deny.append(block)
            continue
        fresh = [f for f in second if (rel, *f.key()) not in seen_keys]
        if fresh:
            deny.append(f"{unit.what} was not run; fix this first:\n  " + "\n  ".join(render(f, where) for f in fresh))
            remember += [[rel, *f.key()] for f in fresh]
        elif second:
            ask.append(f"{unit.what} still holds a finding it was refused for:\n  "
                       + "\n  ".join(render(f, where) for f in second))
        if third and not fresh:
            more = f"\n  and {len(third) - SHOWN} more" if len(third) > SHOWN else ""
            warn.append(f"{unit.what}:\n  " + "\n  ".join(render(f, where) for f in third[:SHOWN]) + more)
    if deny:
        verdict.update(decision="deny", detail="\n".join(deny), refused=remember)
    elif ask:
        verdict.update(decision="ask", detail="\n".join(ask + warn))
    elif warn:
        verdict.update(decision="warn", detail="\n".join(warn))
    return verdict


def judge_write(name: str, text: str, cfg: dict, budget: Budget | None = None) -> str:
    """The findings of tiers 1 to 3 in the text a write would leave in a script file, to attach as a warning."""
    data = text.encode("utf-8")
    language = language_of(name, data)
    if language is None:
        return ""
    try:
        found = judge(data, language, is_file=True, pol=policy(cfg), budget=budget, name=Path(name).name)
    except ToolProblem as e:
        return f"`{Path(name).name}` was not checked: {e}"
    if not found:
        return ""
    return (f"`{Path(name).name}` holds {len(found)} finding(s); a first-tier finding stops the script from running "
            "here, so fix it now:\n  " + "\n  ".join(render(f) for f in found))


# --- the commit gate --------------------------------------------------------------------------------------------------

def _git(root: Path, *args: str, budget: Budget) -> subprocess.CompletedProcess:
    return start(["git", "-C", str(root), *args], None, budget)


def staged_scripts(root: Path, budget: Budget) -> list[tuple[str, bytes, str]]:
    """Each staged script as (path, the staged blob's bytes, language). Read from the index, never the disk."""
    listing = _git(root, "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=ACMR", "-z", budget=budget)
    out = []
    for rel in [n for n in listing.stdout.decode("utf-8", "replace").split("\0") if n]:
        low = rel.lower()
        known = low.endswith(SHELL_EXT + PS_EXT)
        if not known and "." in rel.rsplit("/", 1)[-1]:
            continue                                        # another extension: not a script by its first line
        blob = _git(root, "show", f":{rel}", budget=budget)
        if blob.returncode != 0:
            continue
        language = language_of(rel, blob.stdout)
        if language:
            out.append((rel, blob.stdout, language))
    return out


def check(root: Path, cfg: dict) -> tuple[list[str], list[str]]:
    """The gate: (what fails the commit, what is only reported)."""
    pol = policy(cfg)
    budget = Budget(300.0)
    fails: list[str] = []
    notes: list[str] = []
    for rel, data, language in staged_scripts(root, budget):
        if accepted(rel, data, pol):
            notes.append(f"{rel}: accepted in scripts.accepted, not checked")
            continue
        try:
            found = judge(data, language, is_file=True, pol=pol, budget=budget, name=rel.rsplit("/", 1)[-1])
        except ToolProblem as e:
            fails.append(f"{rel}: not checked: {e}")
            continue
        old: set[tuple[str, str]] = set()
        if any(f.tier > 1 for f in found):
            before = _git(root, "show", f"HEAD:{rel}", budget=budget)
            if before.returncode == 0 and not accepted(rel, before.stdout, pol):
                try:
                    old = {f.key() for f in judge(before.stdout, language, is_file=True, pol=pol, budget=budget,
                                                  name=rel.rsplit("/", 1)[-1])}
                except ToolProblem:
                    old = set()
        for f in found:
            line = render(f, f"{rel}: ")
            if f.tier == 1 or f.key() not in old:
                fails.append(line)
            else:
                notes.append(line + "\n      (in the committed version already; not new)")
    return fails, notes


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig script_check", description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="the commit gate")
    ap.add_argument("files", nargs="*", help="script files to read; nothing of a file is run")
    a = ap.parse_args(argv)
    from . import config as rig_config
    try:
        root, cfg = rig_config.load()
    except rig_config.ConfigError as e:
        print(f"intellirig.script_check: {e}")
        return 1
    if a.check:
        try:
            fails, notes = check(root, cfg)
        except ToolProblem as e:
            print(f"script check: {e}")
            return 1
        for n in notes:
            print(f"script check: {n}")
        for f in fails:
            print(f"script check: {f}")
        enforce = bool(policy(cfg).get("enforce"))
        if not fails:
            print("script check: no finding in a staged script")
            return 0
        if not enforce:
            print(f"script check: {len(fails)} finding(s), reported only: set `scripts.enforce` in rig.config.json "
                  "for the gate to refuse them")
            return 0
        print(f"script check: {len(fails)} finding(s). Fix each, or accept a script the project cannot change in "
              "`scripts.accepted` with a reason")
        return 1
    if not a.files:
        ap.print_usage()
        return 2
    pol, bad = policy(cfg), 0
    for name in a.files:
        path = Path(name)
        try:
            data = path.read_bytes()
        except OSError as e:
            print(f"{name}: not read ({e.__class__.__name__})")
            bad += 1
            continue
        language = language_of(path.name, data)
        if language is None:
            print(f"{name}: neither a shell nor a PowerShell script")
            continue
        try:
            found = judge(data, language, is_file=True, pol=pol, budget=Budget(60.0), name=path.name)
        except ToolProblem as e:
            print(f"{name}: not checked: {e}")
            bad += 1
            continue
        for f in found:
            print(render(f, f"{name}: "))
        print(f"{name}: {len(found)} finding(s)" if found else f"{name}: no finding")
        bad += len(found)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
