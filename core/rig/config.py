# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""One reader of rig.config.json, used by every tool.

Everything a project can vary lives in the config: who approves, how work is
named, where records live, what a release is, and the closed vocabularies of
the causal grammar. A tool that hardcodes one of these has two sources of
truth, and two sources drift.

The file is found by walking up from the starting directory. Values the
project does not set fall back to DEFAULTS; unknown top-level keys are
refused, because a misspelled key that is silently ignored reads as a setting
that was applied.
"""
from __future__ import annotations

import copy
import json
import os
import subprocess
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "the one reader of rig.config.json: defaults, merge, validation",
}

CONFIG_NAME = "rig.config.json"

DEFAULTS: dict = {
    # The role whose approval and rulings the harness records. A word, not a
    # person: "owner", "maintainer", "tech-lead".
    "owner_role": "owner",
    # What a unit of planned work is called: "phase", "milestone", "ticket".
    "work_unit": "phase",
    "paths": {
        "rules": "rig/rules",
        "gates_manifest": ".githooks/fast-gates.txt",
        "run_log": "rig/reports/checks.jsonl",
        "change_log": "docs/history/change-log.md",
        # Changes to the harness itself are recorded here, apart from the product's.
        "harness_log": "docs/history/harness-log.md",
        # One delegation record per leased enforcer, and the policies the project owns.
        "enforcers": "rig/enforcers",
        "constitution": "rig/constitution.md",
        "constitution_ratifications": "rig/records/constitution-ratifications.json",
        "promotion_triage": "rig/records/promotion-triage.json",
        "causal_graph": "rig/records/causal-graph.json",
        "plans": "docs/records/plans",
        # Dated snapshots that can call a deferral: flags-YYYY-MM-DD.json, <probe>-YYYY-MM-DD.json.
        "probes": "rig/probes",
        # Recorded rulings: {"rulings": [{"id", "date", "ruling"}]}.
        "rulings": "rig/records/rulings.json",
        # What the harness's own settings, hooks and servers may consist of.
        "surface": "rig/surface.json",
        "registry": "rig/records/registry.json",
        # The librarian: its generated catalogue, the topic-to-authority map,
        # and the class proposal the owner reviews when adopting it.
        "doc_catalog": "rig/records/doc-catalog.json",
        "topics": "rig/records/topics.json",
        "doc_classification": "rig/records/doc-classification.json",
        # Self-evaluation. The ledger holds first-seen dates and is local, like
        # the run log; acknowledgements and scorecards are committed records.
        "oracle_ledger": "rig/reports/oracle-findings.jsonl",
        "oracle_acks": "rig/records/oracle-acknowledgements.json",
        "scorecards": "docs/records/scorecards",
        # One row per rule version, append-only; and the rules the owner
        # names as must-always-recall: {"canaries": [slug, ...]}.
        "rules_manifest": "rig/records/rules-manifest.json",
        "recall_canaries": "rig/records/recall-canaries.json",
    },
    "memory": {
        # When true, the gate fails on a rule whose text is not its latest
        # manifest row, a rule file that is gone, a rewritten manifest row and
        # a recall route that does not resolve. When false it only reports.
        "enforce": False,
        # A commit. Rule files deleted after it, with no ruling, fail the health check.
        "baseline": None,
        # The task route delivers a rule when it ranks within this many.
        "replay_top": 12,
        # An agent that deletes its own session records must be set to keep
        # them at least this many days. The health check reads the setting.
        "retention_days": 3650,
    },
    "constitution": {
        # When true, a commit fails while there is no ratified constitution.
        # A ratified constitution is protected whatever this says.
        "enforce": False,
        # Different people who must ratify a text before it is in force.
        "quorum": 1,
    },
    "enforcers": {
        # An engine that has not answered in this long has failed, and blocks.
        "timeout_seconds": 60,
    },
    "bench": {
        # Rulings in a decision class before a person counts toward its depth.
        "qualifying_rulings": 3,
        # When true, `bench --check` fails on a class with deferrals owed and
        # nobody who qualifies to rule on it.
        "enforce": False,
        # One person, two addresses: {"old@example.com": "new@example.com"}.
        "aliases": {},
    },
    "contribute": {
        # Where a rule is offered: the repository this harness was bootstrapped
        # from. null = the instructions say so in words.
        "upstream": None,
        # Names that identify this project, its customers or its vendors. The
        # contribution scan flags each one it finds in a draft.
        "private_terms": [],
    },
    "separation": {
        # A commit changes the harness's machinery or the product's code, never
        # both, and a change to the machinery is recorded in the harness log.
        "enforce": True,
        # What counts as machinery, beyond the registry's scope, the gates
        # manifest and its folder, rig.config.json and the surface file.
        "harness": [],
    },
    "oracles": {
        # An unacknowledged finding older than this fails `--due`.
        "stale_after_days": 7,
        # Documents whose causal-grammar examples must parse under the grammar.
        "example_docs": [],
        # The project's own comparisons: {"name", "cmd", "triage"}. A command
        # that exits non-zero is a finding; its last output line is the evidence.
        "commands": [],
        # Setting this environment variable to 1 lets `--due` pass with stale
        # findings. Deliberately loud: the check prints that it was used.
        "allow_stale_env": "RIG_ALLOW_STALE_ORACLES",
    },
    "scorecard": {
        # --all scores entries dated on or after this. null = grammar.adopted.
        "baseline": None,
        # A gate run within this many minutes of the commit counts as its run.
        "gate_window_minutes": 10,
        # Cause classes by what the lesson cost: learned in production, or
        # learned before release.
        "costly_causes": ["incident", "customer"],
        "cheap_causes": ["audit", "owner"],
    },
    "receipts": {
        # Rule origins whose dated strikes count as corrections by the owner.
        "correction_origins": ["ruled"],
        # Discipline is adherence over this many most recent scored units.
        "discipline_window": 10,
        "integrity_window_minutes": 5,
    },
    "librarian": {
        # When true, the gate fails on an unclassified document, a second
        # authority for a topic, a broken link in a living document, and a
        # catalogue that is not a fresh build. When false it only reports.
        "enforce": False,
        # Set by bootstrap when the person chose to classify documents. It
        # cannot be turned on in the install itself, because each existing
        # document's class is theirs to review; until it is, status says so.
        "adopt_requested": False,
        # The documentation corpus: globs from the repository root.
        "include": ["docs/**/*.md", "*.md"],
        "exclude": [],
        # Documents that cannot carry frontmatter, glob to class.
        "declared": {"README.md": "living", "AGENTS.md": "living", "CLAUDE.md": "living",
                     "CONTRIBUTING.md": "living", "CHANGELOG.md": "living"},
        # What --classify proposes, glob to class; anything else is proposed living.
        "propose": {"docs/records/**": "record", "docs/history/**": "record",
                    "docs/templates/**": "template"},
        # A probe snapshot older than this is reported stale when a topic is asked.
        "probe_max_age_days": 7,
    },
    "registry": {
        # Every file matching these globs is a harness file and declares itself.
        "scope": ["rig/tools/*/*.py", ".claude/hooks/*.py", ".codex/hooks/*.py", ".cursor/hooks/*.py", ".githooks/pre-commit",
                  ".githooks/commit-msg"],
        # Where `python -m package.module` in a manifest resolves to.
        "tools_dir": "rig/tools",
        # A session guard's registry, read into the catalogue when present.
        "guard_rules": ".claude/hooks/guard-rules.json",
    },
    # What counts as code. Everything is code unless it matches one of these
    # globs: an unknown file is treated as code, never waved through.
    "code": {
        "not_code": ["docs/**", "**/*.md", "*.md", "rig/rules/**", "rig/records/**", "rig/reports/**",
                     ".gitignore", "LICENSE*"],
    },
    "plan": {
        # When true, a commit that stages code needs an open plan whose approval
        # record is complete, and whose blocking acceptance rows are settled.
        "enforce": False,
        # Headings every plan must carry. A section may answer with a verdict in
        # its heading ("## Rollout: NONE"); it may not be absent.
        "required_sections": ["Context", "Do-not-repeat lookup", "Forbidden actions", "Acceptance",
                              "Post-implementation audit", "Release runbook", "Deferred"],
        # An approval is sealed to the plan's text; a requirement added later is
        # an amendment with a ruling of its own (`rig approve`). These sections
        # are outside the seal, because they are filled in as the work goes.
        "free_sections": ["Acceptance", "Post-implementation audit", "Deferrals taken", "Deferrals on the path",
                          "Deferred", "Appendix"],
        # Approvals given on or after this date must carry the seal. Earlier
        # ones are checked only if they have one. null = not required.
        "sealed_from": None,
        # Acceptance rows of these kinds must be settled before code is committed.
        "blocking_kinds": ["manual"],
        # The pickup duty. A plan owes the open, eligible deferrals on the
        # files it changes, up to this many: each is taken, or left by the
        # owner in words. This is what keeps the debt from accumulating.
        "pickup_max": 3,
        # Setting this environment variable to 1 lets a commit through with open
        # acceptance rows. Deliberately loud: the gate prints that it was used.
        "allow_unverified_env": "RIG_ALLOW_UNVERIFIED",
    },
    "release": {
        # Staging any of these paths marks the commit as a release: level 2.
        "trigger_paths": ["docs/history/change-log.md"],
        # Setting this environment variable to 1 forces level 2 on any commit.
        "force_env": "RIG_FULL",
        # Level-2 runs. Each: {"label", "cmd", "environment", "runtime_cmd",
        # "requires": [{"check": cmd, "unavailable": message}]}.
        "level2": [],
        # How many level-2 runs go at once. A run with "shards": N is started
        # N times with RIG_SHARD=i/N; its command must run only its share.
        "parallel": 1,
    },
    "grammar": {
        # Entries dated on or after this must carry annotations. Earlier
        # entries are legacy: reported, never failed. null = not adopted.
        "adopted": None,
        "cause_classes": ["incident", "customer", "vendor", "owner", "audit",
                          "performance", "planned"],
        # Constraints that bind every builder at once; the owner scans the
        # world for them.
        "blocked_external": ["vendor", "model", "cost", "standard",
                             "regulation", "consent"],
        # Constraints the repository can notify itself about.
        "blocked_internal": ["flag", "soak", "traffic", "recurrence", "owner"],
        "blocked_needs_ref": ["consent", "flag", "soak", "traffic",
                              "recurrence", "standard", "regulation"],
        "defer_cats": ["close", "fix_tested", "fix_visual", "harness",
                       "dependency", "data_repair", "sensitive", "decision",
                       "ops"],
        # Categories a later work unit already on those files may pick up.
        "defer_eligible": ["close", "fix_tested", "fix_visual", "harness",
                           "dependency"],
        # Extra annotation tokens that must be present, each from a date:
        # {"audit": "2026-01-01"}. The value is a repo path or "waived".
        "required_tokens": {},
    },
    "compiler": {
        # Strikes at which a prose rule must be promoted or decided.
        "strike_threshold": 2,
        # A strike dated on or after this, on a rule that is due, fails the
        # commit. Earlier strikes are backlog: reported and triaged once.
        "promotion_adopted": None,
        "promoted_kinds": ["gate", "hook", "oracle", "test"],
    },
    # The commit-msg gate (rig.commit_msg). Both off by default: a project
    # chooses its own contribution policy.
    "commit_msg": {
        # Each commit carries `Signed-off-by:` naming its committer (the
        # Developer Certificate of Origin; `git commit -s`).
        "sign_off": False,
        # A commit made under the plan gate's waiver carries `Waived-by:` with
        # the owner's words, so the waiver is on the record in the repository.
        "waiver_words": False,
    },
    # MCP servers the harness depends on, by name. Each:
    #   {"command": "...", "args": [...], "tools": [...], "freshness_tool": "check_freshness"}
    # {REPO} is the repository root and {PARENT} its parent directory. `tools`
    # lists the tools the server must offer. `freshness_tool` is called and its
    # canary read; set it to null for a server that has no freshness check.
    "mcp_servers": {},
    # What every member's machine must have for this project's harness to do
    # its work: [{"name", "check": a command that exits 0 when it is there,
    # "install": what to tell a member who lacks it}]. `join` and `verify` run
    # each check, so a member learns at joining, not at their first refused commit.
    "requires": [],
}

# Keys whose value is a free-form mapping the project defines, not a fixed shape.
FREEFORM = ("required_tokens", "mcp_servers", "declared", "propose", "aliases")


class ConfigError(Exception):
    pass


def find_root(start: Path | None = None) -> Path:
    here = (start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / CONFIG_NAME).is_file():
            return d
    raise ConfigError(f"{CONFIG_NAME} not found in {here} or any parent directory")


def _merge(base: dict, over: dict, where: str = "") -> dict:
    out = copy.deepcopy(base)
    for key, val in over.items():
        if key.startswith("_"):          # "_about" style comments are allowed
            continue
        if key not in base:
            raise ConfigError(f"unknown config key '{where}{key}'")
        if isinstance(base[key], dict) and key not in FREEFORM:
            if not isinstance(val, dict):
                raise ConfigError(f"'{where}{key}' must be an object")
            out[key] = _merge(base[key], val, f"{where}{key}.")
        else:
            out[key] = val
    return out


def validate(cfg: dict) -> list[str]:
    """Problems that would make a tool misbehave quietly. Empty = usable."""
    out = []
    if not str(cfg["owner_role"]).strip() or " " in str(cfg["owner_role"]):
        out.append("owner_role must be a single word")
    g = cfg["grammar"]
    kinds = g["blocked_external"] + g["blocked_internal"]
    if len(set(kinds)) != len(kinds):
        out.append("grammar: a blocked_by kind appears in both scopes or twice")
    out += [f"grammar.blocked_needs_ref: '{k}' is not a blocked_by kind"
            for k in g["blocked_needs_ref"] if k not in kinds]
    out += [f"grammar.defer_eligible: '{c}' is not in defer_cats"
            for c in g["defer_eligible"] if c not in g["defer_cats"]]
    for i, need in enumerate(cfg["requires"] if isinstance(cfg["requires"], list) else [None]):
        if not isinstance(need, dict) or not need.get("name") or not need.get("check"):
            out.append(f"requires[{i}]: needs a name and a check command")
    for i, run in enumerate(cfg["release"]["level2"]):
        where = f"release.level2[{i}]"
        if not isinstance(run, dict) or not run.get("label") or not run.get("cmd"):
            out.append(f"{where}: needs a label and a cmd")
            continue
        if not (isinstance(run.get("shards", 1), int) and not isinstance(run.get("shards", 1), bool) and run.get("shards", 1) >= 1):
            out.append(f"{where}: `shards` is a whole number, 1 or more")
        if not isinstance(run.get("set", {}), dict):
            out.append(f"{where}: `set` is a map of environment variables to values")
        env = run.get("environment", "host")
        if env != "host" and not run.get("runtime_cmd"):
            # A check that cannot say where it ran is worth nothing.
            out.append(f"{where}: environment '{env}' needs a runtime_cmd that "
                       "prints what the check ran on (an image digest, a version)")
    for name, srv in cfg["mcp_servers"].items():
        if not isinstance(srv, dict) or not srv.get("command"):
            out.append(f"mcp_servers.{name}: needs a command")
    classes = ("living", "record", "generated", "template")
    for key in ("declared", "propose"):
        out += [f"librarian.{key}: '{g}' maps to {c!r}, which is not one of {', '.join(classes)}"
                for g, c in cfg["librarian"][key].items() if c not in classes]
    for i, c in enumerate(cfg["oracles"]["commands"]):
        if not isinstance(c, dict) or not c.get("name") or not c.get("cmd") \
                or c.get("triage", "PROPOSE") not in ("AUTO", "PROPOSE", "ASK"):
            out.append(f"oracles.commands[{i}]: needs a name, a cmd, and a triage of AUTO, PROPOSE or ASK")
    out += [f"commit_msg.{k} is true or false" for k in ("sign_off", "waiver_words")
            if not isinstance(cfg["commit_msg"].get(k), bool)]
    if cfg["compiler"]["strike_threshold"] < 1:
        out.append("compiler.strike_threshold must be at least 1")
    return out


# Set to 1 by the commit runner: every gate it starts judges the commit by the
# config committed before it, not the working copy.
JUDGE_ENV = "RIG_JUDGE_COMMITTED"


def _from_text(text: str) -> dict:
    try:
        raw = json.loads(text)
    except json.JSONDecodeError as e:
        raise ConfigError(f"{CONFIG_NAME} is not valid JSON: {e}") from e
    if not isinstance(raw, dict):
        raise ConfigError(f"{CONFIG_NAME} must hold a JSON object")
    cfg = _merge(DEFAULTS, raw)
    problems = validate(cfg)
    if problems:
        raise ConfigError("; ".join(problems))
    return cfg


def _all_switches_on(cfg: dict) -> dict:
    out = copy.deepcopy(cfg)
    for section in out.values():
        if isinstance(section, dict) and "enforce" in section:
            section["enforce"] = True
    return out


def committed(root: Path) -> tuple[dict, str] | None:
    """(config, where it came from) for the rules in force before the next commit:
    the config at HEAD. None when nothing is committed (the commit that installs
    the harness), and the working copy decides. A committed config that cannot be
    read or does not validate gives the working copy's config with every `enforce`
    switch on: it counts as enforcing, and the commit that repairs it can be made."""
    r = subprocess.run(["git", "-C", str(root), "show", f"HEAD:{CONFIG_NAME}"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL)
    if r.returncode != 0:
        return None
    try:
        return _from_text(r.stdout), "committed"
    except ConfigError as e:
        why = str(e)
    return _all_switches_on(_from_text((root / CONFIG_NAME).read_text(encoding="utf-8"))),         f"working copy, every switch on: the committed config cannot be read ({why})"


def working(root: Path) -> dict:
    """The working copy's config, whatever the commit runner judges by."""
    return _from_text((root / CONFIG_NAME).read_text(encoding="utf-8"))


def load(start: Path | None = None) -> tuple[Path, dict]:
    """(repo root, merged config). Raises ConfigError with every problem.
    Under the commit runner (JUDGE_ENV=1) the committed config, when there is one."""
    root = find_root(start)
    if os.environ.get(JUDGE_ENV) == "1":
        got = committed(root)
        if got is not None:
            return root, got[0]
    return root, working(root)
