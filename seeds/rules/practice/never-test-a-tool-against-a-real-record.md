---
name: never-test-a-tool-against-a-real-record
description: "To find out what a tool that writes will do, run it on a copy; a probe against the real plan, log or ledger leaves a false entry that reads as a result"
transfer: practice
origin: adopted
evidence: "In a project bootstrapped from this harness, an agent checking whether a sealed acceptance row could be changed ran the acceptance tool on the real plan, expecting a refusal. The tool wrote PASS with the word 'probe' as evidence. Nothing had been measured. The agent noticed and reverted it; an unnoticed one would have stood as a passed check"
enforcement:
  kind: prose
  ref: "prose: no check can tell a probe from a real write at the moment it is made"
trigger:
  - "about to run a command that writes, to see whether it is refused or what it does"
  - "testing a claim about how a gate, a seal or a ledger behaves"
relates:
  - {to: a-miss-stays-on-the-record, kind: see-also}
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 404}
---

**The rule.** An experiment with a tool that writes is run on a copy. Never run a write against the real plan, log, ledger, scorecard or record to learn whether it will be refused.

**Why.** "It should refuse" is a prediction. When the prediction is wrong, the experiment has written into the record. A status of PASS, an approval, or a settled deferral then exists that nobody decided. It looks exactly like a real one, and the next reader has no way to tell.

**How to apply.**

- Copy the file to a scratch location outside the repository and run the tool there. Most tools take a path.
- If the tool only works in place, use a scratch repository or a throwaway branch, and discard it.
- Prefer a tool's read-only or dry-run mode when it has one.
- If a probe did write to a real record, revert it at once, read the file back to confirm, and record the miss where the unit's history is kept.
