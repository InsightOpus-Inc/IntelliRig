"""What a team reads before adopting IntelliRig (H-20, decisions 9, 12, 13, 14 and 15: rows A18, A25 and A36)."""
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]


def team_section() -> str:
    text = (SOURCE / "BOOTSTRAP.md").read_text(encoding="utf-8")
    start = text.index("## A member of a team: trying it, proposing it, removing it")
    end = text.index("\n## ", start + 4)
    return " ".join(text[start:end].split())


def test_the_team_section_says_how_to_try_propose_and_bind_it():
    """A18."""
    t = team_section()
    for words in ("personal mode", "`rig remove`", "`rig promote --branch <name>`", "open a pull request",
                  "A reviewer who checks the branch out needs `rig` installed",
                  "After the merge, each member installs `rig` and runs `rig join`",
                  "`rig gates --ci`, run as a required CI check, is the one gate a member cannot skip"):
        assert words in t, words


def test_the_team_section_and_the_distribution_spec_say_what_binds_it_and_what_the_team_owns():
    """A25."""
    t = team_section()
    for words in ("the IntelliRig check required, a review required, administrators included",
                  "IntelliRig does not change a repository's settings",
                  "Removing IntelliRig is a pull request", "`rig remove --branch <name>`",
                  "A `CODEOWNERS` entry", "Require review from Code Owners",
                  "a ruleset** that requires the IntelliRig workflow", "Forks.",
                  "A pull request from a fork is judged by this repository's protection",
                  "uv sync --group harness"):
        assert words in t, words
    spec = " ".join((SOURCE / "spec/distribution.md").read_text(encoding="utf-8").split())
    assert "uv sync --group harness" in spec and "rig gates --ci" in spec and "### Two modes" in spec


def test_the_team_section_says_what_transcripts_keep_and_that_the_team_decides():
    """A36."""
    t = team_section()
    for words in ("IntelliRig copies no transcript", "on each person's own machine, under their home folder",
                  "never in the repository", "to prove that an approval or ruling is their own words",
                  "30 days by default", "offering 3650", "`cleanupPeriodDays`",
                  "the team decides it against its own data-retention policy"):
        assert words in t, words
