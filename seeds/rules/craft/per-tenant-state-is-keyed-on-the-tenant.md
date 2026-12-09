---
name: per-tenant-state-is-keyed-on-the-tenant
description: "When two routes render the same component, switching between them does not remount it; state loaded once on mount for one tenant is silently applied to the next"
transfer: craft
origin: adopted
evidence: "Found in the originating practice where every tenant-scoped route re-exported the same component as its unscoped twin"
enforcement:
  kind: prose
  ref: "checked at review"
trigger:
  - "loading data in a mount-only effect"
  - "a route that re-exports another route's component"
applies_to: [react]
relates:
  - {to: side-effects-split-across-parallel-paths, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 717}
---

**The rule.** Any state that belongs to a tenant, workspace or account is keyed on that identity, so changing it reloads the state.

**Why.** Nothing errors. The interface shows one tenant's data inside another's session even when every server read is correctly scoped.

**How to apply.**

- Put the tenant identity in the dependencies of every effect and cache key that loads tenant data.
- Or key the component on the identity so that it remounts.
- Test by switching tenants without a full page load.
