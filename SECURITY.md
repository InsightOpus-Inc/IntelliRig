---
librarian:
  class: living
---
# Security policy

## Reporting a vulnerability

Report a vulnerability in IntelliRig privately, through GitHub's private
vulnerability reporting: on the repository's **Security** tab, choose
**Report a vulnerability**. If you cannot use GitHub's form, email
security@intellirig.dev. Do not open a public issue, pull request or
discussion about it.

Say what is affected, how to reproduce it, and what an attacker could do with
it. You will get an acknowledgement, and the fix is worked on in private.

## Disclosure

Once a fix is released, the vulnerability is disclosed publicly in a GitHub
security advisory, with the versions affected and the version that fixes it,
and the reporter credited unless they ask not to be.

## Verifying a release

Each version of `intellirig` is published to PyPI from a tag, by
`.github/workflows/publish.yml`, and nowhere else. Three things are made for
the wheel, each of which you can check:

- **PyPI's attestation.** PyPI shows the file's provenance beside it, naming
  this repository and `publish.yml`.
- **GitHub's build provenance.** With the wheel downloaded:
  `gh attestation verify intellirig-<version>-py3-none-any.whl -R InsightOpus-Inc/IntelliRig`.
- **The GitHub release.** Each version has a release for its tag, holding the
  same wheel and its `SHA256SUMS`. Releases are immutable: their tag and files
  cannot change once published. Check one with `gh release verify v<version>
  -R InsightOpus-Inc/IntelliRig`.

pip and uv check a file's hash, not its attestation. A project's lockfile, with
the hashes it records, is still what pins the version it installs.

A version found faulty after it is published is yanked on PyPI and fixed in
the next patch version; nothing published is deleted.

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
