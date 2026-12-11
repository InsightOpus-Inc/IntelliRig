# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""0.17.0: the harness binds through CI, and every test run is traced (H-20, decision 10).

What the update itself brings, as for any update: the guard's new entries proposed for `rig seeds review`, the
`pre-push` hook (written by the next `rig join` in each clone), and the offers it asks yes or no: the CI workflow
`.github/workflows/intellirig.yml`, and the tested-commit article for the constitution (written into a draft, shown
for a person to ratify when it is ratified).

What this migration adds, which no update step writes:
- in project mode, the committed test-run log (`paths.test_runs`), empty, where there is none: from now on each
  release run writes a line to it, and a commit made without one says it is a checkpoint (`Rig-Tested: no
  (checkpoint)`);
- what to do next, told to the owner: run `rig join` in each clone for the pre-push hook, and protect the default
  branch with the workflow's check once it is merged.

Personal mode keeps its records under `rig/`, which the clone's exclude file hides; nothing is added to the
team's files.
"""
from __future__ import annotations

import json

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "migration to 0.17.0: the committed test-run log, and the steps that bind the harness through CI",
}

ID = "0.17.0-ci"
TARGET = "0.17.0"
SUMMARY = "every release run is recorded in the test-run log, and the harness binds through CI"

DEFAULT_LOG = "rig/records/test-runs.jsonl"


def plan(tree, ctx) -> list[str]:
    raw = json.loads(tree.read_text("rig.config.json"))
    personal = raw.get("mode") == "personal"
    log = (raw.get("paths") or {}).get("test_runs") or DEFAULT_LOG
    notes = []
    if not personal and not tree.exists(log):
        tree.write(log, "")
        notes.append(f"added the test-run log, {log}, empty: each release run writes a line to it, and a commit made "
                     "without a passing release run says it is a checkpoint (`Rig-Tested: no (checkpoint)`)")
    notes.append("run `rig join` in each clone: it writes the new pre-push hook, which runs the check CI runs before "
                 "a push")
    if not personal:
        notes.append("once the CI workflow (.github/workflows/intellirig.yml) is merged, require its check on the "
                     "default branch (BOOTSTRAP.md, the team section): the check nobody skips")
    return notes
