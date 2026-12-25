---
librarian:
  class: record
  as_of: "2026-12-25"
---
# Handoff, 2026-12-25: IntelliRig 0.25.4 is on PyPI

True as of 2026-12-25. Written for the agent of a downstream project that takes IntelliRig as a development
requirement and reported the two findings recorded here on 2026-12-23 and 2026-12-24
(`handoff-2026-12-23-unpushed-history.md`, `handoff-2026-12-24-sweep-reads-ignored-files.md`). It says what
shipped and what that project runs. This repository never edits that project; every step below is that project's
own, on its owner's word.

## What shipped

`intellirig` 0.25.4 was published to PyPI on 2026-12-25, the first version there. The versions from 0.25.0 to
0.25.3 were never published. The wheel was built by this repository's `publish.yml` from the tag `v0.25.4`
(commit `e09bc63`), and PyPI and the GitHub release each hold it with its provenance.

```
uv tool install intellirig==0.25.4      # or: pipx install intellirig==0.25.4
```

No folder of wheels is needed any more. A project that verifies what it installs can run
`gh attestation verify <wheel> -R InsightOpus-Inc/IntelliRig` on the downloaded wheel and
`gh release verify v0.25.4 -R InsightOpus-Inc/IntelliRig`; `SECURITY.md` says how.

## What changed since 0.25.1, the version that project ran

None of these versions needs a migration.

- **0.25.2.** The CI workflow `rig init` writes is valid YAML when IntelliRig was installed by version, and
  `rig update` rewrites a project's workflow for the new version.
- **0.25.3.** The answer to the report of 2026-12-23:
  - the commit hook judges what a commit holds, not what the checkout holds, so a commit that passes its hook
    passes `rig gates --ci`;
  - a project bootstrapped before its first push can name a ruled starting point (`ci.judged_after` in
    `rig.config.json`: the commit and the ruling). Commits up to it are listed as not judged; commits after it
    are judged. It opens a person's own branch only: a checkpoint still cannot land on the default branch;
  - `rig update` gives Claude Code's `Stop` hook its own command, so a session ends when IntelliRig is not
    installed.
- **0.25.4.** The answer to the report of 2026-12-24:
  - the dependency sweep pins only the lockfiles git tracks or has staged, and the gate compares only those;
  - `rig sweep` names any other lockfile it finds on disk, apart, and does not compare it;
  - a sweep record made before 0.25.4 that pins an untracked file is refused, naming the files and saying to run
    `rig sweep`. One sweep writes the record in the new shape;
  - the skip list and the rule that a folder whose name starts with a dot is not read both stay as they were.

`BOOTSTRAP.md`, "Updating", is the authority on the update steps, and `docs/history/change-log.md` on what each
version changed.

## What that project runs

1. Close every editor and agent session open on the project, then install the version:
   `uv tool install --force intellirig==0.25.4`.
2. From the project's root, `rig update --to 0.25.4 --dry-run`. Show the person what it prints, and run
   `rig update --to 0.25.4` only on their yes. The project's requirement line and CI workflow then name 0.25.4,
   installed from PyPI with no folder of wheels.
3. `rig sweep` once, with the fetched folder on disk. The record pins the project's own lockfile and names the
   two others as not tracked. Commit the record; its hook passes, and `rig gates --ci` over it passes.
4. For the commits made before the first push, and the three the sweep check refused: they stay refused on
   replay until a ruled starting point names the last of them. Setting it takes the project owner's ruling, a
   harness-log entry and a commit of its own, as `BOOTSTRAP.md` says. How the default branch is first created
   on the remote is that owner's decision; the starting point does not open it.
5. `rig verify`, which also warns when the project's setup installs IntelliRig from a wheel folder while its CI
   workflow installs it from the index, and when the remote's default branch is not one the workflow runs on.

## What is not in 0.25.4

- The check of this release against real agent sessions (tier 3) passed 38 of its 39 plays on the published
  commit; the play that failed was the test's own fixture, and the guard refused nothing it should have allowed.
  The owner published on that record. It is fixed in a later unit.
- Whether a scanner reports findings from files git ignores was not examined; it is a recorded deferral here.

A fault found in 0.25.4 is reported to this repository (`SECURITY.md` for a vulnerability, an issue otherwise).
It is fixed by a later patch version; a published version is never replaced.
