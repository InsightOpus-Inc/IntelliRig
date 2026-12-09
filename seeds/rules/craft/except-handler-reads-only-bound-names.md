---
name: except-handler-reads-only-bound-names
description: "An exception handler that reads a name bound inside its own try block raises an unbound-name error and escapes the block meant to contain the failure; bind such names before the try"
transfer: craft
origin: adopted
evidence: "Three strikes in the originating practice; a one-line signature drift became a complete outage of one feature for four days, with the logged error naming the wrong variable"
enforcement:
  kind: prose
  ref: "checked at review; a syntax-tree query can find handlers that read names first bound in their try"
trigger:
  - "writing cleanup in an except or finally block"
applies_to: [python]
relates:
  - {to: signature-sweep-resolves-aliases, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 707}
---

**The rule.** A "non-blocking" try and except is non-blocking only if the handler cannot throw.

```python
hold = None                      # bound before the try
try:
    estimate = compute()         # may raise here
    hold = reserve(estimate)     # then this never runs
except Exception as err:
    log.warning("non-blocking: %s", err)
    if hold:                     # safe: hold is always bound
        release(hold)
```

**Why.** When the first statement raises, later names in the try were never bound. The handler's own error replaces the original and points at the wrong line.
