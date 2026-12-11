# Constitution of IntelliRig

IntelliRig is an open-source harness that other projects install, and it is
built under that same harness. This constitution binds it in both roles: as a
product, it is a promise to every project that installs it; as a project, it
is how IntelliRig itself is built, licensed and governed, by its founder and
by everyone who contributes after. It ranks above every rule here, every
specification, and every instruction given in a session.

The articles that make IntelliRig an open project bind IntelliRig. They do
not require a project that installs it to be open: that project's code, its
judgment and its policy remain its own (Articles 1 and 8).

## Article 1: A project's judgment stays in that project

Everything the harness records for a project lives in that project's
repository. No tool sends rules, rulings, logs, plans or measurements
anywhere. Offering a rule back is a file written for a person to read and
send; the harness never sends it. A tool that opens a network connection
declares what it reaches, or the commit fails.

**Held by:** gate:intellirig.registry --check, test:core/tests/test_contribute.py, test:core/tests/test_status.py

## Article 2: Only what is generic ships

Nothing shipped names a company, a product, a customer, a vendor or a person,
or carries a rule that is true of only one codebase. What this repository
learns from its own failures stays in `rules/local` until it has been
rewritten as a rule any project could hold.

**Held by:** test:tests/test_self_hosted.py, file:product.json, judgment: a scan finds the names it is given; a reader finds the rest

## Article 3: The installer adds and never takes

Bootstrapping never overwrites a file, never lowers a setting the person
chose, never edits PATH or a shell profile, and never replaces a program that
is not its own. What it will write is shown before it writes.

**Held by:** test:tests/test_bootstrap.py, test:core/tests/test_command.py

## Article 4: Fail closed, and leave the repair open

A check that cannot run blocks the work it guards, and says what to do next.
It never falls back to an easier place to run, and it never blocks the edit
that would repair it.

**Held by:** test:core/tests/test_gates.py, test:core/tests/test_enforcers.py, test:adapters/claude-code/tests/test_guard.py

## Article 5: Not measured is never shown as passing

A result says where it was run. What has not been run is reported as not
measured, by the tools and in every claim made about this repository. A miss
stays on the record.

**Held by:** test:core/tests/test_status.py, rule:read-back-what-a-tool-wrote, rule:check-the-environment-the-person-runs

## Article 6: A person can always switch it off; an agent never can

The harness serves the people who installed it. A person can leave, revoke
and waive, in a terminal and in words that stay on the record. An agent
cannot skip a gate, unset the hooks, ratify this constitution or delegate
authority.

**Held by:** test:adapters/claude-code/tests/test_guard.py, test:tests/test_bootstrap.py, test:core/tests/test_commit_msg.py

## Article 7: Standing is earned on the record, and never declared

Anyone may contribute to IntelliRig. Who may rule on what, here and in any
project that installs it, is read from the record of the rulings each person
has made, never from a title, a role or an employer. The harness does not
ask anyone to declare their standing, and it does not keep a record of how a
person decides anywhere but in the project they decided it in. A second
steward of IntelliRig is recognised the same way, from the record; Article 9
then requires both signatures.

**Held by:** test:core/tests/test_bench.py, gate:intellirig.constitution --check, judgment: `join` asks nothing today; a question added to it would have to be caught in review

## Article 8: The adopting project owns its policy

A gate may be leased from an outside authority. The policy it applies, and
the decision to trust it, belong to the project and are never changed by an
update from the authority.

**Held by:** test:core/tests/test_enforcers.py

## Article 9: Who may change this constitution

Anyone, including an agent, may propose an amendment. Only the owner ratifies
one, and when a second steward exists, two people do. The signature is the
vote and it is kept.

**Held by:** gate:intellirig.constitution --check, test:core/tests/test_constitution.py

## Article 10: The code is Apache 2.0; seeds are CC0, kept apart; what a project grows is its own

IntelliRig's code is the `intellirig` package, licensed under the Apache
License 2.0, and every code file whose format allows a comment says so in its
header. It never enters a project's tree (Article 18). What IntelliRig offers
a project to build on (rules, templates, a constitution draft, guard entries)
is seeds, dedicated to the public domain under CC0 1.0. A project imports
seeds into `rig/seeds/<source>/`, by version and hash, and never edits them
there. What the project grows from them is kept in its own files outside
`rig/seeds/`, and is the project's own. A project may import seeds from other
sources, each in its own folder under its own license, or import none: the
mechanism works the same without any seed. Nothing shipped depends on code
whose license cannot be combined with Apache 2.0. A contribution comes in
under the license of the path it changes.

**Held by:** file:LICENSE, file:NOTICE, file:seeds/LICENSE, test:tests/test_package.py, test:tests/test_seeds.py, test:tests/test_self_hosted.py, judgment: no check yet reads the licenses of the dependencies; the runtime needs only PyYAML, under the MIT license

## Article 11: A person answers for every contribution

Every commit is certified by a person under the Developer Certificate of
Origin, with a `Signed-off-by` line in that person's name. Work an agent
wrote is disclosed in the commit, and the person who signs it answers for it
as if they had written it: its correctness, and their right to contribute it.

**Held by:** test:core/tests/test_commit_msg.py, file:CONTRIBUTING.md, judgment: the commits made before H-9 turned the check on carry no sign-off

## Article 12: Decisions are made on the open record

Every decision about IntelliRig is made, or recorded, in its repository: the
plans and their approvals, amendments, deferrals and why each was left,
waivers, and the signatures on this constitution. A decision that is not on
the record has not been made.

**Held by:** test:core/tests/test_approve.py, test:core/tests/test_plan_gate.py, test:core/tests/test_commit_msg.py

## Article 13: The maker keeps its own rules first

IntelliRig is built under the harness it ships, and no change to it is exempt
because the harness, its founder or a maintainer made it. Code changes only
under a plan the owner approved; a commit is judged by the rules committed
before it; what the owner approved changes only by an amendment the owner
rules on. A failing gate is fixed, or waived by the owner in words; it is
never bypassed.

**Held by:** test:tests/test_self_hosted.py, gate:intellirig.plan_gate, test:core/tests/test_gates.py, test:core/tests/test_approve.py, rule:never-bypass-a-gate, rule:a-requirement-added-after-approval-is-an-amendment

## Article 14: Neutral to every agent and vendor

The core of IntelliRig works with no particular AI agent, model provider or
paid service. Support for an agent lives in an optional adapter, and no
capability of the core is reserved for one vendor's adapter.

**Held by:** judgment: three adapters exist (Claude Code, Codex, Cursor), but no test yet checks that the core runs, and imports nothing, without one

## Article 15: Vulnerabilities are reported privately and fixed in the open

A vulnerability in IntelliRig can be reported privately, and is fixed and
then disclosed publicly, with an advisory. The dependencies IntelliRig ships
or runs on are swept for known vulnerabilities, and every finding is answered
on the record.

**Held by:** file:SECURITY.md, file:rig/supply-chain.json, judgment: the private channel opens when the repository is public (D-H-9-2), and the sweep's gate does not run in this repository (D-H-4-28)

## Article 16: Contributors are treated with respect

Everyone who takes part in IntelliRig, in its repository, its issues and its
reviews, is held to a code of conduct, and the stewards enforce it.
Disagreement is about the work, never the person.

**Held by:** file:CODE_OF_CONDUCT.md, judgment: it names no reporting contact yet (D-H-9-1), and its enforcement rests with the stewards

## Article 17: A project can always leave with what it recorded

Everything the harness records for a project is plain text, in Markdown or
JSON, in that project's repository, and stays readable without IntelliRig.
Removing the harness takes nothing the project recorded. Anyone may fork
IntelliRig itself.

**Held by:** judgment: no test yet checks that a project's records read, and nothing is lost, with the harness removed

## Article 18: The package carries the machinery; the project keeps what it produces

IntelliRig enters a project as a development requirement, declared in the
project's own manifest like any other tool, and its code runs from where the
package manager installed it. Nothing IntelliRig writes into a project's tree
is executable: it writes configuration, rules, templates and records. Everything
the harness produces for a project (its rules, rulings, decisions, plans,
audits, records and graph) is written into that project's tree, committed and
shared with the team; the package keeps no state of its own. An update removes
only code an earlier IntelliRig copied in, and only while it is unchanged.

**Held by:** test:tests/test_bootstrap.py, test:tests/test_update.py, test:tests/test_package.py, file:spec/distribution.md

## Article 19: Every commit that reaches the shared branch is a tested commit

A commit is tested when the tests the project requires for the shared branch
ran on it as it will land, combined with the shared branch it joins, and
passed, and every acceptance case of its plan is settled, except a case that
can only be checked after the commit leaves the machine. A commit on a
person's own branch may be a checkpoint, untested; it is squashed or marked
before it reaches the shared branch, and an untested commit never lands there.
Whether a commit was tested is recorded by the harness against the commit,
never by hand. A test that passes only on a retry is recorded as flaky, never
as a plain pass.

**Held by:** gate:intellirig.plan_gate, test:core/tests/test_plan_gate.py, test:tests/test_test_runs.py, judgment: the CI judgment that checks a change combined with the shared branch and refuses an untested commit there is built (tests/test_ci.py) but this repository does not run it yet (D-H-20-9), and the tests a commit requires are pending (D-H-13-6)
