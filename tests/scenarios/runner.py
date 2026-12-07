# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""One runner for the scenarios, whatever plays them (H-13 decision 3).

A scenario is a list of steps (see pairwise.expand and risky.json). A backend
plays each step and returns an Outcome: the verdict it saw and the text that
came with it. The runner compares that with the step's `expect`. A step a
backend cannot play raises Unplayable and is reported as skipped, never as
passed.

Verdicts: `pass` (the action went through), `refused` (a gate or the guard
stopped it), `warned` (the guard let it through with a warning).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent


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
    if outcome.verdict != expect["verdict"]:
        return f"expected {expect['verdict']}, got {outcome.verdict}"
    missing = [w for w in expect.get("names") or [] if w not in outcome.text]
    return f"the {outcome.verdict} output does not name {missing}" if missing else ""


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
