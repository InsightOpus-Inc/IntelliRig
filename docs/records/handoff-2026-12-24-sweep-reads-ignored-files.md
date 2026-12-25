---
librarian:
  class: record
  as_of: "2026-12-24"
---
# Handoff, 2026-12-24: the dependency sweep reads files git ignores

True as of 2026-12-24 and IntelliRig 0.25.1, the version the reporting project ran. A downstream project that
takes IntelliRig as a development requirement reported it in a handoff of its own. This record keeps what H-37
needed from that handoff, restated in this repository's terms. H-37 is the unit that answers it.

## What happened

The project's build fetches a copy of another repository into a folder at its root. A rule in `.gitignore` covers
the folder, and the copy holds two `requirements*.txt` files the project never installs. Its sweep method is a
scanner program, with `lockfile_root` at the root.

1. `rig sweep` ran with the folder on disk. The record pinned three lockfiles: the project's own, and the two in
   the ignored folder.
2. The record was committed in the commit that closed a unit. At its hook every release gate passed, the sweep
   check among them.
3. `rig gates --ci` then refused that commit and the two after it, each at the sweep check and no other:
   "dependencies changed since the last sweep", naming the two files in the ignored folder.

Nobody staged less than they meant to: the files that differed are ones git is told never to track. The three
commits stayed unpushed.

## The finding

The sweep found lockfiles by walking the disk under `lockfile_root`. It skipped eleven folder names and every
folder whose name starts with a dot, and read any other folder, ignored by git or not. The record's `lockfiles`
was the digests of that walk, and the gate walked again and compared. A replay judges a commit in a worktree
that holds only the commit, where an ignored folder does not exist. So the record was a fact about one machine's
disk:

- a commit that passed its hook was refused by the replay, on the server and at the pre-push check;
- sweeping again on the same machine wrote the same record;
- two members, one with the folder and one without, each saw the other's record as stale;
- every later commit that carried the record was refused too.

The handoff read the code of 0.25.1 and 0.25.2. H-37 reproduced the finding on 0.25.3 before changing anything,
with the built-in method and a `requirements.txt` in an ignored folder. There the commit hook, which since H-35
judges the staged snapshot, refused the commit of the record as well, and a second sweep wrote the same record:
no commit of the sweep's record could pass.

The handoff also raised two matters it had not checked: whether a scanner's own walk can bring a finding from an
ignored file into the record, and that `rig release_artifacts` is not among the release checks `rig init`
installs, so a project that keeps audits learns of a badly formed documentation sweep from the scorecard.

## What H-37 decided

- **The record pins, and the gate compares, the lockfiles git tracks or has staged.** The checkout, the hook's
  snapshot and a replay then read one list.
- **A lockfile on disk that git does not track is named and not compared:** `rig sweep` prints it, and the record
  lists it under `not_tracked`.
- **A record that pins a file git does not track is refused,** naming the files and saying to run `rig sweep`. One
  sweep repairs it.
- **The skip list and the dot rule stay.** A project that moved its fetched copy into a dot folder as a workaround
  needs to change nothing.
- **Outside a git repository** the sweep walks the disk as before.
- **Commits already made** with a record of the old shape are refused on replay, and no later sweep changes them.
  Where no remote holds them, the starting point H-35 built settles them: `ci.judged_after`, set by the owner's
  ruling in a commit of its own. A test shows it covers a commit the sweep check refuses.
- **Deferred, on the owner's choice of the core fix:** what a scanner's own walk reports from an ignored file
  (D-H-37-1), and `rig release_artifacts` for a project that keeps audits (D-H-37-2).

## What the reporting project runs after the release

- `rig sweep` once, with the fetched folder on disk: the record pins the project's own lockfile, and names the
  two others as not tracked.
- A commit of that record passes its hook, and `rig gates --ci` over it passes.
- The three commits already refused stay refused on replay until a ruled starting point names the last of them.

After the first publication, a handoff document written here tells that project's agent what shipped. This
repository never edits that project.
