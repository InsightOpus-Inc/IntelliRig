# Gates

The commit hooks are the harness's trigger on a member's machine. Since H-20
two more run the same gates: the pre-push hook `rig join` writes, and
`rig gates --ci <base>..<head>` on the server, which judges each commit of a
range as its hooks would have. Reference, all in `core/intellirig/`:
`gates.py` (the runner), `ci.py`, `commit_msg.py`, `test_runs.py`,
`testmap.py`, `release_artifacts.py` and `code_graph_fresh.py`, and each
level-1 gate's own module, listed under "The level-1 gates". The manifest a
project receives is `core/hooks/fast-gates.txt`.

## Contract

1. **Two levels in one hook.** Level 1 runs on every commit: each command in
   the gates manifest ("The level-1 gates" lists them). Level 2 runs on a
   release: level 1, then the runs in config `release.level2`. Level 1 runs
   in a temporary worktree of the staged snapshot, HEAD with the index laid
   over it, built by the function `rig gates --ci` uses, so a gate judges what
   the commit holds and nothing else the checkout holds (H-35). `surface` and
   `enforcers` also run in the checkout, because part of each checks the
   machine (its `.git/hooks`, the settings an agent loads). A worktree that
   cannot be made refuses the commit, naming what to do. The gates there keep
   the hook's environment (who is committing, `git -c` settings) less what
   binds it to the commit in progress. In personal mode, whose harness files
   are never committed, and when HEAD does not exist or holds no readable
   `rig.config.json` (a first commit, a config not yet committed or a broken
   one, where the working copy decides), level 1 runs in the checkout.
   Level 2 runs in the checkout (D-H-35-1).
2. **A release is detected, not declared.** A commit that stages one of
   `release.trigger_paths` is a release. Setting the `release.force_env`
   variable to `1` forces level 2. The plan gate uses the same test: at a
   release it holds the commit while any acceptance row is open, except the
   post-release kinds (`spec/plans.md`).
3. **A gate is any command** that exits non-zero on a violation and prints its
   reason on the last line. Adding one is one line in the manifest; the hook
   is never edited.
4. **Every gate runs.** A failure does not stop the remaining gates, so one
   commit attempt reports every failure. A release's level-2 runs, and its
   harness-level runs, are the one thing a failing gate can hold back
   (rule 25).
5. **Every run is recorded** as one JSON line in the run log: timestamp, check,
   status, seconds, detail (the last output line), environment, runtime. A
   failing gate's detail starts with its exit code (`exit 3: ...`), and the
   gate prints `exit <code>` after its output, so a failure whose output reads
   like a pass can still be told apart; a command that cannot start says so
   instead, naming its program. For a line of the gates manifest it also
   names the manifest and the line, and says that the committed manifest
   judges every commit, the one that takes the line out included: the
   program is installed first, then the line is changed (H-39).
6. **A run says where it ran.** A level-2 run outside the host must declare a
   `runtime_cmd`; the config is refused without it.
7. **No fallback.** A level-2 run whose `requires` check fails is recorded as
   failed with the operator's next action. It is not run in another
   environment.
8. **Fail closed.** A config that cannot be read blocks the commit.
9. **No bypass.** `--no-verify` is not a remedy. A waiver is an explicit
   decision by the owner, recorded in the commit message.
10. **Level 2 can be shortened without checking less.** `release.parallel`
    is how many level-2 runs go at once. A run with `"shards": N` is started
    N times, each with `RIG_SHARD` set to `i/N`; its command runs only its
    share. Each shard is recorded as its own run, every run finishes even
    when another fails, and the shares must add up to everything. A release
    check that takes minutes gets skipped, so this is part of the contract
    and not a convenience.
11. **The manifest is read from the commit's parent,** as the config is
    (H-17). A commit that removes a gate's line is still judged by that gate.
    A commit that changes the manifest stages a log entry naming it, or the
    commit is refused (`manifest change`).
12. **A harness level.** A commit that stages the harness log
    (`paths.harness_log`) runs the runs in `release.harness_runs`, whether or
    not it is a release. `rig init` writes `rig verify` and `mcp_health`
    there. Unlike a level-2 run, a harness-level run keeps the commit's
    bindings and is judged by the committed config, as a level-1 gate is.
    A level-2 run that is not one of IntelliRig's own tools also starts
    without IntelliRig's mode variables (`RIG_CI`, `RIG_JUDGED_AUTHOR`, the
    release's force variable, `RIG_JUDGE_COMMITTED`), so a test suite judged
    by `rig gates --ci` builds its projects as its own release run did (H-21).
13. **A run names its waiver.** A level-2 run may carry `waiver`, the
    variable that lets it pass. When the run fails, the gate prints it, with
    the reminder that the owner's words go in the commit message. The run
    itself prints that it was waived.
14. **Every commit names its unit** when `commit_msg.unit` is on: the
    subject starts `H-<n>: ` or the product's `<Unit> 1.2: `, records-only
    commits included. Merges and reverts are exempt, and so is a dependency
    bot's commit that changes only manifests and lock files, as `rig gates
    --ci` judges it (`spec/plans.md`). `RIG_NO_UNIT=1` lets
    one commit through and writes `Unit-waived: yes` into its message. With
    several plans open, the commit-msg gate runs the plan gate against the
    plan the subject names (`spec/plans.md`). In personal mode the check is
    off: a member's commits keep the subjects the team writes (H-20). The
    gate's two other switches are under "The commit-msg gate".
15. **An annotation in a commit message is linted** (H-18). A standalone
    `[cause:...]` line in the message is a record the causal graph reads, so
    the commit-msg gate checks it with the grammar the logs use, and a
    `pattern:` strike in it must have the commit's date in the rule's
    `occurrences`, in the rule file staged with the commit. An annotation
    quoted mid-sentence is prose and is not read.
16. **A config the running IntelliRig cannot read is a message** (H-18).
    `rig` reads the project's config before it starts a tool and, when it
    cannot, prints what is wrong and what to do, and exits 1 with no
    traceback: for a key it does not know, that a newer IntelliRig wrote the
    config, the version running, the version the project requires, and in
    IntelliRig's own clone the source command. The key is still refused: a
    check an older reader skipped would be a check that never runs. `rig
    update` and `rig init` read the config themselves.
17. **The server judges what a member could skip** (H-20). A member can
    skip the local hooks; `rig gates --ci <base>..<head>` cannot be skipped
    once it is a required check. It lays each commit over its parent in a
    temporary worktree and runs the gates and the commit-msg gate there, so
    each check reads that commit's own diff, by the config and manifest
    committed before it. A merge that brings only its parents' commits, and a
    commit GitHub made on the default branch from a pull request, are not
    judged again. A repository's first commit is not judged: nothing was
    committed to judge it by. For a new branch, or a base the clone does not
    have, the range is the head's commits that are on no remote branch.
    Checks that need this machine stand aside: `mcp_health`
    reports itself not applicable, and the clone's hooks are not checked.
    A project's own manifest line runs locally only once the default
    branch's manifest holds it; CI runs it on the pull request. The pre-push
    hook runs the same judgement over the commits being pushed.
    The workflow also runs on each review of a pull request (submitted,
    edited, dismissed), judging the pull request's range, and then runs
    `rig roles --ci`, which holds the merge until each role whose files the
    pull request changes has an approval from one of its holders on what
    would be merged (H-25, `spec/roles.md`). It reads the reviews with the
    job's token, with `pull-requests: read`.
18. **Every release run is traced** (H-20). `rig gates` writes one line per
    release run to the test-run log (`paths.test_runs`,
    `rig/records/test-runs.jsonl`): whether the tree was clean, each check's
    result, duration and a hash of its output. In a commit hook, in project
    mode, it stages the line into the commit it tests; since that commit
    does not exist yet, the line is keyed by the parent and a hash of the
    staged change with the log left out. A commit's verdict is read the same
    way. The parent and the change are what the run saw: a run started by
    `git commit --amend` starts on the commit being replaced, and git tells
    no hook so, so the commit that is made stands on another parent. The
    line therefore also names its `content`, a hash of every staged file's
    mode, object and path with the log left out, which does not depend on
    the parent, and a commit's verdict is found by that too (H-40). A line
    written before 0.25.7 names no content and is read by its parent and
    change. `rig/reports/checks.jsonl` stays the per-check detail. `rig
    test-runs show [<commit>]`, `rig test-runs verdict <commit>` and `rig
    test-runs read <GitHub run id>` (a CI run read back and recorded) read
    and add to it.
19. **A flaky pass is named** (H-20). A level-2 run whose entry says
    `retry: 1` runs once more when it fails; a fail then a pass is recorded
    as `flaky`, with both outputs, never as a plain pass. A test listed in
    `rig/records/quarantine.json` (`paths.quarantine`), with the reason, who
    decided and the ruling that holds their words, is shown under its
    quarantine.
20. **An untested commit says so** (H-20). A commit made without a release
    run that passed over what it stages gets `Rig-Tested: no (checkpoint)`
    in its message from the commit-msg hook (not in personal mode). `rig
    gates --ci --landing`, run for a push to the default branch or a merge
    group, refuses a checkpoint that was not squashed into a tested commit.
    The pre-push hook does the same for a push to the default branch, so the
    refusal comes before the push leaves the machine (H-24); a push to any
    other branch carries a checkpoint as before. A commit made before
    IntelliRig was adopted (neither it nor its parent holds `rig.config.json`)
    is listed as not judged, as the first commit is (H-35). History made
    before a repository's first push can be settled once by a ruled starting
    point, `ci.judged_after` `{commit, ruled}`, read from the config at the
    head of the range: the commits up to it are listed as "not judged: before
    the starting point set by ruling <id>". It opens a person's own branch;
    the default branch still refuses a checkpoint (H-35, decision 9).
21. **Personal mode keeps the harness out of the team's repository**
    (H-20). Level 1 runs `personal --check`, which in personal mode refuses
    a commit that stages a file of the harness. In project mode it checks
    one thing: a commit that deletes `rig.config.json` passes only as the
    complete removal `rig remove` makes, with the harness-log entry it
    writes. `rig gates` judges such a commit by that check alone; the other
    gates check a harness the commit takes away, and stand aside. It also
    judges a commit that sets or moves `ci.judged_after` (H-35): in a commit
    of its own, holding only the key, its harness-log entry naming it and the
    causal graph and document catalogue rebuilt from that entry (Amendment 1),
    under a ruling the staged rulings store holds in force, naming an ancestor
    of HEAD that no remote holds. The sessions ledger and the test-run log
    are allowed beside them (H-39): the commit hook writes both into whatever
    commit is being made, after the gates passed, so a replay meets them in
    the commit. On a replay the last condition is judged against the base of
    the range; for a range given by hand, the base to give is the remote's
    tip. When such a commit passes, the check says so.
22. **An ordinary commit runs the tests that cover its change** (H-23), once
    a project sets `tests.select` to true. After the level-1 gates, the run
    `tests (selected)` takes the code and test files the commit adds or
    changes, finds the test files covering each, and runs them with
    `tests.cmd` (the files appended at its end, with the environment
    variables in `tests.set`), split among `tests.shards`
    runs of whole files, detached as a level-2 run is. A test file is one a
    glob in `tests.paths` matches; a code file is one a glob in `tests.code`
    matches that is not a test file. Both lists are empty by default, so
    until a project fills `tests.code` no file is code to this check, and
    with selection on the config is refused without a `tests.cmd`. What
    covers a file:
    the globs in `tests.map`, and for a Python file, with `tests.references`
    on, every test file (`tests.paths`) that names the module dotted
    (`pkg.mod`), by file name (`mod.py`) or in an import; a changed test file
    covers itself. A commit that changes only documents, records or config
    runs no tests. A release runs the whole suite and selects nothing.
23. **A changed code file no test covers is refused**, at every commit, a
    release included, when selection is on. The failure names the file and
    the two ways out: map a test to it in `tests.map`, or exempt it in
    `tests.exempt` with the reason no test covers it. A deleted file is not
    checked. `rig testmap <path>` shows what covers a file and where each test
    came from; `rig testmap --check` lists every code file with no test and
    no exemption. An absent `tests` block is `select: false`: an update
    switches nothing on.
24. **A commit says which model did the work** (H-26). When its checks have
    passed in a commit hook, `rig gates` writes one line per agent session
    into the sessions ledger (`paths.sessions`, `rig/records/sessions.jsonl`)
    from the session guard's local log, and in project mode stages it into
    the commit. It is written before a release run's line, so that line's
    hash of the staged change covers it. Writing it never blocks a commit: a
    failure is printed and the commit goes on. A commit whose checks failed
    writes none. `spec/self-evaluation.md` gives the line's fields. A commit
    that closes a plan, by staging a log that newly cites it, also prints one
    line naming the plan and saying the next unit starts best in a new
    session, and marks each session that got a line (H-29). The line is said
    and nothing is refused; a commit that closes nothing, or that no session
    worked on, prints none.
25. **A release run stops before its level-2 runs when a gate they rest on
    fails** (H-28). `release.stop_before_runs` is a list of manifest lines,
    by default the catalog gate's, `python -m intellirig.librarian --check`:
    the tests read the document catalog, so a stale one would fail them
    many minutes later. When a gate named there fails in a release run,
    every level-1 gate is still run and reported, no level-2 run is started
    (and no harness-level run, where the release also stages the harness
    log), the run names the gate that stopped it, and each run not started
    is recorded as failed with `not started`. Any other failing gate leaves the level-2
    runs to start as before, and so does a gate that only reports, since it
    does not fail. An empty list lets the runs start whatever the gates
    said. `rig gates --ci` and `rig gates --pre-push` never stop this way:
    they judge a commit already made, with no working tree to be stale, so
    its runs start whatever the gate said.

### The default runs

`rig init` writes these. `rig update` asks yes or no for each one a project
lacks, and for the unit check. With no terminal it adds nothing, and prints
what it offered.

| run | where | what fails it | waiver |
|---|---|---|---|
| `mcp_health` | level 2, harness level; only with an MCP server declared | a declared server that does not start, answer or deliver its canary | `RIG_ALLOW_MCP_DOWN` |
| `oracles --due` | level 2 | an oracle finding past its deadline | `oracles.allow_stale_env` |
| `release_artifacts` | level 2; not written by `rig init` nor offered by `rig update`: this repository runs it, and a project adds it when it keeps audit records | a release whose entry cites no audit, without its scan record (with images to scan), its audit's tools table, a probe row when settings, an image file or a dependency manifest change, or a parallel-paths row when a `release.shared_helpers` file is added or moved; from `release.docs_sweep_from`, an audit without a whole `Documentation sweep` section (a row per document read, `current`, `updated` or `deferred D-<id>`, and a `Result:` line that agrees with them, also when no document needed a change), or one that leaves out a catalogued living document the change touches or a document `release.docs_describe` maps to a changed file; with `release.docs_cover` set, a changed file no document describes that the sweep does not answer ("The cover check", below) | none |
| `code_graph_fresh` | level 2; only with `code_graph.files` declared | an index that disagrees with the files git tracks under `code_graph.include` | none |
| `rig verify --harness` | harness level | a piece of the harness missing on this machine; a tool the project requires that this machine lacks is reported, not failed, since `rig join` said so and the gate that needs it refuses the work that does | none |

### The cover check

`release.docs_describe` maps a document's path to globs of the code it
describes, and a release that changes a matched file lists the document in
its sweep. A file in no document's globs puts no document in the sweep, so
a module nothing describes is never read against a document. The cover
check closes that side (H-28).

`release.docs_cover` is a list of globs: the files a document must describe.
It is empty by default, `rig init` and `rig update` write it empty, and
while it is empty nothing is checked. With it set, a release whose sweep is
due and that changes a file a glob matches and no `docs_describe` entry
covers is refused. The refusal names the file and the two answers:

- add the file to a document's entry in `release.docs_describe`, which puts
  that document in this sweep;
- or list it in the audit's `Documentation sweep` section, in a second
  table, `| file | why no document describes it |`, with the reason.

The second table is found by its header and read as a table: a file named
elsewhere in the section answers nothing, and a row with an empty reason is
refused. A file the release deletes is owed no document.

`rig release_artifacts --cover` is the same check, standing: it lists every
file `docs_cover` matches that no entry describes, changed or not, and exits
1 when there is one. `--cover --json` prints the globs and the list for a
program. The scorecard's `docs_swept` is judged by the same function
(`spec/self-evaluation.md`).

### The level-1 gates

The shipped manifest holds twenty gates, each a line
`python -m intellirig.<gate>`. `rig init` leaves the script gate's line out
unless the person takes it, and writes the guard lint switched off in a
project with no agent. A gate that "reports until" a switch prints what it
found and exits 0 until the project sets that switch.

| gate | what fails a commit | described in |
|---|---|---|
| `compiler --check` | a rule at the strike threshold that is still prose, neither promoted, decided nor planned, when its newest strike is on or after `compiler.promotion_adopted` (an older one is reported as backlog); a ruling its rule file does not show; a malformed rule file; and, with `compiler.resolve_refs` on, as `rig init` sets it, a project rule whose `enforcement.ref` names nothing that exists or whose text has no "How to apply" (for a seed rule these are reported and do not fail, and a seed's gate the project does not run is printed under `seed:` and counted apart from the backlog) | `spec/judgment-compiler.md` |
| `causal_lint` | a log entry without its causal annotation, a strike that does not reach its rule, an audit record without its do-not-repeat lookup (from `grammar.lookup_from`) | `spec/causal-grammar.md` |
| `causal_graph --check` | a stored causal graph that differs from a fresh build | `spec/causal-grammar.md` |
| `surface` | a setting, hook, git hook or MCP server the declared surface does not list | `spec/surface-and-registry.md` |
| `registry --check` | a harness tool that does not declare itself, or a registry that is not a fresh build | `spec/surface-and-registry.md` |
| `librarian --check` | an unclassified document, a second authority for a topic, a broken link in a living document, a catalog that is not a fresh build; reports until `librarian.enforce` | `spec/librarian.md` |
| `memory --check` | a rule whose text is not its latest manifest row, a rule file that is gone, a recall route that does not resolve; reports until `memory.enforce` | `spec/memory.md` |
| `separation` | a commit that changes the harness's machinery and the product together, or machinery with no harness-log entry; off with `separation.enforce` false | `spec/teams.md` |
| `constitution --check` | a constitution that is not well formed, or a ratified text that is no longer the text that was signed; a draft, or none, passes unless `constitution.enforce` is on | `spec/constitution.md` |
| `classification --check` | an unclassified store, a data file no store or two stores claim, a bin changed without a ruling; inert until `classification.enforce` | `spec/classification.md` |
| `enforcers --check` | a leased enforcer that fails, or runs outside its recorded delegation; passes with none leased | `spec/enforcers.md` |
| `scorecard --check` | a committed scorecard record that differs from its row in the series; passes with nothing scored | `spec/self-evaluation.md` |
| `seeds --check` | an imported seed that is not what its lock says; passes with no seeds imported | `spec/distribution.md` (the seed lock), `BOOTSTRAP.md` |
| `privacy --check` | a staged file that names a term the project never names ("The naming gate", below); passes with none configured | this document |
| `ratchet` | an agent's instruction file (`CLAUDE.md`, `AGENTS.md`) that grows in a commit staging no log entry that names it; shrinking it is free | this document |
| `guard lint` | a session guard entry and the rule files that disagree, in either direction | `adapters/claude-code/README.md` |
| `skills --check` | a declared role's skill that is not what the committed record compiles to; a skill folder left by a role no longer declared; passes with no roles declared | `spec/roles.md` |
| `script_check --check` | a finding in a staged shell or PowerShell script ("The script gate", below); reports until `scripts.enforce` | this document |
| `plan_gate` | staged code with no open, approved plan, or with what the plan still owes; inert until `plan.enforce` | `spec/plans.md` |
| `personal --check` | in personal mode, a staged file of the harness; in project mode, a removal that is not the one `rig remove` makes (rule 21) | `spec/teams.md` |

A project adds its own gates as further lines (rule 3), and a pack adds its
own (`packs/supply-chain/README.md`).

### The naming gate

`python -m intellirig.privacy --check` keeps a term the project never names,
such as a customer's or another project's name, out of what it commits
(H-16). Reference: `core/intellirig/privacy.py`.

1. **The terms are kept as hashes.** `privacy.term_hashes` is a list of
   SHA-256 hex digests, so the config does not name what it hides. A term is
   normalised before it is hashed, to lower-case letters and digits only:
   "Some Name", "some-name" and "SomeName" are one term. The config is
   refused when an item is not a digest.
2. **What it reads.** The staged version of each file the commit adds,
   changes or renames, as text; a binary file is skipped. It hashes every
   word of each line, and every run of two or three words joined, and fails
   on a match.
3. **It names the place, never the term.** A failure prints the file and
   the line, and the fix is to reword the line.
4. **It passes with no hashes configured**, which is the default.
5. **A person runs it too.** `rig privacy --hash` reads terms from its
   input, one a line, and prints their hashes, so the person who knows a
   term adds its hash without anyone writing the term down.
   `rig privacy --check --tree` reads every tracked file as it is in the
   working tree, not only what is staged.

### The commit-msg gate

The `commit-msg` hook runs `python -m intellirig.commit_msg` on the message
git is about to record, and `rig gates --ci` runs it on each commit's
message. Reference: `core/intellirig/commit_msg.py`. It has three switches
under `commit_msg`, each `false` by default: a project chooses its own
contribution policy.

| switch | when on, a commit is refused unless | set by |
|---|---|---|
| `sign_off` | its message carries `Signed-off-by: <name> <email>` with the committer's email, the Developer Certificate of Origin; `git commit -s` adds the line | the project |
| `waiver_words` | a commit made with the plan gate's waiver variable set (`plan.allow_unverified_env`, `RIG_ALLOW_UNVERIFIED`) carries a `Waived-by:` line holding the owner's words in quotes; without it the waiver is only in that machine's run log | the project |
| `unit` | its subject starts with its unit (rule 14) | `rig init` turns it on in project mode; `rig update` offers it |

**The unit label.** A unit of work has a number, and `rig units` prints
the last one of each kind and the next (`core/intellirig/units.py`;
`--json` for a program). There are two sequences, because the two kinds of
change are kept apart (`spec/teams.md`):

| work | label | example |
|---|---|---|
| product | `<Unit> MAJOR.MINOR[.PATCH]`, where `<Unit>` is the project's word for a unit of work, config `work_unit` (`phase` by default; `rig init` asks) | `Phase 3.2`, and `Phase 3.2.1` for a fix or follow-up to a unit already shipped |
| harness | `H-N` | `H-1` is the bootstrap, `H-2` the first change after it |

The label goes in the plan's file name (`phase-3.2-plan.md`, `H-7-plan.md`),
in the plan's title, in the log entry's title and at the start of every
commit subject of the work, followed by a colon. A number is never reused
and never renumbered: the record refers to it. The `unit` switch, the plan
gate's choice among several open plans (`spec/plans.md`) and the scorecard
all read a subject's unit with the one parser in `units.py`: a unit named
later in the subject is not the commit's unit, and the product's word is
matched in any letter case.

Like every gate, it is judged by the config committed before the commit. A
committed config that cannot be read is judged with all three switches on.
Whatever the switches say, the gate also checks an annotation in the
message (rule 15), marks a checkpoint (rule 20), and with several plans
open runs the plan gate against the plan the subject names (rule 14). It
writes one record to the run log, under the label `commit-msg`.

### The script gate

`python -m intellirig.script_check --check` is a level-1 gate (H-27).
Reference: `core/intellirig/script_check.py` and its PowerShell helper,
`ps_script_check.ps1`. The session guard's `shell_script` and
`powershell_script` entries call the same module, so a script gets one
verdict whoever asks; the guard sees what passes through an agent's session,
and the gate sees every script a commit stages, whoever wrote it.

1. **What it reads.** Each staged file that is a script: a name ending
   `.sh`, `.bash`, `.ksh`, `.zsh`, `.ps1` or `.psm1`, or a file with no
   extension whose staged blob starts with a shebang naming a shell (`sh`,
   `bash`, `dash`, `zsh`, `ksh`, `ash`, `busybox`) or PowerShell (`pwsh`,
   `powershell`). It reads the blob from the index, as bytes. Shell code
   goes to ShellCheck (`--norc --format=json1 --shell=<dialect> -`);
   PowerShell code goes to the helper, which parses it with PowerShell's
   own parser. Both take the code on standard input. The dialect is the
   shebang's when ShellCheck knows it (`sh`, `bash`, `dash`, `ksh`,
   `busybox`; `ash` is read as `dash`), `ksh` for a `.ksh` file with no
   shebang, and `bash` otherwise. Nothing of a script is run. With no
   script staged the gate starts neither ShellCheck nor PowerShell; it only
   asks git what is staged.
2. **Three tiers.** Tier 1: a recursive delete whose path can come out empty
   or as the root (SC2115, SC2114; in PowerShell a path made only of
   variables and separators), a `cd` with no exit on failure in code that
   holds a destructive command (SC2164), a `find` that deletes from a start
   path made only of variables, a recursive delete with a variable in its
   path and no fail-closed header before it, a parse error, and a
   `shellcheck disable` directive naming a first-tier code. Tier 2: a
   finding ShellCheck rates a warning or an error, or an unquoted variable
   (`scripts.quoting`), on a line holding a command in
   `scripts.destructive`. Tier 3: every other warning or error. What
   ShellCheck rates info or style is not shown. PowerShell code gets the
   first tier only (D-H-27-3).
3. **What fails a commit.** A first-tier finding in a staged script, new or
   old. A second- or third-tier finding the file's version in `HEAD` did not
   have, matched by its code and the line's text; a new or renamed script
   has no earlier version, so every finding in it is new. An old finding of
   tiers 2 and 3 is reported and does not fail. Each failure prints the
   file, the line, the code, the tier and the fix.
4. **Off until chosen.** The gate reports and exits 0 until the project sets
   `scripts.enforce`. Its line reaches a project's manifest only on a yes:
   `rig init` asks (`script_gate`), and `rig update` asks a project that has
   not got it. A gate a project has not taken is recorded in the registry
   (`level1_not_taken`) and is not a fault.
5. **The tools are prerequisites.** With `enforce` on, a script staged and
   ShellCheck or PowerShell absent, the gate fails naming the tool and its
   install line; that holds in CI too, so a CI job that runs the gates
   installs ShellCheck (`pip install "intellirig[shellcheck]"`, or the
   system's package). ShellCheck is looked for on `PATH`, then beside the
   Python running the check.
6. **The policy is the project's,** under `scripts` in `rig.config.json`:

   | key | default | meaning |
   |---|---|---|
   | `enforce` | `false` | the gate refuses, instead of reporting |
   | `seconds` | `7` | the seconds the tools started for one call the guard judges share, from 1 to 120. A call whose tool has not answered by then is refused, never passed, and the refusal names this key; a slow machine raises it. The commit gate allows 300 seconds and `script_check --check <file>` 60, whatever it says. PowerShell is started with `POWERSHELL_TELEMETRY_OPTOUT=1` and `POWERSHELL_UPDATECHECK=Off`, the startup work its documentation describes and the check does not need (H-30) |
   | `tiers` | `{}` | a code moved to a tier: `{"SC2154": 2}`, or `0` to hide it. A first-tier code moves only with a reason: `{"SC2164": {"tier": 3, "reason": "..."}}` |
   | `quoting` | `["SC2086"]` | codes that count for tier 2 though ShellCheck rates them below a warning |
   | `destructive` | `rm`, `rmdir`, `mv`, `cp`, `dd`, `truncate`, `shred`, `chmod`, `chown`, `rsync`, `find`, `git clean`, `git reset` | the commands that make a line, and the code around a `cd`, destructive |
   | `accepted` | `[]` | scripts the project did not write and cannot make pass: `{"path": "<repository-relative>", "sha256": "<hex>", "reason": "<why>"}`. A file whose path and bytes match is not checked, at a run or at a commit; a changed file no longer matches |

   The configuration is refused at load when an `accepted` item or a
   first-tier move has no reason.
7. **A person runs it too.** `rig script_check <file>...` prints a file's
   findings with their tiers and exits non-zero when there are any.

## What varies

The manifest's contents, the release trigger, the level-2 runs and their
environments, which gates hold those runs back (`release.stop_before_runs`),
which files a document must describe (`release.docs_cover`), the commit-msg
gate's switches (`commit_msg`), the terms never named
(`privacy.term_hashes`), and what is code, what is a test and what covers a
file (`tests`). Level 1 should stay under about 30 seconds in total; the tests an ordinary commit selects take what those tests take (H-23 sets no budget).

## Guidance

Keep the harness's own tests on the host and the product's tests in the
environment the product ships in. A host that holds no product dependency
cannot misreport product behaviour.
