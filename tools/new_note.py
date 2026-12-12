"""Create a new note from the template, plus a failing check stub you must fill in.

    python tools/new_note.py 2999 "Count Powerful Integers" --difficulty Hard --folder DP_Advanced --tags dp-digit
    python tools/new_note.py 1 "Two Sum" --difficulty Easy --folder Arrays_and_Hashing --tags hashing --slug two-sum

It writes <Folder>/<N>.<Title>.md from LeetcodeTemplates/ActiveTemplate.md and appends a @case(N) stub to
tools/verify/tests_<folder>.py that raises until you replace it with real checks, so a note can never land
without tests. Then: write the note and both solutions, write the checks, run
`python tools/verify/verify.py N` and `python tools/build_index.py`.

Concept notes (Interview_Prep/<Subject>/, see tools/notebook/concepts.py) use the `concept` subcommand:

    python tools/new_note.py concept OS 12 "Virtualization and Containers" --asked both

It writes Interview_Prep/<Subject>/NN_Title.md from LeetcodeTemplates/ConceptTemplate.md as a Stub and adds its
row to the subject README's topic table.

SQL notes (SQL_Problems/, see tools/notebook/sql_problems.py) use the `sql` subcommand; the problem must be listed
in tools/sql_plan.json, which supplies the title and the theory page:

    python tools/new_note.py sql 1757 --difficulty Easy
"""
import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from notebook.concepts import ASKED_BY, PREP_DIR, SUBJECTS, TOPIC_RE  # noqa: E402
from notebook.model import DIFFICULTIES, REPO, check_tags, leetcode_slug, note_paths, taxonomy  # noqa: E402

TEMPLATE = REPO / "LeetcodeTemplates" / "ActiveTemplate.md"
SQL_TEMPLATE = REPO / "LeetcodeTemplates" / "SqlTemplate.md"
CONCEPT_TEMPLATE = REPO / "LeetcodeTemplates" / "ConceptTemplate.md"
VERIFY = REPO / "tools" / "verify"
STUB = '''

@case({number})
def _(h):
    brute, opt = h.lc_all({number}, "Solution")
    b, o = brute["Solution"](), opt["Solution"]()
    # 1. LeetCode's examples:   assert o.method(example_input) == expected
    # 2. Random inputs:         for _ in range(300): assert b.method(x) == o.method(x), x
    # 3. One max-size run:      timed_call(lambda: o.method(big_input), 2)  (from tests_b10)
    raise NotImplementedError("write the checks for #{number}, then delete this line")
'''


def file_name(number, title):
    cleaned = re.sub(r"[^\w()'.-]+", "_", title.strip()).strip("_")
    return f"{number}.{cleaned}.md"


def fill(template, values):
    text = template.read_text(encoding="utf-8")
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", value)
    return text


def concept_file_name(nn, title):
    return f"{nn:02d}_{re.sub(r'[^0-9A-Za-z]+', '_', title).strip('_')}.md"


def scaffold_concept(subject, nn, title, asked="both", repo=REPO):
    """Create a Stub concept note and list it in the subject README; return its path. SystemExit on bad input."""
    if subject not in SUBJECTS:
        raise SystemExit(f"subject must be one of {SUBJECTS}")
    if asked not in ASKED_BY:
        raise SystemExit(f"--asked must be one of {ASKED_BY}")
    folder = Path(repo) / PREP_DIR / subject
    readme = folder / "README.md"
    if not readme.exists():
        raise SystemExit(f"{readme.relative_to(repo).as_posix()} is missing")
    if not 1 <= nn <= 99:
        raise SystemExit("NN must be between 1 and 99")
    taken = sorted(folder.glob(f"{nn:02d}_*.md"))
    if taken:
        raise SystemExit(f"{nn:02d} is taken: {taken[0].relative_to(repo).as_posix()}")
    note = folder / concept_file_name(nn, title)
    if not TOPIC_RE.match(note.name):
        raise SystemExit(f"title {title!r} gives the file name {note.name}, which the concept lint would skip")
    lines = readme.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
    rows = [i for i, line in enumerate(lines) if re.match(r"^\| \d\d \| \[", line)]
    if not rows:  # check before writing anything, so a failure leaves no unlisted note behind
        raise SystemExit(f"{readme.relative_to(repo).as_posix()} has no topic table")
    after = max((i for i in rows if lines[i][2:4] < f"{nn:02d}"), default=rows[0] - 1)
    lines.insert(after + 1, f"| {nn:02d} | [{title}]({note.name}) | Stub | {asked} |")
    heading = lines[0].removeprefix("# ")
    note.write_text(fill(CONCEPT_TEMPLATE, {"title": title, "subject": heading, "asked": asked}),
                    encoding="utf-8", newline="\n")
    readme.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return note


def slug_of(title):
    return leetcode_slug(title)


def tests_file(folder, verify_dir=VERIFY):
    return verify_dir / f"tests_{folder.lower()}.py"


def scaffold(number, title, difficulty, folder, tags, slug=None, repo=REPO, verify_dir=VERIFY):
    """Create the note and the check stub; return (note path, tests path). SystemExit on bad input."""
    if difficulty not in DIFFICULTIES:
        raise SystemExit(f"--difficulty must be one of {DIFFICULTIES}")
    errors = check_tags(tags, folder)
    if errors:
        raise SystemExit("; ".join(errors))
    existing = [p for p in note_paths(repo) if p.name.split(".", 1)[0] == str(number)]
    if existing:
        raise SystemExit(f"#{number} already has a note: {existing[0].relative_to(repo).as_posix()}")
    note = repo / folder / file_name(number, title)
    text = fill(TEMPLATE, {"number": str(number), "title": title, "slug": slug or slug_of(title),
                           "difficulty": difficulty, "tags": ", ".join(tags)})
    note.parent.mkdir(parents=True, exist_ok=True)
    note.write_text(text, encoding="utf-8", newline="\n")
    tests = tests_file(folder, verify_dir)
    if not tests.exists():
        tests.write_text(f'"""Checks for the notes in {folder}/ added with tools/new_note.py."""\n'
                         "from harness import case  # noqa: F401\n", encoding="utf-8", newline="\n")
    with tests.open("a", encoding="utf-8", newline="\n") as f:
        f.write(STUB.format(number=number))
    return note, tests


def scaffold_sql(number, difficulty, repo=REPO):
    """Create SQL_Problems/<N>.<Title>.md from the SQL template; return its path. SystemExit on bad input."""
    if difficulty not in DIFFICULTIES:
        raise SystemExit(f"--difficulty must be one of {DIFFICULTIES}")
    plan = json.loads((Path(repo) / "tools" / "sql_plan.json").read_text(encoding="utf-8"))
    entry = next((p for s in plan["sections"] for p in s["problems"] if p["number"] == number), None)
    if entry is None:
        raise SystemExit(f"#{number} is not in tools/sql_plan.json: add it to a section first")
    folder = Path(repo) / "SQL_Problems"
    if list(folder.glob(f"{number}.*.md")):
        raise SystemExit(f"#{number} already has a note in SQL_Problems/")
    page = Path(repo) / "Interview_Prep" / "SQL" / entry["theory"]
    theory_title = f"{entry['theory'][:2]}. {page.read_text(encoding='utf-8').split(chr(10), 1)[0].removeprefix('# ')}"
    note = folder / file_name(number, re.sub(r"[^0-9A-Za-z ]+", " ", entry["title"]))
    note.write_text(fill(SQL_TEMPLATE, {"number": str(number), "title": entry["title"], "difficulty": difficulty,
                                        "slug": slug_of(entry["title"]), "theory": entry["theory"],
                                        "theory_title": theory_title}), encoding="utf-8", newline="\n")
    return note


def sql_main(argv):
    p = argparse.ArgumentParser(prog="new_note.py sql", description="Create a SQL_Problems note.")
    p.add_argument("number", type=int)
    p.add_argument("--difficulty", required=True, choices=DIFFICULTIES)
    args = p.parse_args(argv)
    note = scaffold_sql(args.number, args.difficulty)
    print(f"created {note.relative_to(REPO).as_posix()}\nnext: fill it in, then "
          f"`python tools/build_index.py` and `python tools/verify/sql_check.py {args.number}`")
    return 0


def concept_main(argv):
    p = argparse.ArgumentParser(prog="new_note.py concept", description="Create a Stub concept note.")
    p.add_argument("subject", choices=SUBJECTS)
    p.add_argument("nn", type=int, help="two-digit position in the subject (01, 02, ...)")
    p.add_argument("title")
    p.add_argument("--asked", default="both", choices=ASKED_BY)
    args = p.parse_args(argv)
    note = scaffold_concept(args.subject, args.nn, args.title, args.asked)
    print(f"created {note.relative_to(REPO).as_posix()} (Stub) and listed it in the subject README\n"
          "next: write it, set Status to Draft, then `python tools/build_index.py --check`")
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["concept"]:
        return concept_main(argv[1:])
    if argv[:1] == ["sql"]:
        return sql_main(argv[1:])
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("number", type=int)
    p.add_argument("title")
    p.add_argument("--difficulty", required=True, choices=DIFFICULTIES)
    p.add_argument("--folder", required=True, choices=list(taxonomy()["folders"]))
    p.add_argument("--tags", required=True, help="comma-separated slugs from tools/taxonomy.json")
    p.add_argument("--slug", help="LeetCode URL slug (default: from the title)")
    args = p.parse_args(argv)
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    note, tests = scaffold(args.number, args.title, args.difficulty, args.folder, tags, args.slug)
    print(f"created {note.relative_to(REPO).as_posix()} and a check stub in {tests.relative_to(REPO).as_posix()}\n"
          f"next: fill in the note, replace the stub, then `python tools/verify/verify.py {args.number}` "
          "and `python tools/build_index.py`")
    return 0


if __name__ == "__main__":
    sys.exit(main())
