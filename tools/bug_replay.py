"""Write and check the bugs the site replays under each note's Bugs to Watch (tools/bug_replay.json).

    python tools/bug_replay.py list Binary_Search     # each note's Bugs to Watch and optimized code, to write bugs from
    python tools/bug_replay.py find                   # look up an input that shows each bug still without one
    python tools/bug_replay.py check                  # every bug applies, and goes wrong on its stored input

An entry, under the note's number: {"watch": piece of the bullet, "from": piece of one optimized-code line,
"to": what it becomes, "input": {...}}. Rules and the input search: tools/site/bug_run.py.
"""
import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "tools"), str(REPO / "tools" / "site"), str(REPO / "tools" / "verify")]

import bug_run  # noqa: E402
import harness  # noqa: E402

DATA = REPO / "tools" / "bug_replay.json"
EXAMPLES = REPO / "tools" / "verify" / "official_examples.json"
WATCH_RE = re.compile(r"^## Bugs to Watch\n(.*?)(?=^## |\Z)", re.S | re.M)


def load():
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else {}


def save(data):
    ordered = {k: data[k] for k in sorted(data, key=int)}
    DATA.write_text(json.dumps(ordered, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def cmd_list(folder):
    for path in sorted((REPO / folder).glob("[0-9]*.md"), key=lambda p: int(p.name.split(".")[0])):
        text = path.read_text(encoding="utf-8")
        watch = WATCH_RE.search(text)
        blocks = harness.blocks_of(path)
        print(f"=== {path.name.split('.')[0]} {path.name}")
        print(watch.group(1).strip() if watch else "(no Bugs to Watch)")
        print("--- optimized")
        print(blocks[-1].rstrip() if blocks else "(no code)")


def check_all(data, examples, fill):
    """Problems found, as lines; with fill=True, bugs without an input get one first."""
    problems = []
    for number, bugs in data.items():
        path = harness.lc_path(int(number))
        for k, bug in enumerate(bugs):
            where = f"{number}[{k}] {bug.get('to', '')!r}"
            try:
                if fill and "input" not in bug:
                    found = bug_run.find_input(path, examples.get(number), bug, seed=int(number) * 10 + k)
                    if found is None:
                        problems.append(f"{where}: no input found where it goes wrong")
                        continue
                    bug["input"] = found[0]
                if "input" not in bug:
                    problems.append(f"{where}: no input (run find)")
                    continue
                if not bug_run.goes_wrong(path, examples.get(number), bug):
                    problems.append(f"{where}: on its input the buggy copy ends like the correct code")
                    continue
                bug_run.replay(path, examples.get(number), bug)  # the bullet is found and both runs record
            except bug_run.BadBug as error:
                problems.append(f"{where}: {error}")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["list", "find", "check"])
    parser.add_argument("folder", nargs="?")
    args = parser.parse_args(argv)
    if args.command == "list":
        cmd_list(args.folder or "Binary_Search")
        return 0
    data, examples = load(), json.loads(EXAMPLES.read_text(encoding="utf-8"))
    problems = check_all(data, examples, fill=args.command == "find")
    if args.command == "find":
        save(data)
    total = sum(map(len, data.values()))
    print(f"{total} bugs in {len(data)} notes; {len(problems)} problems")
    for line in problems:
        print("  " + line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
