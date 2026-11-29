"""Compile and run every note's Java solution against LeetCode's official examples.

    python tools/verify/java_check.py [N ...] [--require]

The Python blocks are checked by verify.py; this does the same for the ```java blocks that define
class Solution: each is compiled with javac and run on official_examples.json, and its answers must
match (with the same any-order rules as tests_official.py). A note without examples, or with types
java_driver.py does not support, is still compiled. Without a JDK the check is skipped, unless
--require (as in CI) makes that an error.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import java_driver  # noqa: E402
from build_index import note_paths  # noqa: E402
from tests_official import ANY_ANSWER, DATA, accept  # noqa: E402

TIMEOUT = 60


def java_notes(numbers=None):
    """[(number, path, [Solution blocks])] for notes with Java solutions."""
    found = []
    for path in note_paths():
        head = path.name.split(".", 1)[0]
        if not head.isdigit() or (numbers and int(head) not in numbers):
            continue
        blocks = java_driver.solution_blocks(path.read_text(encoding="utf-8"))
        if blocks:
            found.append((int(head), path, blocks))
    return sorted(found)


def examples_of(number):
    entry = DATA.get(str(number))
    if not entry or entry["kind"] != "function":
        return None, []
    return entry, [[json.loads(t) for t in ex["input"]] for ex in entry["cases"]]


def run_block(number, block, workdir):
    """(examples checked, [error messages]) for one Java Solution block."""
    entry, examples = examples_of(number)
    try:
        source = java_driver.driver(block, entry, examples)
    except java_driver.Unsupported as exc:
        entry, examples, source = None, [], java_driver.driver(block, None, [])
        print(f"  #{number}: {exc} not supported; compile only")
    (workdir / "Main.java").write_text(source, encoding="utf-8")
    javac = subprocess.run(["javac", "-encoding", "UTF-8", "Main.java"], cwd=workdir, capture_output=True,
                           text=True, timeout=TIMEOUT)
    if javac.returncode:
        return 0, [f"#{number}: javac failed:\n{javac.stderr.strip()[:1500]}"]
    if entry is None or not examples:
        return 0, []
    run = subprocess.run(["java", "-cp", ".", "Main"], cwd=workdir, capture_output=True, text=True,
                         timeout=TIMEOUT)
    lines = run.stdout.splitlines()
    if run.returncode or len(lines) != len(examples):
        return 0, [f"#{number}: java run failed ({run.returncode}): {run.stderr.strip()[:800]}"]
    errors = []
    for example, line in zip(entry["cases"], lines):
        if line.startswith("!ERR"):
            errors.append(f"#{number} {entry['method']}{tuple(example['input'])}: {line[5:]}")
            continue
        want, got = json.loads(example["output"]), json.loads(line)
        if accept(str(number), entry, got, want) is False and str(number) not in ANY_ANSWER:
            errors.append(f"#{number} {entry['method']}{tuple(example['input'])}: expected {want}, got {got}")
    return len(examples), errors


def main(argv):
    require = "--require" in argv
    numbers = {int(a) for a in argv if a.isdigit()}
    if not (shutil.which("javac") and shutil.which("java")):
        print("java_check: no JDK on PATH" + ("" if require else "; skipped"))
        return 1 if require else 0
    notes = java_notes(numbers)
    checked, errors, blocks = 0, [], 0
    with tempfile.TemporaryDirectory() as tmp:
        for number, _, note_blocks in notes:
            for k, block in enumerate(note_blocks):
                workdir = Path(tmp) / f"{number}_{k}"
                workdir.mkdir()
                done, errs = run_block(number, block, workdir)
                checked, errors, blocks = checked + done, errors + errs, blocks + 1
    for err in errors:
        print(f"FAIL {err}")
    print(f"java: {blocks} Solution blocks in {len(notes)} notes compiled; {checked} examples run; "
          f"{len(errors)} failures")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
