# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import datetime as dt
import json
import urllib.error

from intellirig.packs.supply_chain import liveness, settings

NOW = dt.datetime(2026, 7, 1, tzinfo=dt.timezone.utc)


def pypi_doc(last="2026-05-01T00:00:00Z", pinned="1.0", yanked=False, classifiers=(), summary="A library"):
    return {"info": {"version": "1.0", "classifiers": list(classifiers), "summary": summary},
            "releases": {pinned: [{"upload_time_iso_8601": last, "yanked": yanked}]}}


def fetcher(table):
    def fetch(url, accept=None):
        name = url.rstrip("/").split("/")[-2] if url.endswith("/json") else url.rsplit("/", 1)[-1]
        got = table[name]
        if isinstance(got, Exception):
            raise got
        return got
    return fetch


def assess(doc, pinned="1.0"):
    facts = liveness.pypi("x", pinned, NOW, fetcher({"x": doc}))
    return liveness.assess("x", pinned, facts, 730)


def test_a_live_package_is_not_a_finding():
    assert assess(pypi_doc()) is None


def test_each_signal():
    assert assess(pypi_doc(last="2021-10-01T00:00:00Z"))["reasons"] == ["NO-RELEASE-4Y"]
    assert assess(pypi_doc(yanked=True))["reasons"] == ["PIN-YANKED"]
    assert assess(pypi_doc(classifiers=["Development Status :: 7 - Inactive"]))["reasons"] == ["INACTIVE-MARKER"]
    assert assess(pypi_doc(summary="Deprecated: use other-lib instead"))["reasons"] == ["DEPRECATION-TEXT"]


def test_a_failed_lookup_is_not_checked_never_current():
    f = assess(urllib.error.URLError("down"))
    assert f["reasons"] == ["NOT-CHECKED"] and "lookup failed: URLError" in f["note"]


def test_npm_deprecation_string_is_carried():
    doc = {"dist-tags": {"latest": "3.0.0"}, "time": {"created": "2020-01-01T00:00:00Z", "2.0.0": "2026-06-01T00:00:00Z"},
           "versions": {"2.0.0": {"deprecated": "renamed; install the new package"}}}
    facts = liveness.npm("y", "2.0.0", NOW, fetcher({"y": doc}))
    f = liveness.assess("y", "2.0.0", facts, 730)
    assert f["reasons"] == ["DEPRECATION-TEXT"] and f["note"].startswith("renamed") and f["latest"] == "3.0.0"


def test_requirements_parsing(tmp_path):
    req = tmp_path / "requirements.txt"
    req.write_text("# comment\nFlask==3.0.1  # pinned\nrequests[socks]>=2.0\nmy_pkg\n-r other.txt\n"
                   "git+https://example.com/x.git\n--index-url https://example.com\n\n")
    assert liveness.python_packages(req) == {"flask": "3.0.1", "requests": "", "my-pkg": ""}


def test_report_reads_configured_manifests_and_never_fails(tmp_path, monkeypatch, capsys):
    (tmp_path / "rig.config.json").write_text("{}")
    (tmp_path / "requirements.txt").write_text("alive==1.0\nstale==1.0\n")
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"gone": "^2.0.0"}}))
    table = {"alive": pypi_doc(), "stale": pypi_doc(last="2020-01-01T00:00:00Z"), "gone": urllib.error.URLError("x")}
    root, cfg = settings.load(tmp_path)
    findings, read = liveness.report(root, cfg, NOW, fetcher(table))
    assert read == ["requirements.txt", "package.json"]
    assert [(f["package"], f["surface"], f["reasons"]) for f in findings] == [
        ("stale", "python", ["NO-RELEASE-6Y"]), ("gone", "npm", ["NOT-CHECKED"])]

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(liveness, "report", lambda r, c: (findings, read))
    assert liveness.main([]) == 0                               # findings never fail a commit
    out = capsys.readouterr().out
    assert "1 finding(s), 1 not checked" in out
    log = (tmp_path / "rig" / "reports" / "dependency-findings.jsonl").read_text()
    assert json.loads(log)["findings"][0]["package"] == "stale"
