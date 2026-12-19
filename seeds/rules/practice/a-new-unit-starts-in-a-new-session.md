---
name: a-new-unit-starts-in-a-new-session
description: "When a commit closes a unit of work, the next unit is planned in a new session; what the session learned that the next one needs is written into the repository first"
transfer: practice
origin: adopted
evidence: "Observed in the project that built this harness: one session went on across the commits of three units, and its two ledger lines each held a largest context of about 390,000 tokens, though the plan, the log entry and the memory index of each unit already held what the next one needed"
enforcement:
  kind: prose
  ref: "prose, with a prompt where an agent can ask: the Claude Code adapter's session guard puts the next plan to the person (next_plan_in_a_closed_session); where an agent cannot ask, it is a warning"
trigger:
  - "a commit whose log entry closes a plan"
  - "writing the next unit's plan"
  - "ending a session"
relates:
  - {to: what-is-worth-remembering-goes-in-the-repository, kind: see-also}
  - {to: plan-approved-before-code, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 119, hook: "After the commit that closes a unit, plan the next one in a new session"}
---

**The rule.** When a commit closes a unit of work, the next unit is planned in a new session. Before the session ends, what it learned that the next one needs goes into the repository: a rule, a log entry, a record, or a draft of the next plan.

**Why.** A session carries everything it has read and done into every later call. After the commit that closes a unit, most of that is the closed unit's history: the next unit pays for it in every call and reads its own work through it. The harness is built so that a fresh session starts with what it needs: the plan, the change log, the rulings and the memory index are in the repository, and the lookup finds the rest. Nothing made a session stop at the boundary, so a session went on from one unit to the next out of habit.

**How to apply.**

- A commit closes a unit when a log it stages cites a plan the committed log does not. `rig gates` then prints one line naming the plan, and `rig status` lists the session under "Sessions that closed a unit", with what it has carried.
- One session guard entry holds the rule, `next_plan_in_a_closed_session`. When a session that has closed a unit goes to create a plan (a `.md` file directly in the plans folder), the person is asked in the agent's own permission prompt. Allowing the call goes on in the same session, and that is the person's choice to make; nothing is typed.
- Codex cannot ask, and Cursor cannot ask before a file write. There the agent is told the reminder and the write goes ahead.
- A draft is not asked about. A file in a folder under the plans folder is where a session hands the next unit to a new one.
- Clearing the context or starting a new session ends it: the session that closed the unit is gone.
- A project that does not want the prompt switches the entry off in its own `rig/guard-rules.json`, with a reason, or declines it at `rig seeds review`.
- What this does not see: a plan made through the shell (a move, a copy, a redirect); a commit in personal mode, where no log is committed to compare; a session whose agent's hooks are not installed.
