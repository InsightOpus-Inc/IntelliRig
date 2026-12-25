# Supply-chain pack

Checks on what a project depends on and ships. Seven tools, each answering a
different question, plus the pin file that governs the scanners themselves.

| Question | Tool | Gate or report |
|---|---|---|
| Are the scanners themselves trustworthy? | `python -m intellirig.packs.supply_chain.pins --check` | Commit gate |
| Is what ships vulnerable? Is what we declare vulnerable? | `python -m intellirig.packs.supply_chain.release_scan --tag <tag>` | Release gate |
| What is known to be wrong with what we lock, before we plan? | `python -m intellirig.packs.supply_chain.sweep` | Run at the start of a unit; its record is a commit gate |
| Is each dependency still alive? | `python -m intellirig.packs.supply_chain.liveness` | Report; never fails |
| Is there a newer version? | `python -m intellirig.packs.supply_chain.currency` | Report; never a gate |
| Does an image hold native code no package manager installed, and is it declared? | `python -m intellirig.packs.supply_chain.native --service <service> --image <image>` | Run by hand on one image; the release scan takes the same inventory and gates on it |
| Which sweep methods does this machine have? | `python -m intellirig.packs.supply_chain.runners` | Report; prints JSON and exits 0 |

Each tool also answers to the `rig` command, by its module's name: `rig pins`,
`rig release_scan`, `rig sweep`, `rig liveness`, `rig currency`, `rig native`
and `rig runners`.

The questions do not overlap. An update tool reads transitive dependencies,
lockfiles and floating base-image tags, so currency is asked of Renovate, run
from its pinned digest, and is not reimplemented here. A dependency with no
release in years has "no update available", which reads like good news; that
is the liveness report's question.

## When bootstrap should offer this pack

Offer it when the target builds container images (a `Dockerfile` or a compose
file), or when it has dependency manifests (`requirements*.txt`,
`package.json`). The release scan and the pins need a container engine; the
liveness report needs only network access to the package registries.

## What it installs

```
intellirig/packs/supply_chain/ (in the package)  this pack's code; switched on by `packs` in rig.config.json
rig/supply-chain.json           the pack's settings, written from supply-chain.example.json with the sweep method chosen
rig/scanner-pins.json           created by the first `pins --add`
```

`rig init` and `rig update` merge `surface.fragment.json` into the project's
surface (`python -m intellirig.surface --merge <fragment>` does it by hand), so
a change to the pin file or to the declared native components needs a log
entry naming it: the harness log's, since the pack's files are classed as
harness.

Hook points:

1. **Commit gate.** One line in the gates manifest:
   `python -m intellirig.packs.supply_chain.pins --check`
   The gate fails until the scanners are pinned. Until then, list it as off,
   with the reason, so the registry records that it is not running:
   `# off: python -m intellirig.packs.supply_chain.pins --check  # scanners not pinned yet`
2. **Release.** Run the scan between build and push, in the project's own
   release script, and stop on a non-zero exit:
   `python -m intellirig.packs.supply_chain.release_scan --tag <tag> --baseline <live tag>`
   Exit 0 is PASS or OVERRIDDEN, 2 is STOPPED, 3 is NOT SCANNED.
   `--baseline` takes one tag for every service, or one for each service
   (`api=2.3.1,web=2.3.0`). The record is
   `docs/records/supply-chain/release-<tag>-scan.md` (the folder is `records`
   in the settings; `--out <path>` writes it elsewhere).
   `--allow-showstopper "<reason>"` goes on past STOPPED or NOT SCANNED: the
   record says OVERRIDDEN with the reason, and the exit is 0. `--report-only`
   writes the record and exits 0 whatever the scan found; a malformed tag or
   settings that cannot be read still exit 3, before any scan.
3. **Start of each unit of work.** Run the dependency sweep (`rig sweep`,
   below), so the plan starts from current findings. Where they apply, also
   run the liveness report, the currency report and a scan of the last
   release's images with `--report-only`.
4. **Commit gate for the sweep.** One line in the gates manifest:
   `python -m intellirig.packs.supply_chain.sweep --check`
   Bootstrap writes it, switched on when a method was chosen.

The scan is not listed as a level-2 run in `rig.config.json` because it needs
the release tag, which a commit does not have. It belongs in the release
script. What a release commit can be held to is the record: where
`python -m intellirig.release_artifacts` is one of the project's level-2 runs,
`supply-chain` is under `packs` and `images` lists a service, a release is
refused unless a scan record names a tag its change-log entry names, with the
verdict PASS, or OVERRIDDEN with its reason.

The pack's tools run whether or not `packs` lists it. Listing it also puts the
pack's modules in the registry of harness tools.

## First setup

Pin each scanner. This needs the container engine and network access, and the
owner's approval, because it decides which scanner builds are trusted:

```
python -m intellirig.packs.supply_chain.pins --add trivy aquasec/trivy aquasecurity/trivy <version> \
    --unsigned "<where the vendor says the image is unsigned>"
python -m intellirig.packs.supply_chain.pins --add osv-scanner ghcr.io/google/osv-scanner google/osv-scanner <version> \
    --image-tag v<version> --unsigned "<source>"
```

For a vendor that signs its images, pin the verifier (`cosign`) first, then
add the tool with `--identity` (or `--identity-regexp`), `--issuer` and
`--source` instead of `--unsigned`. Check the image names, release
repositories and signing identities against each vendor's current
documentation; do not take them from this file.

To move a pin later, which is again the owner's decision:

```
python -m intellirig.packs.supply_chain.pins --propose                each pinned tool's newer releases, their age in days, and `eligible` or `too new`
python -m intellirig.packs.supply_chain.pins --pin <name> <version>   move one pin, under the same checks as `--add`
```

Then list the images in `rig/supply-chain.json`:

```json
{ "images": { "api": "myproject-api:{tag}", "web": "myproject-web:{tag}" } }
```

`{tag}` is replaced by the release's tag. Other settings in the same file:

| Setting | Default | Meaning |
|---|---|---|
| `exempt` | `{}` | Service to the reason it is not scanned. The release scan skips it, and every scan record says so |
| `blocking_fixable` | `["CRITICAL", "HIGH", "MEDIUM"]` | The severities at which a finding with a fix stops a release, or asks the sweep for an answer |
| `lockfile_root` | `.` | The folder whose lockfiles the sweep and the release scan's lockfile scan read |
| `engine` | `docker` | The container engine's command |
| `pins` | `rig/scanner-pins.json` | The pin file |
| `records` | `docs/records/supply-chain` | Where the scan and sweep records are written |

A key the pack does not know is refused. `supply-chain.example.json` shows
every key; `settings.py` in the pack holds the defaults.

### The dependency sweep

The release scan needs a container engine and a built image. The sweep needs
neither: it reads lockfiles, so a project with no images and no deploy step
still learns what is known about its dependencies, at the point where a fix
can be planned.

There are three methods. The person chooses one at bootstrap, after the
installer has looked at what the machine has, and is shown what each sends
off the machine:

| Method | Needs | Leaves the machine |
|---|---|---|
| `osv-api` | Nothing installed; network access to OSV.dev | The name and version of each locked dependency |
| `trivy` | The Trivy program | Nothing about the project; it downloads a database and matches locally |
| `osv-scanner` | The OSV-Scanner program | The name and version of each locked dependency |
| `off` | | Nothing. No sweep is made. The default. |

**One method for the whole project.** The choice is written in
`rig/supply-chain.json` (`sweep.method`, and `sweep.version` for a scanner
program, set to the version found on the installing machine). It binds every
member:

- `rig sweep` runs by that method or does not run. There is no fallback to
  another method. A machine without the scanner gets NOT SWEPT and the place
  to install it.
- `rig join` and `rig verify` run `sweep --ready` (the project's `requires`
  list in `rig.config.json`), so a new member is told at joining.
- The gate refuses a record made with another method or another version.
- `rig/supply-chain.json` is classed as harness. Changing the method is a
  commit of its own with a harness-log entry, never a side effect of other
  work.

Different scanners read different advisory sources. Two members on two
methods would be keeping two records that cannot be compared.

```
rig sweep            sweep by the project's method and write the record
rig sweep --show     print the last record
rig sweep --ready    can this machine sweep by the project's method?
rig sweep --check    the commit gate
```

With `--json`, `--show` prints the record as JSON alone; a sweep prints it
and then the line that names the record's file. Exit 0: swept,
or the gate passes, or the machine is ready. Exit 1: the gate fails, the
machine is not ready, or the settings cannot be read. Exit 3: NOT SWEPT, or
`--show` found no record. A sweep that could not run writes no record.

`python -m intellirig.packs.supply_chain.runners` (`rig runners`) prints, as
JSON, the version of each method's program found on this machine, and whether
`docker`, `node` and `npx` are there. The installer reads the same module to
show the person what the machine has before they choose.

**The record** is `docs/records/supply-chain/sweep-<date>.json`: the method
and version, a digest of every lockfile, the findings, and what the method
could not read. Commit it; the next member starts from it and need not sweep
again until something changes.

**Which files it pins.** A lockfile is a file named `requirements*.txt` or one
of `package-lock.json`, `npm-shrinkwrap.json`, `yarn.lock`, `pnpm-lock.yaml`,
`Pipfile.lock`, `poetry.lock`, `uv.lock`, `go.sum`, `Cargo.lock`,
`Gemfile.lock` and `composer.lock`. In a git repository the sweep pins the
ones git tracks or has staged, and the gate compares those: they are the files
a commit holds, so the record gives one answer in this checkout, in a clone
and on the server.

A lockfile on disk that git does not track is named and nothing more: one that
a rule in `.gitignore` covers, or a new one not yet added. The sweep prints it,
the record lists it under `not_tracked`, and the gate never compares it. Add a
new lockfile with `git add` and sweep again, and it is pinned. With no tracked
lockfile at all, the sweep says NOT SWEPT and names the ones on disk.

Two rules hold for tracked files too. No file is read from a folder whose name
starts with a dot, or from `node_modules`, `venv`, `env`, `__pycache__`,
`dist`, `build`, `rig` or `site-packages`. Outside a git repository there is
no list of tracked files, and the sweep reads every lockfile on disk that
those two rules leave.

A record made before 0.25.4 may pin a file git does not track. The gate
refuses it, names the files, and says to run `rig sweep`; one sweep writes a
record of the new shape. A commit already made with such a record is refused
when the server replays it, and no later sweep changes that commit. Where
those commits were never pushed, a ruled starting point settles them:
`ci.judged_after`, in BOOTSTRAP.md, Step 1.

**The gate** (`sweep --check`) reads only the record, never the network. It
fails when:

- there is no record;
- the record pins a file git does not track;
- a lockfile changed since the record was made;
- the record is older than `sweep.max_age_days` (14);
- a finding that has a fix, at a severity in `blocking_fixable` or of unknown
  severity, has no answer.

A finding is answered by naming its id (or an alias, such as its CVE) in a
plan that takes the fix, in a log entry that defers it, or under
`sweep.holds` with a reason. The gate looks for the id as a whole word in
every plan in the plans folder, open or closed, and anywhere in the change log
and the harness log; it does not read what the plan or the entry says about
it. A finding with no published fix asks for nothing: nobody can act on it.

The commit that installs the harness is exempt. The first sweep is owed
straight after it.

What the built-in method does not do: it reads `package-lock.json`,
`npm-shrinkwrap.json`, `requirements*.txt` lines pinned with `==`, and
`Pipfile.lock`. Any other lockfile is listed in the record as not covered. It
cannot see a base image's system packages; that is the release scan's
question.

The Trivy and OSV-Scanner runners parse each tool's JSON report as its
documentation describes it. They are tested against sample reports, not yet
against the programs themselves.

### Liveness

`rig liveness` reads what the project declares, not the resolved tree: the
requirements files and `package.json` files named in the settings. It asks
PyPI and the npm registry about each dependency and reports a pinned version
that was yanked, an inactive classifier, deprecation wording, and no release
in more than `stale_days`. A lookup that failed is reported as NOT-CHECKED.
Each run appends one line to the report file; `--json` prints the findings.
It always exits 0.

```json
{ "liveness": { "stale_days": 730, "python_manifests": ["requirements.txt"],
                "npm_manifests": ["package.json"],
                "report": "rig/reports/dependency-findings.jsonl" } }
```

Those are the defaults. `python_manifests` is also where the release scan and
the currency report read a manifest's upper bounds and `# hold:` tokens.

### Currency

Pin `renovate` the same way as the scanners. The wrapper runs it on Renovate's
`local` platform, which works on the checked-out directory in lookup mode: no
branch, no pull request, no remote. Renovate's documentation marks that
platform experimental. The updates are read from its JSON log, from a record
that is not a documented interface, so a pinned version that stops emitting
it is reported as NOT CHECKED. `rig currency --from-log <file>` reads a saved
run, and `--json` prints the updates as JSON.

An update is reported as `deliberate` when it would cross a major version and
the manifest states an upper bound or a `# hold:` token; `known` when an open
deferral names the package; `open` otherwise.

### Native code no package manager installed

A library compiled in a Dockerfile, or a binary copied in, is in no package
database, so no scanner reports on it. To have the release scan inventory an
image for such files, name the service's Dockerfile:

```json
{ "native": { "dockerfiles": { "worker": "Dockerfile.worker" } } }
```

Declare each component in `rig/unpackaged-components.json`:

```json
{ "components": [ {
    "name": "libexample", "images": ["worker"], "paths": ["/usr/local/lib/libexample.so*"],
    "upstream": "https://example.org/libexample", "commit": "<full commit>",
    "pin": { "dockerfile": "Dockerfile.worker", "arg": "LIBEXAMPLE_COMMIT" } } ] }
```

The inventory is taken from an export of a created, never started, container
and compared with the Dockerfile's base image. Only the first four bytes of
each file are read.

The release scan takes this inventory for each service that names its
Dockerfile. `rig native --service <service> --image <image>` takes it for one
image by hand (`--base <image>` names the base instead of reading the
Dockerfile). It exits 0, 2 when a file is undeclared or a declared commit
differs from the Dockerfile's `ARG`, and 3 when the inventory could not be
taken.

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
- **A decision already made is not proposed again.** A package named by an
  open deferral, or held in a manifest by an upper bound or a `# hold:`
  token, is left out of the proposals and listed in the record's notes.
- **Earlier proposals are re-rated.** Each scan reads the baseline release's
  proposals against its own findings and reports a severity that moved, a fix
  that appeared, or a finding that is gone.
- **An undeclared native file stops the release,** and so does a declaration
  whose pinned commit differs from the Dockerfile's. An inventory that could
  not be taken is NOT SCANNED.
- **An override is recorded** with its reason, and the record keeps the history
  of every run.
- **The liveness report never fails a commit,** and a lookup that failed is
  reported as not checked, never as current.

## Not yet in the pack

- Looking up known advisories for a declared component's commit.
- The proof that the update tool and the scanners were actually run from
  their pins in a live engine: every test here uses a fake engine.

## Tests

```
python -m pytest packs/supply-chain/tests -q
```

The tests replace the container engine and the registries with fakes. The pack
has not been run against a real engine or real scanner images.
