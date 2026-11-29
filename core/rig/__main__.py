"""Run a harness tool by path, with nothing to set first.

    python rig/tools/rig <tool> [arguments]      for example: python rig/tools/rig causal_graph --write

The same as `python -m rig.<tool>` with `rig/tools` on the module path. This
form needs no environment variable, so one command line works in every shell
on every platform.
"""
import runpy
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool",
    "summary": "launcher: python rig/tools/rig <tool> runs rig.<tool> with no environment to set",
}

TOOLS = Path(__file__).resolve().parents[1]


def main() -> int:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    names = sorted(p.stem for p in Path(__file__).resolve().parent.glob("*.py") if not p.stem.startswith("_"))
    if len(sys.argv) < 2 or sys.argv[1] not in names:
        print("usage: python rig/tools/rig <tool> [arguments]\ntools: " + ", ".join(names))
        return 2
    tool = sys.argv.pop(1)
    sys.argv[0] = f"rig.{tool}"
    runpy.run_module(f"rig.{tool}", run_name="__main__", alter_sys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
