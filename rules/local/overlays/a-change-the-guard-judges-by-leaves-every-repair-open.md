---
extends: intellirig/a-change-the-guard-judges-by-leaves-every-repair-open@0.16.0
occurrences:
- '2026-12-01'
- '2026-12-03'
- '2026-12-15'
enforcement:
  kind: hook
  ref: guard:guard_file_loads
---

Why this repository holds it: Three times the guard locked the session so that only the owner, editing by hand, could undo it. On 2026-12-01 a half-applied batch of edits made the guard's own loader raise on every call, the repair included (H-10). On 2026-12-03 a package rename changed the paths the config declares while the clone's local `.mcp.json` still named the old ones, and an approval had been recorded without the owner's message time. The surface check then refused every edit except to the surface files, and the plan check refused the one surface file that needed the repair, so each check blocked the only repair the other allowed (H-11). On 2026-12-15 the agent edited the guard in steps, and one step made `main` call a helper that a later step was to define: every hook call raised `NameError`, the repair included, until the owner pasted the helper in by hand (H-26).

What holds it here since H-26 Amendment 1: the guard's `main` answers a defect anywhere in its own code by letting the repair through and refusing every other call, and the entry `guard_file_loads` refuses a Write or Edit that would leave a Python file in the guard's directory unable to compile. Neither sees a guard file rewritten by a shell command or a script, and two checks that each block the other's repair are still owed (D-H-11-3).
