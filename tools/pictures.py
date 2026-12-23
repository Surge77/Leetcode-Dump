"""Draw the example of every tree, grid and graph note (tools/notebook/pictures.py).

    python tools/pictures.py          # write the pictures
    python tools/pictures.py check    # fail when one is missing or old
"""
import json
import sys

from notebook import pictures
from notebook.model import REPO, note_paths

FOLDERS = {"Trees", "Graphs", "Graph_Advanced", "Graph_Shortest_Path"}
OTHERS = {105, 108, 337, 968}  # tree problems filed under another pattern
EXAMPLES = REPO / "tools" / "verify" / "official_examples.json"


def answers_with_a_tree(entry):
    """Whether the problem returns a tree, or changes the tree it is given."""
    return entry.get("return") == "TreeNode" or (entry.get("return") == "void" and entry["params"][:1] == ["TreeNode"])


def drawn():
    """(path, text now, text with its pictures) for every note that can have one."""
    examples = json.loads(EXAMPLES.read_text(encoding="utf-8"))
    for path in note_paths():
        number = int(path.name.split(".")[0])
        if path.parent.name in FOLDERS or number in OTHERS:
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            yield path, text, pictures.with_pictures(text, number, answers_with_a_tree(examples.get(str(number), {})))


def main(argv):
    old = [(path, new) for path, text, new in drawn() if text != new]
    if argv == ["check"]:
        for path, _ in old:
            print(f"{path.relative_to(REPO).as_posix()}: run `python tools/pictures.py`")
        return 1 if old else 0
    for path, new in old:
        path.write_text(new, encoding="utf-8", newline="\n")
    print(f"{len(old)} notes drawn")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
