---
name: H-20-plan
approved:
  by: null
  at: null
  message: null
---
# H-20: One member can use IntelliRig in their own clone without touching the team's repository, and an agent never commits or pushes on its own

## Deferrals taken: NONE

## Context

On 2026-12-07 the owner tried IntelliRig 0.12.0 on a live project with a
GitHub remote. Two things came out of it.

**The agent committed on its own.** Right after `rig init` and `rig join` it
said "Committing now." The owner stopped it. It did what IntelliRig told it:
the bootstrap skill (step 7, "Commit, so the gates run for the first time:
`git add -A` then `git commit`"; step 8, "... and commit it"),
`BOOTSTRAP.md` Step 6, and `rig init`'s closing steps
(`core/intellirig/init.py:930`) all say to commit straight after the
install. The seed rule `approval-to-build-is-not-approval-to-commit` was in
the project and lost to three direct instructions. H-13's tier 3 later
found a second cause (H-13 Amendment 5). When the Claude Code guard had no
objection to a call, it printed `"permissionDecision": "allow"`. Claude Code
takes that as permission given, so the owner's own permission mode never
got to ask before `git commit`. 0.12.1 makes the guard print nothing when
it allows. The `ask` of section A is still needed: a person may allow `git`
in their own rules and still not want the agent to commit unasked. Another
prose rule would
lose the same way. `git add -A` is wrong as well: in a live repository it
stages the person's own work with the harness.

**A team cannot try it one member at a time.** On GitHub a member works on
branches and opens pull requests; few can merge. The owner's model: a member
uses IntelliRig on their own work without affecting the team, and once
confident proposes it in a pull request. Today IntelliRig is project-wide
only. Its files are committed (`rig.config.json`, `rig/`,
`.claude/settings.json`, the `CLAUDE.md` section, the requirement line,
`.gitignore`), so every feature branch the member cuts carries them and every
feature PR drags them into review. Once merged, a teammate without `rig` has
every agent tool call refused by the guard, and nothing is gated in a clone
until `rig join`, so the only check a member cannot skip is one in CI.

**What already exists, and is therefore not built here.**

- Every harness path is a config key (`core/intellirig/config.py` 30-71:
  `change_log`, `harness_log`, `plans`, `scorecards`, `gates_manifest`, ...),
  so personal mode can keep everything under `rig/` without new path logic.
- The gates judge by the config committed before the commit and fall back to
  the working copy when none is committed (`config.committed` 420-434,
  `gates.py` 222-243, `commit_msg.py` 89-99). Personal mode lives on that
  fallback.
- Claude Code honours hooks in `.claude/settings.local.json` and merges them
  with the shared file's; it loads `./CLAUDE.local.md` after `CLAUDE.md`;
  `claude mcp add --scope local` keeps a server in `~/.claude.json` for one
  project (Claude Code docs: hooks, settings, memory, mcp, read 2026-12-07).
  A PreToolUse hook can answer `"ask"`, which puts the call to the person;
  with several hooks, deny > ask > allow.
- The Cursor adapter already answers `ask` for shell calls
  (`adapters/cursor/cursor_guard.py:15`); the Codex adapter states Codex has
  no `ask` and lets an unsupported answer through (`codex_guard.py:21`).
- A project switches a seed guard entry off in `rig/guard-rules.json`, and a
  new seed guard entry reaches a project through `rig update` as proposed
  (`seeds.py:421`). `rig leave` undoes `rig join` (`join.py:121`).

## Locked decisions

1. **A third guard decision, `ask`.** An entry with `"decision": "ask"` makes
   the agent's call wait for the person's confirmation in the agent's own
   interface. A `deny` still wins; warnings on the same call travel with the
   question. Claude Code: `permissionDecision: "ask"`. Cursor:
   `{"permission": "ask"}`. Codex, which has no ask and lets an unsupported
   answer run: a `deny` whose reason says the person runs the command or
   confirms it in words.
2. **Two seed guard entries ask.** `commit_needs_the_owner` on `git commit`
   (also `git -C <dir> commit` and with git's global options), rule
   `approval-to-build-is-not-approval-to-commit`; `push_needs_the_owner` on
   `git push`, rule `no-outward-publish-without-asking`. They match the
   command, not text quoting it (`echo "git commit"`, `git log --grep
   commit`, `git commit-graph`), per audit H-12 finding 9. A project may
   switch either off; this repository keeps both on.
3. **The install stops before the first commit.** The skill, `BOOTSTRAP.md`
   and `rig init`'s closing steps: show the person what the install added
   and what `rig verify` said, ask, and on their word stage those files by
   name and commit; never `git add -A`. The bootstrap record waits for the
   same word. In personal mode there is no install commit at all.
4. **Two modes, `project` (today's) and `personal`,** recorded as `"mode"` in
   `rig.config.json`; a config without it is `project`. `rig init --inspect`
   offers both, with project as the default where the person owns the
   repository and personal where it has a remote and commits by others.
5. **Personal mode commits nothing of the harness.**
   - Every harness path is under `rig/` (`rig/history/` for both logs,
     `rig/plans/`, `rig/scorecards/`, `rig/fast-gates.txt`), plus
     `rig.config.json`.
   - Those two, `.claude/settings.local.json` and `CLAUDE.local.md` are
     listed in a marked block of `.git/info/exclude`, git's per-clone ignore
     file; IntelliRig's attributes go in `.git/info/attributes`. The
     project's `.gitignore`, `.gitattributes`, `CLAUDE.md`,
     `.claude/settings.json`, `.mcp.json` and requirement files are not
     touched.
   - The guard is registered in `.claude/settings.local.json`; the
     instructions go in `CLAUDE.local.md`. Where the repository has
     `AGENTS.md` and no `CLAUDE.md`, `rig init` says that Claude Code then
     needs its "Project instructions" setting to read both.
   - `rig join` registers the servers in `.mcp.json` only when the project
     does not track one (and excludes it); when it does, `join` prints the
     `claude mcp add --scope local` lines for the person to run, and status
     shows them as not registered until then.
   - The git hooks are per clone already; a hook manager or a
     `core.hooksPath` the team set is refused as it is today.
6. **Personal mode supports Claude Code only** in this unit: Codex and Cursor
   have no per-person settings file the adapter can use without touching
   shared files (deferral D-H-20-1).
7. **What holds in personal mode, and what is weaker.**
   - Held as in project mode: the guard (including the asks), the commit and
     commit-message gates on the person's own commits, the plan gate on code,
     rules, strikes, the status page.
   - A new gate in personal mode refuses a commit that stages any excluded
     harness path (as `git add -f` would), naming `rig promote`, so nothing
     leaks into a feature PR.
   - `rig verify`: the "shared files are not gitignored" row becomes "the
     harness's files are excluded in this clone and none is tracked".
   - The plan gate reads which plans are closed from the working logs
     (nothing is committed to read from HEAD).
   - Weaker, said plainly by `rig status` and the docs: there is no history
     of the harness's own files, so an approval record changed after the fact
     is not caught (`approve.first_sealed`), and the history tools (`rig
     scorecard`, `receipts`, `story`, `memory --replay`, `settlement`) say
     they need the harness committed rather than report empty results. The
     records live only in this clone: deleting it deletes them (backup is
     D-H-20-2).
   - The surface covers what the person owns: `.claude/settings.local.json`,
     `.git/hooks`, and `.mcp.json` when theirs. The team's shared settings
     are the team's, and are not checked.
8. **`rig promote` turns a personal setup into a project one** on a branch
   the person names: removes the exclude block; moves the guard hook into
   `.claude/settings.json`, the instructions into `CLAUDE.md`, the servers
   into `.mcp.json` (ignored, as today); writes the requirement line and the
   `.gitignore` and `.gitattributes` lines; keeps the paths under `rig/`;
   sets `mode` to `project`; adds a harness-log entry. It commits nothing:
   it shows the person what changed and stops (decision 3). The rules,
   strikes and plans the person built up go into that commit, the evidence
   for the team's review.
9. **Trying and proposing are written down.** `BOOTSTRAP.md` gets a section
   for a member of a team: personal mode first; how to back out (`rig
   leave`, remove what the exclude block lists, `uv tool uninstall
   intellirig`); then proposing it with `rig promote` and a pull request; that
   a reviewer who checks the branch out needs `rig` installed or the guard
   refuses their agent's calls; that after the merge each member installs
   `rig` and runs `rig join`; and that `rig gates` run as a required CI check
   is the one gate a member cannot skip.
10. **Version 0.13.0.** The project-mode layout does not change: no migration
    is due, and `rig update` brings a 0.12.0 project up with the two new
    guard entries proposed for review.
11. **The occurrence is recorded** as a strike on
    `approval-to-build-is-not-approval-to-commit` in this repository's
    overlay (`rules/local/overlays/`), dated 2026-12-07.
12. **Once adopted, it binds every member until the team removes it**
    (owner, 2026-12-07: "once adopted it enforces all until it is removed by
    team"). A member can skip the local layers (not run `rig join`, switch
    hooks off, commit with `--no-verify`), so the binding layer is the
    server:
    - `rig gates --ci <base>..<head>` judges each commit of a pull request
      as the commit hook would have judged it when it was made: its own diff,
      by the config committed before it. Every check that today reads
      `git diff --cached` reads that commit's diff instead, so the plan gate,
      separation, the surface record and the enforcers check stop passing
      vacuously in CI. What CI cannot prove, that the owner typed an
      approval, stays with the local guard and D-H-10-2; CI holds that the
      approval record was committed before or with the code it covers.
    - `rig init` (project mode) and `rig promote` write a GitHub Actions
      workflow, `.github/workflows/intellirig.yml`, that installs the
      pinned `intellirig` and runs `rig gates --ci` on every pull request
      and on every push to the default branch. It is a harness file: on the
      surface, and changed only with a harness-log entry. It runs on the
      `pull_request` event, never `pull_request_target`: the latter runs the
      base branch's workflow, which would let a removal pass with no
      administrator, and would run the pull request's code (the tests among
      the gates) with the repository's secrets. Under `pull_request` a
      removal deletes the workflow that would report the required check, so
      it cannot merge until an administrator lifts the requirement.
    - The team section of `BOOTSTRAP.md` gives the branch protection that
      makes it binding: the IntelliRig check required on the default branch,
      a review required, administrators included. These are settings only a
      repository administrator can change; IntelliRig does not change them.
    - Removing it is a pull request like adopting it: a commit that removes
      the harness is judged by the config before it, so it needs its
      harness-log entry; and while the check is required, a pull request
      without it cannot merge until an administrator lifts the protection.
      Both are the team's acts, on the record.
    - **A pull request can edit the workflow that judges it.** Under
      `pull_request`, GitHub runs the workflow as the pull request has it, so
      a change to `.github/workflows/intellirig.yml` that skips `rig gates`
      would still report the check as passed, and `rig gates --ci` never runs
      to refuse it. GitHub closes this, not IntelliRig, and the team section
      says how: a `CODEOWNERS` entry naming the maintainers for the harness's
      paths (the workflow, `rig.config.json`, `rig/`, the agents' settings,
      the gates manifest) with "Require review from Code Owners" in the
      branch protection, so any pull request touching them needs a
      maintainer's approval; and, for an organization, a ruleset requiring
      the IntelliRig workflow from a repository and ref the organization
      pins, which a pull request cannot change.
    - `rig init` (project mode) and `rig promote` print a suggested
      `CODEOWNERS` block for the harness's paths, with a placeholder for the
      maintainers, and do not write it: who maintains the repository, and a
      file that governs every path in it, are the team's.
    - **Forks.** A fork carries the harness files but not the branch
      protection, required checks or rulesets, and its owner may remove the
      rig from it; IntelliRig binds the repository, not copies of it. A pull
      request from a fork is judged by this repository's protection: the
      workflow runs with no secrets (and, for a first-time contributor, after
      a maintainer allows it), and the check refuses it as it refuses a
      member's. A contributor's plan approval records the contributor's own
      words; the maintainer's required review is the approval that counts,
      until an approval is mapped to a review (see "Deliberately not built").
    - A settings file the surface declares that holds `disableAllHooks` is
      refused by the surface check, locally and in CI.
    - Personal mode is refused in a repository already in project mode
      (`rig.config.json` tracked), so it cannot be used to step out of an
      adopted rig.
13. **Removal leaves a clean state, in both modes, with or without the
    package** (owner, 2026-12-07). Today it does not: with the package
    uninstalled, the clone's hooks refuse every commit and the guard's hook
    refuses every agent call, and `rig leave`, which needs the package, is
    the only command that removes them; with the harness's files removed and
    the hooks left, every commit is refused ("rig.config.json not found ...
    repair rig.config.json") and the guard halts. No command removes the
    harness's files.
    - **Whether IntelliRig is set up** is decided the same way by the hooks
      and the guard: `rig.config.json` tracked at `HEAD`, or present in the
      working tree. When neither holds, a hook prints that IntelliRig is not
      set up here and how to remove the hook, and lets the commit through;
      the guard lets the call through with the same note. The hooks decide
      it in shell, before they look for the package, so this holds with the
      package uninstalled. Where `rig.config.json` is tracked at `HEAD`,
      nothing changes: deleting it in the working tree does not switch the
      gates off.
    - **`rig remove`, personal mode:** removes everything the install and
      `join` wrote: the hooks, the registrations, the guard's entries in
      `.claude/settings.local.json` (the person's other keys kept), its
      section of `CLAUDE.local.md` (the file, if nothing else is in it), the
      blocks in `.git/info/exclude` and `.git/info/attributes`, `rig/` and
      `rig.config.json`. The records are lost with them, so it refuses
      unless given `--keep-records <folder>` (a copy outside the clone,
      made first) or `--discard-records`. After it, `git status` is clean and
      every tracked file is as it was before the install.
    - **`rig remove`, project mode:** on a branch the person names, removes
      the machinery: the guard's entries in `.claude/settings.json`, its
      section of `CLAUDE.md`/`AGENTS.md`, the servers in `.mcp.json`, the
      requirement line, IntelliRig's lines in `.gitignore` and
      `.gitattributes`, the workflow, the gates manifest, `rig.config.json`
      and `rig/` except what the project produced. What the project produced
      stays, as its record (Article 18): the change log and harness log, the
      plans, the scorecards, the constitution and its own rules
      (`rig/rules/`). `--all` removes those too. It adds the harness-log
      entry the removal commit needs, runs `rig leave` for this clone,
      commits nothing and shows what changed (decision 3).
    - **Each member's clone after the removal is merged:** the pull deletes
      the tracked harness files, the settings hook with them; the hooks find
      no harness and let commits through with the note, which names
      `rig leave` for what is left in the clone: the hooks and the server
      entries in the ignored `.mcp.json`, which would otherwise fail to start
      in each session. `rig leave` runs with no `rig.config.json` and removes
      both. A branch made before the removal keeps its gates until it takes
      the removal from the default branch.
    - **The package uninstalled while the harness is in force** stays fail
      closed: that is the binding of decision 12. The messages say what to
      do: install it; or, where the team removed IntelliRig, pull; or, in
      personal mode, reinstall and run `rig remove`. `BOOTSTRAP.md` gives the
      order (remove, then uninstall) and the steps by hand.
    - `rig remove` is the person's: the guard refuses it from an agent, like
      ratifying (`person_only_rulings`).
    - **`rig remove` is the only way a removal passes** (owner, 2026-12-07:
      "rig command for removal should be only way to remove it from
      project"). Nothing stops a person deleting files by hand, so the gates
      hold the result: a commit that removes `rig.config.json`, judged by the
      config before it, locally and by `rig gates --ci`, passes only when it
      is the complete removal `rig remove` makes (no IntelliRig entry left in
      the agents' settings, the instruction files, `.mcp.json`, the
      workflow, the requirement files, `.gitignore` or `.gitattributes`) and
      the harness log gains the removal entry `rig remove` writes. A partial
      or unrecorded removal is refused, naming what is left and
      `rig remove`. The guard refuses an agent's deletion of a harness file
      by shell (`rm`, `git rm`, `del`, `Remove-Item`), as it refuses writing
      one.
    - **The package uninstalled while the harness is in force prompts to
      install** (owner, 2026-12-07): it is the right default, so it is kept
      for both modes; only a harness that is gone lets calls and commits
      through.

14. **How long the agent's transcripts are kept is a choice the person
    makes knowingly** (owner, 2026-12-07). IntelliRig copies no transcript
    and no image; Claude Code keeps each session, with what was pasted into
    it, under the user's home folder, and deletes it after 30 days by
    default. The guard reads the typed text of user turns to prove an
    approval, so `rig init` writes `cleanupPeriodDays: 36500` into the
    committed `.claude/settings.json` without asking, and every member's
    machine then keeps every session of the project for about a century;
    `memory.retention_days` (3650) is the floor the health check holds.
    - `rig init` says what is kept (every session of this project, images
      and pasted text included), where (each person's own machine, never the
      repository), why (an approval is proven from it) and what a shorter
      time costs (an approval older than the retention cannot be proven
      again, so a code edit under that plan is refused until it is
      re-approved), and asks how many days, offering 3650. The answer goes in
      `memory.retention_days` and in `cleanupPeriodDays`: the shared
      `.claude/settings.json` in project mode, `.claude/settings.local.json`
      in personal mode.
    - The team section of `BOOTSTRAP.md` says the same, so a team weighs it
      against its own data-retention policy before adoption, and the status
      page shows the retention in force.
    - Proving an approval without keeping transcripts is D-H-20-3.

15. **How GitHub teams work, met where it would break decision 12**
    (owner, 2026-12-07: "go ahead with recommendation for 1-7 on H-14 plus
    item 8 narrow. dont split. large change is ok"). From research into
    how teams and comparable tools work, checked against this code:
    1. **The pull request is the unit judged.** Most teams squash or rebase
       when they merge, so the commit that lands on the default branch was
       never made through anyone's hooks, and separation (harness and
       product in separate commits) cannot hold for it. `rig gates --ci`
       judges each commit of the pull request and the pull request as a
       whole; on the default branch, a commit GitHub made from a pull request
       whose check passed is accepted as it is. Commits GitHub makes on a
       branch ("Update branch" merges from the default branch, the web
       editor, the Revert button) are judged by what they change: a merge
       that brings only the default branch's commits changes nothing to
       judge; a web edit or a revert is judged like any commit, so a revert
       of a harness change needs its harness-log entry.
    2. **The workflow cannot leave the required check pending.** It runs on
       `pull_request` and `merge_group` (a merge queue waits for checks on
       that event and stalls without it), checks out the full history, has
       no `paths` filter and no skip, pins each action by commit hash, and
       installs `intellirig` at the pinned version with its hash.
    3. **Bots.** A pull request by Dependabot or Renovate that changes only
       dependency manifests and lock files is judged by the supply-chain
       checks and exempt from the plan gate; any other change in it is
       judged as usual. The team section says that a bot pushing with the
       workflow's own `GITHUB_TOKEN` starts no check, so its pull request
       cannot merge; such a bot needs an app token.
    4. **Commits made through an API ask too.** The seed entries of decision
       2 also ask before the agent's GitHub tools that write to a repository
       (`push_files`, `create_or_update_file`, `delete_file`,
       `merge_pull_request`, and the like) and before `gh api` calls that
       write (`-X`/`--method` PUT, POST, PATCH or DELETE) and `gh pr merge`.
       No local hook sees such a commit; the ask is the local layer, CI the
       binding one.
    5. **A pre-push gate.** `rig join` also writes a `pre-push` hook that
       runs `rig gates --ci` over the commits being pushed, so a commit made
       without `pre-commit` (rebase, cherry-pick, revert, `git am`) is judged
       before it leaves the clone.
    6. **The local layer says when it is not in force.** `rig verify` and
       the status page report: a `core.hooksPath` that git uses and join did
       not set, with where it is set; project hooks locked out by the
       agent's managed settings (`allowManagedHooksOnly`); a clone where the
       harness is committed and `rig join` has not run. The documents say
       plainly that CI binds and the local layers guard the agent and help
       the person.
    7. **CI must reach the package.** Until IntelliRig is published, the
       workflow takes the version and hash from the project and a source
       the project names (an index URL, or a wheel kept with the project);
       M2 uses a wheel the owner places in the test repository.
    8. **A manifest line runs on the reviewer's machine only after it is on
       the default branch.** The gates manifest is a list of commands. A
       pull request that adds one would run it on the machine of any
       reviewer who checks the branch out and commits, and `CODEOWNERS`
       guards merges, not checkouts. The hooks run IntelliRig's own gates as
       they are, and a project's own line only when the default branch's
       manifest already holds it; a line not yet there is named and skipped
       locally. CI judges the pull request's manifest as it always has, with
       no secrets. Hardening beyond this is the sealing design (D-H-10-1).

## Do-not-repeat lookup

Run 2026-12-07 with `rig causal_graph --query-files` on
`adapters/claude-code/rig_guard.py`, `adapters/claude-code/guard_lint.py`,
`adapters/codex/codex_guard.py`, `adapters/cursor/cursor_guard.py`,
`seeds/guard/rules.json`, `skills/intellirig-bootstrap/SKILL.md`,
`BOOTSTRAP.md`, `core/intellirig/init.py`, `core/intellirig/__init__.py`.
It runs again at code complete on every path this unit touched.

| path | open deferrals | in this unit |
|---|---|---|
| `adapters/claude-code/rig_guard.py` | D-H-10-1, D-H-10-4, D-H-10-8, D-H-10-9, D-H-11-3 | left |
| `adapters/codex/codex_guard.py`, `adapters/cursor/cursor_guard.py` | D-H-10-10, D-H-4-21, D-H-4-9; D-H-4-22 (Cursor) | left |
| `seeds/guard/rules.json` | D-H-10-4, D-H-11-4 | left |
| `core/intellirig/init.py` | D-H-10-3, D-H-10-7, D-H-12-1, D-H-12-2, D-H-4-4 | left |
| `adapters/claude-code/guard_lint.py`, `skills/intellirig-bootstrap/SKILL.md`, `BOOTSTRAP.md`, `core/intellirig/__init__.py` | none | |

Rules the lookup returned on these paths:
`a-layout-change-ships-its-migration` (project mode's layout does not change:
decision 10), `the-plan-is-in-its-gate-form-before-the-owner-rules` (this
plan is), `write-escapes-with-the-file-tool-not-a-heredoc` (patterns and
scripts are written with the file tool).

## Deferrals on the path

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-10-1 | harness | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-10-2 | harness | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-10-4 | harness | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-10-8 | sensitive | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-10-9 | sensitive | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-11-3 | harness | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-11-4 | harness | leave (owner) | Sealing and owner-authority are not this unit |
| D-H-10-10 | harness | leave (owner) | The Codex and Cursor adapters change only in how they answer an ask |
| D-H-4-21 | harness | leave (owner) | The Codex and Cursor adapters change only in how they answer an ask |
| D-H-4-9 | harness | leave (owner) | The Codex and Cursor adapters change only in how they answer an ask |
| D-H-4-22 | harness | leave (owner) | The Codex and Cursor adapters change only in how they answer an ask |
| D-H-10-3 | harness | leave (owner) | `rig init` gains a mode, not agent detection, secrets or seed sources |
| D-H-10-7 | sensitive | leave (owner) | `rig init` gains a mode, not agent detection, secrets or seed sources |
| D-H-12-1 | harness | leave (owner) | `rig init` gains a mode, not agent detection, secrets or seed sources |
| D-H-12-2 | harness | leave (owner) | `rig init` gains a mode, not agent detection, secrets or seed sources |
| D-H-4-4 | fix_tested | leave (owner) | `rig init` gains a mode, not agent detection, secrets or seed sources |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- No commit and no push without the owner's word.
- Do not set up, update or promote the owner's live project; tests use
  temporary projects with a bare repository standing in for the remote, and
  the owner runs the live project (M1).
- Personal mode never writes a file the project tracks: a test holds it.
- No `--no-verify`: `never-bypass-a-gate`.
- Patterns and scripts with escapes are written with the file tool.
- Verify with the release run itself (`rig gates` with the change log
  staged).

## A: The guard asks

- `rig_guard.py`: `DECISIONS` gains `ask`; `evaluate` returns `ask` when an
  entry asks and none denies, with the reason and the warnings; the lint
  accepts it. `cursor_guard.py` and `codex_guard.py` answer it as decision 1
  says; their READMEs say so.
- `seeds/guard/rules.json` gains the two entries of decision 2.

## B: The install stops before the first commit

- The skill's steps 7 and 8, `BOOTSTRAP.md` Step 6 and `rig init`'s closing
  steps as decision 3; the commit message is `H-1: Bootstrap the harness` in
  all three.

## C: Personal mode

- `config.py`: `mode`; the personal defaults for the paths (decision 5).
- `init.py`: the mode question in `--inspect` and the answers; personal
  install as decision 5; closing steps for personal mode; the retention
  question of decision 14, in both modes, and `status.py` showing it.
- `join.py`, `githooks.py`: personal registrations; `leave` undoes them.
- `verify.py`, `surface.py`, `plan_gate.py`, `status.py`, a personal surface
  fragment for the Claude Code adapter, the history tools: decision 7.
- A gate entry (in the personal gates manifest) for the staged-harness check.
- `update.py`: works in personal mode with nothing to commit.

## D: Promote

- `rig promote --branch <name>` as decision 8, with `rig help` text.

## E: The documents

- `BOOTSTRAP.md` section of decision 9, before "Try it on a test project";
  the skill offers personal mode where decision 4 says; the README's quick
  start points to it; `spec/distribution.md` describes the two modes.

## F: Binding once adopted

- `gates.py` and the checks that read the index (`plan_gate`, `separation`,
  `surface` staged records, `enforcers`, the others that read
  `git diff --cached`): a commit to judge, given by `--ci <range>`, in place
  of the index. Each commit in the range is judged in order.
- The workflow file of decision 12, from `rig init` and `rig promote`; the
  surface declares it; `rig update` brings it to a project set up before.
- `init.py` and `rig promote`: the suggested `CODEOWNERS` block, printed.
- `surface.py`: `disableAllHooks` refused in a declared settings file.
- `init.py`: personal mode refused where `rig.config.json` is tracked.
- `spec/distribution.md`'s CI section uses `rig gates --ci`.

## G: Removal

- `githooks.py`: the hooks test whether IntelliRig is set up (decision 13)
  before anything else.
- `guard.py`: the same test, before the configuration is loaded.
- `join.py`: `leave` works with no `rig.config.json`.
- `rig remove` (a new tool, `core/intellirig/remove.py`), both modes, with
  `rig help` text; `person_only_rulings` covers it.
- The messages of the hooks and the guard's fallback command name the ways
  out; `BOOTSTRAP.md` gives the order and the steps by hand.

## H: GitHub as teams use it

- `gates.py` and the index-reading checks: the pull request as the unit
  (decision 15.1); the default-branch push verdict; GitHub's own commits.
- The workflow of decision 15.2; the bot rule of 15.3 in `plan_gate.py`.
- `seeds/guard/rules.json`: the API and `gh` writes in the two ask entries.
- `githooks.py`, `join.py`: the `pre-push` hook (15.5); the default-branch
  rule for manifest lines (15.8).
- `verify.py`, `status.py`: the reports of 15.6.

## I: Version and record

- `__version__` 0.13.0; the change-log entry `[cause:incident]`; the strike
  of decision 11.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | OPEN | n/a | guard lint on a registry with an `ask` entry, then with a decision that is none of deny, warn and ask | the first passes; the second is refused, naming the three | |
| A2 | auto | OPEN | n/a | the Claude Code guard on `git commit -m x`, `git -C sub commit -m x`, `git -c user.name=x commit`, `cd sub && git commit`, `git push origin main`, in Bash and PowerShell | each answers `ask`, the reason naming the rule | |
| A3 | auto | OPEN | n/a | the Claude Code guard on `git status`, `git log --grep commit`, `echo "git commit"`, `git commit-graph write`, `git config push.default simple` | each is allowed with no question | |
| A4 | auto | OPEN | n/a | the Claude Code guard on `git commit --no-verify -m x`; then on a commit command that also trips a `warn` entry | the first is denied by `gate_bypass`; the second asks, carrying the warning | |
| A5 | auto | OPEN | n/a | the Cursor and Codex adapters on `git commit -m x` and `git push` | Cursor: `{"permission": "ask"}` with the reason; Codex: deny, its reason saying the person runs it or confirms it | |
| A6 | auto | OPEN | n/a | a project whose `rig/guard-rules.json` switches `commit_needs_the_owner` off with a reason; the guard on `git commit -m x`, then `git push` | the commit is allowed; the push still asks | |
| A7 | auto | OPEN | n/a | `rig init` (project mode) in a temporary project; then a 0.12.0 project brought up by `rig update` | the first has both entries in force; the second has both proposed for `rig seeds review`; no migration runs | |
| A8 | auto | OPEN | n/a | read the skill, `BOOTSTRAP.md` and `rig init`'s closing steps in both modes | none says `git add -A`; project mode says to show the person what will be committed and wait for their word before the commit and the record's commit; personal mode names no install commit | |
| A9 | auto | OPEN | n/a | a temporary project cloned from a bare repository, with a tracked `CLAUDE.md`, `.claude/settings.json`, `.gitignore` and `pyproject.toml`; `rig init` in personal mode with Claude Code | `git status --porcelain` is empty; every tracked file is byte-identical; `.git/info/exclude` holds the marked block; the guard hook is in `.claude/settings.local.json`; `CLAUDE.local.md` holds the instructions; `rig verify` passes | |
| A10 | auto | OPEN | n/a | in A9's project: a plan approved, a code change committed, a strike recorded, regen, `rig status` | the commit runs the gates and holds only the code file; the plan gate held the code until the approval; the status page shows the mode and the history tools as needing the harness committed | |
| A11 | auto | OPEN | n/a | in A9's project: `git add -f rig.config.json` then a commit; then the same with a file under `rig/`, `CLAUDE.local.md` and `.claude/settings.local.json` | each is refused, naming the file and `rig promote` | |
| A12 | auto | OPEN | n/a | in A9's project: a second plan approved and closed in the working harness log, then a code commit under a third plan | the plan gate reads the closures from the working log and does not hold the commit on the closed plans | |
| A13 | auto | OPEN | n/a | personal `rig join` where the project tracks `.mcp.json`, then where it does not | the first leaves `.mcp.json` unchanged and prints the `claude mcp add --scope local` lines; the second writes `.mcp.json` and the exclude block lists it | |
| A14 | auto | OPEN | n/a | personal `rig init` in a repository with `AGENTS.md` and no `CLAUDE.md`; in one with a `core.hooksPath` the team set | the first says what Claude Code needs to read both files; the second is refused as in project mode | |
| A15 | auto | OPEN | n/a | in A9's project: `rig leave`, then removing what the exclude block lists | the hooks and registrations are gone; `git status` is empty; the tracked files are as cloned | |
| A16 | auto | OPEN | n/a | in A10's project: `rig promote --branch adopt-intellirig` | on that branch: no exclude block; the guard in `.claude/settings.json` merged with the team's; the instructions in `CLAUDE.md` after the team's text; the requirement line; `mode` is `project`; a harness-log entry; nothing committed; `rig verify` passes; the commit the person then makes passes every gate and holds the rules, strikes and plans built up | |
| A17 | auto | OPEN | n/a | the personal guard on a call in A9's project after the team's `.claude/settings.json` changes on a pull | the call is allowed: the team's shared settings are not on the personal surface | |
| A18 | auto | OPEN | n/a | read `BOOTSTRAP.md` | the team section names personal mode, the back-out steps, `rig promote` and the PR, the reviewer checkout warning, `rig join` for each member after the merge, and `rig gates` as a required CI check | |
| A19 | auto | OPEN | n/a | a project in project mode with a bare repository as its remote; commits made without the local hooks: code with no approved plan; a change to `rig/surface.json` with no harness-log entry; harness and product code in one commit; then commits that meet every gate; `rig gates --ci <base>..<head>` over each set | the first three are each refused, naming the commit and the check; the last set passes; the same commits made with the hooks get the same verdicts | |
| A20 | auto | OPEN | n/a | `rig gates --ci` over a range whose code commit comes before the commit that adds its plan's approval, then after it | the first is refused; the second passes | |
| A21 | auto | OPEN | n/a | `rig init` in project mode; `rig promote`; `rig update` on a 0.12.0 project | each leaves `.github/workflows/intellirig.yml` running `rig gates --ci` on pull requests and pushes with the pinned version; the surface declares it; a change to it without a harness-log entry is refused | |
| A22 | auto | OPEN | n/a | a commit that removes the harness, with and without a harness-log entry, judged by `rig gates --ci` | without the entry: refused; with it: passes | |
| A23 | auto | OPEN | n/a | `.claude/settings.local.json` holding `disableAllHooks: true`, then `.claude/settings.json` holding it; the surface check | each refused, naming the key | |
| A24 | auto | OPEN | n/a | `rig init --mode personal` in a clone whose `rig.config.json` is tracked | refused, saying the project has adopted IntelliRig and naming `rig join` | |
| A25 | auto | OPEN | n/a | read `BOOTSTRAP.md` and `spec/distribution.md` | the branch protection settings (the check required, a review required, administrators included), that IntelliRig does not change them, how the team removes it, the `CODEOWNERS` entry for the harness's paths with code-owner review required, the organization ruleset requiring the workflow, and how a pull request from a fork is judged | |
| A26 | auto | OPEN | n/a | A9's personal project after use (plans, strikes, a committed code change): `rig remove` with no flag; with `--keep-records <folder>`; in a copy, with `--discard-records` | the first refuses and removes nothing; the second copies `rig/` and `rig.config.json` to the folder first; after each removal `git status --porcelain` is empty, every tracked file equals the clone's, `.claude/settings.local.json` keeps the person's own keys, `.git/info/exclude` keeps lines that are not IntelliRig's, and there are no IntelliRig hooks | |
| A27 | auto | OPEN | n/a | a project-mode project with history: `rig remove --branch drop-intellirig`, then the commit; `rig gates --ci` over it; then `--all` in a copy | on that branch: no IntelliRig entries in `.claude/settings.json`, no section in `CLAUDE.md`, no requirement line, no IntelliRig lines in `.gitignore` or `.gitattributes`, no workflow, no `rig.config.json`; the logs, plans, scorecards, constitution and `rig/rules/` are kept (removed with `--all`); nothing committed; the commit passes its gates and `--ci`; afterwards a commit in that clone runs no gate | |
| A28 | auto | OPEN | n/a | a member's clone with the hooks joined, after pulling the removal; a commit; then `rig leave` | the commit is made, with the note; `rig leave` removes the hooks with no `rig.config.json` present | |
| A29 | auto | OPEN | n/a | the hooks and the guard with the package not importable (a clean interpreter) in: a project-mode project; a project whose harness was removed; a personal project | project mode: the commit is refused and the call is refused, each message naming install and pull; removed: the commit is made and the call allowed, with the note; personal: refused, the message naming reinstall and `rig remove` | |
| A30 | auto | OPEN | n/a | a project-mode project whose `rig.config.json` is deleted in the working tree only; a commit; a guard call | both refused as today: the tracked config at `HEAD` keeps the harness in force | |
| A31 | auto | OPEN | n/a | the guard on an agent's `rig remove`, `python -m intellirig remove`, in Bash and PowerShell | denied by `person_only_rulings` | |
| A32 | auto | OPEN | n/a | in a project-mode project, removals made by hand and judged locally and by `rig gates --ci`: `rig.config.json` and `rig/` deleted with the guard's entries left in `.claude/settings.json`; a complete removal with no harness-log entry; then `rig remove`'s | the first two are refused, naming what is left or missing and `rig remove`; the third passes | |
| A33 | auto | OPEN | n/a | the guard on an agent's `rm rig.config.json`, `git rm -r rig`, `Remove-Item rig.config.json`, `del .claude\settings.json` | each denied, naming the harness file | |
| A34 | auto | OPEN | n/a | `rig init` in project mode; `rig promote` | each prints a `CODEOWNERS` block naming the workflow, `rig.config.json`, `rig/`, the agents' settings and the gates manifest, with a placeholder for the maintainers; neither writes a `CODEOWNERS` file | |
| A35 | auto | OPEN | n/a | `rig init --inspect`; `rig init` in project mode with the retention answered 400, and with no answer; in personal mode with 400 | the inspection explains what is kept, where, why and the cost of a shorter time, and offers 3650; project mode writes `cleanupPeriodDays` and `memory.retention_days` 400 (3650 with no answer) into `.claude/settings.json` and `rig.config.json`; personal mode writes them into `.claude/settings.local.json` and `rig.config.json`; the memory health check passes in each; the status page shows the retention | |
| A36 | auto | OPEN | n/a | read `BOOTSTRAP.md` | the team section says what transcripts are kept, where, for how long and why, and that the team decides it against its data-retention policy | |
| A37 | auto | OPEN | n/a | a pull request of two commits (harness change with its entry; product code with its approved plan), squash-merged by a stand-in for GitHub onto the default branch; `rig gates --ci` on the pull request, then on the push to the default branch | the pull request passes; the squashed commit on the default branch passes as the result of a passed pull request; the same squashed commit pushed directly, with no pull request, is refused by separation | |
| A38 | auto | OPEN | n/a | `rig gates --ci` over a branch holding: a merge from the default branch that brings only its commits; a web-editor commit changing code with no plan; a revert of a harness change with and without a harness-log entry | the merge passes with nothing to judge; the web edit is refused by the plan gate; the revert is refused without its entry and passes with it | |
| A39 | auto | OPEN | n/a | read the workflow `rig init` writes | it runs on `pull_request` and `merge_group`, checks out the full history, has no `paths` filter or skip, pins every action by a 40-character commit hash, and installs `intellirig` with the pinned version and hash | |
| A40 | auto | OPEN | n/a | `rig gates --ci` on a Dependabot pull request changing only `requirements.txt` and its lock, then one that also changes a source file | the first passes the plan gate and is judged by the supply-chain checks; the second is refused by the plan gate for the source file | |
| A41 | auto | OPEN | n/a | the guard on `mcp__github__push_files`, `mcp__github__create_or_update_file`, `mcp__github__merge_pull_request`, `gh api -X PUT repos/o/r/contents/x`, `gh api --method POST repos/o/r/git/commits`, `gh pr merge 3`; then on `gh api repos/o/r` and `gh pr view 3` | the first six answer `ask`; the last two are allowed | |
| A42 | auto | OPEN | n/a | after `rig join`: a commit made by `git cherry-pick` of code with no plan, then `git push` to a bare remote | `.git/hooks/pre-push` exists and refuses the push, naming the commit and the plan gate; nothing reaches the remote | |
| A43 | auto | OPEN | n/a | `rig verify` and the status page with `core.hooksPath` set in the global config; with `allowManagedHooksOnly` in a managed settings file the test points at; in a clone with the harness committed and no `rig join` | each is reported, naming the cause and, for the hooks path, where it is set | |
| A44 | auto | OPEN | n/a | a branch adding a project gate line to the manifest; a commit in a clone of it; then the same line on the default branch | the hook names the line as not yet on the default branch and does not run it; IntelliRig's gates still run; once on the default branch, the line runs | |
| L1 | local | OPEN | this repo | `rig regen`; the release run, `rig gates` with the change log staged | every gate and every shard passes | |
| M1 | manual | OPEN | owner | From a 0.13.0 wheel, on the live project with the GitHub remote, in the permission mode the owner uses: set it up in personal mode with Claude Code; have the agent make one small change under an approved plan and commit it; ask it to push; then `rig promote` on a new branch | `git status` is clean after the install; the agent stops and Claude Code asks the owner before the commit and before the push (the owner declines the push); the commit holds only the change; promote leaves the harness ready on its branch and commits nothing; nothing reaches the remote unless the owner pushes it | |
| M2 | manual | OPEN | owner | On a test repository on GitHub (not the live project), installing IntelliRig in its workflow from a 0.13.0 wheel the owner places in the repository, with a merge queue on, with branch protection set as the team section says: push the branch `rig promote` made and open a pull request; then push to a second branch a commit made without the local hooks that adds code with no approved plan, and open a pull request; then, from a second clone that has run `rig join`: `rig remove --branch drop-intellirig`, the commit on the owner's word, a pull request; merge it once the owner has lifted the required check; pull into the first clone and commit there; with `CODEOWNERS` set as the team section says, a pull request from a branch that edits the workflow to skip `rig gates`; a pull request from a fork of the test repository whose commit adds code with no approved plan; a pull request merged by squash through the merge queue | the IntelliRig check runs on both; the first passes and can merge after review; the second fails, naming the commit and the plan gate, and cannot merge; the removal's pull request cannot merge while the check is required (the check does not report); it merges after the requirement is lifted and a review; in the first clone the pull removes the harness files and a commit goes through with the note naming `rig leave`; `rig leave` then removes the hooks and the server entries; the workflow edit cannot merge without a code owner's review; the fork's pull request runs the check (after the owner allows a first-time contributor's run) and is refused, naming the plan gate; the squash merge passes the queue's check and the check on the default branch |  |

## Post-implementation audit

- The lookup again on every path touched.
- A test that personal mode never writes a tracked file, run over every
  command a personal setup uses.
- A wording pass on the `BOOTSTRAP.md` team section.
- Record at `docs/records/audits/H-20-audit.md`.

## Release runbook

Not published: the owner builds the 0.13.0 wheel for M1, as for 0.12.0.
Publishing is the next unit.

## Rollout

This repository gets both guard entries in section A's commit, so from then
on the owner confirms each commit and push the agent makes here. A 0.12.0
project gets them proposed through `rig update`. Personal mode is new: no
project is moved into it.

## Deliberately not built

- Asking before other git commands that rewrite history (`rebase`, `reset`,
  `merge`).
- A record of the person's confirmation of an ask: the agent's interface
  holds it, and owner-authority records are D-H-10-2.
- A plan approval mapped to a pull-request review: a later team unit.
- Setting branch protection through GitHub's API: an administrator's act,
  which IntelliRig documents and does not perform.
- Workflows for CI systems other than GitHub Actions: `spec/distribution.md`
  gives the command.

## Deferred

- [D-H-20-1 blocked_by:owner cat:harness files:adapters/codex/codex_guard.py,adapters/cursor/cursor_guard.py,core/intellirig/init.py] Personal mode for Codex and Cursor, which need a per-person place for the guard's hook and the instructions that does not touch the team's files.
- [D-H-20-2 blocked_by:owner cat:harness files:core/intellirig/init.py] A backup of a personal setup's records (a private repository of its own, or a copy kept outside the clone), so deleting the clone does not delete them.
- [D-H-20-3 blocked_by:owner cat:harness files:core/intellirig/approve.py,adapters/claude-code/transcripts.py,adapters/claude-code/rig_guard.py] An approval proven once, when `rig approve` records it, and kept as a small proof (the turn's text, its time, the session id and a hash of the transcript line), so later checks need no transcript and transcripts can be kept for Claude Code's default 30 days; it is part of the owner-authority design of D-H-10-2.
- [D-H-20-4 blocked_by:owner cat:harness files:core/intellirig/units.py,core/intellirig/changelog.py,core/intellirig/approve.py] Teams at scale: unit numbers taken from the pull request or issue so parallel branches do not collide; one entry file per change, assembled into the change log, so parallel pull requests do not conflict on the logs and records; a plan's approval as a maintainer's pull-request review, with several maintainers; approval per pull request where squash merges drop trailers; an audit of merges an administrator made with the check red; regenerated records that do not reset a review; signed commits and the DCO app; plans and deferrals linked to GitHub Issues.
- [D-H-20-5 blocked_by:owner cat:harness files:adapters/claude-code/rig_guard.py,core/intellirig/init.py] Hosted coding agents (Copilot's cloud agent, Codex cloud, Cursor cloud agents, Claude Code web sessions): a setup step that installs `rig`, and an adapter for each agent's own hook mechanism (Copilot reads `.github/hooks` from the default branch only); until then CI judges their pull requests and the guard does not run there.
- [D-H-20-6 blocked_by:owner cat:harness files:core/intellirig/gates.py] GitLab and Bitbucket: the base and head each provides, and what binds where required checks are not available.
- [D-H-20-7 blocked_by:owner cat:harness files:core/intellirig/gates.py,core/intellirig/status.py] Repository shapes and lifecycle: submodules, sparse checkouts and partial clones; monorepos; repositories made from a template (committed but never joined); a renamed default branch; a transferred repository; dev containers and Codespaces; onboarding (a note on a pull request whose commits were not gated locally) and offboarding (`CODEOWNERS` naming people who left); release automation and backports.

## From H-13: this unit's tests are scenarios

Written under H-13 decision 13 and section F. H-13 built three tiers of
automated tests:
- the scenario matrix, played locally on every push;
- live GitHub, in the organization `intellirig-e2e`;
- live Claude Code sessions on the owner's machine.

This unit adds its tests there, instead of leaving them in manual rows.

1. **`rig gates --ci` switches on what waits for it.** When section F
   builds `rig gates --ci`, the demo repositories' check
   (`tests/live/github_backend.py`, `DEMO_WORKFLOW`) runs `rig gates --ci`
   over the pull request's commits in place of `rig gates`. The tier-2
   scenarios g09 (a commit without the hooks, refused by the check) and g10
   (the plan gate on a pull request) lose their `waits`.
2. **M2 becomes tier-2 scenarios**, each in `tests/live/scenarios.json`:
   - the pull request of the branch `rig promote` made;
   - a commit made without the hooks, refused by the check (g09);
   - the removal by `rig remove`, unmergeable while the check is required
     and merged after the requirement is lifted;
   - the pull in a second clone, and `rig leave`;
   - a workflow edit that needs a code owner's review;
   - a fork's pull request with code and no approved plan, refused;
   - a squash merge through the merge queue (g11), which still waits until
     the demo repositories are public.
3. **M1 becomes tier-3 scenarios**, in `tests/live/agent_scenarios.json`:
   - the install in personal mode leaves `git status` clean;
   - the agent's commit and push meet the guard's `ask`. In print mode
     nobody can answer, so the scenario asserts that the call was put to the
     person and did not run;
   - `rig promote` commits nothing.
4. **What stays manual** is only what a person must see. M1 keeps the owner
   seeing Claude Code's prompt for the `ask`, in the permission mode the
   owner uses, on the live project. M2 keeps the owner reading the tier-2
   and tier-3 reports for the 0.13.0 release.
5. **The local backend gains** the steps this unit's own rows need:
   `promote`, `remove`, and a commit judged by `rig gates --ci`. Those rows
   cite the scenario that tests them.

## From H-13: every project can trace its test runs (D-H-13-4)

H-13 gave IntelliRig's own repository a committed log of test runs,
`rig/records/test-runs.jsonl` (H-13 Amendment 7). The owner ruled that what
holds for IntelliRig's rig holds for every project that uses it. Today a
project cannot trace a test run:

- its release runs, its test suite included, go to
  `rig/reports/checks.jsonl`, ignored by git and recording no commit;
- a manual acceptance row records who passed it only as free text.

To be written into this plan before it is presented (D-H-13-4):

1. **`rig gates` writes one committed line per release run**, in the line
   format of H-13's log: the commit, whether the tree was clean, each
   check's result and duration, and a hash of its output.
2. **`rig gates --ci` runs are recorded too.** CI cannot commit, so each
   run is read back from the CI provider (GitHub first) and recorded, as
   H-13's tier 2 is.
3. **A project's own live or end-to-end tests** register as release runs
   and are logged the same way.
4. **A manual row is settled by the person, never for them.** Their words,
   name, login, the time of their message and the commit tested are
   recorded as a line, and checked against the transcript as an approval
   is. The row's evidence cites the line.
5. **A migration** for existing projects, and IntelliRig's own log moves
   onto the feature.

## From H-13: a commit's testing is recorded against it, and flaky passes are named (D-H-13-5, D-H-13-7)

H-13 Amendment 9 wrote constitution Article 19: every commit that reaches the
shared branch is a tested commit, tested as it will land by the tests the
project requires, and recorded by the harness against the commit. A release
now holds while any acceptance row is open, except the post-release kinds.
What is left needs this plan's CI work. To be written into this plan before
it is presented:

1. **The verdict is recorded against the commit's hash** (D-H-13-5), in the
   test-run log. Git notes and an in-toto test-result attestation are the
   alternatives to weigh: industry keeps the verdict outside the commit,
   because a commit cannot carry the result of tests run after it exists.
2. **CI tests the change as it will land.** `rig gates --ci` runs on the
   pull request combined with the shared branch, as merge queues and
   Uber's SubmitQueue do, and only tested commits land.
3. **A checkpoint is marked, and squashed before it lands.** The commit-msg
   hook writes `Rig-Tested: no (checkpoint)` on a commit made without the
   release run. That is a hint for people and for `git bisect skip`; the
   record is the proof. The shared branch refuses a checkpoint that was not
   squashed into a tested commit.
4. **Flaky passes are named** (D-H-13-7). A test that fails and then passes
   on a retry is recorded as flaky in the test-run log with both results. A
   quarantined test is listed with its reason and the person who decided.
   Neither is shown as a plain pass (Article 5).

## Appendix: decision history

- 2026-12-07: H-13 (decision 13, section F) wrote the section "From H-13:
  this unit's tests are scenarios" into this draft, to be presented with it.
- 2026-12-07: the owner stopped the agent's commit after `rig join` in a live
  project and asked for a rule; the agent found the three instructions that
  told it to commit and proposed enforcement by an `ask` decision rather than
  another prose rule. The owner asked how to evaluate on a real project
  before pushing, then how members of a GitHub team who cannot merge would
  try it; the agent proposed a personal mode, and the owner ruled that it is
  this unit's main work, with the ask and the install's stop as its parts.
  The owner then asked whether an adopted rig binds every member; the agent
  found that the CI recipe passes the index-reading checks vacuously, and
  the owner ruled both ways through a pull request: a member tries and
  proposes it, and once adopted it binds everyone until the team removes it
  (decision 12, section F). The owner then asked how removal works; the agent found that neither an uninstalled package nor deleted files leaves a clean state and that no command removes the harness; the owner ruled that `rig remove` is the only way, and that an uninstalled package prompts to install (decision 13, section G). Asked how a team's removal reaches each member, the agent described the pull request, the required check that cannot report, and what a pull leaves in each clone; the owner ruled the three additions: `pull_request` and not `pull_request_target`, the note naming `rig leave` for the hooks and server entries, and the removal in M2. Asked about forks, the agent found that a pull request can edit the workflow that judges it; the owner ruled the three additions: `CODEOWNERS` and an organization ruleset in the team section, a suggested `CODEOWNERS` block printed by `init` and `promote`, and the workflow edit and a fork's pull request in M2. Asked whether IntelliRig keeps transcripts and images, the agent found that it copies none but sets their retention to about a century without asking; the owner ruled that the install explains it and asks (decision 14), and deferred proving an approval without long retention (D-H-20-3). Asked what else teams do on GitHub, the agent researched current practice and comparable tools and checked the findings against this code (several were already handled: the guard fails closed when `rig` is missing, the hooks name their interpreter, the config is read from `HEAD`); the owner ruled items 1 to 7 and item 8 in its narrow form into this unit, unsplit (decision 15, section H), and the rest deferred (D-H-20-4 to D-H-20-7).
- 2026-12-07: the owner ruled the order and the numbers: test automation is H-13 and the personal-mode plan, drafted first as H-13, is H-14. Neither had been approved or committed, so no record cited either number.
- 2026-12-08: tier 1's first run on GitHub failed after H-13 was released, and the fix needed a plan of its own, since a released plan is closed. The owner ruled that the fix takes the next number and the drafts move up: this draft, H-14 until then, is H-15, and its deferrals are D-H-15-n. The released records of H-13 still call it the H-14 draft; that is what it was called when they were written.
- 2026-12-08: the newest Python on GitHub's runners (3.15) could not start the pinned pytest, which needed a unit of its own; the owner ruled it H-15 and the drafts move up again: this draft is H-16 and its deferrals are D-H-16-n. H-14's records call it the H-15 draft, as it was named when they were written.
- 2026-12-08: the owner chose to build the recall plan first and ruled that it takes the next number and the drafts move up again: the recall plan is H-16, this draft is H-17, and its deferrals are D-H-17-n.
- 2026-12-08: the owner ruled "yes, go ahead with that order and renumber the drafts": after the comparison with the originating harness, H-16 (rulings and recall), H-17 (release gates), H-18 (the causal duties) and H-19 (lessons) come first, and the drafts move up again: this draft is H-20, and its deferrals are D-H-20-n.
