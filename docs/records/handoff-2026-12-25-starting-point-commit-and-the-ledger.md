---
librarian:
  class: record
  as_of: "2026-12-25"
---
# Handoff, 2026-12-25: the hook adds the sessions ledger to the one commit that may not hold it

True as of 2026-12-25 and IntelliRig 0.25.4, the version the reporting project ran. A downstream project that
takes IntelliRig as a development requirement reported it in a handoff of its own. This record keeps what H-39
needed from that handoff, restated in this repository's terms. H-39 is the unit that answers it.

## What happened

The project settled history made before its first push by a ruled starting point, as H-35 built it
(`handoff-2026-12-23-unpushed-history.md`): a commit of its own that sets `ci.judged_after`, with its
harness-log entry and the two stores `rig regen` rebuilds from the entry.

1. An agent's session had worked since the previous commit, so a row was pending in the local sessions log.
2. The commit was staged with its four files and made through the hook. Every gate passed, the check of the
   starting point among them.
3. After the gates passed, the hook wrote the session's line into the sessions ledger and staged the ledger
   into the commit, as it does for every commit. The commit now held five files.
4. `rig gates --ci` refused that commit: it "holds nothing else but its harness-log entry; it also changes
   rig/records/sessions.jsonl".

The project also gave a replay a range by hand whose base was a local commit, and read "which the remote
already had" about a commit no remote held. And with a valid starting point staged, `rig personal --check`
printed that no starting point was set.

## The finding

H-35 moved the gates onto the staged snapshot, so the hook and the replay judge the same files. What the hook
itself adds after the gates is outside that snapshot. The check of the starting-point commit allowed the config,
the harness log and the two rebuilt stores, and the hook's own writing made a fifth file. After a release run
the hook also stages the test-run log, by the same path; H-39 read that half in the code and tested it.

On a replay the base of the range stands for what the remote held. For a range a person gives by hand that is
an assumption the refusal did not state.

The commit that removes the harness is the other commit a gate limits. H-39 made it through its hook with a
session row pending: the hook judges a removal by the removal check alone and writes no ledger line into it, and
its replay passes with the ledger in the commit or without. No second defect.

## What H-39 decided

- **The commit that sets or moves `ci.judged_after` may hold the sessions ledger and the test-run log.** Any
  other file is refused as before, and the refusal says what the commit may hold.
- **Every gate that limits what a commit holds is tested through the hook,** with a session row pending.
- **A replay's refusal of a pushed starting point names the base it judged against,** and says that a range
  given by hand takes the remote's tip as its base. The refusal stays.
- **`rig personal --check` says a staged starting point passed,** and says none is set only when none is.

## What the reporting project runs after the release

1. `rig update` to 0.25.6, and its commit.
2. The commit that sets the starting point, made through the hook as any commit is. It holds the ledger, and
   `rig gates --ci <the remote's tip>..HEAD` passes it.
