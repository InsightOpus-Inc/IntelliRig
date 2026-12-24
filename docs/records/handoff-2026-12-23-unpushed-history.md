---
librarian:
  class: record
  as_of: "2026-12-23"
---
# Handoff, 2026-12-23: a repository bootstrapped before its first push

True as of 2026-12-23 and IntelliRig 0.25.1, the version the reporting project ran. A downstream project that
takes IntelliRig as a development requirement reported it in a handoff of its own. This record keeps what H-35
needed from that handoff, restated in this repository's terms. H-35 is the unit that answers it.

## What happened

The project was created, scaffolded and bootstrapped on one machine and never pushed. Its remote had no
branches. Its history, oldest first: two commits made before IntelliRig, the bootstrap, then five commits made
with the hooks installed, each passing its commit hook and each a checkpoint (`Rig-Tested: no (checkpoint)`).

- A push to the shared branch was judged first and refused: six checkpoints, as the tested-commit article
  requires. The project did not ask for that to change.
- A push to a branch of its own was refused by the pre-push hook, which judged all eight commits because the
  remote had no branch:
  - the second commit before adoption, with "rig.config.json not found", because no config existed to judge it by;
  - a commit whose dependency-sweep record was on disk and not staged when it was made;
  - a commit that added a harness-log entry and left the rebuilt causal graph unstaged.

The project's owner ruled that its history stays unpushed until a harness unit settles it, and ruled out
rewriting, squashing or reordering it, and skipping the hook.

## The two findings

**A, a defect.** The commit hook ran the level-1 gates in the checkout, so a gate that reads a record from disk
passed a commit that did not hold the record. `rig gates --ci` replays the commit in a worktree of what it holds,
so the two disagreed about the same commit. The handoff named two gates. H-35 found twelve of the twenty that read
repository files from disk.

**B, a missing capability.** A project that pushed before adopting IntelliRig never meets this. A repository
bootstrapped before its first push had no way to settle commits already made under the defect without rewriting
history or skipping the hook.

## What H-35 decided

- **A:** level 1 runs in a temporary worktree of the staged snapshot, built by the function `rig gates --ci`
  uses. `surface` and `enforcers` also run in the checkout, because part of each checks the machine.
- **A commit before adoption** (neither it nor its parent holds `rig.config.json`) is listed as not judged, as the
  first commit is.
- **B:** a starting point, `ci.judged_after` `{commit, ruled}`, set by the owner's ruling, in a commit of its own
  with its harness-log entry and the stores rebuilt from it (Amendment 1), naming a commit no remote holds. The
  commits up to it are listed as "not judged: before the starting point set by ruling <id>". It opens a person's
  own branch only; the shared branch still refuses a checkpoint (the owner's decision O5, 2026-12-23).
- **The documentation:** `BOOTSTRAP.md` Step 1 and the bootstrap skill say to push the history before the
  bootstrap first, and how the starting point is ruled and set. `rig verify` warns when `origin/HEAD` names a
  branch the CI workflow does not run on, and when the setup installs from a wheel folder while the workflow
  installs from the index.

## What the reporting project runs after the release

- `rig gates --ci <first>..main` passes. The commits up to the starting point are listed as not judged, naming the
  ruling, and the two after it are judged and pass.
- `rig gates --ci --landing <first>..main` still refuses the checkpoints.
- On a scratch copy with the starting point set, a new commit that fails a gate is refused.

After the first publication, a handoff document written here tells that project's agent what shipped. This
repository never edits that project.
