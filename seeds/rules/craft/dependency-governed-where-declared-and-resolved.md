---
name: dependency-governed-where-declared-and-resolved
description: "A dependency is governed only where it is declared and only where resolution actually re-runs; a minimum-version floor in a cached build layer freezes, and an environment with no manifest entry is governed by nothing"
transfer: craft
origin: adopted
evidence: "Seven strikes in the originating practice; the repository line looked right while an environment ran a different version"
enforcement:
  kind: prose
  ref: "behavioural; probing each environment for the installed version settles it"
trigger:
  - "adding or upgrading a dependency"
  - "a fix that depends on a library version"
relates:
  - {to: reproduce-in-the-shipping-runtime, kind: see-also}
  - {to: scan-what-ships-at-the-start, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 706}
---

**The rule.** Three parts, each of which fails on its own:

1. Declare the dependency in every manifest that provisions an environment which runs the code.
2. Pin it exactly, in a place where resolution re-runs.
3. Settle which version is live by probing each environment, never by reading the repository.

**Why.** A `>=` constraint in a cached layer resolves once and stays at whatever was current that day. A second environment whose manifest omits the dependency runs whatever happens to be installed.

**How to apply.**

- When adding or moving a dependency, list every environment that runs the code (each image, each job, each machine role) and find the manifest that provisions each one. One with no entry is a finding.
- Pin the version where resolution actually re-runs on the next build. A floor in a cached layer is not a pin.
- To say which version is live, run the probe in that environment (the interpreter's own import and version), and quote its output.
