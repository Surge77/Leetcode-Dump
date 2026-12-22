"""Which notes to practise today, and narrowing the pool to a sheet or a topic.

By default new problems come from the core list (CORE_SHEET), topic by topic and easiest first, and the rest of the
repo follows once it is done. One slot a day stays free for a new core problem: with three problems a day, due
reviews alone would fill the list within a few weeks and the core would take until autumn 2027.
"""
import json
from datetime import date
from pathlib import Path

from drill.schedule import logged_on

REPO = Path(__file__).resolve().parents[2]
SHEETS_FILE = REPO / "tools" / "sheets.json"
DEFAULT_PICKS = 3  # problems a day (review.py today, the site's Today page)
CORE_SHEET = "NeetCode 150"  # what `today` and `plan` work through unless told otherwise
DIFFICULTY_ORDER = {"Easy": 0, "Medium": 1, "Hard": 2}
EXAM_WEIGHT = 3  # new problems from exam-heavy topics are drawn this many times as often
EXAM_FOLDERS = ("DP", "Graph", "Math", "Range_Queries", "Prefix_Sum", "Binary_Search", "Greedy", "Intervals")
EXAM_TAGS = {"binary-lifting", "meet-in-the-middle", "string-matching", "rolling-hash", "game-theory", "union-find",
             "segment-tree", "fenwick-tree", "number-theory", "combinatorics", "modular-arithmetic", "dp-tree",
             "dp-bitmask", "dp-digit", "matrix-exponentiation", "binary-search-on-answer", "difference-array"}


def folder_of(note):
    return note.path.relative_to(REPO).parts[0]


def weight(note):
    exam = folder_of(note).startswith(EXAM_FOLDERS) or bool(EXAM_TAGS & set(getattr(note, "tags", ())))
    return EXAM_WEIGHT if exam else 1


def sheet_topics(name, sheets_file=SHEETS_FILE):
    """[[problem numbers], ...], one list per topic of the sheet whose name contains `name` (case-insensitive)."""
    sheets = json.loads(Path(sheets_file).read_text(encoding="utf-8"))
    hits = [s for s in sheets if name.lower() in s.lower()]
    if len(hits) != 1:
        raise SystemExit(f"--sheet {name!r} matches {hits or 'no sheet'}; sheets: {', '.join(sheets)}")
    return [topic["problems"] for topic in sheets[hits[0]]["topics"]]


def sheet_numbers(name, sheets_file=SHEETS_FILE):
    return {num for problems in sheet_topics(name, sheets_file) for num in problems}


def learning_order(notes, sheet=CORE_SHEET, sheets_file=SHEETS_FILE):
    """The sheet's notes topic by topic in its own order, easiest first inside a topic, each note once."""
    by_number = {n.number: n for n in notes}
    ordered = {}
    for problems in sheet_topics(sheet, sheets_file):
        here = [by_number[num] for num in problems if num in by_number]
        ordered.update((n.number, n) for n in sorted(here, key=lambda n: DIFFICULTY_ORDER[n.difficulty])
                       if n.number not in ordered)
    return list(ordered.values())


def scope(notes, sheet=None, topic=None, sheets_file=SHEETS_FILE, company=None, company_slugs=None):
    """Notes in the chosen sheet, whose folder or a tag contains `topic`, and/or asked at `company`."""
    if sheet:
        wanted = sheet_numbers(sheet, sheets_file)
        notes = [n for n in notes if n.number in wanted]
    if topic:
        t = topic.lower()
        notes = [n for n in notes if t in folder_of(n).lower() or any(t in tag for tag in getattr(n, "tags", ()))]
        if not notes:
            raise SystemExit(f"--topic {topic!r} matches no folder or tag")
    if company:
        if company_slugs is None:
            from notebook.pages import company_slugs as lookup  # local: only --company needs tools/companies.json
            company_slugs = lookup(company)
        notes = [n for n in notes if getattr(n, "slug", "") in company_slugs]
    return notes


def morning(entry, today):
    """(last review, due date) of an entry as they stood at the START of `today`, whatever was logged since."""
    iso, history = today.isoformat(), entry["history"]
    if logged_on(entry, today):
        return history[-2]["date"] if len(history) > 1 else iso, history[-1].get("due", iso)
    return history[-1]["date"] if history else entry["due"], entry["due"]


def urgency(entry, today):
    """How overdue a review is relative to the gap before it: a day late on a 1-day gap beats a day late on 35."""
    last, due = (date.fromisoformat(d) for d in morning(entry, today))
    return ((today - due).days + 1) / max(1, (due - last).days)


def pick(notes, entries, today, count, rng, order=()):
    """Due reviews first (most urgent first), then never-reviewed notes: those in `order` as they come, then the
    rest drawn by topic weight. While `order` has a note left, one of the `count` slots is kept for it.

    Never-reviewed Solved notes are drawn too: they were marked solved before the drill existed, so they
    have never been checked. Every pool is rebuilt as it stood at the START of `today`, so logging
    a review does not reshuffle the rest of the day's list.
    """
    iso = today.isoformat()

    def entry(n):
        return entries.get(str(n.number))

    def first_logged_today(e):
        return bool(e) and bool(e["history"]) and e["history"][0]["date"] == iso

    def due_this_morning(e):
        return bool(e) and not first_logged_today(e) and (e["due"] <= iso or logged_on(e, today))

    due = sorted((n for n in notes if due_this_morning(entry(n))),
                 key=lambda n: (-urgency(entry(n), today), n.number))
    fresh = {n.number: n for n in notes if entry(n) is None or first_logged_today(entry(n))}
    queue = [fresh.pop(n.number) for n in order if n.number in fresh]
    picks = due[:count - 1 if queue and count > 1 else count]
    picks += queue[:count - len(picks)]
    pool = list(fresh.values())
    while len(picks) < count and pool:
        chosen = rng.choices(pool, weights=[weight(n) for n in pool])[0]
        pool.remove(chosen)
        picks.append(chosen)
    return picks
