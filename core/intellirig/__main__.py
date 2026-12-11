# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The rig command: run a harness tool of the installed package against the project you stand in.

    rig <tool> [arguments]                 the console script the package installs
    python -m intellirig <tool> [arguments]   the same, through the interpreter that has the package
    rig help                               every tool, with what it does
    rig --version                          the package's version

The same as `python -m intellirig.<tool>`. Each tool finds the nearest rig.config.json upward from the
current folder.
"""
import ast
import runpy
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool",
    "summary": "the rig command: rig <tool> runs intellirig.<tool> against the project you stand in",
}

TOOLS = Path(__file__).resolve().parents[1]
# Short names for the two things done most often.
ALIASES = {"rule": ("rulings", []), "classify": ("classification", []), "regen": ("join", ["--regen"]),
           "leave": ("join", ["--leave"]), "status": ("status", ["--open"]), "test-runs": ("test_runs", [])}
ALIAS_HELP = {"rule": "record the owner's ruling in their own words; open questions; --list",
              "classify": "classify what the project stores: --adopt the template, --check the commit gate",
              "regen": "rebuild every generated store; run before a commit",
              "leave": "undo join in this clone; --command also removes the rig command"}


# Shown first by `rig help`: what a person runs by hand.
COMMON = ("status", "story", "constitution", "join", "regen", "leave", "units", "approve", "rule", "bench", "enforcers", "verify", "contribute", "settlement", "scorecard", "oracles", "memory", "command", "promote", "remove")


def _summary(path: Path) -> str:
    """A tool's one-line summary, read from its RIG declaration without importing it."""
    try:
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "RIG":
                return str(ast.literal_eval(node.value).get("summary", ""))
    except (OSError, SyntaxError, ValueError):
        pass
    return ""


def described(path: Path, name: str) -> bool:
    """For `rig <tool> --help` on a tool with no options parser of its own: print its description and run nothing,
    so asking about a tool (`rig leave --help`) never does what the tool does. True when it answered."""
    if not any(a in ("-h", "--help") for a in sys.argv[2:]):
        return False
    text = path.read_text(encoding="utf-8")
    if "argparse" in text:
        return False                                  # the tool answers --help itself
    doc = ast.get_docstring(ast.parse(text)) or _summary(path) or "no description"
    print(f"rig {name}\n\n{doc}")
    return True


def pack_dirs() -> list[Path]:
    """The packs inside the package: intellirig/packs/<name>/."""
    root = Path(__file__).resolve().parent / "packs"
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "__init__.py").is_file()) if root.is_dir() else []


def usage(names: list[str]) -> str:
    here = Path(__file__).resolve().parent
    line = lambda n: f"  {n:<18} {_summary(here / (ALIASES.get(n, (n,))[0] + '.py')) if n not in ALIAS_HELP else ALIAS_HELP[n]}"   # noqa: E731
    common = [n for n in COMMON if n in names or n in ALIASES]
    rest = [n for n in names if n not in common and not n.endswith("_server")]
    packs = [f"  {p.stem:<18} {_summary(p)}" for d in pack_dirs() for p in sorted(d.glob("*.py"))
             if not p.stem.startswith("_") and "__main__" in p.read_text(encoding="utf-8", errors="replace")]
    return "\n".join(["usage: rig <tool> [arguments]      (or: python -m intellirig <tool> [arguments])", "",
                      "Run by hand:", *map(line, common), "", "Run by the gates, or for a closer look:", *map(line, rest), "",
                      *(["From installed packs:", *packs, ""] if packs else []),
                      "rig <tool> --help says what a tool accepts."])


def config_message(error: Exception, tool: str) -> str:
    """What a person reads when the project's config cannot be read (H-18, decision 13, D-H-17-2): the problem,
    and what to do, never a traceback. An unknown key is still refused: a check an older reader skipped would
    be a check that never runs while it reads as on."""
    import re
    from intellirig import __version__
    text = str(error)
    try:
        from intellirig import config as rig_config
        root = rig_config.find_root()
        raw = (root / rig_config.CONFIG_NAME).read_text(encoding="utf-8", errors="replace")
    except Exception:                                   # nothing more can be said about where it is
        root, raw = None, ""
    wanted = re.search(r"intellirig\s*(?:==|>=|~=)\s*[\w.]+", raw)
    own_clone = root is not None and (root / "core" / "intellirig" / "__main__.py").is_file()
    clone = f"\n  In IntelliRig's own clone, run the source instead: python core/intellirig {tool}" if own_clone else ""
    key = re.search(r"unknown config key '([^']+)'", text)
    if key:
        need = (f"the version the project requires ({wanted.group(0).replace(' ', '')})" if wanted
                else "the newer IntelliRig that wrote it")
        return (f"rig {tool}: rig.config.json holds the key `{key.group(1)}`, which IntelliRig {__version__}, the one "
                f"running, does not know: a newer IntelliRig wrote this config.\n  Install {need}, then run "
                f"`rig {tool}` again; `rig update` moves the project and the config together." + clone)
    if "not valid JSON" in text or "must hold a JSON object" in text:
        where = root / rig_config.CONFIG_NAME if root is not None else "rig.config.json"
        return f"rig {tool}: {where} cannot be read: {text}\n  Repair the file, or restore it from git." + clone
    return f"rig {tool}: the project's config cannot be used: {text}" + clone


# The tools that move a config from one version to another read it themselves.
READS_ITS_OWN_CONFIG = ("intellirig.update", "intellirig.init")


def _run(module: str, tool: str) -> int:
    from intellirig import config as rig_config
    if module not in READS_ITS_OWN_CONFIG:
        # Read before the tool starts, with the reader every tool uses: a tool that catches the error itself would
        # print only its reason, and the person would not hear what to install.
        try:
            root = rig_config.find_root()
        except rig_config.ConfigError:
            root = None                                   # no project here: the tool says what it needs
        if root is not None and (root / rig_config.CONFIG_NAME).is_file():   # deleted, HEAD's is in force (H-20)
            try:
                rig_config.working(root)
            except rig_config.ConfigError as e:
                print(config_message(e, tool), file=sys.stderr)
                return 1
    try:
        runpy.run_module(module, run_name="__main__", alter_sys=True)
    except rig_config.ConfigError as e:
        print(config_message(e, tool), file=sys.stderr)
        return 1
    return 0


def main() -> int:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    names = sorted(p.stem for p in Path(__file__).resolve().parent.glob("*.py") if not p.stem.startswith("_"))
    asked = sys.argv[1] if len(sys.argv) > 1 else ""                 # the name typed, before an alias is expanded
    if len(sys.argv) > 1 and sys.argv[1] in ALIASES and (sys.argv[1] not in names or len(sys.argv) == 2):
        tool, extra = ALIASES[sys.argv[1]]
        sys.argv[1:2] = [tool, *extra]
    if len(sys.argv) > 1 and sys.argv[1] in ("--version", "version", "-V"):
        from intellirig import __version__
        print(f"intellirig {__version__}")
        return 0
    if len(sys.argv) < 2 or sys.argv[1] in ("help", "--help", "-h"):
        print(usage(names))
        return 0 if len(sys.argv) > 1 else 2
    if sys.argv[1] not in names:
        # A pack is a subpackage of intellirig.packs; its tools answer to the same command.
        for pack in (p for p in pack_dirs() if (p / f"{sys.argv[1]}.py").is_file()):
            if described(pack / f"{sys.argv[1]}.py", sys.argv[1]):
                return 0
            tool = sys.argv.pop(1)
            module = f"intellirig.packs.{pack.name}.{tool}"
            sys.argv[0] = module
            return _run(module, tool)
        print(f"rig: no tool named {sys.argv[1]}\n\n{usage(names)}")
        return 2
    if described(Path(__file__).resolve().parent / f"{sys.argv[1]}.py", asked):
        return 0
    tool = sys.argv.pop(1)
    sys.argv[0] = f"intellirig.{tool}"
    return _run(f"intellirig.{tool}", asked or tool)          # named as the person typed it: `rig regen`, not join


if __name__ == "__main__":
    sys.exit(main())
