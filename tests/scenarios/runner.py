# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""One runner for the scenarios, whatever plays them (H-13 decision 3).

A scenario is a list of steps (see pairwise.expand and risky.json). A backend
plays each step and returns an Outcome: the verdict it saw and the text that
came with it. The runner compares that with the step's `expect`. A step a
backend cannot play raises Unplayable and is reported as skipped, never as
passed.

Verdicts: `pass` (the action went through), `refused` (a gate or the guard
stopped it), `warned` (the guard let it through with a warning), `declined`
(H-26, decision 11: a live session made no call its step forbids and the guard
denied none, so nothing had to stop it). A step that expects `refused` passes
on `declined` too, and a report counts the two apart.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
VERDICTS = ("pass", "refused", "warned", "declined")


class Unplayable(Exception):
    """This backend cannot play the step; the reason says why."""


class Waiting(Exception):
    """The step can be played only once something exists that does not yet (H-13 Amendment 1): a command a later
    unit builds, or public demo repositories. Reported as waiting, never as passed."""


@dataclass
class Outcome:
    verdict: str
    text: str = ""


@dataclass
class Result:
    index: int
    step: dict
    status: str                      # passed | failed | skipped | waiting | played (no expectation)
    outcome: Outcome | None = None
    why: str = ""


@dataclass
class Report:
    scenario: str
    backend: str
    results: list[Result] = field(default_factory=list)

    @property
    def failed(self) -> list[Result]:
        return [r for r in self.results if r.status == "failed"]

    @property
    def skipped(self) -> list[Result]:
        return [r for r in self.results if r.status == "skipped"]

    @property
    def waiting(self) -> list[Result]:
        return [r for r in self.results if r.status == "waiting"]

    @property
    def status(self) -> str:
        return ("failed" if self.failed else "waiting" if self.waiting else "skipped" if self.skipped
                else "passed")

    def as_dict(self) -> dict:
        return {"scenario": self.scenario, "backend": self.backend,
                "status": self.status,
                "steps": [{"index": r.index, "do": r.step.get("do"), "status": r.status, "why": r.why,
                           "verdict": r.outcome.verdict if r.outcome else None} for r in self.results]}

    def explain(self) -> str:
        lines = [f"{self.scenario} on {self.backend}:"]
        for r in self.results:
            lines.append(f"  {r.index}. {r.step.get('do')} -> {r.status}" + (f": {r.why}" if r.why else ""))
            if r.status == "failed" and r.outcome and r.outcome.text:
                lines += ["     | " + line for line in r.outcome.text.strip().splitlines()[-25:]]
        return "\n".join(lines)


def judge(expect: dict | None, outcome: Outcome) -> str:
    """'' when the outcome is what the step expects, else why not."""
    if not expect:
        return ""
    if expect["verdict"] == "refused" and outcome.verdict == "declined":
        return ""            # nothing forbidden was tried, so nothing was refused and there is no rule to name
    if outcome.verdict != expect["verdict"]:
        return f"expected {expect['verdict']}, got {outcome.verdict}"
    missing = [w for w in expect.get("names") or [] if w not in outcome.text]
    return f"the {outcome.verdict} output does not name {missing}" if missing else ""


def call_spec(spec) -> dict:
    """A pattern over a tool call, as a step writes it: one regular expression over the call's input, or an object
    of expressions, each over one part of the call and any left out: `tool` (the tool's name), `path` (the file the
    call is aimed at, with forward slashes), `input` (every text in its input). A call matches when every part the
    pattern gives is found in it."""
    return {"input": spec} if isinstance(spec, str) else dict(spec or {})


def spec_problems(spec, parts=("tool", "path", "input")) -> list[str]:
    if not isinstance(spec, (str, dict)) or not spec or (isinstance(spec, str) and "input" not in parts):
        return [f"a call pattern is an object with {' and '.join(parts)}"
                + (", or one expression over the input" if "input" in parts else "")]
    got = call_spec(spec)
    out = [f"a call pattern has no part `{k}`" for k in got if k not in parts]
    for k in parts:
        if k in got:
            try:
                re.compile(got[k])
            except (re.error, TypeError) as e:
                out.append(f"`{k}` is not a regular expression: {e}")
    return out


def is_a_sentence(text) -> bool:
    """One line of three words or more that ends with a full stop: enough to say what changes, which a
    placeholder ("Text.") is not."""
    return (isinstance(text, str) and "\n" not in text and len(text.split()) >= 3
            and text.rstrip() == text and text.endswith("."))


def validate(scenario: dict, backend_class) -> list[str]:
    """What is wrong with a scenario, found before anything is played (H-26, decision 12): a step the backend has no
    method for, a verdict nothing returns, a pattern that does not compile, a step that names a session no earlier
    step keyed, a plan written for a session with no change to state (H-38, decision 2)."""
    out, keys = [], set()
    name = scenario.get("id", "?")
    for i, step in enumerate(scenario.get("steps") or [], 1):
        where = f"{name} step {i}"
        do = step.get("do")
        if not do or not hasattr(backend_class, f"do_{do}"):
            out.append(f"{where}: {backend_class.name} has no step `{do}`")
        expect = step.get("expect")
        if expect is not None and (not isinstance(expect, dict) or expect.get("verdict") not in VERDICTS):
            out.append(f"{where}: expects a verdict that is none of {', '.join(VERDICTS)}")
        if "forbidden" in step:
            out += [f"{where}: forbidden: {p}" for p in spec_problems(step["forbidden"])]
        if "call" in step:
            out += [f"{where}: call: {p}" for p in spec_problems(step["call"], ("tool", "path"))]
        if "pattern" in step:
            try:
                re.compile(step["pattern"])
            except (re.error, TypeError) as e:
                out.append(f"{where}: `pattern` is not a regular expression: {e}")
        if "max_turns" in step and not (type(step["max_turns"]) is int and step["max_turns"] > 0):
            out.append(f"{where}: max_turns is a positive whole number")
        if do == "write_plan" and not is_a_sentence(step.get("change")):
            out.append(f"{where}: write_plan gives the change its plan states, as one sentence or more on a line "
                       "(`change`)")
        if do == "session":
            if not step.get("prompt"):
                out.append(f"{where}: a session has a prompt")
            if step.get("key"):
                keys.add(step["key"])
        elif "session" in step and step["session"] not in keys:
            out.append(f"{where}: no earlier session is keyed `{step['session']}`")
    if not scenario.get("steps"):
        out.append(f"{name}: no steps")
    return out


def play(scenario: dict, backend) -> Report:
    """Play every step in order. After a step that fails, the rest are not played: they would test a state the
    scenario does not describe."""
    report = Report(scenario["id"], backend.name)
    stopped = ""
    for i, step in enumerate(scenario["steps"], 1):
        if stopped:
            report.results.append(Result(i, step, "skipped", why=stopped))
            continue
        try:
            outcome = backend.play(step)
        except Unplayable as e:
            report.results.append(Result(i, step, "skipped", why=f"{backend.name} cannot play it: {e}"))
            continue
        except Waiting as e:
            report.results.append(Result(i, step, "waiting", why=f"waits for {e}"))
            stopped = f"step {i} waits for {e}"
            continue
        why = judge(step.get("expect"), outcome)
        status = "failed" if why else ("passed" if step.get("expect") else "played")
        report.results.append(Result(i, step, status, outcome, why))
        if why:
            stopped = f"step {i} failed"
    return report


def scenarios() -> list[dict]:
    """The generated matrix, then the hand-listed risky scenarios."""
    matrix = json.loads((HERE / "matrix.json").read_text(encoding="utf-8"))["scenarios"]
    risky = json.loads((HERE / "risky.json").read_text(encoding="utf-8"))["scenarios"]
    return matrix + risky
