# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Unit numbering: Phase MAJOR.MINOR[.PATCH] for the product, H-N for the harness, and the next of each."""
from intellirig import config as rig_config, units


def setup_repo(repo, log="", harness=""):
    (repo / "docs/history").mkdir(parents=True, exist_ok=True)
    (repo / "docs/history/change-log.md").write_text("# Change log\n\n" + log)
    (repo / "docs/history/harness-log.md").write_text("# Harness log\n\n" + harness)
    return rig_config.load(repo)


def test_a_new_project_starts_at_one_point_zero_and_h_one(repo):
    repo.configure()
    n = units.next_numbers(*setup_repo(repo))
    assert n["last_product"] is None and n["next_unit"] == "Phase 1.0" and n["next_fix"] is None
    assert n["last_harness"] is None and n["next_harness"] == "H-1"


def test_the_next_numbers_follow_the_record_wherever_a_number_appears(repo):
    repo.configure()
    root, cfg = setup_repo(
        repo,
        log="- **2026-03-02** Phase 2.9.1: a fix\n  **Trigger:** [cause:incident] x\n\n"
            "- **2026-03-01** Phase 2.9: a feature\n  **Trigger:** [cause:planned] x\n",
        harness="- **2026-02-01** H-1: Harness bootstrapped\n  **Trigger:** [cause:planned] x\n")
    plans = root / cfg["paths"]["plans"]
    plans.mkdir(parents=True)
    (plans / "phase-2.10-plan.md").write_text("# Phase 2.10\n")          # planned, not yet logged; 2.10 is after 2.9
    (plans / "H-3-plan.md").write_text("# H-3\n")
    n = units.next_numbers(root, cfg)
    assert n["last_product"] == "Phase 2.10" and n["next_unit"] == "Phase 2.11"
    assert n["next_fix"] == "Phase 2.10.1" and n["next_major"] == "Phase 3.0"
    assert n["last_harness"] == "H-3" and n["next_harness"] == "H-4"
    repo.git("add", "-A")
    repo.git("commit", "-qm", "feat: Phase 2.11 - shipped; and H-9 - a gate")       # commit subjects count too
    n = units.next_numbers(root, cfg)
    assert n["next_unit"] == "Phase 2.12" and n["next_harness"] == "H-10"


def test_the_projects_own_word_for_a_unit_is_used(repo):
    repo.configure(work_unit="milestone")
    root, cfg = setup_repo(repo, log="- **2026-03-01** Milestone 4.2: x\n  **Trigger:** [cause:planned] x\n"
                                     "\n- **2026-02-01** Phase 9.9: an older word, not counted\n  **Trigger:** [cause:planned] x\n")
    n = units.next_numbers(root, cfg)
    assert n["next_unit"] == "Milestone 4.3"
    assert units.plan_name("Milestone 4.3") == "milestone-4.3-plan.md" and units.plan_name("H-7") == "H-7-plan.md"
    text = units.render(n)
    assert "milestone-4.3-plan.md" in text and "H-1-plan.md" in text and "never reused" in text
