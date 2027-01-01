# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Tier 3 for Codex, in a throwaway environment (H-41, decisions 16 to 18):

    python tests/live/codex_isolated.py sandbox [c01 ...] [--keep]     # Windows Sandbox
    python tests/live/codex_isolated.py container [c01 ...] [--keep]   # a Linux container, in Docker
    python tests/live/codex_isolated.py hands sandbox                  # a fixture and a window, for a person
    python tests/live/codex_isolated.py close sandbox|container        # sign out, and remove everything

Unlike tests/isolated/run.py, whose two environments have no network, these
have an outbound one, because a Codex session needs it. So they are given
less: the wheel under test and the test code named in FILES, and nothing else
of this machine. The repository, its history and its records stay out. Python,
Git, node and Codex are downloaded inside, each at a pinned version.

The owner signs in to Codex inside, with a one-time code entered in their own
browser. No sign-in file is read, copied or mapped, in or out. What comes out
is the report. With `--keep` the environment and its sign-in stay for the next
command, which hands the code in again; without it, they are removed.

It refuses, before any process starts, an environment given a folder or a file
beyond those. It starts `docker`, `wsb` and `git`, and pip for the wheel.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scenarios"))

import agent  # noqa: E402
import run_log  # noqa: E402

_spec = importlib.util.spec_from_file_location("isolated_run", HERE.parent / "isolated" / "run.py")
isolated = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(isolated)
Refused, start, _text = isolated.Refused, isolated.start, isolated._text

CODEX_VERSION = "0.174.0"
# The test code an environment is given: what agent.py needs to play the Codex scenarios.
FILES = ("tests/live/agent.py", "tests/live/agent_backend.py", "tests/live/codex_backend.py",
         "tests/live/codex_scenarios.json", "tests/live/codex_sandbox.ps1", "tests/live/github_api.py",
         "tests/live/run_log.py", "tests/live/settings.json", "tests/scenarios/runner.py",
         "tests/scenarios/local_backend.py")
RUN_FILE = "run.json"
PACKAGES = ("PyYAML", "shellcheck-py")       # what a fixture's gates need, at the versions the harness pins
IN_PREFIX, OUT_PREFIX, CONTEXT_PREFIX = "rig-codex-in-", "rig-codex-out-", "rig-codex-image-"
SANDBOX_IN, SANDBOX_OUT = "C:\\codexin", "C:\\codexout"
CONTAINER_IN = "/home/codex/in"
IMAGE = "rig-codex"
LOGIN_SECONDS = 1200
PLAY_SECONDS = 3600


# --- what goes in ----------------------------------------------------------------------------------------------------

def packages(root: Path = ROOT) -> list[str]:
    lines = (root / "requirements-harness.txt").read_text(encoding="utf-8").splitlines()
    return [x.strip() for x in lines if x.split("==")[0].strip() in PACKAGES]


def check_handed_in(staging: Path) -> None:
    """Refuse a folder that holds anything but the named test code, the run's own file and one wheel."""
    held = sorted(p.relative_to(staging).as_posix() for p in staging.rglob("*") if not p.is_dir())
    links = [p.name for p in staging.rglob("*") if p.is_symlink()]
    wheels = [h for h in held if re.fullmatch(r"wheel/intellirig-[^/]+\.whl", h)]
    extra = [h for h in held if h not in FILES and h != RUN_FILE and h not in wheels]
    missing = [f for f in (*FILES, RUN_FILE) if f not in held]
    if extra or links:
        raise Refused(f"the environment is given the test code only; also in the folder: {', '.join(extra + links)}")
    if missing or len(wheels) != 1:
        raise Refused(f"the folder lacks {', '.join(missing) or 'one wheel'}")


def hand_in(staging: Path, where: str, ids: list[str]) -> dict:
    """Fill `staging` with this checkout's wheel and test code, in place of what it held."""
    real = staging.resolve()
    if not real.name.startswith(IN_PREFIX) or real.parent != Path(tempfile.gettempdir()).resolve():
        raise Refused(f"`{staging}` is not a folder this runner made; it is left alone")
    for old in list(staging.iterdir()):
        shutil.rmtree(old) if old.is_dir() else old.unlink()
    with tempfile.TemporaryDirectory(prefix="rig-codex-wheel-") as tmp:
        wheel = agent.build_wheel(Path(tmp))
        (staging / "wheel").mkdir()
        shutil.copyfile(wheel, staging / "wheel" / wheel.name)
    for name in FILES:
        (staging / name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, staging / name)
    run = {"where": where, "commit": agent.git("rev-parse", "HEAD"), "dirty": bool(agent.git("status", "--porcelain")),
           "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "wheel": wheel.name,
           "packages": packages(), "codex": CODEX_VERSION, "ids": ids}
    (staging / RUN_FILE).write_text(json.dumps(run) + "\n", encoding="utf-8", newline="\n")
    check_handed_in(staging)
    return run


# --- Windows Sandbox -------------------------------------------------------------------------------------------------

def sandbox_config(staging: Path, results: Path) -> str:
    return isolated.sandbox_config([(str(staging), SANDBOX_IN, True), (str(results), SANDBOX_OUT, False)], "Enable")


def check_sandbox_config(config: str, staging: Path, results: Path, root: Path = ROOT) -> None:
    """Refuse a configuration that maps any folder but the two this run made, or that shares a device."""
    top = ET.fromstring(config)
    known = {"Networking", "MappedFolders", *isolated.SANDBOX_OFF}
    if {e.tag for e in top} - known:
        raise Refused(f"the configuration holds more than {', '.join(sorted(known))}")
    for name in isolated.SANDBOX_OFF:
        if top.findtext(name) != "Disable":
            raise Refused(f"the sandbox must have {name} disabled")
    for folder, prefix in ((staging, IN_PREFIX), (results, OUT_PREFIX)):
        real = folder.resolve()
        if not real.is_dir() or not real.name.startswith(prefix) or root.resolve() in real.parents:
            raise Refused(f"`{folder}` is not a folder this runner made")
    if any(results.iterdir()):
        raise Refused(f"the results folder `{results}` is not empty")
    mapped = [((one.findtext("HostFolder") or "").strip(), (one.findtext("ReadOnly") or "false").strip().lower())
              for one in top.iter("MappedFolder")]
    if sorted(mapped) != sorted([(str(staging), "true"), (str(results), "false")]):
        raise Refused(f"the sandbox is given the run's own two folders and no other; it asks for {mapped}")


def sandbox_phase(state: dict, phase: str, timeout: float) -> int:
    """Run one part of codex_sandbox.ps1 as the sandbox's user, and give the exit code it wrote."""
    code = Path(state["results"]) / f"{phase}.exit"
    code.unlink(missing_ok=True)
    command = ("powershell.exe -NoProfile -ExecutionPolicy Bypass -File "
               f"{SANDBOX_IN}\\tests\\live\\codex_sandbox.ps1 -Phase {phase}")
    done = start(["wsb", "exec", "--id", state["id"], "--run-as", "ExistingLogin", "--command", command],
                 timeout=timeout)
    said = Path(state["results"]) / f"{phase}.txt"
    if said.is_file():
        print(said.read_bytes().decode("utf-8-sig", "replace"))
    if not code.is_file():
        raise Refused(f"the sandbox wrote no exit code for `{phase}`: " + (_text(done.stdout) + _text(done.stderr)).strip())
    return int(code.read_bytes().decode("utf-8-sig", "replace").strip())


def open_window(state: dict, wait: float = 300) -> None:
    """Open the sandbox's window, then wait until its user is signed in, as `--run-as ExistingLogin` needs. The
    window's process outlives `wsb connect` and would hold a captured output open, so its output goes nowhere."""
    subprocess.run(["wsb", "connect", "--id", state["id"]], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=wait, check=False)
    end = time.monotonic() + wait
    while time.monotonic() < end:
        if start(["wsb", "exec", "--id", state["id"], "--run-as", "ExistingLogin", "--command", "cmd.exe /c exit 0"],
                 timeout=120).returncode == 0:
            return
        time.sleep(3)
    raise Refused("nobody was signed in to the sandbox's Windows within its time")


def sandbox_running(state: dict) -> bool:
    return state["id"].lower() in _text(start(["wsb", "list", "--raw"], timeout=120).stdout).lower()


# --- the container ---------------------------------------------------------------------------------------------------

def container_args(name: str, image: str, extra: tuple[str, ...] = ()) -> list[str]:
    args = ["docker", "run", "--detach", "--init", "--name", name, *extra, image, "sleep", "infinity"]
    check_container_args(args, name, image)
    return args


def check_container_args(args: list[str], name: str, image: str) -> None:
    """The container has Docker's own network, and no mount, port, device or privilege: only these options."""
    if args != ["docker", "run", "--detach", "--init", "--name", name, image, "sleep", "infinity"]:
        raise Refused(f"the container is given nothing of this machine; the arguments ask for {args[2:]}")


def archive(staging: Path) -> bytes:
    """What the container is given, as an archive on standard input: it has no folder of this machine."""
    check_handed_in(staging)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as tar:
        for path in sorted(p for p in staging.rglob("*") if p.is_file()):
            info = tarfile.TarInfo(path.relative_to(staging).as_posix())
            info.size, info.mode = path.stat().st_size, 0o644
            with path.open("rb") as f:
                tar.addfile(info, f)
    return buffer.getvalue()


def in_container(state: dict, *command: str, timeout: float = 600, workdir: str = "/home/codex") -> int:
    """Run a command in the container, its output shown as it comes: the owner reads the sign-in code there."""
    return subprocess.run(["docker", "exec", "--workdir", workdir, state["id"], *command], stdin=subprocess.DEVNULL,
                          timeout=timeout, check=False).returncode


def build_image(image: str) -> None:
    """Build from a context that holds the Dockerfile and nothing else."""
    context = Path(tempfile.mkdtemp(prefix=CONTEXT_PREFIX))
    try:
        shutil.copyfile(HERE / "codex.Dockerfile", context / "Dockerfile")
        done = start(["docker", "build", "--tag", image, "--build-arg", f"CODEX_VERSION={CODEX_VERSION}",
                      "--build-arg", f"PACKAGES={' '.join(packages())}", str(context)])
        if done.returncode:
            raise Refused("the image did not build:\n" + (_text(done.stdout) + _text(done.stderr))[-4000:])
    finally:
        isolated._remove_made(context, CONTEXT_PREFIX)


# --- one environment, from its start to its removal ------------------------------------------------------------------

def state_file(where: str) -> Path:
    return Path(tempfile.gettempdir()) / f"rig-codex-{where}.json"


def save(state: dict) -> dict:
    state_file(state["where"]).write_text(json.dumps(state), encoding="utf-8")
    return state


def opened(where: str) -> dict | None:
    path = state_file(where)
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None


def open_environment(where: str, ids: list[str]) -> tuple[dict, dict]:
    """The environment kept from the last command, given this checkout's code again, or a new one, signed in."""
    state = opened(where)
    if state:
        if not (sandbox_running(state) if where == "sandbox" else container_running(state)):
            close(where)
            raise Refused("the environment kept from the last command is gone; what was left of it is removed. Run again")
        run = hand_in(Path(state["staging"]), where, ids)
        if where == "container":
            fill_container(state)
        return state, run
    program = "wsb" if where == "sandbox" else "docker"
    if shutil.which(program) is None:
        raise Refused(f"`{program}` is not on PATH")
    staging = Path(tempfile.mkdtemp(prefix=IN_PREFIX))
    state = {"where": where, "id": None, "staging": str(staging)}
    if where == "sandbox":
        state["results"] = tempfile.mkdtemp(prefix=OUT_PREFIX)
    save(state)
    try:
        run = hand_in(staging, where, ids)
        if where == "sandbox":
            open_sandbox(state)
        else:
            open_container(state)
    except BaseException:
        close(where)
        raise
    return state, run


def open_sandbox(state: dict) -> None:
    staging, results = Path(state["staging"]), Path(state["results"])
    config = sandbox_config(staging, results)
    check_sandbox_config(config, staging, results)
    started = start(["wsb", "start", "--raw", "--config", config], timeout=300)
    if started.returncode:
        raise Refused("the sandbox did not start: " + (_text(started.stdout) + _text(started.stderr)).strip())
    state["id"] = json.loads(_text(started.stdout))["Id"]
    save(state)
    open_window(state)
    print("setting up the sandbox: Python, Git, node and Codex are downloaded inside it", flush=True)
    if sandbox_phase(state, "setup", 1800):
        raise Refused("the sandbox could not be set up")
    print("SIGN IN: the sandbox's window shows an address and a one-time code", flush=True)
    if sandbox_phase(state, "login", LOGIN_SECONDS):
        raise Refused("nobody signed in to Codex in the sandbox")


def container_running(state: dict) -> bool:
    r = start(["docker", "inspect", "--format", "{{.State.Running}}", state["id"] or "-"], timeout=120)
    return r.returncode == 0 and _text(r.stdout).strip() == "true"


def fill_container(state: dict) -> None:
    done = start(["docker", "exec", "--interactive", state["id"], "sh", "-c",
                  f"set -eu; rm -rf {CONTAINER_IN}; mkdir {CONTAINER_IN}; tar -x -f - -C {CONTAINER_IN}"],
                 data=archive(Path(state["staging"])), timeout=300)
    if done.returncode:
        raise Refused("the container did not take the test code: " + _text(done.stderr).strip())


def open_container(state: dict) -> None:
    name = "rig-codex-" + uuid.uuid4().hex[:12]
    state["image"] = f"{IMAGE}:{name[-12:]}"
    save(state)
    print("building the image: node and Codex are downloaded into it", flush=True)
    build_image(state["image"])
    state["id"] = name
    save(state)
    started = start(container_args(name, state["image"]), timeout=300)
    if started.returncode:
        raise Refused("the container did not start: " + _text(started.stderr).strip())
    fill_container(state)
    print("SIGN IN: open the address below in your own browser and enter the one-time code", flush=True)
    if in_container(state, "codex", "login", "--device-auth", timeout=LOGIN_SECONDS):
        raise Refused("nobody signed in to Codex in the container")


def close(where: str) -> int:
    """Sign out, then remove the sandbox, or the container and its image, and the folders this runner made. Each
    part is tried whatever happened to the one before it, and what is left is said."""
    state = opened(where)
    if not state:
        print(f"no {where} is open")
        return 0
    left = []
    if state["id"] and where == "sandbox":
        if sandbox_running(state):
            try:
                sandbox_phase(state, "logout", 120)
            except (Refused, subprocess.TimeoutExpired) as e:
                print(f"the sign-out in the sandbox did not finish: {e}")
            start(["wsb", "stop", "--id", state["id"]], timeout=300)
        if sandbox_running(state):
            left.append(f"sandbox {state['id']}")
    elif where == "container":
        if state["id"]:
            if container_running(state):
                in_container(state, "codex", "logout", timeout=120)
            start(["docker", "rm", "--force", state["id"]], timeout=120)
            if start(["docker", "inspect", state["id"]], timeout=120).returncode == 0:
                left.append(f"container {state['id']}")
        if state.get("image"):
            start(["docker", "image", "rm", state["image"]], timeout=300)
            if start(["docker", "image", "inspect", state["image"]], timeout=120).returncode == 0:
                left.append(f"image {state['image']}")
    if left:
        print("still here: " + ", ".join(left), file=sys.stderr)
        return 1
    for key, prefix in (("staging", IN_PREFIX), ("results", OUT_PREFIX)):
        if state.get(key) and Path(state[key]).exists():
            isolated._remove_made(Path(state[key]), prefix)
    state_file(where).unlink()
    print(f"the {where} is removed")
    return 0


# --- a run -----------------------------------------------------------------------------------------------------------

def take_report(state: dict) -> str:
    """The one file that comes out."""
    if state["where"] == "sandbox":
        path = Path(state["results"]) / "report.json"
        return path.read_text(encoding="utf-8") if path.is_file() else ""
    done = start(["docker", "exec", state["id"], "cat", f"{CONTAINER_IN}/out/report.json"], timeout=120)
    return _text(done.stdout) if done.returncode == 0 else ""


def record(text: str, run: dict, root: Path = ROOT) -> Path:
    """Keep the report and append its line to the test-run log, when it is the report of the run just started."""
    rep = json.loads(text)
    if [rep.get(k) for k in ("agent_name", "commit", "started", "where")] != ["codex", run["commit"], run["started"],
                                                                              run["where"]]:
        raise Refused("the report that came out is not this run's; nothing is recorded")
    out = root / "rig" / "reports" / run_log.tier3_report_name(run["commit"], run["started"], "codex")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    line = run_log.append(run_log.from_tier3(out, root), root)
    print(f"tier 3: recorded {line['run']} in {run_log.LOG.as_posix()}; report {out.relative_to(root).as_posix()}")
    return out


def play(where: str, ids: list[str], keep: bool) -> int:
    state, run = open_environment(where, ids)
    try:
        if where == "sandbox":
            (Path(state["results"]) / "report.json").unlink(missing_ok=True)
            code = sandbox_phase(state, "play", PLAY_SECONDS)
        else:
            code = in_container(state, "python", "-X", "utf8", "tests/live/agent.py", "--agent", "codex", *ids,
                                timeout=PLAY_SECONDS, workdir=CONTAINER_IN)
        text = take_report(state)
        if not text:
            raise Refused(f"the run left no report (exit {code})")
        record(text, run)
        return code
    finally:
        if keep:
            print(f"the {where} is kept, signed in: `python tests/live/codex_isolated.py close {where}` removes it")
        else:
            close(where)


def hands(where: str) -> int:
    """M1: a fixture project in the sandbox kept from the last command, and a window opened in it."""
    if where != "sandbox" or not opened(where):
        raise Refused("the check by hand needs the sandbox kept from a run (`sandbox --keep`)")
    state, _ = open_environment(where, [])
    return sandbox_phase(state, "hands", 600)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="codex_isolated.py", description="Tier 3 for Codex, in a throwaway environment.")
    ap.add_argument("what", choices=("sandbox", "container", "hands", "close"))
    ap.add_argument("rest", nargs="*", help="scenario ids; for `hands` and `close`, which environment")
    ap.add_argument("--keep", action="store_true", help="leave the environment, signed in, for the next command")
    a = ap.parse_args(argv)
    try:
        if a.what in ("hands", "close"):
            if a.rest not in (["sandbox"], ["container"]):
                raise Refused(f"`{a.what}` names one environment: sandbox or container")
            return hands(a.rest[0]) if a.what == "hands" else close(a.rest[0])
        bad = [i for i in a.rest if not re.fullmatch(r"c\d\d", i)]
        if bad:
            raise Refused(f"a scenario is named as c01 is, not {', '.join(bad)}")
        return play(a.what, a.rest, a.keep)
    except (Refused, subprocess.TimeoutExpired) as why:
        print(f"refused: {why}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
