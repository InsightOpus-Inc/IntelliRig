---
extends: intellirig/a-change-the-guard-judges-by-leaves-every-repair-open@0.16.0
occurrences:
- '2026-12-01'
- '2026-12-03'
enforcement:
  kind: prose
  ref: prose until the guard lets a repair one of its checks allows through the others
  planned: D-H-11-3
---

Why this repository holds it: Twice the guard locked the session so that only the owner, editing by hand, could undo it. On 2026-12-01 a half-applied batch of edits made the guard's own loader raise on every call, the repair included (H-10). On 2026-12-03 a package rename changed the paths the config declares while the clone's local `.mcp.json` still named the old ones, and an approval had been recorded without the owner's message time. The surface check then refused every edit except to the surface files, and the plan check refused the one surface file that needed the repair, so each check blocked the only repair the other allowed (H-11).
