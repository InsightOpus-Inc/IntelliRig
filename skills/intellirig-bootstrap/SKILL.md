---
name: intellirig-bootstrap
description: Install the IntelliRig harness (commit gates, rules and a session guard) into the current project. Use when the person asks to bootstrap, install or set up a harness or IntelliRig in a project.
---

# Bootstrap a harness into this project

The source is at `{SOURCE}`. Every command below is run from this project's
root. Use the interpreter name that works here: `python`, `python3` or `py`.

Do the steps in order. Do not skip one, and do not change anything in the
project before step 6.

1. **Check the machine.**
   `python {SOURCE}/preflight.py --target .`
   If anything is MISSING, tell the person what you will install, get a yes,
   run the install command it printed, and run preflight again. Go on only
   when it prints `ready to bootstrap`.

2. **Inspect.**
   `python {SOURCE}/install.py --target . --inspect`
   It prints JSON: `facts`, `blockers`, `questions`, `suggested_answers`.

3. **Report and ask.** Tell the person what was found, in two or three
   sentences. Then ask the `questions` that have no `kind`, as written, in
   one batch, offering each default. You are one of the coding agents the
   `agents` question asks about: include yourself. If you see something in
   the project that bears on the install and is not under `facts`, say so.

   **Then walk through each `choice` question, one at a time.** These are
   policy decisions, and the person should not have to discover them later.
   For each: show the question, then every option with its `label` and its
   `means`, in the words given. Use a multiple-choice prompt if you have
   one. The person picks. A reply of "defaults" to the batch does not answer
   a choice, and you never pick one for them. One of them may be how
   dependencies are checked for known vulnerabilities: it is a privacy
   choice as well, each option says what leaves the machine, and it binds
   every member who joins later. If the machine lacks the scanner they
   pick, tell them what to install; never substitute another method.

4. **Write the answers** to a JSON file outside the project (the system's
   temporary folder), using the keys under `suggested_answers`.

5. **Show the plan.**
   `python {SOURCE}/install.py --target . --answers <file> --dry-run`
   Show its output, with one sentence each on what a gate is, what the rules
   are and what the session guard does. Then stop and wait for the person to
   approve in their own words.

6. **Install**, only after that approval.
   `python {SOURCE}/install.py --target . --answers <file>`

7. **Commit**, so the gates run for the first time:
   `git add -A` then `git commit -m "Bootstrap the harness"`
   If a gate fails, fix what it names. Never pass `--no-verify`.

8. **Finish the record.** Add what you found and each question with its
   answer to `rig/BOOTSTRAP-RECORD.md`, and commit it.

9. **Present the constitution.** The install wrote a draft to
   `rig/constitution.md`. Show the person its articles (`rig constitution`)
   and say plainly: a constitution is the foundation an AI project stands on,
   because an agent writes most of the code and the only limits on it are the
   ones written down. Ask them what this project must never do, whatever a
   customer or a task asks, and write their answers into the last section as
   articles. Do not ratify it. They do, with
   `rig constitution --ratify --reason "<why>"`.

10. **Tell the person** the next steps the installer printed, and that they
   must start a new session: hooks and tools load when a session starts.

**If the project already has a harness** (step 2 says `rig.config.json`
exists), do not install. Offer an update instead:
`python {SOURCE}/install.py --target . --update --dry-run`, show the person
what it prints, and on their yes run it again without `--dry-run`. It keeps
everything the project decided and prints what to do next.

If step 2 lists `blockers`, or the dry run ends with `IN THE WAY`, the project
has hooks or files of its own that the installer will not touch. Stop and
follow "Applying by hand" in `{SOURCE}/BOOTSTRAP.md`.
