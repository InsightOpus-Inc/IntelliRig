# Supply-chain pack

Checks on what a project depends on and ships. Three tools, each answering a
different question, plus the pin file that governs the scanners themselves.

| Question | Tool | Gate or report |
|---|---|---|
| Are the scanners themselves trustworthy? | `python -m rig_supply_chain.pins --check` | Commit gate |
| Is what ships vulnerable? Is what we declare vulnerable? | `python -m rig_supply_chain.release_scan --tag <tag>` | Release gate |
| Is each dependency still alive? | `python -m rig_supply_chain.liveness` | Report; never fails |

"Is there a newer version?" is a fourth question. An update tool such as
Renovate answers it, and this pack does not wrap one yet.

## When bootstrap should offer this pack

Offer it when the target builds container images (a `Dockerfile` or a compose
file), or when it has dependency manifests (`requirements*.txt`,
`package.json`). The release scan and the pins need a container engine; the
liveness report needs only network access to the package registries.

## What it installs

```
rig/tools/rig_supply_chain/     this pack's package, beside the core
rig/supply-chain.json           the pack's settings (start from supply-chain.example.json)
rig/scanner-pins.json           created by the first `pins --add`
```

Merge `surface.fragment.json` into the project's surface
(`python -m rig.surface --merge`), so a change to the pin file needs a
change-log entry naming it.

Hook points:

1. **Commit gate.** One line in the gates manifest:
   `python -m rig_supply_chain.pins --check`
   The gate fails until the scanners are pinned. Until then, list it as off,
   with the reason, so the registry records that it is not running:
   `# off: python -m rig_supply_chain.pins --check  # scanners not pinned yet`
2. **Release.** Run the scan between build and push, in the project's own
   release script, and stop on a non-zero exit:
   `python -m rig_supply_chain.release_scan --tag <tag> --baseline <live tag>`
   Exit 0 is PASS or OVERRIDDEN, 2 is STOPPED, 3 is NOT SCANNED.
3. **Start of each unit of work.** Run the liveness report and a scan of the
   last release's images with `--report-only`, so planning starts from current
   findings.

The scan is not listed as a level-2 run in `rig.config.json` because it needs
the release tag, which a commit does not have. It belongs in the release
script.

## First setup

Pin each scanner. This needs the container engine and network access, and the
owner's approval, because it decides which scanner builds are trusted:

```
python -m rig_supply_chain.pins --add trivy aquasec/trivy aquasecurity/trivy <version> \
    --unsigned "<where the vendor says the image is unsigned>"
python -m rig_supply_chain.pins --add osv-scanner ghcr.io/google/osv-scanner google/osv-scanner <version> \
    --image-tag v<version> --unsigned "<source>"
```

For a vendor that signs its images, pin the verifier (`cosign`) first, then
add the tool with `--identity` (or `--identity-regexp`), `--issuer` and
`--source` instead of `--unsigned`. Check the image names, release
repositories and signing identities against each vendor's current
documentation; do not take them from this file.

Then list the images in `rig/supply-chain.json`:

```json
{ "images": { "api": "myproject-api:{tag}", "web": "myproject-web:{tag}" } }
```

## The rules it enforces

- **A scanner is pulled by digest, never by tag,** and a pin moves only to a
  published release that is past the minimum age and, where the vendor signs,
  verifies.
- **A scan that did not happen is never a pass.** A missing image, a missing
  engine or a broken pin file is NOT SCANNED, and stops the release.
- **A showstopper is** a finding at a blocking severity with a fix available,
  or a CRITICAL the live image did not have. An unfixable finding already live
  does not stop a release, because nobody can act on it.
- **Everything else is proposed, not acted on.** Other findings go into the
  scan record as proposed deferrals for the owner.
- **An override is recorded** with its reason, and the record keeps the history
  of every run.
- **The liveness report never fails a commit,** and a lookup that failed is
  reported as not checked, never as current.

## Not yet in the pack

- A wrapper for an update tool (currency).
- The inventory of native code that no package manager installed.
- Re-rating the previous release's proposed deferrals against a new scan.
- Excluding findings that an open deferral already names.

## Tests

```
python -m pytest packs/supply-chain/tests -q
```

The tests replace the container engine and the registries with fakes. The pack
has not been run against a real engine or real scanner images.
