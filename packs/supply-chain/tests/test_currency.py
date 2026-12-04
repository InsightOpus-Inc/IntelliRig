# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json

from sc_fixtures import pin_entry

from intellirig import config as rig_config
from intellirig.packs.supply_chain import currency, intent, settings


def log(*records):
    return "\n".join(["plain text line", json.dumps({"msg": "something else", "config": {}}),
                      *[json.dumps(r) for r in records], "{not json"])


def dep(name, current, *new):
    return {"depName": name, "currentValue": current, "updates": [{"newVersion": v} for v in new]}


UPDATES = {"msg": "packageFiles with updates", "config": {
    "pip_requirements": [{"packageFile": "requirements.txt", "deps": [
        dep("Held_Pkg", "==1.30.0", "1.31.0", "2.1.0"), dep("patchy", "==2.0.0", "2.0.1"),
        dep("deferred-pkg", "==3.1.0", "3.2.0"), dep("current", "==1.0.0"), dep("odd", "==1.0.0", "0.9.0")]}],
    "npm": [{"packageFile": "web/package.json", "deps": [dep("left-pad", "^1.0.0", "1.3.0")]}]}}


def test_bump_classes():
    assert [currency.bump_class(a, b) for a, b in (("1.2.3", "1.2.4"), ("==1.2.3", "1.3.0"), ("^1.2", "2.0.0"),
                                                   ("1.2.3", "1.2.3"), ("2.0", "1.9"), ("latest", "1.0"), ("1", "1.0.1"))] == \
        ["patch", "minor", "major", None, None, None, "patch"]


def test_no_update_record_is_none_and_the_last_record_wins():
    assert currency.parse_log(log()) is None                    # the tool ran and said nothing we can read
    assert currency.parse_log("") is None
    assert currency.parse_log(log({"msg": "packageFiles with updates", "config": {}})) == {}     # checked, nothing to do
    first = {"msg": "packageFiles with updates", "config": {"npm": []}}
    assert currency.parse_log(log(first, UPDATES)) == UPDATES["config"]


def test_findings_carry_the_highest_offer_and_the_recorded_intent():
    got = currency.findings(UPDATES["config"], ceilings={"held-pkg"}, words={"deferred-pkg"})
    rows = {f["package"]: f for f in got}
    assert set(rows) == {"Held_Pkg", "patchy", "deferred-pkg", "left-pad"}        # no forward move: not a finding
    assert (rows["Held_Pkg"]["latest"], rows["Held_Pkg"]["bump"], rows["Held_Pkg"]["status"]) == ("2.1.0", "major", "deliberate")
    assert rows["deferred-pkg"]["status"] == "known" and rows["patchy"]["status"] == "open"
    assert [f["package"] for f in got][:2] == ["left-pad", "patchy"]              # undecided first, larger bumps first
    # A hold excuses not crossing a major. It does not excuse a minor inside the range.
    minor = {"pip_requirements": [{"packageFile": "requirements.txt", "deps": [dep("held-pkg", "==1.30.0", "1.31.0")]}]}
    assert currency.findings(minor, {"held-pkg"}, set())[0]["status"] == "open"


def test_intent_is_read_from_manifest_tokens_and_open_deferrals(project):
    root, _, _ = project
    (root / "requirements.txt").write_text(
        "bounded>=1.3,<2.0\nheld_pkg==1.30.0  # hold: 2.x changes the init call\n"
        "free==1.0.0  # we should hold this one someday\n# hold: a comment line\n-r other.txt\n")
    assert intent.ceilinged(root, ["requirements.txt", "absent.txt"]) == {"bounded", "held-pkg"}   # a token, never prose
    log_path = root / "docs/history/change-log.md"
    log_path.parent.mkdir(parents=True)
    log_path.write_text("# Change log\n\n- **2026-03-02** Closed\n  **Trigger:** [cause:planned resolves:D-1-2] done\n\n"
                        "- **2026-03-01** Deps\n  **Trigger:** [cause:planned] x\n"
                        "  **Deferred:** [D-1-1 blocked_by:vendor cat:dependency] upgrade `Deferred_Pkg` to 4.x; unrelated words\n"
                        "  [D-1-2 blocked_by:vendor cat:dependency] upgrade settled-pkg\n")
    words = intent.deferred_words(root, rig_config.load(root)[1])
    assert "deferred-pkg" in words and "settled-pkg" not in words and "unrelated" not in words


def test_the_tool_runs_by_digest_and_a_run_that_did_not_happen_is_not_checked(project, monkeypatch, capsys):
    root, _, pins = project
    cfg = settings.load(root)[1]
    assert currency.run(root, cfg)[0] is None and "renovate is not pinned" in currency.run(root, cfg)[1]
    pins(pin_entry("trivy"), pin_entry("osv-scanner"), pin_entry("renovate"))
    seen = {}

    class Done:
        returncode, stdout = 0, log(UPDATES)

    def fake(cmd, **kw):
        seen["cmd"] = cmd
        return Done()
    monkeypatch.setattr(currency.subprocess, "run", fake)
    pf, why = currency.run(root, cfg)
    assert pf == UPDATES["config"] and why == ""
    assert seen["cmd"][-1].startswith("vendor/renovate@sha256:") and "RENOVATE_PLATFORM=local" in seen["cmd"]
    Done.stdout = "no json here"
    assert currency.run(root, cfg) == (None, "renovate ran, and its log holds no 'packageFiles with updates' record")
    Done.returncode = 1
    assert currency.run(root, cfg)[1] == "renovate exited 1"

    monkeypatch.chdir(root)
    assert currency.main([]) == 0
    assert "NOT CHECKED: renovate exited 1. Currency was not checked; this is not a clean result." in capsys.readouterr().out
    saved = root / "run.log"
    saved.write_text(log(UPDATES))
    assert currency.main(["--from-log", str(saved)]) == 0
    out = capsys.readouterr().out
    assert "open       major requirements.txt: Held_Pkg ==1.30.0 -> 2.1.0" in out
    assert "2 manager(s), 2 manifest(s), 6 dependency(ies); 4 update(s) available, 4 with no recorded decision" in out
