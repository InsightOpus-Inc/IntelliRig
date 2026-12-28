# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The CI workflow that makes an adopted harness binding, and the CODEOWNERS block that protects it (H-20, decision 12).

A member can skip the local layers: not run `rig join`, switch hooks off, commit with `--no-verify`. The server is
the layer nobody skips: `rig gates --ci` judges each commit of a pull request as its commit hook would have. This
module writes the workflow that runs it, on `pull_request`, `pull_request_review` (a role's ruling given as a review,
H-25), `merge_group` and pushes to the default branch, with the
pinned version of IntelliRig, and prints the suggested CODEOWNERS block. It never writes CODEOWNERS: who maintains
the harness is the team's to say.

The workflow runs on `pull_request`, never `pull_request_target`: the latter runs the base branch's workflow, so a
removal would pass with no administrator, and it runs the pull request's code (the tests among the gates) with the
repository's secrets.
"""
from __future__ import annotations

from pathlib import Path

from . import __version__

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "the CI workflow that runs rig gates --ci, and the suggested CODEOWNERS block for the harness",
}

PATH = ".github/workflows/intellirig.yml"
# Each action pinned by the commit its release tag named when this version was made (decision 15.2): a tag can be
# moved, a commit cannot. The tag is kept beside it, for a person reading the file.
ACTIONS = {"checkout": ("actions/checkout", "3d3c42e5aac5ba805825da76410c181273ba90b1", "v7.0.1"),
           "setup-python": ("actions/setup-python", "6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", "v7.1.0")}
CODEOWNERS_PLACEHOLDER = "@your-org/harness-maintainers"


def wheel_hash() -> str | None:
    """The sha256 of the wheel this IntelliRig was installed from, when it was installed from one."""
    import hashlib
    from .init import installed_from
    how, wheel = installed_from()
    if how != "wheel" or not wheel or not Path(wheel).is_file():
        return None
    return hashlib.sha256(Path(wheel).read_bytes()).hexdigest()


def _install(how: str, sha256: str | None = None) -> list[str]:
    """The steps that install the pinned IntelliRig the way the project's setup declares it: by version, and by
    hash where one is known (uv's lock holds it for a pyproject; otherwise the wheel this version came from)."""
    pinned = f"intellirig=={__version__}"
    if how == "pyproject":
        return ["      - name: Install the project's harness group (pinned IntelliRig)",
                "        run: |",
                "          python -m pip install uv",
                "          uv sync --group harness",
                "          echo \"$PWD/.venv/bin\" >> \"$GITHUB_PATH\""]
    if sha256:
        steps = ["      - name: Install the pinned IntelliRig, by version and hash",
                 "        run: |",
                 f"          echo '{pinned} --hash=sha256:{sha256}' > \"$RUNNER_TEMP/intellirig.txt\"",
                 "          python -m pip install --require-hashes -r \"$RUNNER_TEMP/intellirig.txt\""]
    else:
        steps = ["      - name: Install the pinned IntelliRig by version (it was not installed from a wheel here, "
                 "so there is no hash to pin)",
                 f"        run: python -m pip install \"{pinned}\""]
    if how == "requirements-dev":                    # the hashed IntelliRig first, so the file's line is met by it
        steps += ["      - name: Install the development requirements",
                  "        run: python -m pip install -r requirements-dev.txt"]
    return steps


def default_branch(root: Path) -> str:
    """The branch pushes are judged on: the remote's default, else this clone's current branch, else main."""
    import subprocess
    run = lambda *a: subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True,   # noqa: E731
                                    stdin=subprocess.DEVNULL)
    r = run("symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if r.returncode == 0 and "/" in r.stdout.strip():
        return r.stdout.strip().split("/", 1)[1]
    r = run("branch", "--show-current")
    return r.stdout.strip() or "main"


def text(how: str, branch: str = "main", sha256: str | None = None) -> str:
    """The workflow file, for a project whose requirement is declared as `how` (init's `ecosystem`). It runs on every
    pull request, review of one (H-25: a review can satisfy a role), merge group and push to the default branch, checks out the full history, and has no `paths`
    filter and no skip, so the required check is never left pending (decision 15.2)."""
    checkout, setup = ACTIONS["checkout"], ACTIONS["setup-python"]
    lines = [
        f"# Written by IntelliRig {__version__} (rig init, rig promote): the harness's gates, run on the server.",
        "# A member can skip the local hooks; this check is the one gate nobody skips once the branch protection",
        "# requires it. It is a file of the harness: change it only with a harness-log entry naming it.",
        "# rig update writes this file again for each version, and names every line it replaces: a step added",
        "# here is put back by hand after an update.",
        "# It runs on pull_request, never pull_request_target, so a pull request cannot run with the base",
        "# branch's workflow or with the repository's secrets.",
        "name: intellirig",
        "",
        "on:",
        "  pull_request:",
        "  pull_request_review:",
        "    types: [submitted, edited, dismissed]",
        "  merge_group:",
        "  push:",
        f"    branches: [{branch}]",
        "",
        "permissions:",
        "  contents: read",
        "  pull-requests: read",
        "",
        "jobs:",
        "  gates:",
        "    name: intellirig",
        "    runs-on: ubuntu-latest",
        "    steps:",
        f"      - uses: {checkout[0]}@{checkout[1]}  # {checkout[2]}",
        "        with:",
        "          fetch-depth: 0",
        f"      - uses: {setup[0]}@{setup[1]}  # {setup[2]}",
        "        with:",
        "          python-version: \"3.12\"",
        *_install(how, sha256),
        "      - name: Judge each commit as its commit hook would have",
        "        env:",
        "          EVENT: ${{ github.event_name }}",
        "          PR_BASE: ${{ github.event.pull_request.base.sha }}",
        "          PR_HEAD: ${{ github.event.pull_request.head.sha }}",
        "          MG_BASE: ${{ github.event.merge_group.base_sha }}",
        "          MG_HEAD: ${{ github.event.merge_group.head_sha }}",
        "          PUSH_BEFORE: ${{ github.event.before }}",
        "          PUSH_AFTER: ${{ github.sha }}",
        "        run: |",
        "          landing=\"--landing\"",
        "          case \"$EVENT\" in",
        "            pull_request|pull_request_review) range=\"$PR_BASE..$PR_HEAD\"; landing=\"\" ;;",
        "            merge_group)  range=\"$MG_BASE..$MG_HEAD\" ;;",
        "            *)            range=\"$PUSH_BEFORE..$PUSH_AFTER\" ;;",
        "          esac",
        "          rig gates --ci $landing \"$range\"",
        "      # H-25: a pull request that changes a role's files waits for a holder of the role to approve what",
        "      # would be merged. Passes when the project declares no roles.",
        "      - name: Hold the merge to each role's ruling",
        "        if: github.event_name == 'pull_request' || github.event_name == 'pull_request_review'",
        "        env:",
        "          GITHUB_TOKEN: ${{ github.token }}",
        "          PR_BASE: ${{ github.event.pull_request.base.sha }}",
        "          PR_HEAD: ${{ github.event.pull_request.head.sha }}",
        "          PR_NUMBER: ${{ github.event.pull_request.number }}",
        "        run: rig roles --ci \"$PR_BASE\" \"$PR_HEAD\" \"$PR_NUMBER\"",
    ]
    return "\n".join(lines) + "\n"


def replaced(root: Path, how: str) -> list[str]:
    """The lines of the workflow on disk that the file `write` is about to write does not hold, in the file's order,
    each once: what an update takes out, the pinned version's own lines and any step a project added among them
    (H-39, decision 12). Empty where there is no file, or the file is already the one `write` would write."""
    path = root / PATH
    if not path.is_file():
        return []
    new = set(text(how, default_branch(root), wheel_hash()).splitlines())
    out: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip() and line not in new and line not in out:
            out.append(line)
    return out


def replaced_note(lines: list[str], would: bool = False) -> str:
    """What `rig update` says of the lines it replaces, after a real run and in a dry run."""
    head = (f"{PATH}: would replace {len(lines)} line(s) the new file does not hold:" if would
            else f"it replaced {len(lines)} line(s) the new file does not hold:")
    return "\n".join([head, *(f"  | {ln}" for ln in lines)])


def write(root: Path, how: str) -> bool:
    """Write the workflow; True when it changed. The surface lists it under `record_required_for`."""
    path = root / PATH
    new = text(how, default_branch(root), wheel_hash())
    if path.is_file() and path.read_text(encoding="utf-8") == new:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(new, encoding="utf-8", newline="\n")
    return True


def declare(surface: dict) -> dict:
    """The surface with the workflow among the files that change only with a record."""
    out = dict(surface)
    guarded = list(out.get("record_required_for") or [])
    if PATH not in guarded:
        guarded.append(PATH)
    out["record_required_for"] = guarded
    return out


def codeowners(cfg: dict, surface: dict | None = None) -> str:
    """The suggested CODEOWNERS block for the harness's paths, with a placeholder for the maintainers. Printed, not
    written: with "Require review from Code Owners" in the branch protection, a pull request cannot change the
    workflow that judges it without a maintainer's review."""
    paths = [PATH, "rig.config.json", "rig/", cfg["paths"]["gates_manifest"],
             *sorted(((surface or {}).get("settings_files") or {}))]
    seen: list[str] = []
    for p in paths:
        if p not in seen:
            seen.append(p)
    width = max(len(p) for p in seen) + 2
    lines = ["# IntelliRig: the harness's files, reviewed by its maintainers. Replace the placeholder with the team",
             "# or people who maintain the harness, and require review from Code Owners in the branch protection."]
    lines += [f"/{p.ljust(width)}{CODEOWNERS_PLACEHOLDER}" for p in seen]
    return "\n".join(lines) + "\n"
