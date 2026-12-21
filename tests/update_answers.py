"""H-30, decision 5: `rig update` asks a person at a terminal what to do with work not committed, and no flag answers
for them. A test that keeps its work through an update answers as a person would, through `update.main`'s `ask`,
here in a child process like the suite's other runs of `rig update`, or in-process with `in_place`."""
import subprocess
import sys

ANSWER = ("import sys\nfrom intellirig import update\nanswers = iter(sys.argv[1].split(','))\n"
          "def ask(q):\n    print(q)\n    return next(answers, '')\n"          # then Enter: no
          "sys.exit(update.main(sys.argv[2:], ask=ask))\n")

IN_PLACE = ("n", "y")                                                # not set aside; go on with the work in place


def answered(target, answers, env, *args):
    """`rig update --target <target> <args>`, with a person answering each question in turn, then Enter."""
    return subprocess.run([sys.executable, "-c", ANSWER, ",".join(answers), "--target", str(target), *map(str, args)],
                          cwd=target, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)


def in_place(question):
    """For `update.main(..., ask=in_place)`: keep the work in place, and answer no to every other question."""
    return "y" if question.startswith("Go on with this work in place") else "n"
