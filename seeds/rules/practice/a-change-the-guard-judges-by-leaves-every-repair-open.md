---
name: a-change-the-guard-judges-by-leaves-every-repair-open
description: Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session locks and only a person can undo it
transfer: practice
origin: adopted
evidence: 'Recorded three times in IntelliRig''s own development: a change to what the session guard reads locked the session so that only the owner, editing by hand, could undo it'
enforcement:
  kind: prose
  ref: 'prose: whether a repair is still allowed depends on the change and the guard together'
trigger:
- editing the session guard or the registry it loads
- renaming a path the config, the surface or an agent setting names
- recording a plan approval
relates:
- to: read-back-what-a-tool-wrote
  kind: see-also
occurrences: []
index:
  section: Gates and commits
  order: 206
---

**The rule.** The session guard decides every tool call from files the agent can change. A change to one of those files is made so that, if it is wrong, some tool call that repairs it is still allowed. Where it cannot be, the change is made in one step that leaves the files consistent, and checked before the next call.

**Why.** The guard's own loader, its config, its surface and a plan's approval are all files. A half-applied change to them can make the guard refuse every call, the repair included, or make two checks each refuse the only repair the other allows. The session is then locked until a person edits by hand.

**How to apply.**

- Before a rename or move, list every file outside git that names the old path (`.mcp.json`, local settings) and change it in the same step.
- Change what the guard loads (its registry, the config, the surface) one change at a time, each leaving it runnable.
- Compose a change to the guard's own code whole, on a copy. Run the guard's tests and one sample call against the copy. Then replace the file in one write, never as a run of edits in which one calls what a later one defines.
- Change a guard file with the edit tools only, never with a shell command or a script: the guard can check the text an edit would leave, and it cannot see a rewrite.
- If a check refuses, ask before the next change what repair is still allowed. If none is, stop and give the owner the one edit to make.
