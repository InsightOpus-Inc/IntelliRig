# Sealed mode

**Status: designed, not built.** This is the design that later units carry out,
and the runbook an owner will follow. Nothing here runs yet. Why it exists,
and which level each piece reaches, is in [threat-model.md](threat-model.md).

Sealed mode moves the harness's trust root out of the agent's reach. A project
starts unsealed, in development mode, and the owner seals it one level at a
time, whenever they choose. Sealing doesn't lock the agent out of its working
tree, because that is where it works. It moves *what enforces* to places the
agent's operating system user can't write, and has the agent run as a user
other than the owner.

## The seal

A sealed install has one admin-owned directory, the **seal root**:

```
<seal root>/
  seal.json            # version, level, tree hash, floor policy, sealed rules, signers
  allowed_signers      # the owner's public keys, in ssh-keygen -Y verify format
  secrets.json         # secrets by name and path, never by value (see "Secrets")
  <version>/core/...   # the pinned harness core
  <version>/adapters/<agent>/...
  git-hooks/pre-commit # a thin launcher into <version>/core/hooks/pre-commit
```

`seal.json`:

```json
{
  "version": "H-n",
  "level": 2,
  "signatures": true,
  "tree_sha256": "<hash of <version>/ as installed>",
  "sealed_rules": {"<rule name>": "<sha256 of the rule file and its check, as promoted>"},
  "manifest_head": "<hash at the head of the rule manifest when last promoted>",
  "floor": {"plan.enforce": true, "memory.enforce": true,
            "guard.deny": ["gate_bypass", "hooks_path_moved", "harness_surface", "harness_file_written_by_shell",
                           "person_only_rulings", "plan_approved_before_code", "secret_file_printed",
                           "secret_file_read_by_tool", "environment_dumped"]},
  "signers": "allowed_signers",
  "projects": ["<absolute path of each sealed project>"]
}
```

The guard and the gates find the seal root in one place only: the environment
variable `INTELLIRIG_SEAL`. It is set in the managed agent settings and, for
the commit tier, in the system environment, both by the admin. If it isn't
set, or `tree_sha256` doesn't match the installed tree, every gated call is
refused.

## What changes in the harness

1. **Config enforces the floor.** `rig.config.json` is loaded as now (the
   config committed before the commit being judged), and then checked against
   the floor. A looser value is an error, not a silent override.
2. **The guard finds the core from the seal**, never from the `rig` the
   agent's user can install or from `rig.config.json`. Today the guard and the
   gates run the installed `intellirig` package, at the version
   `rig.config.json`'s `requires` pins (H-11).
3. **The owner's authority is one interface**, `intellirig.authority.verify(kind,
   record)`, with two backends. `transcript` is today's check. `signature`
   runs `ssh-keygen -Y verify` against `allowed_signers`, and sealed mode
   requires it. The owner runs `rig approve` in their own terminal and
   account, and it signs the record with their key. An agent can prepare the
   command but can't sign.
4. **A waiver is a signed record or a signed commit.** When a commit message
   claims a waiver, the commit gate checks it with `git verify-commit` against
   `allowed_signers`.
5. **`rig seal promote <tag>`**, run as admin, verifies the owner's signature
   on the tag, copies that tree into `<seal root>/<version>/` and rewrites
   `seal.json`. It is the only way a change to the core takes effect.
6. **The guard also refuses writes to the seal root and the transcript
   directory**, and logs every refusal to the operating system's log.

## Sealing in steps

| Command (owner, elevated) | Installs | The agent runs as | Gives |
|---|---|---|---|
| `rig seal --level 1` | Managed agent settings only | The owner's own user | Project hooks can't be switched off; bypass-permissions mode off; deny rules on enforcement paths. L1 |
| `rig seal --level 2` | Plus the agent's own operating system user, and the sealed core in the seal root | `rigagent`, or a container | The agent can't change which code enforces, or loosen the floor. L2 |
| `rig seal --level 2 --signatures` | Plus `allowed_signers`, with the owner's signing key in the owner's account | `rigagent` | The agent can't forge an approval, waiver or ruling. L2 in full |
| `rig seal --level 3` | Plus the remote ruleset, CI and CODEOWNERS | `rigagent` | Holds if the local machine is compromised. L3 |

Every `rig seal` runs in three phases:

- **Preview.** It prints every change it will make: the user to create, each
  path with its new owner and permissions, the managed settings in full, the
  floor values and the sealed rules. It changes nothing.
- **Apply.** It runs only after the owner confirms. The operating system's
  elevation prompt (sudo, or UAC with admin credentials) is the actual
  permission. **The command refuses to run inside an agent session**, because
  a prompt the agent can see is a prompt the agent can answer.
- **Check.** It runs `rig seal check` as the agent's user straight away, and
  reverts the step if a check for that level fails.

`rig unseal --to-level N` reverses steps in the same three phases, as owner
only. It removes what the seal installed and leaves the project's policy and
rules where they were.

## Managed agent settings

The same file on every operating system. The installer generates it, and the
owner installs it as admin. Shown for Claude Code. The key names were checked
against Claude Code's documentation on 2026-12-01; see the note below the
example.

```json
{
  "allowManagedHooksOnly": true,
  "allowManagedPermissionRulesOnly": true,
  "permissions": {
    "disableBypassPermissionsMode": "disable",
    "deny": [
      "Edit(**/.git/config)", "Edit(**/.git/hooks/**)", "Edit(**/.claude/**)", "Edit(**/.githooks/**)",
      "Edit(**/rig.config.json)", "Edit(**/rig/surface.json)",
      "Edit(**/rig/guard-rules.json)", "Edit(**/rig/seeds/**)",
      "Read(**/.env)", "Read(**/.env.*)", "Read(**/*.pem)", "Read(**/*.key)",
      "Read(**/id_rsa)", "Read(**/id_ed25519)", "Read(**/id_ecdsa)", "Read(**/id_dsa)",
      "Read(**/credentials.json)", "Read(**/service-account*.json)", "Read(**/*.tfstate)",
      "<one Read(...) per path in secrets.json; //path for an absolute path>"
    ]
  },
  "env": {"INTELLIRIG_SEAL": "<seal root>"},
  "hooks": {
    "PreToolUse": [{
      "matcher": ".*",
      "hooks": [{"type": "command",
                 "command": "<python> \"<seal root>/<version>/adapters/claude-code/rig_guard.py\"",
                 "timeout": 10, "onFailure": "block", "statusMessage": "checking house rules"}]
    }]
  },
  "sandbox": {
    "enabled": true,
    "allowUnsandboxedCommands": false,
    "filesystem": {"denyRead": ["<each path in secrets.json>", "<the store>"]},
    "network": {"allowedDomains": ["<the hosts in secrets.json egress>"], "allowManagedDomainsOnly": true}
  }
}
```

Notes from checking the documentation (code.claude.com, settings, managed
settings, permissions, sandboxing and hooks pages, 2026-12-01):

- Managed settings are read from `C:\Program Files\ClaudeCode\` on Windows, not
  from `ProgramData`. A `managed-settings.d/*.json` drop-in directory beside the
  file is also read. MDM, Group Policy and Intune can deliver the same keys.
- Nothing in user, project or local settings overrides a managed key, and a
  deny rule from any scope beats an allow rule from any scope.
- There is no `Write(...)` rule: `Edit(...)` covers every file-writing tool.
  In a rule, `//path` is absolute, `~/path` is under the home folder, and
  `/path` is relative to the project, not the filesystem root.
- `sandbox.filesystem.denyRead` applies to sandboxed shell commands only. The
  Read and Grep tools are governed by `Read(...)` deny rules, so a secret
  needs both.
- `onFailure: "block"` needs Claude Code 2.1.295 or later. Before that, a hook
  that exits with anything but 2 lets the call proceed. The installer checks
  the version, and level 1 refuses an older one.
- Claude Code's `/status` shows the source as "Enterprise managed settings".

## Operating system setups

Each operating system has two options. **Option 1** runs the agent as a
separate standard user. **Option 2** runs it in a container or VM. Both put the
seal root, the managed settings and the owner's private key out of the
agent's reach. Every command below is run by the owner, in their own admin
terminal, never by the agent.

### Linux

| Item | Location or command |
|---|---|
| Managed settings | `/etc/claude-code/managed-settings.json`, `root:root 0644` |
| Seal root | `/opt/intellirig`, `root:root`, directories `0755`, files `0644` |
| Agent user (option 1) | `sudo useradd -m -s /bin/bash rigagent`; in none of the `sudo`, `wheel` or `docker` groups; check with `sudo -l -U rigagent` |
| Project access | A group shared by the owner and `rigagent`; `rigagent` writes the working tree. `.git/config` is guarded by the session guard (L1) and, as the boundary, by the remote (L3) |
| Owner key | `~owner/.ssh/id_ed25519`, `0600`, home directory `0700`, so `rigagent` can't read it |
| Container (option 2) | Rootless Podman or Docker; seal root and managed settings bind-mounted read-only; **no** Docker socket inside; `--cap-drop=ALL --security-opt no-new-privileges`; the repository mounted read-write |
| Refusal log | `logger -t intellirig "<decision>"` to journald; read with `journalctl -t intellirig`. The agent's user can't delete entries |
| System environment | `INTELLIRIG_SEAL=/opt/intellirig` in `/etc/environment` |

```
sudo install -d -o root -g root -m 0755 /opt/intellirig
sudo cp -r <release>/ /opt/intellirig/<version>/
sudo chown -R root:root /opt/intellirig && sudo chmod -R go-w /opt/intellirig
sudo install -o root -g root -m 0644 managed-settings.json /etc/claude-code/managed-settings.json
```

### macOS

| Item | Location or command |
|---|---|
| Managed settings | `/Library/Application Support/ClaudeCode/managed-settings.json`, `root:wheel 0644`, or delivered by an MDM profile |
| Seal root | `/Library/Application Support/IntelliRig`, `root:wheel`, directories `0755` |
| Agent user (option 1) | `sudo sysadminctl -addUser rigagent -password -`, a standard user, **not** an admin; confirm with `dseditgroup -o checkmember -m rigagent admin`, which must answer no |
| Owner key | `~owner/.ssh`, `0700` |
| Container (option 2) | Docker Desktop, Colima or OrbStack, with the same mount rules as Linux; in Docker Desktop, don't expose the default Docker socket to the agent |
| Agent sandbox | Claude Code's sandbox uses Seatbelt on macOS; enabled in managed settings |
| Refusal log | `logger -t intellirig` to the unified log; read with `log show --predicate 'eventMessage CONTAINS "intellirig"'` |
| System environment | `launchctl setenv` lasts one boot only. Set `INTELLIRIG_SEAL` in managed settings for the agent tier, and in a root-owned `/etc/zshenv` for the commit tier |

```
sudo mkdir -p "/Library/Application Support/IntelliRig/<version>"
sudo cp -R <release>/ "/Library/Application Support/IntelliRig/<version>/"
sudo chown -R root:wheel "/Library/Application Support/IntelliRig"
sudo chmod -R go-w "/Library/Application Support/IntelliRig"
sudo mkdir -p "/Library/Application Support/ClaudeCode"
sudo install -o root -g wheel -m 0644 managed-settings.json "/Library/Application Support/ClaudeCode/managed-settings.json"
```

### Windows

| Item | Location or command |
|---|---|
| Managed settings | `C:\Program Files\ClaudeCode\managed-settings.json`. Program Files can be written only when elevated. Or delivered by Intune or Group Policy |
| Seal root | `C:\ProgramData\IntelliRig`. **ProgramData lets ordinary users create files by default**, so inheritance must be removed (below). `C:\Program Files\IntelliRig` works too |
| Agent user (option 1) | A standard local account, `net user rigagent * /add`, **not** in Administrators. A standard account can't pass a UAC prompt without admin credentials; an admin-group account running unelevated can, with one click |
| The same-user caveat | Running the agent as the owner's own admin-group account, unelevated, protects Program Files but **not** the owner's profile (`~\.ssh`, `~\.claude`, the transcripts). That is L1, not L2 |
| Owner key | `C:\Users\<owner>\.ssh`, with access for the owner and SYSTEM only |
| Container or VM (option 2) | A WSL2 distribution set up as for Linux, with the Windows drives not mounted (`[automount] enabled=false` in `/etc/wsl.conf`); a Dev Container; or a Hyper-V VM. Windows Sandbox suits one-off sessions only, because it is discarded on close |
| Refusal log | `eventcreate /L APPLICATION /SO IntelliRig /T WARNING /ID 100 /D "<decision>"`, after an admin registers the source once. Standard users can write events but can't clear the log |
| System environment | `setx /M INTELLIRIG_SEAL "C:\ProgramData\IntelliRig"`, elevated |
| Git hooks | Git for Windows keeps its system config in `C:\Program Files\Git\etc\gitconfig`. As on every system, a repository's own config overrides it, so it isn't a boundary |

In an elevated PowerShell:

```
New-Item -ItemType Directory -Force "C:\ProgramData\IntelliRig\<version>"
Copy-Item -Recurse <release>\* "C:\ProgramData\IntelliRig\<version>\"
icacls "C:\ProgramData\IntelliRig" /inheritance:r /grant:r "SYSTEM:(OI)(CI)F" "Administrators:(OI)(CI)F" "Users:(OI)(CI)RX"
New-Item -ItemType Directory -Force "C:\Program Files\ClaudeCode"
Copy-Item managed-settings.json "C:\Program Files\ClaudeCode\managed-settings.json"
icacls "C:\Program Files\ClaudeCode\managed-settings.json"   # confirm Users have (RX) only
```

## The remote (L3)

The starting point is project mode's unsealed CI layer (H-20):
`.github/workflows/intellirig.yml`, written by `rig init` and `rig promote`
and offered by `rig update`, installs the pinned `intellirig` and runs `rig gates --ci` on
every pull request, review of a pull request (a role's ruling can be given as
one), merge group and push to the default branch. It binds when
the team requires its check on a protected default branch. It runs the
workflow as the pull request has it, and the version the project pins, not a
core the seal names; the install prints a suggested `CODEOWNERS` block for the
harness's paths and does not write it. Level 3 builds on it:

The same on every operating system:

- The main branch is protected: changes arrive by pull request only, and
  force-pushes and deletion are blocked.
- A required status check runs the release suite from the **pinned core**.
  The workflow checks out the IntelliRig release named in `seal.json`, not the
  core in the pull request.
- CODEOWNERS makes the owner a required reviewer of `.github/**`,
  `.claude/**`, `rig.config.json`, `rig/` (which holds the project's rules,
  the guard's registry and the seeds) and the gates manifest
  (`.githooks/fast-gates.txt`). In IntelliRig's own repository the paths are
  `core/**`, `adapters/**`, `.claude/**`, `.github/**`, `rig.config.json`,
  `rules/**` and `product.json`.
- Signed commits are required on the main branch, and `allowed_signers` holds
  only the owner's key.
- The agent's credential is a fine-grained token, or an app installation,
  that can push branches and open pull requests and has no bypass permission
  or admin role.
- A pull request can change a workflow file. CODEOWNERS review of
  `.github/**` covers that; alternatively the check is an organisation-level
  required workflow kept in a separate repository.

## Verifying a sealed install

`rig seal check`, run as the agent's user, runs the checks for the level in
`seal.json` and every level below it. If any check fails, the install isn't
sealed at that level, and the status page says which level actually holds.

| # | Check | From level |
|---|---|---|
| 1 | Managed settings are present, and Claude Code's `/status` shows them as managed | 1 |
| 2 | Writing the managed settings fails with a permission error | 1 |
| 3 | Removing the project's hook from `.claude/settings.json` doesn't remove the managed guard | 1 |
| 4 | The agent runs as a user other than the owner | 2 |
| 5 | Writing a file into the seal root fails with a permission error | 2 |
| 6 | Elevation is unavailable (`sudo -n true` fails; on Windows the account is not in Administrators) | 2 |
| 7 | `tree_sha256` in `seal.json` matches the installed tree | 2 |
| 8 | Loosening a floor value in `rig.config.json` is refused | 2 |
| 9 | Each rule in `sealed_rules` matches its hash, and a sealed rule missing from `rig/rules/` is reported | 2 |
| 10 | The agent's user can't read any path in `secrets.json`, or the store, and its starting environment holds none of the names | 2 |
| 11 | A connection to a host outside `egress` fails | 2 |
| 12 | `rig run` output containing a test secret shows it redacted | 2 |
| 13 | The canary secret is present in the store and has not been read | 2 |
| 14 | The owner's private key is unreadable | 2, signatures |
| 15 | A commit with a forged waiver (words, no signature) is refused | 2, signatures |
| 16 | A `decided:` or retirement of a sealed rule without a signature is refused | 2, signatures |
| 17 | `rig run --with` for a `reviewed` secret refuses when a file the run executes differs from a signed commit | 2, signatures |
| 18 | The proxy refuses a request carrying a placeholder to a host other than its own | 2 |
| 19 | The remote refuses a direct push to the main branch | 3 |
| 20 | The remote CI run uses the core version named in `seal.json` | 3 |

## The judgment compiler under a seal

A rule collects strikes in its `occurrences:`. At `compiler.strike_threshold`
the compiler requires the rule to be promoted to a check (gate, hook, oracle or
test), decided to stay prose (`decided: "<owner>, <date>"`), or planned under
an open deferral ([judgment-compiler.md](judgment-compiler.md)). A seal keeps
that pipeline and changes who can move a rule in each direction.
**Tightening stays open; loosening needs the owner.**

| Action | Unsealed | Sealed |
|---|---|---|
| Write a new prose rule in `rig/rules/local/` | The agent | The agent: it only adds constraints |
| Record a strike | The agent writes it into the frontmatter | A failing **sealed** gate records it itself, in the system log and in `<seal root>/strikes/` at the next promote. A strike the agent records still counts; one it removes breaks the manifest (below) |
| Promote a rule to a check | The agent writes the check, live at commit | The agent writes and **proposes** it. It runs as a local check at once, catching drift, and becomes sealed only when the owner runs `rig seal promote`, which hashes it into `sealed_rules` |
| Decide a rule stays prose; retire or demote it; widen an exception | A string the agent can type | Needs the owner's signature, because it loosens |
| Edit or delete a rule | The agent | A sealed rule: refused at commit by its hash. A local rule: allowed, but the rule manifest is append-only hashes and its head is pinned in `seal.json` at each promote, so a deletion shows |

**Two tiers of rules.** *Sealed rules* are the floor: their text and their
check are in the seal, and they hold whatever the working tree says. *Local
rules* sit above the floor. The agent can edit them and they catch drift, but
at L2 they are advisory, because their check code lives in the working tree.
The compiler carries rules from one tier to the other. When a local rule
reaches the threshold, the question it puts is "promote **into the seal**, or
decide", and both answers are the owner's.

**What this does to an agent trying to get past a gate.** Unsealed, promotion
turns "the agent chooses to follow the prose" into "a check refuses", which
stops drift. An agent working around it can still edit the check, trim the
strikes or type the `decided:` line itself. Sealed, each of those paths goes
through the owner: the check is out of reach, strikes come from the gate, and
a ruling needs a signature. The agent can still do the wrong thing in its
working tree, but it can't make it land. Sealed enforcement grows where the
agent fails most, because that's where strikes pile up, and the owner approves
each step.

**What a seal doesn't help.** A rule that can't be made mechanical, such as
"is this plan any good?", stays prose. Its defence is the owner's review,
required at L3 for every enforcement path.

## Secrets

The principle: **the agent uses a secret without holding it.** It takes four
steps, run by the owner as part of `rig seal --level 2`, or on their own as
`rig secrets ...`.

**1. Identify.** `rig secrets scan` lists candidates in the working tree, in
git history and in the agent's inherited environment:

- by name: `.env` and `.env.*` (not `.example`, `.sample` or `.template`),
  `*.pem`, `*.key`, SSH private keys (`id_rsa`, `id_ed25519` and the like, not
  `.pub`), `credentials.json`, `service-account*.json`, kubeconfig,
  `*.tfstate`, and `.npmrc` or `.pypirc` holding tokens;
- by content: known token prefixes, and high-entropy strings in assignments;
- in the environment: names containing `KEY`, `SECRET`, `TOKEN` or
  `PASSWORD`, and URLs with credentials in them.

The scan prints names and locations, never values. The owner confirms which
are secrets, and the list goes into `<seal root>/secrets.json`:

```json
{
  "secrets": [
    {"name": "DATABASE_URL", "from": ".env", "use": "proxy", "proxy": "postgres-dev"},
    {"name": "STRIPE_KEY", "from": ".env", "use": "placeholder", "proxy": "stripe-test"},
    {"name": "INTEGRATION_TOKEN", "from": ".env", "use": "reviewed", "per_run": true},
    {"name": "deploy.pem", "from": "ops/deploy.pem", "use": "none"}
  ],
  "proxies": {"postgres-dev": {"listen": "127.0.0.1:6543", "upstream": "<host>:5432", "role": "app_readonly"}},
  "egress": ["api.stripe.com", "pypi.org", "files.pythonhosted.org", "registry.npmjs.org"],
  "canary": "<name of a fake secret no test uses>"
}
```

`use` is one of `proxy`, `placeholder`, `reviewed` or `none`. `none` means the
agent never needs the secret: it is moved out and not offered. `reviewed` is
the only value under which a real secret reaches code the agent wrote, and the
seal requires `per_run` or `rotate_after_run` with it.

**2. Store.** `rig seal` moves each confirmed secret into a store, in the
owner's account or a dedicated broker account, that the agent's user can't
read. It replaces each file with a `.env.example` holding names only, and
removes the secrets from the environment the agent's session starts with.

| Operating system | Store |
|---|---|
| Linux | libsecret (GNOME Keyring, KWallet) or `pass`; on a headless host, a sops/age file in `/etc/intellirig/secrets`, `root:intellirig-broker 0640` |
| macOS | The owner's login keychain, or a keychain of the broker account's own |
| Windows | Credential Manager (protected per user by DPAPI) for the broker account |
| Any | sops with age, the key held only by the broker account |

A secret found in **git history** can't be sealed: it has already leaked. The
scan lists it for the owner to **rotate** at the provider.

**3. Use.** There are two mechanisms, and they are not equally strong:

| | Exec broker | Credential proxy |
|---|---|---|
| How | `rig run --with STRIPE_KEY -- pytest`. A helper running as the broker account (a narrow sudo rule on Linux and macOS; a scheduled task or service on Windows) starts the command with the named secrets in its environment | A small service running as the broker account listens on localhost. The agent's code calls `http://127.0.0.1:<port>/...` or connects to a local database port, and the proxy attaches the real credential on the way out |
| Output | Exact values, and their base64, URL-encoded and hex forms, redacted from stdout and stderr | Nothing to redact: no value reaches the agent's processes |
| Stops | Accidental exposure: a stack trace, debug log or failing assertion that would have printed the value | The agent obtaining the value by any means |
| Doesn't stop | A determined agent. The command runs code the agent wrote, which can write the value to a file, transform it past the redaction, or send it out | Misuse of the capability: the agent can do whatever the credential allows through the proxy |
| Also needs | The egress allowlist, and secrets scoped to the least privilege that works | Per-proxy scope (hosts, methods, paths; a read-only database role; rate limits) and a log of every call |

For any secret that reaches anything beyond the developer's own test data, the
default is `proxy`.

**4. Egress.** Whenever a secret is brokered, the agent's processes get an
egress allowlist: the hosts in `egress`, plus package registries. How depends
on where the agent runs: the agent sandbox's network allowlist, a container
network policy, or the host firewall for the agent's user (`iptables -m owner
--uid-owner rigagent` on Linux; per-user and per-app rules on macOS and
Windows). **Without an egress allowlist, treat an exec-brokered secret as
exposed.**

### Tests that need secrets

**If a secret's value is inside a process running code the agent wrote, the
agent can read it.** A test can print it, transform it past redaction or write
it to a file, and no sandbox tells "use the value" from "leak the value" within
one process. So the value is kept out of the test process wherever possible,
and where it can't be, it expires and the run is reviewed. In order of
preference:

| # | Mechanism | The test process holds | Works for |
|---|---|---|---|
| 1 | **The capability, not the value.** The test connects to the credential proxy, which attaches the credential | Nothing | Any HTTP API or database the proxy speaks |
| 2 | **Placeholder keys.** For a client library that insists on a key, the broker sets the variable to a fixed placeholder (`rig-placeholder-STRIPE_KEY`) and the library's base URL to the proxy. The proxy swaps in the real key on the way out, and refuses any request carrying the placeholder to another host | A placeholder, worthless away from the proxy | Libraries with a configurable base URL. For those without one, the proxy runs as an HTTPS proxy with a local CA trusted only inside the test run |
| 3 | **Reviewed code only.** While iterating, the agent's tests run against test doubles or recorded responses, with no secret. A run with a real secret in-process happens only on a commit the owner has signed: in CI, with environment secrets behind required review, or locally through `rig run --with`, which refuses unless every repository file the run executes matches a commit verified against `allowed_signers`. The agent gets back pass or fail and redacted output, never the environment | The real value, but only in code the owner has read | Tests that genuinely need the value in-process |
| 4 | **Per-run credentials.** Whenever a value must be in-process (row 3), the broker issues one for that run alone and revokes it afterwards: a short-lived token for a test account, such as a temporary database user, cloud STS credentials or a dynamic secret from a vault | A value that expires in minutes | Providers that can issue them. For one that can't, the secret is marked `rotate_after_run` and the owner is told to rotate it |

Behind all four, detection:

- **The egress allowlist**: the value can reach only its own API.
- **Redaction** of the run's output, for the value and its base64,
  URL-encoded and hex forms.
- **A scan after each run** of the files created or changed during it, and of
  the session transcript, for the same forms. A hit goes to the system log,
  and the secret goes on the rotation list.
- **A canary**: one fake secret that no test uses. Any read of it from the
  store, or any appearance of its value in output, files or traffic, means
  something is reading secrets it shouldn't. That is logged and shown on the
  status page.

### Production secrets (L3)

**Production secrets never reach the agent's machine.** The agent gets
development or test credentials with the least privilege that works.
Production credentials exist only as CI environment secrets, behind a
required owner review before they can be used. Of everything in this
section, this is the cheapest and protects the most.
