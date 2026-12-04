# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import io
import json
import tarfile

from intellirig.packs.supply_chain import native, settings

ELF = b"\x7fELF" + b"\0" * 12


def image(files, links=()):
    """An exported image filesystem as a tar stream."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as tf:
        for src, dst in links:
            info = tarfile.TarInfo(src.lstrip("/"))
            info.type, info.linkname = tarfile.SYMTYPE, dst
            tf.addfile(info)
        for path, data in files.items():
            info = tarfile.TarInfo("./" + path.lstrip("/"))
            info.size = len(data)
            tf.addfile(info, io.BytesIO(data))
    buf.seek(0)
    return buf


def test_only_native_files_no_package_manager_owns_are_listed():
    files = {
        "/var/lib/dpkg/info/libc6.list": b"/lib/x86_64/libc.so.6\n/usr/bin/owned\n",
        "/usr/lib/x86_64/libc.so.6": ELF,                       # dpkg lists it through the /lib symlink
        "/usr/bin/owned": ELF,
        "/lib/apk/db/installed": b"P:musl\nF:usr/lib\nR:libmusl.so\n",
        "/usr/lib/libmusl.so": ELF,
        "/site/pkg-1.0.dist-info/RECORD": b"pkg/_speed.so,sha256=x,1\n",
        "/site/pkg/_speed.so": ELF,
        "/app/node_modules/@scope/addon/package.json": b"{}",
        "/app/node_modules/@scope/addon/build/addon.node": ELF,
        "/usr/local/lib/libbuilt.so.1": ELF,                    # compiled in the Dockerfile
        "/opt/tool": ELF,                                       # copied in
        "/opt/readme.txt": b"\x7fEL",                            # too short to be ELF
        "/opt/script.sh": b"#!/bin/sh\n",
    }
    assert native.inventory_tar(image(files, links=[("/lib", "usr/lib")])) == ["/opt/tool", "/usr/local/lib/libbuilt.so.1"]


def test_the_base_image_is_the_final_stage_and_follows_aliases():
    text = ("# FROM scratch in a comment\nFROM node:20@sha256:abc AS base\nRUN echo FROM nothing\n"
            "FROM golang:1.22 AS build\nFROM --platform=linux/amd64 base AS runner\n")
    assert native.base_image(text) == "node:20@sha256:abc"
    assert native.base_image("RUN true\n") is None
    assert native.arg_values("ARG LIB_COMMIT=abc123\n# ARG LIB_COMMIT=zzz\nRUN echo ARG LIB_COMMIT=nope\n", "LIB_COMMIT") == ["abc123"]


def test_files_are_matched_to_declarations_and_a_pin_must_equal_the_dockerfile(project):
    root, configure, _ = project
    configure(native={"dockerfiles": {"worker": "Dockerfile.worker"}})
    cfg = settings.load(root)[1]
    comp = {"name": "libbuilt", "images": ["worker"], "paths": ["/usr/local/lib/libbuilt.so*"], "commit": "abc123",
            "pin": {"dockerfile": "Dockerfile.worker", "arg": "LIBBUILT_COMMIT"}}
    other = {"name": "libgone", "images": ["worker"], "paths": ["/usr/local/lib/libgone.so*"]}
    (root / "rig/unpackaged-components.json").write_text(json.dumps({"components": [comp, other]}))
    (root / "Dockerfile.worker").write_text("FROM debian:12\nARG LIBBUILT_COMMIT=abc123\n")
    got = native.assess(root, cfg, "worker", ["/opt/tool", "/usr/local/lib/libbuilt.so.1"])
    assert got["matched"] == {"libbuilt": ["/usr/local/lib/libbuilt.so.1"]} and got["undeclared"] == ["/opt/tool"]
    assert got["stale"] == ["libgone"] and got["pin_problems"] == []
    assert native.assess(root, cfg, "api", ["/usr/local/lib/libbuilt.so.1"])["undeclared"] == ["/usr/local/lib/libbuilt.so.1"]

    (root / "Dockerfile.worker").write_text("FROM debian:12\nARG LIBBUILT_COMMIT=def456\n")
    assert "has `ARG LIBBUILT_COMMIT=def456` but the declaration says abc123" in \
        native.assess(root, cfg, "worker", ["/usr/local/lib/libbuilt.so.1"])["pin_problems"][0]
    (root / "Dockerfile.worker").write_text("FROM debian:12\n")
    assert "no `ARG LIBBUILT_COMMIT=` line" in native.assess(root, cfg, "worker", ["/usr/local/lib/libbuilt.so.1"])["pin_problems"][0]


def test_unreadable_declarations_are_not_an_empty_list(project):
    root, _, _ = project
    cfg = settings.load(root)[1]
    assert native.assess(root, cfg, "worker", ["/opt/tool"])["undeclared"] == ["/opt/tool"]      # no file: nothing declared
    (root / "rig/unpackaged-components.json").write_text("{broken")
    assert native.assess(root, cfg, "worker", ["/opt/tool"]) is None
    (root / "rig/unpackaged-components.json").write_text(json.dumps({"components": [{"name": "x"}]}))
    assert native.assess(root, cfg, "worker", ["/opt/tool"]) is None


def test_an_inventory_that_could_not_run_is_none(project):
    assert native.image_inventory("no-such-engine-xyz", "img:1") is None
    assert native.unpackaged("no-such-engine-xyz", "img:1", "base:1") is None
