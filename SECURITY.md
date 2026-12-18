---
librarian:
  class: living
---
# Security policy

## Reporting a vulnerability

Report a vulnerability in IntelliRig privately, through GitHub's private
vulnerability reporting: on the repository's **Security** tab, choose
**Report a vulnerability**. Do not open a public issue, pull request or
discussion about it.

Until the repository is public, that channel is not open (D-H-9-2). The
founder turns it on in the repository's settings when IntelliRig is
published.

Say what is affected, how to reproduce it, and what an attacker could do with
it. You will get an acknowledgement, and the fix is worked on in private.

## Disclosure

Once a fix is released, the vulnerability is disclosed publicly in a GitHub
security advisory, with the versions affected and the version that fixes it,
and the reporter credited unless they ask not to be.

## Supported versions

IntelliRig has no release branches. Fixes are made on `main`; a project picks
them up by installing the fixed version of the `intellirig` package and running `rig update`.

## Dependencies

The dependencies IntelliRig runs on are swept for known vulnerabilities. Each
sweep is a dated record under `docs/records/supply-chain/`. A finding that has
a fix, of medium severity or above or of unknown severity, is answered on the
record: taken in a plan that names it, deferred in the change log or the harness
log, or held
with a reason under `sweep.holds` in `rig/supply-chain.json`, the sweep's
settings.
