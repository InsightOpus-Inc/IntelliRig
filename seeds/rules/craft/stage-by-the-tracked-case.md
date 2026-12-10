---
name: stage-by-the-tracked-case
description: On a case-insensitive file system, stage a file by the case git tracks and check the commit's file list, because a pathspec in another case stages nothing and the commit still succeeds
transfer: craft
origin: adopted
evidence: In the originating practice a commit on a case-insensitive file system named a path in the wrong case; it staged nothing for that file and the commit reported success
enforcement:
  kind: prose
  ref: 'prose: a project can add a hook comparing staged paths with the ones intended'
trigger:
- staging files on Windows or macOS
- a commit that should include a renamed file
occurrences: []
index:
  section: Gates and commits
  order: 212
  hook: Stage by the exact case git tracks, and check the commit's file list; a wrong-case path stages nothing
---

**The rule.** On a case-insensitive file system, stage a file by the exact case git tracks, and read the
commit's file list before calling it done.

**Why.** A pathspec in another case matches nothing in git's index, so the file is not staged, and the commit still
succeeds with what was.

**How to apply.**

- Copy paths from `git status`, not from memory.
- After committing, compare `git show --name-only` with what was meant.
