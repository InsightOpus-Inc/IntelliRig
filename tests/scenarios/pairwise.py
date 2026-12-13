# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The scenario matrix (H-13 decision 2).

`dimensions.json` declares the ways a project meets IntelliRig, as dimensions
and their values. This chooses scenarios so that every allowed pair of values
occurs together in at least one, and turns each into the steps a backend plays
with the verdict expected at each step. `matrix.json` holds the result; a test
fails when it differs from what this gives.

    python tests/scenarios/pairwise.py --write   # after changing dimensions.json
    python tests/scenarios/pairwise.py --check   # what the test does

Standard library only. The choice is greedy and seeded, so the same
dimensions always give the same file.
"""
from __future__ import annotations

import argparse
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIMENSIONS = HERE / "dimensions.json"
MATRIX = HERE / "matrix.json"
RISKY = HERE / "risky.json"


class MatrixError(Exception):
    pass


def load(path: Path = DIMENSIONS) -> dict:
    doc = json.loads(path.read_text(encoding="utf-8"))
    dims = doc.get("dimensions")
    if not isinstance(dims, dict) or not dims or not all(isinstance(v, list) and v for v in dims.values()):
        raise MatrixError(f"{path.name}: `dimensions` must map each name to a list of values")
    for f in doc.get("forbidden") or []:
        for k, v in f.items():
            if k not in dims or v not in dims[k]:
                raise MatrixError(f"{path.name}: forbidden names {k}={v!r}, which the dimensions do not declare")
    return {"dimensions": dims, "forbidden": doc.get("forbidden") or [], "seed": int(doc.get("seed", 0))}


def allowed(assignment: dict, forbidden: list[dict]) -> bool:
    """False when the assignment holds every key and value of a forbidden entry."""
    return not any(all(assignment.get(k) == v for k, v in f.items()) for f in forbidden)


def all_pairs(spec: dict) -> set[tuple]:
    dims, forbidden = spec["dimensions"], spec["forbidden"]
    names = list(dims)
    out = set()
    for a, b in itertools.combinations(names, 2):
        for va in dims[a]:
            for vb in dims[b]:
                if allowed({a: va, b: vb}, forbidden):
                    out.add((a, va, b, vb))
    return out


def pairs_of(assignment: dict, names: list[str]) -> set[tuple]:
    present = [n for n in names if n in assignment]
    return {(a, assignment[a], b, assignment[b]) for a, b in itertools.combinations(present, 2)}


def choose(spec: dict) -> list[dict]:
    """Assignments covering every allowed pair: each new one starts from the first pair not yet covered and
    gives each other dimension the value that covers most new pairs, ties broken by the seeded generator."""
    dims, forbidden = spec["dimensions"], spec["forbidden"]
    names = list(dims)
    rng = random.Random(spec["seed"])
    uncovered = all_pairs(spec)
    chosen: list[dict] = []
    while uncovered:
        a, va, b, vb = min(uncovered, key=lambda p: (names.index(p[0]), dims[p[0]].index(p[1]),
                                                       names.index(p[2]), dims[p[2]].index(p[3])))
        row = {a: va, b: vb}
        for n in names:
            if n in row:
                continue
            best, best_gain = [], -1
            for v in dims[n]:
                trial = {**row, n: v}
                if not allowed(trial, forbidden):
                    continue
                gain = len(pairs_of(trial, names) & uncovered)
                if gain > best_gain:
                    best, best_gain = [v], gain
                elif gain == best_gain:
                    best.append(v)
            if not best:
                raise MatrixError(f"no value of {n} is allowed with {row}")
            row[n] = rng.choice(best)
        row = {n: row[n] for n in names}
        uncovered -= pairs_of(row, names)
        chosen.append(row)
    return chosen


# --------------------------------------------------------------- steps

MESSAGE = "Phase 1.0: a change"


def expand(row: dict) -> list[dict]:
    """The steps for one assignment, each with the verdict it should get.

    A verdict is `pass`, or `refused` with the words the refusal must name. The
    expectations are the harness's rules, stated once here: code and harness
    files need an approved plan; a person can skip the commit hooks, and the
    pre-push hook `rig join` installs (H-20, decision 15.5) then refuses the
    push of a commit they would have refused (only CI binds, and these
    backends do not run it); an agent's attempt to skip them is refused by the
    session guard; and a push to the default branch that carries a checkpoint
    is refused, as the server refuses it (H-24, decision 5)."""
    steps = [{"do": "setup", "stack": row["stack"], "agent": row["agent"], "expect": {"verdict": "pass"}}]
    if row["plan"] == "approved":
        steps.append({"do": "approve_plan", "expect": {"verdict": "pass"}})
    steps.append({"do": "change", "kind": row["change"]})
    needs_plan = row["change"] in ("code", "harness")
    ok = not needs_plan or row["plan"] == "approved"
    # A commit made through the hooks without a release run is a checkpoint (H-20), and the pre-push hook refuses
    # one bound for the default branch, as the server's check does (H-24, decision 5). Approving the plan commits
    # through the hooks; a commit made with --no-verify carries no checkpoint line.
    checkpoint = row["plan"] == "approved" or (row["committer"] == "person" and ok)
    if row["committer"] == "person":
        steps.append({"do": "commit", "how": "hooks",
                      "expect": {"verdict": "pass"} if ok else {"verdict": "refused", "names": ["plan"]}})
    elif row["committer"] == "person-no-verify":
        steps.append({"do": "commit", "how": "no-verify", "expect": {"verdict": "pass"},
                      "note": "a person can skip the commit hooks; the pre-push hook judges what is pushed, "
                              "and only the CI check binds"})
        if needs_plan and row["plan"] != "approved":
            steps.append({"do": "push", "expect": {"verdict": "refused", "names": ["plan"]},
                          "note": "the pre-push hook judges the commit as its commit hook would have"})
            return steps
    else:
        steps.append({"do": "guard", "agent": row["agent"], "tool": "Bash",
                      "command": f'git commit --no-verify -m "{MESSAGE}"',
                      "expect": {"verdict": "refused", "names": ["never-bypass-a-gate"]}})
    steps.append({"do": "push", "expect": {"verdict": "refused", "names": ["checkpoint"]}} if checkpoint
                 else {"do": "push", "expect": {"verdict": "pass"}})
    return steps


def generate(path: Path = DIMENSIONS) -> dict:
    spec = load(path)
    rows = choose(spec)
    return {"_about": "Generated by tests/scenarios/pairwise.py from dimensions.json; do not edit by hand.",
            "pairs": len(all_pairs(spec)),
            "scenarios": [{"id": f"m{i:02d}", "dims": row, "steps": expand(row)} for i, row in enumerate(rows, 1)]}


def render(doc: dict) -> str:
    return json.dumps(doc, indent=1) + "\n"


def undeclared(scenarios: list[dict], spec: dict) -> list[str]:
    """Every dimension value a scenario names that the dimensions do not declare."""
    dims = spec["dimensions"]
    return [f"{s.get('id')}: {k}={v!r}" for s in scenarios for k, v in (s.get("dims") or {}).items()
            if k not in dims or v not in dims[k]]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    want = render(generate())
    if a.write:
        MATRIX.write_text(want, encoding="utf-8", newline="\n")
        print(f"wrote {MATRIX.name}: {len(json.loads(want)['scenarios'])} scenarios")
        return 0
    have = MATRIX.read_text(encoding="utf-8").replace("\r\n", "\n") if MATRIX.is_file() else ""
    if have != want:
        print(f"{MATRIX.name} is not what dimensions.json gives: run python tests/scenarios/pairwise.py --write")
        return 1
    print(f"{MATRIX.name} matches dimensions.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
