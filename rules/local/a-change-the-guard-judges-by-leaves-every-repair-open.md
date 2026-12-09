---
name: a-change-the-guard-judges-by-leaves-every-repair-open
description: "Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session locks and only a person can undo it"
transfer: practice
origin: induced
enforcement:
  kind: prose
  ref: "prose until the guard lets a repair one of its checks allows through the others"
  planned: D-H-11-3
trigger:
  - "editing the session guard or the registry it loads"
  - "renaming a path the config, the surface or an agent setting names"
  - "recording a plan approval"
relates:
  - {to: read-back-what-a-tool-wrote, kind: see-also}
occurrences:
  - "2026-12-01"
  - "2026-12-03"
index: {section: "Gates and commits", order: 206}
---

**The rule.** The session guard decides every tool call from files the agent can change. A change to one of those files is made so that, if it is wrong, some tool call that repairs it is still allowed. Where it cannot be, the change is made in one step that leaves the files consistent, and checked before the next call.

**Why.** Twice the guard locked the session so that only the owner, editing by hand, could undo it. On 2026-12-01 a half-applied batch of edits made the guard's own loader raise on every call, the repair included (H-10). On 2026-12-03 a package rename changed the paths the config declares while the clone's local `.mcp.json` still named the old ones, and an approval had been recorded without the owner's message time. The surface check then refused every edit except to the surface files, and the plan check refused the one surface file that needed the repair, so each check blocked the only repair the other allowed (H-11).

**How to apply.**

- Before a rename or move, list every file outside git that names the old path (`.mcp.json`, local settings) and change it in the same step.
- Record an approval with `--at` set to the owner's message time, never the time the command runs.
- Edit the guard and what it loads one change at a time, each leaving it runnable.
- If a check refuses, ask before the next change what repair is still allowed. If none is, stop and give the owner the one edit to make.
