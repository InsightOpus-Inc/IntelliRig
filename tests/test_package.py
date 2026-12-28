"""IntelliRig as a package: the wheel, its installation, and a project that uses it with no IntelliRig code in
its tree. Everything runs from a wheel built from this clone, installed into temporary virtual environments;
nothing is installed into the Python that runs the suite."""
import hashlib
import json
import os
import shutil
import stat
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import __version__                                             # noqa: E402

WINDOWS = os.name == "nt"
WHEEL_NAME = f"intellirig-{__version__}-py3-none-any.whl"
CLEAN = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "CLAUDE_PROJECT_DIR") and not k.startswith("RIG_")}
CLEAN.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_NAME="t",
             GIT_COMMITTER_EMAIL="t@example.com", RIG_COMMAND_DIR="-", PYTHONDONTWRITEBYTECODE="1")


def said(stdout: str) -> dict:
    """What the Claude Code guard told the hook, as a decision: it prints nothing to allow, and context with no
    decision to allow with a warning (H-13 Amendment 5)."""
    import json as _json
    spec = (_json.loads(stdout) if stdout.strip() else {}).get("hookSpecificOutput") or {}
    return {"hookEventName": "PreToolUse", "permissionDecision": "allow", **spec}


def bin_dir(venv: Path) -> Path:
    return venv / ("Scripts" if WINDOWS else "bin")


def python_of(venv: Path) -> Path:
    return bin_dir(venv) / ("python.exe" if WINDOWS else "python")


def env_for(venv: Path | None) -> dict:
    """The environment of a person whose shell has the venv activated, or (None) has no IntelliRig at all."""
    env = dict(CLEAN)
    # Any other rig on PATH (an older launcher in the home folder) is left out: "absent from PATH" means absent.
    path = [p for p in env.get("PATH", "").split(os.pathsep)
            if p and not any((Path(p) / n).exists() for n in ("rig", "rig.exe", "rig.cmd"))]
    env["PATH"] = os.pathsep.join(([str(bin_dir(venv))] if venv else []) + path)
    return env


def make_venv(where: Path, wheel: Path) -> Path:
    """A venv that sees the suite's PyYAML (no network), with the wheel installed from the folder alone."""
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(where)], check=True, capture_output=True)
    r = subprocess.run([str(python_of(where)), "-m", "pip", "install", "-q", "--no-index", "--no-deps", str(wheel)],
                       capture_output=True, text=True, env=env_for(None))
    assert r.returncode == 0, r.stdout + r.stderr
    return where


def site_package(venv: Path) -> Path:
    r = subprocess.run([str(python_of(venv)), "-c", "import intellirig, pathlib; print(pathlib.Path(intellirig.__file__).parent)"],
                       capture_output=True, text=True, env=env_for(venv), cwd=venv)
    return Path(r.stdout.strip())


def rig(venv, cwd, *args):
    return subprocess.run(["rig", *map(str, args)], cwd=cwd, capture_output=True, text=True, env=env_for(venv),
                          shell=WINDOWS)


def git(cwd, *args, venv=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, env=env_for(venv))


@pytest.fixture(scope="module")
def wheel(tmp_path_factory):
    out = tmp_path_factory.mktemp("wheel")
    # Built from a copy: a build writes build/ and an egg-info beside the source, and the release suite runs its
    # shards at once, so a build in the repository would meet another shard's (A26).
    src = tmp_path_factory.mktemp("source") / "intellirig"
    shutil.copytree(SOURCE, src, ignore=shutil.ignore_patterns(
        ".git", "build", "dist", "*.egg-info", "__pycache__", ".pytest_cache", ".benchmarks", ".venv", "venv"))
    r = subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-q", "-w", str(out), str(src)],
                       capture_output=True, text=True, env=CLEAN)
    assert r.returncode == 0, r.stdout + r.stderr
    return out / WHEEL_NAME


@pytest.fixture(scope="module")
def venv(wheel, tmp_path_factory):
    return make_venv(tmp_path_factory.mktemp("venv") / "v", wheel)


def new_project(where: Path, files: dict[str, str]) -> Path:
    where.mkdir(parents=True)
    for rel, text in files.items():
        (where / rel).parent.mkdir(parents=True, exist_ok=True)
        (where / rel).write_text(text)
    git(where, "init", "-q")
    git(where, "config", "core.autocrlf", "false")
    git(where, "add", "-A")
    git(where, "commit", "-qm", "the product so far")
    return where


def init(venv, project, answers):
    a = project.parent / f"{project.name}-answers.json"
    a.write_text(json.dumps(answers))
    r = rig(venv, project, "init", "--answers", a)
    assert r.returncode == 0, r.stdout + r.stderr
    return r


# ------------------------------------------------------------------------------- A1: the wheel

def test_the_wheel_holds_the_package_and_its_shipped_data_and_nothing_else(wheel):
    names = zipfile.ZipFile(wheel).namelist()
    assert all(n.startswith(("intellirig/", f"intellirig-{__version__}.dist-info/")) for n in names), \
        [n for n in names if not n.startswith("intellirig")]
    for needle in ("intellirig/__main__.py", "intellirig/guard.py", "intellirig/packs/supply_chain/sweep.py",
                   "intellirig/script_check.py", "intellirig/ps_script_check.ps1",               # H-27, A21
                   "intellirig/_shipped/adapters/claude-code/rig_guard.py", "intellirig/_shipped/seeds/guard/rules.json",
                   "intellirig/_shipped/seeds/rules/practice/never-bypass-a-gate.md",
                   "intellirig/_shipped/seeds/rules/practice/state-the-precondition-with-the-instruction.md",
                   "intellirig/_shipped/seeds/templates/plan.md", "intellirig/_shipped/seeds/LICENSE",
                   f"intellirig-{__version__}.dist-info/licenses/seeds/LICENSE",
                   "intellirig/_shipped/core/surface.example.json", "intellirig/_shipped/LICENSE", "intellirig/_shipped/NOTICE"):
        assert needle in names, needle
    assert not any("/tests/" in n or n.endswith(".pyc") or "rules/local/" in n or "guard-rules.json" in n for n in names)
    meta = zipfile.ZipFile(wheel).read(f"intellirig-{__version__}.dist-info/entry_points.txt").decode()
    assert "rig = intellirig.__main__:main" in meta and "intellirig = intellirig.__main__:main" in meta
    assert "Root-Is-Purelib: true" in zipfile.ZipFile(wheel).read(f"intellirig-{__version__}.dist-info/WHEEL").decode()


def test_the_wheel_carries_what_its_index_page_shows(wheel):
    """A20: the README as the long description, and the links, so the index page is not blank."""
    from email.parser import Parser
    meta = Parser().parsestr(zipfile.ZipFile(wheel).read(f"intellirig-{__version__}.dist-info/METADATA").decode())
    readme = (SOURCE / "README.md").read_text(encoding="utf-8")
    assert meta["Description-Content-Type"] == "text/markdown"
    assert " ".join(meta.get_payload().split()) == " ".join(readme.split()) and "\n# intellirig\n" in readme
    assert "not on PyPI" not in meta.get_payload() and "not yet published" not in meta.get_payload()   # H-31, 18
    repo = "https://github.com/InsightOpus-Inc/IntelliRig"
    urls = meta.get_all("Project-URL")
    # H-39 A9, decision 14: the page's first two links open the site, which answered when the unit was built; the
    # other three stay on the repository.
    assert dict(u.split(", ", 1) for u in urls) == {
        "Homepage": "https://intellirig.dev/", "Documentation": "https://intellirig.dev/docs/",
        "Source": repo, "Issues": f"{repo}/issues", "Changelog": f"{repo}/blob/main/docs/history/change-log.md"}, urls
    assert "(https://intellirig.dev/)" in readme                       # and the README names the site
    assert all(u.split(", ", 1)[1].startswith("https://") for u in urls), urls
    # Article 10: the code is Apache 2.0; the seeds are CC0 1.0, kept apart in seeds/ with their own LICENSE.
    assert meta["License-Expression"] == "Apache-2.0 AND CC0-1.0" and meta["Keywords"] and meta.get_all("Classifier")
    # H-38, decision 6: the index shows the description away from this repository, so every image in it is linked
    # by a full address; a relative one points nowhere there (the mark on the page of 0.25.4).
    import re
    page = meta.get_payload()
    images = re.findall(r'\b(?:src|srcset)="([^"]*)"', page) + re.findall(r"!\[[^\]]*\]\(([^)\s]*)", page)
    assert len(images) >= 3 and [i for i in images if not i.startswith("https://")] == []
    # H-38, decision 7: the classifiers name each minor version from the oldest `Requires-Python` admits, which is
    # the oldest Python tier 1 runs, with none left out up to the newest they name.
    minors = sorted(int(c.rsplit(".", 1)[1]) for c in meta.get_all("Classifier")
                    if re.fullmatch(r"Programming Language :: Python :: 3\.\d+", c))
    assert "Programming Language :: Python :: 3.10" in meta.get_all("Classifier")
    assert minors == list(range(minors[0], minors[-1] + 1)) and len(minors) > 1, minors
    assert meta["Requires-Python"] == f">=3.{minors[0]}"
    workflow = (SOURCE / ".github/workflows/tests.yml").read_text(encoding="utf-8")
    ran = {int(n) for n in re.findall(r'python(?:-version)?"?\s*:\s*"3\.(\d+)"', workflow)}
    assert ran and min(ran) == minors[0], (ran, minors)


# --------------------------------------------------------------- P1: installed from a folder, offline, by hash

def stand_in_shellcheck(folder: Path) -> Path:
    """A wheel named shellcheck-py that puts a `shellcheck` file beside Python. A stand-in: the suite reaches no
    index, so the real package cannot be fetched here. It is never run."""
    name, version = "shellcheck_py", "9999.0"
    info = f"{name}-{version}.dist-info"
    files = {f"{name}-{version}.data/scripts/shellcheck": "#!python\nprint('a stand-in for ShellCheck')\n",
             f"{info}/METADATA": f"Metadata-Version: 2.1\nName: shellcheck-py\nVersion: {version}\n",
             f"{info}/WHEEL": "Wheel-Version: 1.0\nGenerator: intellirig-tests\nRoot-Is-Purelib: true\nTag: py3-none-any\n"}
    path = folder / f"{name}-{version}-py3-none-any.whl"
    with zipfile.ZipFile(path, "w") as z:
        for rel, text in files.items():
            z.writestr(rel, text)
        z.writestr(f"{info}/RECORD", "".join(f"{rel},,\n" for rel in [*files, f"{info}/RECORD"]))
    return path


def test_the_shellcheck_extra_brings_a_shellcheck_the_check_finds_beside_that_python(wheel, tmp_path):
    """H-27, row A21: `pip install "intellirig[shellcheck]"`."""
    meta = zipfile.ZipFile(wheel).read(f"intellirig-{__version__}.dist-info/METADATA").decode()
    assert "Provides-Extra: shellcheck" in meta
    assert any(ln.startswith("Requires-Dist: shellcheck-py>=0.11") and "extra" in ln for ln in meta.splitlines()), meta
    links = tmp_path / "links"
    links.mkdir()
    shutil.copy(wheel, links)
    stand_in_shellcheck(links)
    v = tmp_path / "v"
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(v)], check=True, capture_output=True)
    # `eager`, so that a shellcheck-py the suite's own Python already holds does not satisfy the extra from outside.
    r = subprocess.run([str(python_of(v)), "-m", "pip", "install", "-q", "--no-index", "--find-links", str(links),
                        "--upgrade", "--upgrade-strategy", "eager", f"intellirig[shellcheck]=={__version__}"],
                       capture_output=True, text=True, env=env_for(None))
    assert r.returncode == 0, r.stdout + r.stderr
    probe = "from intellirig import script_check; print(script_check.find_shellcheck() or '')"
    found = subprocess.run([str(python_of(v)), "-c", probe], capture_output=True, text=True,
                           env={**env_for(None), "PATH": str(bin_dir(v))}, stdin=subprocess.DEVNULL)
    assert found.returncode == 0, found.stderr
    where = found.stdout.strip()
    assert where and Path(where).parent.resolve() == bin_dir(v).resolve(), where
    assert (site_package(v) / "ps_script_check.ps1").is_file()                    # the helper, beside the check


def test_pip_installs_from_a_folder_by_hash_and_refuses_a_wrong_one(wheel, tmp_path):
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    v = tmp_path / "v"
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(v)], check=True, capture_output=True)
    pip = [str(python_of(v)), "-m", "pip", "install", "-q", "--no-index", "--no-deps", "--find-links", str(wheel.parent),
           "--require-hashes", "-r"]
    bad = tmp_path / "bad.txt"
    bad.write_text(f"intellirig=={__version__} --hash=sha256:{'0' * 64}\n")
    refused = subprocess.run([*pip, str(bad)], capture_output=True, text=True, env=env_for(None))
    assert refused.returncode != 0 and "DO NOT MATCH THE HASHES" in refused.stdout + refused.stderr
    good = tmp_path / "good.txt"
    good.write_text(f"intellirig=={__version__} --hash=sha256:{digest}\n")
    ok = subprocess.run([*pip, str(good)], capture_output=True, text=True, env=env_for(None))
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert rig(v, tmp_path, "--version").stdout.strip() == f"intellirig {__version__}"


@pytest.mark.skipif(not shutil.which("uv"), reason="uv is not installed on this machine")
def test_uv_installs_from_a_folder_by_hash_offline(wheel, tmp_path):
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    v = tmp_path / "v"
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(v)], check=True, capture_output=True)
    req = tmp_path / "req.txt"
    req.write_text(f"intellirig=={__version__} --hash=sha256:{digest}\n")
    r = subprocess.run(["uv", "pip", "install", "--python", str(python_of(v)), "--offline", "--no-index", "--no-deps",
                        "--find-links", str(wheel.parent), "--require-hashes", "-r", str(req)],
                       capture_output=True, text=True, env=env_for(None))
    assert r.returncode == 0, r.stdout + r.stderr
    req.write_text(f"intellirig=={__version__} --hash=sha256:{'0' * 64}\n")
    refused = subprocess.run(["uv", "pip", "install", "--python", str(python_of(v)), "--offline", "--no-index", "--no-deps",
                              "--reinstall", "--find-links", str(wheel.parent), "--require-hashes", "-r", str(req)],
                             capture_output=True, text=True, env=env_for(None))
    assert refused.returncode != 0 and "hash" in (refused.stdout + refused.stderr).lower()


# ------------------------------------------------- A3: rig init from the wheel, in projects of three stacks

STACKS = {
    "python": ({"pyproject.toml": '[project]\nname = "demo"\nversion = "0.1"\n', "demo/__init__.py": "x = 1\n"},
               "pyproject.toml", 'harness = ["intellirig=='),
    "node": ({"package.json": '{"name": "demo", "version": "0.1.0"}\n', "index.js": "module.exports = 1\n"},
             "README.md", "uv tool install intellirig=="),
    "go": ({"go.mod": "module example.com/demo\n\ngo 1.22\n", "main.go": "package main\n\nfunc main() {}\n"},
           "README.md", "uv tool install intellirig=="),
}


@pytest.mark.parametrize("stack", sorted(STACKS))
def test_a_project_of_any_stack_is_set_up_from_the_wheel_and_commits_through_the_gates(venv, tmp_path, stack):
    files, where, needle = STACKS[stack]
    p = new_project(tmp_path / stack, files)
    before = {rel for rel in files}
    init(venv, p, {"agents": ["claude-code"], "stack": [stack] if stack == "python" else []})
    assert needle in (p / where).read_text()
    # A4: nothing written into the tree is code; the project's own files are its own.
    for f in p.rglob("*"):
        rel = f.relative_to(p).as_posix()
        if f.is_file() and not rel.startswith(".git/") and rel not in before:
            assert f.suffix not in (".py", ".sh", ".ps1", ".cmd", ".exe") and f.read_bytes()[:2] != b"#!", rel
    git(p, "add", "-A")
    c = git(p, "commit", "-m", "H-1: Bootstrap the harness", venv=venv)
    assert c.returncode == 0 and "FAIL" not in c.stderr, c.stdout + c.stderr
    for args in (("status", "--no-open"), ("regen",), ("units",)):
        r = rig(venv, p / ("demo" if stack == "python" else "."), *args)
        assert r.returncode == 0, (args, r.stdout + r.stderr)
    # A22: every component is found in the installed package; none reads "Missing" for want of a file in the tree.
    facts = json.loads(rig(venv, p, "status", "--json").stdout)
    parts = [i for items in facts["sections"]["components"]["stages"].values() for i in items]
    parts += facts["sections"]["components"]["on_demand"]
    assert len(parts) > 30 and [i["file"] for i in parts if i["word"] == "Missing"] == []


# ------------------------------------- A17: where the wheel comes from is asked, offering the folder it came from

def test_inspect_offers_the_folder_the_wheel_was_installed_from(venv, wheel, tmp_path):
    project = new_project(tmp_path / "app", {"package.json": "{}\n"})
    r = rig(venv, project, "init", "--inspect")
    assert r.returncode == 0, r.stdout + r.stderr
    res = json.loads(r.stdout)
    keys = [q["key"] for q in res["questions"]]
    assert keys.index("find_links") == keys.index("requirement") + 1
    asked = {q["key"]: q for q in res["questions"]}
    assert "note" not in asked["requirement"]
    assert Path(asked["find_links"]["default"]) == wheel.parent == Path(res["suggested_answers"]["find_links"])
    assert asked["find_links"]["found"] == f"this IntelliRig was installed from the wheel {Path(asked['find_links']['default']) / wheel.name}"


# --------------------------------------- A23: every rig tool works in a project set up from the package

def test_the_servers_start_help_runs_nothing_and_update_finds_the_project_from_a_subfolder(venv, tmp_path):
    p = new_project(tmp_path / "p", STACKS["node"][0])
    init(venv, p, {"agents": ["claude-code"]})
    git(p, "add", "-A")
    assert git(p, "commit", "-m", "H-1: Bootstrap the harness", venv=venv).returncode == 0
    # The servers are declared with {PYTHON}; the release gate starts them as join registers them.
    h = rig(venv, p, "mcp_health")
    assert h.returncode == 0 and "DOWN" not in h.stdout + h.stderr, h.stdout + h.stderr
    # Asking about a tool does not run it: `leave --help` once removed the clone's git hooks.
    for tool in ("leave", "join", "regen", "verify", "gates"):
        r = rig(venv, p, tool, "--help")
        assert r.returncode == 0 and r.stdout.startswith(f"rig {tool}\n"), (tool, r.stdout + r.stderr)
    assert (p / ".git/hooks/pre-commit").is_file() and git(p, "status", "--porcelain").stdout.strip() == ""
    # update finds the project upward, as every other tool does.
    (p / "src" / "deep").mkdir(parents=True)
    u = rig(venv, p / "src" / "deep", "update", "--dry-run")
    assert u.returncode == 0 and "does not look like a project" not in u.stdout, u.stdout + u.stderr


# --------------------------------------------- A7: a clone joins; without the package its commits are refused

def test_a_clone_joins_and_without_the_package_its_commits_are_refused(wheel, tmp_path):
    v = make_venv(tmp_path / "v", wheel)
    p = new_project(tmp_path / "p", STACKS["python"][0])
    init(v, p, {"agents": ["claude-code"]})
    git(p, "add", "-A")
    assert git(p, "commit", "-m", "H-1: Bootstrap the harness", venv=v).returncode == 0
    clone = tmp_path / "clone"
    assert git(tmp_path, "clone", "-q", str(p), str(clone)).returncode == 0
    old = tmp_path / "home-bin"                                            # A18: the launcher joining a clone left before H-11
    old.mkdir()
    for name in ("rig", "rig.cmd", "rig-launcher.py"):
        (old / name).write_text("rig-command-launcher (IntelliRig)\n")
    j = subprocess.run(["rig", "join"], cwd=clone, capture_output=True, text=True, shell=WINDOWS,
                       env={**env_for(v), "RIG_COMMAND_DIR": str(old)})
    assert j.returncode == 0, j.stdout + j.stderr
    assert "removed the old rig launcher" in j.stdout and list(old.iterdir()) == []
    assert f"rig on PATH: {bin_dir(v)}" in j.stdout and f"intellirig {__version__}" in j.stdout
    assert "It is this environment's own rig" in j.stdout and f"uv tool install intellirig=={__version__}" in j.stdout
    hook = (clone / ".git/hooks/pre-commit").read_text()
    assert f"INSTALL_PYTHON='{python_of(v).as_posix()}'" in hook.replace("\\", "/")
    (clone / "demo/__init__.py").write_text("x = 2\n")
    git(clone, "add", "-A")
    assert git(clone, "commit", "-m", "Phase 1.0: a change", venv=v).returncode == 0

    r = subprocess.run([str(python_of(v)), "-m", "pip", "uninstall", "-y", "-q", "intellirig"], capture_output=True, text=True,
                       env=env_for(None))
    assert r.returncode == 0, r.stdout + r.stderr
    (clone / "demo/__init__.py").write_text("x = 3\n")
    git(clone, "add", "-A")
    refused = git(clone, "commit", "-m", "another", venv=v)                 # the venv on PATH, the package gone from it
    assert refused.returncode != 0
    assert "install the project's dev requirements, then run: rig join" in refused.stdout + refused.stderr


# -------------------------------------------------- A5: the package read-only, a full cycle in the project

def _snapshot(folder: Path) -> dict:
    return {p.relative_to(folder).as_posix(): (p.stat().st_size, p.stat().st_mtime_ns)
            for p in folder.rglob("*") if p.is_file()}


def _read_only(folder: Path, on: bool) -> None:
    for p in folder.rglob("*"):
        if p.is_file():
            p.chmod(stat.S_IREAD if on else stat.S_IREAD | stat.S_IWRITE)
    if not WINDOWS:
        for d in [folder, *(p for p in folder.rglob("*") if p.is_dir())]:
            d.chmod(0o555 if on else 0o755)


PLAN = """---
approved:
  by: null
---
# U-1: a first unit

## Context
A change to the product.

## Do-not-repeat lookup
Nothing found.

## Forbidden actions
None.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | run it | it runs | ran |

## Post-implementation audit
## Release runbook: NONE
## Deferred: NONE
"""


def test_with_the_package_read_only_every_artifact_lands_in_the_project(wheel, tmp_path):
    v = make_venv(tmp_path / "v", wheel)
    package = site_package(v)
    p = new_project(tmp_path / "p", STACKS["python"][0])
    init(v, p, {"agents": ["claude-code"], "packs": ["supply-chain"], "plan_enforce": True})
    git(p, "add", "-A")
    first = git(p, "commit", "-m", "H-1: Bootstrap the harness", venv=v)
    assert first.returncode == 0, first.stdout + first.stderr
    venv_before = _snapshot(v)
    _read_only(package, True)
    try:
        plan = p / "docs/records/plans/U-1-plan.md"
        plan.write_text(PLAN)
        approved = rig(v, p, "approve", plan.relative_to(p).as_posix(), "--message", "yes, build it")
        assert approved.returncode == 0, approved.stdout + approved.stderr
        (p / "demo/__init__.py").write_text("x = 2\n")
        log = p / "docs/history/change-log.md"
        log.write_text(log.read_text().replace("# Change log\n", "# Change log\n\n- **2026-12-03** U-1: a first unit\n"
                                               "  **Trigger:** [cause:planned plan:docs/records/plans/U-1-plan.md] the first change\n", 1))
        for args in (("regen",), ("compiler", "--check"), ("scorecard",), ("sweep", "--ready"), ("status", "--no-open")):
            r = rig(v, p, *args)
            assert r.returncode == 0, (args, r.stdout + r.stderr)
        git(p, "add", "-A")
        c = git(p, "commit", "-m", "Phase 1.0: a first unit", venv=v)          # U-1 is the plan's name; the subject takes the project's unit form
        assert c.returncode == 0, c.stdout + c.stderr
    finally:
        _read_only(package, False)
    assert _snapshot(v) == venv_before                                       # nothing written in the package or the venv
    for rel in ("rig/records/causal-graph.json", "rig/records/registry.json", "rig/reports/status.html",
                "rig/reports/checks.jsonl", "docs/records/plans/U-1-plan.md"):
        assert (p / rel).is_file(), rel
    assert git(p, "status", "--porcelain").stdout.strip() == ""


# ------------------------------------------- A8: the project requires another version: everything stops, and says how

def test_a_version_the_project_does_not_require_stops_the_gates_the_guard_and_the_servers(venv, tmp_path):
    p = new_project(tmp_path / "p", STACKS["python"][0])
    init(venv, p, {"agents": ["claude-code"]})
    git(p, "add", "-A")
    assert git(p, "commit", "-m", "H-1: Bootstrap the harness", venv=venv).returncode == 0
    log = p / "docs/history/harness-log.md"
    head, rest = log.read_text().split("\n- ", 1)
    log.write_text(f"{head}\n- **2026-12-03** H-2: Require another version\n"
                   "  **Trigger:** [cause:owner files:rig.config.json] the team moves to 9.9.9\n\n- {rest}")
    assert rig(venv, p, "regen").returncode == 0
    cfg = json.loads((p / "rig.config.json").read_text())
    cfg["requires"] = ["intellirig==9.9.9"]
    (p / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    want = 'pip install "intellirig==9.9.9"'
    assert want in rig(venv, p, "regen").stdout + rig(venv, p, "regen").stderr     # the tools stop too, and say how
    git(p, "add", "-A")
    # The commit that changes the requirement is judged by the config before it (H-5), which this version meets.
    moved = git(p, "commit", "-m", "H-2: require another version", venv=venv)
    assert moved.returncode == 0, moved.stdout + moved.stderr
    (p / "demo/__init__.py").write_text("x = 2\n")
    git(p, "add", "-A")
    gates = git(p, "commit", "-m", "Phase 1.0: the next change", venv=venv)
    assert gates.returncode != 0 and want in gates.stdout + gates.stderr, gates.stdout + gates.stderr

    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}, "session_id": "s"})
    guard = subprocess.run(["rig", "guard", "claude-code"], input=payload, capture_output=True, text=True, cwd=p,
                           env=env_for(venv), shell=WINDOWS)
    out = said(guard.stdout)
    assert out["permissionDecision"] == "deny" and want in out["permissionDecisionReason"]

    for server in ("graph_server", "docs_server"):
        s = subprocess.run([str(python_of(venv)), "-m", f"intellirig.{server}", str(p)], input="", capture_output=True,
                           text=True, cwd=tmp_path, env=env_for(venv), timeout=60)
        assert s.returncode != 0 and want in s.stdout + s.stderr, (server, s.stdout + s.stderr)
