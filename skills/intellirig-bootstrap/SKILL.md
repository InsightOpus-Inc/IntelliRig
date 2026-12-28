---
name: intellirig-bootstrap
description: Install the IntelliRig harness (commit gates, rules and a session guard) into the current project. Use when the person asks to bootstrap, install or set up a harness or IntelliRig in a project.
---

# Bootstrap a harness into this project

IntelliRig is a Python package, `intellirig`, that the project takes as a
development requirement. It writes only data into the project: configuration,
records, and the seeds the person chooses (rules, templates and guard entries,
public domain under CC0 1.0, copied into `rig/seeds/intellirig/` exactly as
published). Its code stays in the package. Every command below is run from
this project's root.

Do the steps in order. Do not skip one, and do not change anything in the
project before step 6.

1. **Check the machine.** `rig --version` must print the IntelliRig version.
   If `rig` is not found, it is not installed for this person. Tell them, and
   with their yes install it for their user, once per machine:
   `uv tool install intellirig` (or `pipx install intellirig`), from PyPI.
   Where the machine cannot reach an index, it needs the folder of wheels the
   person built or was given: ask for it, never guess one, and add
   `--find-links <folder>`. That puts
   `rig` where every terminal, editor and agent finds it, including the
   session guard you are about to register. Do not install it only into the
   project's virtual environment: an agent started from an editor never sees
   that environment, and the guard would refuse every call. Never install it
   into the system Python. Git and Python 3.10 or later must also be
   installed.

   The session guard reads a shell or PowerShell script before an agent runs
   it, and needs ShellCheck for that. Install with the extra,
   `uv tool install "intellirig[shellcheck]"`, which brings ShellCheck on
   Windows x64, macOS and Linux x64; elsewhere the person installs the
   system's package. On a Mac or Linux machine where PowerShell scripts are
   run, PowerShell 7 (`pwsh`) is needed too. Without ShellCheck the guard
   refuses a script run or a recursive delete, naming the install line, and
   nothing else. `rig join` says what the machine lacks.

2. **Inspect.**
   `rig init --inspect`
   It prints JSON: `facts`, `blockers`, `questions`, `suggested_answers`,
   and `for_the_agent`, which says how to put the questions to the person.
   If the target has commits and no remote branch holds them
   (`git branch -r`), have the person push that history before `rig init`:
   what is pushed before the bootstrap is never judged. A repository already
   bootstrapped with unpushed history that would be refused is settled by a
   ruled starting point (BOOTSTRAP.md, Step 1), which opens the person's own
   branch, never the shared one. The commit that sets it may also hold the
   sessions ledger and the test-run log, which its hook writes.

3. **Report and ask.** Tell the person what was found, in two or three
   sentences. Then ask the `questions` that have no `kind` and no
   `ask_when`, as written, in one batch, offering each default. You are one
   of the coding agents the `agents` question asks about: include yourself.
   The batch holds the `retention_days` question: ask it as given, because it
   says what the agent's transcripts keep, where, and what a shorter time
   costs. If you see something in the project that bears on the install and
   is not under `facts`, say so.

   The `mode` question is a `choice`, the first of them. Put it as given:
   **project** (the harness is committed and binds the team) or **personal**
   (one member's, in their own clone, nothing committed, the team's
   repository untouched). On a team that has not adopted IntelliRig, personal
   is the way to try it; `rig promote` proposes it to the team later.
   Personal mode supports Claude Code only and declares no requirement. In
   personal mode the install commits nothing, so steps 7 and 8 below have no
   commit: show `git status`, which stays clean.

   **Then walk through each `choice` question, one at a time.** These are
   policy decisions, and the person should not have to discover them later.
   For each: show the question, then every option with its `label` and its
   `means`, in the words given. Use a multiple-choice prompt if you have
   one. The person picks. A reply of "defaults" to the batch does not answer
   a choice, and you never pick one for them. One of them is where the
   project declares its IntelliRig requirement, so that a clone installs
   the same version. Right after it, unless the answer was `none`, ask the
   `find_links` question, the one with `ask_when`: where members get the
   wheel. Its default is the folder this IntelliRig was installed from, and
   its `found` says how it was installed; offer both. The install writes the
   answer into the install line of files the project commits, so it should
   be a share or a path every machine has. One may be how dependencies are
   checked for known vulnerabilities: it is a privacy choice as well, each
   option says what leaves the machine, and it binds every member who joins
   later. If the machine lacks the scanner they pick, tell them what to
   install; never substitute another method.

   One is which **seeds** to take: all (the default), choose, or none. If
   they choose, ask the two questions under that option's `then`, one after
   the other: which groups (practice rules, craft rules for the stack,
   templates, guard entries), and whether to pick the rules one by one. The
   answer is `{"include": [<groups>], "pick": false}`, or `"pick": true`
   to pick. When they pick, after step 6 run `rig seeds review --list`, put
   each rule to them in plain words, one at a time, and record only what they
   answer: `rig seeds review --accept <name>...`, and
   `--decline <name>... --reason "<their words>"`. A rule they leave for
   later stays proposed, not in force.

4. **Write the answers** to a JSON file outside the project (the system's
   temporary folder), using the keys under `suggested_answers`. Two answers
   have no key there: add `classify_data` and `script_gate` yourself, each
   with what the person chose. In personal mode set `requirement` to `none`:
   `suggested_answers` carries where a project would declare it, which
   personal mode refuses.

5. **Show the plan.**
   `rig init --answers <file> --dry-run`
   Show its output, with one sentence each on what a gate is, what the rules
   are and what the session guard does. Then stop and wait for the person to
   approve in their own words.

6. **Install**, only after that approval.
   `rig init --answers <file>`
   It writes the project's files, declares the requirement, and runs
   `rig join`, which writes this clone's three git hooks (`pre-commit`,
   `commit-msg`, `pre-push`) into `.git/hooks`.

7. **Stop before the first commit.** Show the person what the install
   added (`git status`) and what `rig verify` said, and ask whether to
   commit it. Do not commit until they say so in their own words. Then stage
   those files by name, never with `git add -A`, which would stage their own
   work too, and commit with `git commit -m "H-1: Bootstrap the harness"`.
   If a gate fails, fix what it names. Never pass `--no-verify`.

8. **Finish the record.** Add what you found and each question with its
   answer to `rig/BOOTSTRAP-RECORD.md`. Commit it only on the person's word,
   staging it by name.

9. **Present the constitution.** The install wrote a draft to
   `rig/constitution.md`. Show the person its articles (`rig constitution`)
   and say plainly: a constitution is the foundation an AI project stands on,
   because an agent writes most of the code and the only limits on it are the
   ones written down. Ask them what this project must never do, whatever a
   customer or a task asks, and write their answers into the last section as
   articles. Do not ratify it. They do, with
   `rig constitution --ratify --reason "<why>"`.

   If the installer said the agent keeps memory for this project outside the
   repository, move it in with the person: `rig harvest` lists it (Claude
   Code's memory folder for the project, the one agent's it reads); draft
   each lesson as a rule or log entry for them to keep, edit or drop; an
   instruction they gave becomes a ruling only from their words typed now, as
   an ordinary message (`rig rule`); `rig harvest --land <file> --into
   <path>` records where each went, and `rig harvest --land <file>
   --dropped` that they dropped what is left of it. They delete the files
   themselves, with `rig harvest --delete` in a terminal: it removes only
   what has landed or was dropped.

10. **Tell the person** the next steps the installer printed: each teammate
   installs `rig` for their user, once per machine, at the version the
   project requires (the "Development setup" section gives the line), and
   runs `rig join` once per clone; and they must start a new session,
   because hooks and tools load when a session starts. In project mode, also
   tell them that the install wrote the CI workflow
   `.github/workflows/intellirig.yml`, which runs `rig gates --ci` on every
   pull request, review of one, merge group and push to the default branch,
   and `rig roles --ci` on a pull request or a review; that it binds only
   once a repository administrator requires its check in the default
   branch's protection; and show them the
   suggested `CODEOWNERS` block the installer printed, which it did not
   write. The team section of `BOOTSTRAP.md` has the settings.

**If the project already has a harness** (step 2 says `rig.config.json`
exists), do not install. Offer an update instead. Before the person installs
the newer version, have them close every editor and agent session open on a
project that uses IntelliRig: on Windows the install otherwise fails with
"Access is denied". Then run `rig update --to <version> --dry-run`, show the
person what it prints, and on their yes run `rig update --to <version>`.
Name the version: a copy in an active virtual environment answers first, and
only `--to` makes a copy of another version refuse. With work not committed
the update stops and lists it, because whether to set it aside is the
person's call: they run `rig update` in a terminal, or commit or stash first.
Afterwards `rig update --stage` stages exactly what it wrote, `rig update
--undo` puts back the tree it found, and after the commit `rig update
--restore` brings back work the person set aside. It keeps
everything the project decided. What it offers (a gate, a check, a release
run this version has and the project lacks) is asked yes or no only of a
person at a terminal: run by you, it takes none and lists each as offered,
not added, and the person runs `rig update` in a terminal to answer. An
update from an older version first runs the migrations that version needs
(for 0.12.0, moving the rules a project
set up before it planted into seeds and overlays; for 0.13.0, an empty
rulings store; for 0.17.0, the empty test-run log in project mode, and
notes to run `rig join` in each clone for the new `pre-push` hook and to
require the CI workflow's check). The dry run lists every change they make.
While a migration is due, commit the harness's own files first: the update
then refuses while they have uncommitted changes. In project mode, any
update refuses while an earlier one is applied and not committed, and says
which of `--stage`, `--undo` and `--restore` applies. In personal mode git does not
see the harness's files, so there is nothing to commit and git cannot undo
the update; `rig update` says so. If the guard refuses every call because
the installed IntelliRig is newer than the project requires, the update
calls are still allowed, with `--dry-run`, `--to <version>` or both. Run the
dry run, show the person, then update.

When an update adds seed rules it writes `rig/reports/seed-update.md`: each
new seed with the project's three nearest rules. Read it, judge each new seed
against the project's rules for meaning, not words, and put every likely
repeat to the person with its three choices: keep both, linked (the usual
answer; the project's rule gains `relates: [{to: <seed>, kind: see-also}]`);
adopt the seed (`rig seeds adopt <project rule> <seed>`); or decline it
(`rig seeds decline <seed> --reason "<their words>"`). Nothing changes until
they choose. Then go through `rig seeds review --list` with them in the same
way.

If step 2 lists `blockers`, or the dry run ends with `IN THE WAY`, the project
has hooks or files of its own that the installer will not touch. Stop and
follow "Applying by hand" in the IntelliRig BOOTSTRAP.md
(https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md). It is a
guide, not shipped in the package.
