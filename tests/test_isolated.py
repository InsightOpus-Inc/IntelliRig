# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The runner of the throwaway environments (H-27, decision 29, row A25): what it would start is checked
before anything starts, with `docker` and `wsb` replaced by stubs. No test here starts either."""
import importlib.util
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
RUNNER = SOURCE / "tests" / "isolated" / "run.py"


def _load():
    spec = importlib.util.spec_from_file_location("rig_isolated_run", RUNNER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUN = _load()


@pytest.fixture
def no_process(monkeypatch):
    """Fail the test if anything tries to start a process."""
    def refuse(*args, **kwargs):
        raise AssertionError(f"a process was started: {args!r}")
    monkeypatch.setattr(subprocess, "run", refuse)
    monkeypatch.setattr(subprocess, "Popen", refuse)


def _options(args, image):
    return args[2:args.index(image)]


def test_a25_the_default_container_has_no_network_and_no_mount(no_process):
    args = RUN.container_args("img", "name-1", ["-k", "one"])
    assert args[:2] == ["docker", "run"]
    options = _options(args, "img")
    assert options[options.index("--network") + 1] == "none"
    assert "--rm" in options and "--interactive" in options
    flags = [o.split("=", 1)[0] for o in options]
    for refused in RUN.CONTAINER_REFUSED:
        if refused != "--network":
            assert refused not in flags, refused
    assert flags.count("--network") == 1
    assert args[-2:] == ["-k", "one"]                      # the tests' arguments reach pytest untouched
    assert args[args.index("img") + 1:args.index("img") + 3] == ["sh", "-c"]


@pytest.mark.parametrize("extra", [
    ("-v", "C:/data:/data"),
    ("--volume=/:/host",),
    ("--mount", "type=bind,src=/,dst=/host"),
    ("--volumes-from", "another"),
    ("--network", "host"),
    ("--network=bridge",),
    ("--net=host",),
    ("--privileged",),
    ("--device", "/dev/sda"),
    ("--publish", "8080:80"),
])
def test_a25_a_mount_a_network_or_a_privilege_is_refused_before_a_process_starts(extra, no_process):
    with pytest.raises(RUN.Refused):
        RUN.container_args("img", "name-1", [], extra=extra)


def test_a25_an_argument_list_with_no_network_option_is_refused(no_process):
    with pytest.raises(RUN.Refused):
        RUN.check_container_args(["docker", "run", "--rm", "img", "sh"], "img")


def test_a25_the_runner_starts_docker_wsb_and_git_only(no_process):
    for program in ("bash", "sh", "powershell.exe", "pwsh", "python", "cmd.exe"):
        with pytest.raises(RUN.Refused):
            RUN.start([program, "anything"])


def _folders(tmp_path):
    made = {}
    for name in ("in", "out", "py", "git"):
        made[name] = tmp_path / "host" / name
        made[name].mkdir(parents=True)
    repo = tmp_path / "repo"
    repo.mkdir()
    return made, repo


def test_a25_the_default_sandbox_has_no_network_and_one_writable_folder(tmp_path, no_process):
    made, repo = _folders(tmp_path)
    config = RUN.sandbox_config([(str(made["in"]), RUN.SANDBOX_IN, True), (str(made["out"]), RUN.SANDBOX_OUT, False),
                                 (str(made["py"]), RUN.SANDBOX_PY, True), (str(made["git"]), RUN.SANDBOX_GIT, True)])
    RUN.check_sandbox_config(config, made["out"], repo)
    top = ET.fromstring(config)
    assert top.findtext("Networking") == "Disable"
    for name in RUN.SANDBOX_OFF:
        assert top.findtext(name) == "Disable", name
    read_only = {m.findtext("SandboxFolder"): m.findtext("ReadOnly") for m in top.iter("MappedFolder")}
    assert read_only == {RUN.SANDBOX_IN: "true", RUN.SANDBOX_OUT: "false", RUN.SANDBOX_PY: "true",
                         RUN.SANDBOX_GIT: "true"}


def test_a25_a_sandbox_with_a_network_is_refused(tmp_path, no_process):
    made, repo = _folders(tmp_path)
    folders = [(str(made["in"]), RUN.SANDBOX_IN, True), (str(made["out"]), RUN.SANDBOX_OUT, False)]
    for networking in ("Enable", "Default", ""):
        with pytest.raises(RUN.Refused):
            RUN.check_sandbox_config(RUN.sandbox_config(folders, networking=networking), made["out"], repo)


def test_a25_a_second_writable_folder_is_refused(tmp_path, no_process):
    made, repo = _folders(tmp_path)
    folders = [(str(made["in"]), RUN.SANDBOX_IN, False), (str(made["out"]), RUN.SANDBOX_OUT, False)]
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(RUN.sandbox_config(folders), made["out"], repo)
    only_other = [(str(made["in"]), RUN.SANDBOX_IN, False), (str(made["out"]), RUN.SANDBOX_OUT, True)]
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(RUN.sandbox_config(only_other), made["out"], repo)


def test_a25_a_results_folder_that_is_not_empty_or_is_in_the_repository_is_refused(tmp_path, no_process):
    made, repo = _folders(tmp_path)

    def config(results):
        return RUN.sandbox_config([(str(made["in"]), RUN.SANDBOX_IN, True), (str(results), RUN.SANDBOX_OUT, False)])

    (made["out"] / "left-over.txt").write_text("x", encoding="utf-8")
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(config(made["out"]), made["out"], repo)
    inside = repo / "results"
    inside.mkdir()
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(config(inside), inside, repo)
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(config(repo), repo, repo)
    with pytest.raises(RUN.Refused):                       # the repository inside the results folder
        RUN.check_sandbox_config(config(tmp_path), tmp_path, repo)
    with pytest.raises(RUN.Refused):
        RUN.check_sandbox_config(config(tmp_path / "absent"), tmp_path / "absent", repo)


def _done(args, stdout=b"", code=0):
    return subprocess.CompletedProcess(args, code, stdout, b"")


def test_a25_the_sandbox_is_stopped_and_the_copy_removed_when_a_step_fails(tmp_path, monkeypatch, no_process):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    made, _ = _folders(tmp_path)
    calls, staged = [], []

    def fake_start(args, *, data=None, timeout=0.0):
        calls.append(list(args))
        if args[:2] == ["wsb", "start"]:
            return _done(args, b'{ "Id": "abc-1" }')
        if args[:2] == ["wsb", "exec"]:
            raise subprocess.TimeoutExpired(args, timeout)
        return _done(args)

    def fake_folders(staging, results, shellcheck):
        staged.append(staging)
        return [(str(staging), RUN.SANDBOX_IN, True), (str(results), RUN.SANDBOX_OUT, False),
                (str(made["py"]), RUN.SANDBOX_PY, True)]

    monkeypatch.setattr(RUN, "start", fake_start)
    monkeypatch.setattr(RUN, "tree_files", lambda root=None: [])
    monkeypatch.setattr(RUN, "sandbox_folders", fake_folders)
    monkeypatch.setattr(RUN.shutil, "which", lambda name: "C:/stub/" + name)
    monkeypatch.setattr(sys, "platform", "win32")
    with pytest.raises(subprocess.TimeoutExpired):
        RUN.run_sandbox(["-k", "one"])
    assert ["wsb", "stop", "--id", "abc-1"] in calls
    assert [c[:2] for c in calls] == [["wsb", "start"], ["wsb", "exec"], ["wsb", "stop"]]
    assert staged and not staged[0].exists()


def test_a25_a_sandbox_that_would_be_refused_is_never_started(tmp_path, monkeypatch, no_process):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    made, _ = _folders(tmp_path)
    calls = []

    def fake_start(args, *, data=None, timeout=0.0):
        calls.append(list(args))
        return _done(args)

    def two_writable(staging, results, shellcheck):
        return [(str(staging), RUN.SANDBOX_IN, False), (str(results), RUN.SANDBOX_OUT, False)]

    monkeypatch.setattr(RUN, "start", fake_start)
    monkeypatch.setattr(RUN, "tree_files", lambda root=None: [])
    monkeypatch.setattr(RUN, "sandbox_folders", two_writable)
    monkeypatch.setattr(RUN.shutil, "which", lambda name: "C:/stub/" + name)
    monkeypatch.setattr(sys, "platform", "win32")
    with pytest.raises(RUN.Refused):
        RUN.run_sandbox([])
    assert calls == []


def test_a25_the_container_is_removed_when_the_run_is_cut_short(monkeypatch, no_process):
    calls = []

    def fake_start(args, *, data=None, timeout=0.0):
        calls.append(list(args))
        if args[:2] == ["docker", "run"]:
            assert data == b"the archive"                   # the tree goes in on standard input, not as a mount
            raise subprocess.TimeoutExpired(args, timeout)
        return _done(args)

    monkeypatch.setattr(RUN, "start", fake_start)
    monkeypatch.setattr(RUN, "tree_archive", lambda root=None: b"the archive")
    monkeypatch.setattr(RUN.shutil, "which", lambda name: "/stub/" + name)
    with pytest.raises(subprocess.TimeoutExpired):
        RUN.run_container(["-k", "one"])
    run = next(c for c in calls if c[:2] == ["docker", "run"])
    name = run[run.index("--name") + 1]
    assert calls[-1] == ["docker", "rm", "--force", name]


def test_a25_the_runner_removes_only_a_folder_it_made(tmp_path, monkeypatch, no_process):
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))
    kept = tmp_path / "someone-elses"
    kept.mkdir()
    (kept / "file.txt").write_text("x", encoding="utf-8")
    with pytest.raises(RUN.Refused):
        RUN._remove_made(kept, RUN.STAGING_PREFIX)
    nested = tmp_path / "deeper" / (RUN.STAGING_PREFIX + "abc")
    nested.mkdir(parents=True)
    with pytest.raises(RUN.Refused):                       # ours by name, but not directly under the temporary folder
        RUN._remove_made(nested, RUN.STAGING_PREFIX)
    assert (kept / "file.txt").is_file() and nested.is_dir()
    ours = tmp_path / (RUN.STAGING_PREFIX + "abc")
    ours.mkdir()
    RUN._remove_made(ours, RUN.STAGING_PREFIX)
    assert not ours.exists()


def test_a25_the_image_is_pinned():
    text = (SOURCE / "tests" / "isolated" / "Dockerfile").read_text(encoding="utf-8")
    froms = [ln for ln in text.splitlines() if ln.startswith("FROM ")]
    assert len(froms) == 1 and "@sha256:" in froms[0], froms
    assert "ARG PWSH_VERSION=" in text and "ARG PWSH_SHA256=" in text and "sha256sum -c" in text
    assert "requirements-harness.txt" in text and ":latest" not in text
