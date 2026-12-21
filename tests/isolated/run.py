# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Run this repository's tests where nothing can be lost (H-27, decision 29).

A test that writes a script holding a destructive command passes here before
its first run on a developer's machine. Two throwaway environments, each given
a copy of the working tree and neither given a network:

    python tests/isolated/run.py container [-- <pytest arguments>]
    python tests/isolated/run.py sandbox [--shellcheck <path>] [-- <pytest arguments>]

`container` is a Linux container with no host folder mounted: the working tree
reaches it as an archive on standard input. `sandbox` is Windows Sandbox, for
Windows PowerShell 5.1 and Windows paths: the copy, this machine's Python and
Git are mapped read-only, and one empty folder is mapped for the results.

    python tests/isolated/run.py image

builds the container's image. It downloads packages, so in this repository it
waits for the owner's word. `python tests/isolated/run.py image --remove`
removes the image.

This file starts `docker`, `wsb` and `git` and nothing else. It refuses, before
any process starts, a container with a mount or a network, and a sandbox whose
configuration has networking on or any folder writable but the results folder.
"""
from __future__ import annotations

import argparse
import io
import json
import shutil
import subprocess
import sys
import sysconfig
import tarfile
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
IMAGE = "rig-isolated:1"
STAGING_PREFIX = "rig-isolated-in-"
RESULTS_PREFIX = "rig-isolated-out-"
ARGS_FILE = ".isolated-args.txt"

# What the container runs. The archive on standard input is unpacked into a
# folder of the container's own, and the tests run there.
CONTAINER_SCRIPT = (
    'set -eu; mkdir -p /work; tar -x -f - -C /work; cd /work; '
    'exec python -m pytest -q -p no:cacheprovider "$@"'
)
CONTAINER_ENV = ("PYTHONPATH=core", "PYTEST_DISABLE_PLUGIN_AUTOLOAD=1", "PYTHONDONTWRITEBYTECODE=1", "PYTHONUTF8=1")
# Options that would give a container something of the host, or a network.
CONTAINER_REFUSED = ("-v", "--volume", "--mount", "--volumes-from", "--network", "--net", "--privileged",
                     "--device", "--pid", "--ipc", "--cap-add", "--add-host", "--publish", "-p", "-P")

SANDBOX_IN, SANDBOX_OUT = "C:\\rigin", "C:\\rigout"
SANDBOX_PY, SANDBOX_GIT, SANDBOX_SC = "C:\\rigpy", "C:\\riggit", "C:\\rigsc"
SANDBOX_COMMAND = ("powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass "
                   "-File C:\\rigin\\tests\\isolated\\sandbox_run.ps1")
SANDBOX_OFF = ("vGPU", "ClipboardRedirection", "AudioInput", "VideoInput", "PrinterRedirection")


class Refused(Exception):
    """The environment asked for could reach the host, or cannot be made here."""


def start(args: list[str], *, data: bytes | None = None, timeout: float = 3600.0) -> subprocess.CompletedProcess:
    """The one place a process starts. Standard input is `data`, or closed."""
    program = Path(args[0]).name.lower()
    if program not in ("docker", "docker.exe", "wsb", "wsb.exe", "git", "git.exe"):
        raise Refused(f"this runner starts docker, wsb and git only, not `{args[0]}`")
    return subprocess.run(args, input=data, stdin=None if data is not None else subprocess.DEVNULL,
                          capture_output=True, timeout=timeout, shell=False, check=False)


def _text(raw: bytes) -> str:
    return raw.decode("utf-8", "replace")


def tree_files(root: Path = ROOT) -> list[str]:
    """Every file of the working tree git tracks or would track, as it is on disk now."""
    done = start(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                 timeout=120)
    if done.returncode != 0:
        raise Refused("git could not list the working tree: " + _text(done.stderr).strip())
    return [n for n in _text(done.stdout).split("\0") if n and (root / n).is_file()]


def tree_archive(root: Path = ROOT) -> bytes:
    """The working tree as a tar archive, for a container that is given no folder."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for name in tree_files(root):
            tar.add(root / name, arcname=name, recursive=False)
    return buffer.getvalue()


# --- the container ---------------------------------------------------------------------------------------------------

def container_args(image: str, name: str, pytest_args: list[str], extra: tuple[str, ...] = ()) -> list[str]:
    """The `docker run` argument list. `extra` options are refused when they reach the host or a network."""
    args = ["docker", "run", "--rm", "--interactive", "--network", "none", "--name", name]
    for item in CONTAINER_ENV:
        args += ["--env", item]
    args += [*extra, image, "sh", "-c", CONTAINER_SCRIPT, "rig-isolated", *pytest_args]
    check_container_args(args, image)
    return args


def check_container_args(args: list[str], image: str) -> None:
    """Refuse an argument list whose options hold a mount, a network other than none, or a privilege."""
    if args[:2] != ["docker", "run"] or image not in args:
        raise Refused("not a `docker run` of the runner's image")
    options = args[2:args.index(image)]
    networks = [options[i + 1] for i, a in enumerate(options[:-1]) if a == "--network"]
    networks += [a.split("=", 1)[1] for a in options if a.startswith("--network=") or a.startswith("--net=")]
    if networks != ["none"]:
        raise Refused(f"the container must have no network; the options ask for {networks or 'the default'}")
    for i, a in enumerate(options):
        flag = a.split("=", 1)[0]
        if flag == "--network" and options[i + 1:i + 2] == ["none"]:
            continue
        if flag in CONTAINER_REFUSED:
            raise Refused(f"the container is given nothing of this machine: `{a}` is refused")


def run_container(pytest_args: list[str], image: str = IMAGE) -> int:
    if shutil.which("docker") is None:
        raise Refused("docker is not on PATH; without it, tier 1's jobs on the branch's pull request stand in "
                      "(CONTRIBUTING.md)")
    if start(["docker", "image", "inspect", image], timeout=120).returncode != 0:
        raise Refused(f"the image `{image}` is not built: run `python tests/isolated/run.py image` "
                      "(it downloads packages, so here it waits for the owner's word)")
    name = "rig-isolated-" + uuid.uuid4().hex[:12]
    args = container_args(image, name, pytest_args)
    archive = tree_archive()
    try:
        done = start(args, data=archive)
        sys.stdout.write(_text(done.stdout))
        sys.stderr.write(_text(done.stderr))
        return done.returncode
    finally:
        start(["docker", "rm", "--force", name], timeout=120)     # gone already unless the run was cut short


def build_image(image: str = IMAGE) -> int:
    """Build the image from a context that holds the Dockerfile and the pinned requirements, and nothing else."""
    context = Path(tempfile.mkdtemp(prefix="rig-isolated-image-"))
    try:
        shutil.copyfile(HERE / "Dockerfile", context / "Dockerfile")
        shutil.copyfile(ROOT / "requirements-harness.txt", context / "requirements-harness.txt")
        done = start(["docker", "build", "--tag", image, "--file", str(context / "Dockerfile"), str(context)])
        sys.stdout.write(_text(done.stdout))
        sys.stderr.write(_text(done.stderr))
        return done.returncode
    finally:
        _remove_made(context, "rig-isolated-image-")


# --- the sandbox -----------------------------------------------------------------------------------------------------

def sandbox_config(folders: list[tuple[str, str, bool]], networking: str = "Disable") -> str:
    """The configuration `wsb start --config` takes. `folders` holds (host folder, sandbox folder, read-only)."""
    top = ET.Element("Configuration")
    ET.SubElement(top, "Networking").text = networking
    for name in SANDBOX_OFF:
        ET.SubElement(top, name).text = "Disable"
    mapped = ET.SubElement(top, "MappedFolders")
    for host, inside, read_only in folders:
        one = ET.SubElement(mapped, "MappedFolder")
        ET.SubElement(one, "HostFolder").text = host
        ET.SubElement(one, "SandboxFolder").text = inside
        ET.SubElement(one, "ReadOnly").text = "true" if read_only else "false"
    return ET.tostring(top, encoding="unicode")


def check_sandbox_config(config: str, results: Path, root: Path = ROOT) -> None:
    """Refuse a configuration with a network, or with any folder writable but an empty results folder
    that lies outside the repository."""
    top = ET.fromstring(config)
    if (top.findtext("Networking") or "").strip() != "Disable":
        raise Refused("the sandbox must have networking disabled")
    results = results.resolve()
    root = root.resolve()
    if not results.is_dir():
        raise Refused(f"the results folder `{results}` does not exist")
    if any(results.iterdir()):
        raise Refused(f"the results folder `{results}` is not empty")
    if results == root or root in results.parents or results in root.parents:
        raise Refused(f"the results folder `{results}` must lie outside the repository")
    writable = []
    for one in top.iter("MappedFolder"):
        host = (one.findtext("HostFolder") or "").strip()
        if not host:
            raise Refused("a mapped folder names no host folder")
        if (one.findtext("ReadOnly") or "false").strip().lower() != "true":
            writable.append(Path(host).resolve())
    if writable != [results]:
        raise Refused("only the results folder may be writable; the configuration makes writable: "
                      + (", ".join(str(w) for w in writable) or "nothing"))


def _remove_made(folder: Path, prefix: str) -> None:
    """Remove a folder this runner made: one of ours by name, directly under the temporary folder."""
    folder = folder.resolve()
    if not folder.name.startswith(prefix) or folder.parent != Path(tempfile.gettempdir()).resolve():
        raise Refused(f"`{folder}` is not a folder this runner made; it is left alone")
    shutil.rmtree(folder, ignore_errors=True)


def stage_tree(pytest_args: list[str], staging: Path, root: Path = ROOT) -> Path:
    """A copy of the working tree in `staging`, with the tests' arguments beside it."""
    for name in tree_files(root):
        target = staging / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)
    (staging / ARGS_FILE).write_bytes("".join(a + "\n" for a in pytest_args).encode("utf-8"))
    return staging


def sandbox_folders(staging: Path, results: Path, shellcheck: Path | None) -> list[tuple[str, str, bool]]:
    python_dir = Path(sys.base_prefix)
    git = shutil.which("git")
    if git is None:
        raise Refused("git is not on PATH")
    # Git for Windows: <Git>/cmd/git.exe, which a POSIX shell reaches as <Git>/mingw64/bin/git.exe.
    git_dir = next((p for p in Path(git).resolve().parents if (p / "cmd" / "git.exe").is_file()), None)
    if git_dir is None:
        raise Refused(f"`{git}` is not inside a Git for Windows folder with `cmd/git.exe`")
    folders = [(str(staging), SANDBOX_IN, True), (str(results), SANDBOX_OUT, False),
               (str(python_dir), SANDBOX_PY, True), (str(git_dir), SANDBOX_GIT, True)]
    if shellcheck is not None:
        if not shellcheck.is_file():
            raise Refused(f"`{shellcheck}` is not a file")
        folders.append((str(shellcheck.resolve().parent), SANDBOX_SC, True))
    elif not any((Path(sysconfig.get_path("scripts")) / n).is_file() for n in ("shellcheck.exe", "shellcheck")):
        raise Refused("ShellCheck is not beside this Python (`python -m pip install -r requirements-harness.txt`); "
                      "or name one with --shellcheck <path>")
    return folders


def run_sandbox(pytest_args: list[str], shellcheck: Path | None = None) -> int:
    if sys.platform != "win32" or shutil.which("wsb") is None:
        raise Refused("Windows Sandbox's `wsb` is not here; without it, tier 1's Windows jobs on the branch's "
                      "pull request stand in (CONTRIBUTING.md)")
    results = Path(tempfile.mkdtemp(prefix=RESULTS_PREFIX))
    staging = Path(tempfile.mkdtemp(prefix=STAGING_PREFIX))
    sandbox = None
    try:
        stage_tree(pytest_args, staging)
        config = sandbox_config(sandbox_folders(staging, results, shellcheck))
        check_sandbox_config(config, results)
        started = start(["wsb", "start", "--raw", "--config", config], timeout=300)
        if started.returncode != 0:
            raise Refused("the sandbox did not start: " + (_text(started.stdout) + _text(started.stderr)).strip())
        sandbox = json.loads(_text(started.stdout))["Id"]
        done = start(["wsb", "exec", "--id", sandbox, "--run-as", "System", "--command", SANDBOX_COMMAND])
        sys.stderr.write(_text(done.stderr))
    finally:
        if sandbox is not None:
            start(["wsb", "stop", "--id", sandbox], timeout=300)
        _remove_made(staging, STAGING_PREFIX)
    report, code = results / "pytest.txt", results / "exit.txt"
    if report.is_file():
        sys.stdout.write(report.read_bytes().decode("utf-8-sig", "replace"))
    print(f"results: {results}")
    if not code.is_file():
        print("the sandbox wrote no exit code: the run did not finish", file=sys.stderr)
        return 2
    digits = code.read_bytes().decode("utf-8-sig", "replace").strip()
    return int(digits) if digits.lstrip("-").isdigit() else 2


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    pytest_args: list[str] = []
    if "--" in argv:
        cut = argv.index("--")
        argv, pytest_args = argv[:cut], argv[cut + 1:]
    parser = argparse.ArgumentParser(description="Run tests in a throwaway container or Windows Sandbox.")
    parser.add_argument("where", choices=("container", "sandbox", "image"))
    parser.add_argument("--shellcheck", type=Path, help="sandbox: a ShellCheck program to map in, read-only")
    parser.add_argument("--remove", action="store_true", help="image: remove the image")
    opts = parser.parse_args(argv)
    try:
        if opts.where == "container":
            return run_container(pytest_args)
        if opts.where == "sandbox":
            return run_sandbox(pytest_args, opts.shellcheck)
        if opts.remove:
            done = start(["docker", "image", "rm", IMAGE], timeout=300)
            sys.stdout.write(_text(done.stdout))
            sys.stderr.write(_text(done.stderr))
            return done.returncode
        return build_image()
    except Refused as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
