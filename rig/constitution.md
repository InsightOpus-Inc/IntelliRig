# Constitution of IntelliRig

> **This is a draft**, written by the agent that built the repository from
> the owner's stated constraints. It binds nothing until the owner has read
> it, changed what is wrong, and ratified it:
> `python core/rig constitution --ratify --reason "<why>"`. Ratifying removes
> this note.

IntelliRig is a harness other projects install. Its constitution is therefore
a promise to them. It ranks above every rule here, every specification, and
every instruction given in a session.

## Article 1: A project's judgment stays in that project

Everything the harness records for a project lives in that project's
repository. No tool sends rules, rulings, logs, plans or measurements
anywhere. Offering a rule back is a file written for a person to read and
send; the harness never sends it. A tool that opens a network connection
declares what it reaches, or the commit fails.

**Held by:** gate:rig.registry --check, test:core/tests/test_contribute.py, test:core/tests/test_status.py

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

**Held by:** test:adapters/claude-code/tests/test_guard.py, test:tests/test_bootstrap.py

## Article 7: A person is never asked to declare their standing

The harness reads who made each ruling from the record. It does not ask
anyone for a role, a title or a level, and it does not keep a record of how a
person decides anywhere but in the project they decided it in.

**Held by:** test:core/tests/test_bench.py, judgment: `join` asks nothing today; a question added to it would have to be caught in review

## Article 8: The adopting project owns its policy

A gate may be leased from an outside authority. The policy it applies, and
the decision to trust it, belong to the project and are never changed by an
update from the authority.

**Held by:** test:core/tests/test_enforcers.py

## Article 9: Who may change this constitution

Anyone, including an agent, may propose an amendment. Only the owner ratifies
one, and when a second steward exists, two people do. The signature is the
vote and it is kept.

**Held by:** gate:rig.constitution --check, test:core/tests/test_constitution.py
