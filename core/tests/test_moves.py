# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""A moved file keeps its history and its open deferrals (H-11, Amendment 1)."""
import json

from intellirig import causal_graph, causal_lint, config, moves

LOG = """# Change log

- **2026-03-10** Made the parser
  **Trigger:** [cause:planned files:src/parse.py] wrote `src/parse.py`
  **Deferred:** [D-1-1 blocked_by:owner cat:fix_tested files:src/parse.py] tidy the parser
"""


def make_moved(repo):
    repo.configure(grammar={"adopted": "2026-01-01"})
    (repo / "src").mkdir()
    (repo / "src" / "parse.py").write_text("x = 1\n")
    (repo / "docs" / "history").mkdir(parents=True)
    (repo / "docs" / "history" / "change-log.md").write_text(LOG)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "first")
    (repo / "lib").mkdir()
    repo.git("mv", "src/parse.py", "lib/parse.py")
    return config.load(repo)


def test_a_staged_move_keeps_an_open_deferral_valid_before_regen(repo):
    root, cfg = make_moved(repo)
    failures, _ = causal_lint.lint(root, cfg)
    assert not [f for f in failures if "does not exist" in f]
    assert not (root / cfg["paths"]["moves"]).exists()                 # nothing written yet: the staged rename is read


def test_regen_records_the_move_and_the_lookup_follows_it(repo):
    root, cfg = make_moved(repo)
    assert moves.write(root, cfg) == 1
    rows = json.loads((root / cfg["paths"]["moves"]).read_text())["moves"]
    assert rows == [{"from": "src/parse.py", "to": "lib/parse.py", "commit": "staged"}]
    graph = causal_graph.build(root, cfg)
    assert graph["nodes"]["D-1-1"]["files"] == ["lib/parse.py"]          # the plan gate's pickup sees it on the new path
    lines = causal_graph.query_files(graph, ["lib/parse.py"])
    assert any("D-1-1" in ln and ln.endswith("(as src/parse.py)") for ln in lines)
    assert any("[ENTRY]" in ln and ln.endswith("(as src/parse.py)") for ln in lines)
    repo.git("add", "-A")
    repo.git("commit", "-qm", "moved")
    moves.write(root, cfg)                                               # once committed, the record names the commit
    rows = json.loads((root / cfg["paths"]["moves"]).read_text())["moves"]
    assert len(rows) == 1 and rows[0]["commit"] != "staged"


def test_a_move_of_a_file_the_log_never_named_is_not_recorded(repo):
    root, cfg = make_moved(repo)
    (repo / "notes.txt").write_text("n\n")
    repo.git("add", "-A")
    repo.git("commit", "-qm", "n")
    repo.git("mv", "notes.txt", "lib/notes.txt")
    moves.write(root, cfg)
    froms = {r["from"] for r in json.loads((root / cfg["paths"]["moves"]).read_text())["moves"]}
    assert froms == {"src/parse.py"}


def test_resolve_follows_a_chain_and_stops_at_a_cycle():
    assert moves.resolve("a", {"a": "b", "b": "c"}) == "c"
    assert moves.resolve("a", {"a": "b", "b": "a"}) in {"a", "b"}
    assert moves.resolve("z", {"a": "b"}) == "z"
