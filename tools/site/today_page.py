"""The site's Today page: the drill's picks for the day, the same list `python tools/review.py today` prints.

build_site.py writes it into site_src/ when it stages the site; it is never committed. The nightly LeetCode
sync workflow rebuilds the site, so the page follows the calendar (India Standard Time, like the sync). It
shows titles, difficulty and LeetCode links only, never a note's folder: naming the pattern is part of the
exercise. PRACTICE_STATE may name a second state file, the open sync pull request's copy, which already
holds the newest submissions; a note takes that copy only when its history extends this one's.
"""
import os
import random
import sys
from datetime import timedelta
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from drill.leetcode import practice_today  # noqa: E402
from drill.picks import CORE_SHEET, DEFAULT_PICKS, learning_order, pick  # noqa: E402
from drill.schedule import logged_on  # noqa: E402
from drill.state import STATE_FILE, load_state  # noqa: E402
from notebook.render import plural  # noqa: E402

PAGE = "today.md"
WEEK = 7
PREMIUM = "> LeetCode Premium"  # notes of Premium problems carry this line (CLAUDE.md, note format)


def progress(path=STATE_FILE, pending=None):
    """The drill state, with the notes of the `pending` state file merged in when it exists."""
    state = load_state(Path(path))
    if pending and Path(pending).exists():
        other = load_state(Path(pending))
        for key, entry in other["notes"].items():
            mine = state["notes"].get(key)
            if mine is None or (len(entry["history"]) > len(mine["history"])
                                and entry["history"][:len(mine["history"])] == mine["history"]):
                state["notes"][key] = entry
        state["leetcode"] = {**state["leetcode"], **other["leetcode"]}
    return state


def why(note, entry, day):
    if logged_on(entry, day):
        reason = "done today"
    elif entry:
        reason = f"review, due {entry['due']}"
    else:
        reason = "re-check: marked solved before the drill existed" if note.status == "solved" else "new"
    if note.path.exists() and PREMIUM in note.path.read_text(encoding="utf-8"):
        reason += f"; Premium, so the sync cannot see it: solve the free copy, then `review.py log {note.number} ok`"
    return reason


def render(notes, state, day):
    entries = state["notes"]
    core = learning_order(notes)
    picks = pick(notes, entries, day, DEFAULT_PICKS, random.Random(day.toordinal()), core)  # as review.py today
    user = state["leetcode"].get("user")
    lines = ["---", 'description: "The LeetCode problems to practise today, picked by a spaced-repetition drill."', "---", "",
             "# Today", "",
             f"Practice for **{day:%A %d %B %Y}**: the problems `python tools/review.py today` gives for this day. "
             "Solve each one on LeetCode without opening its note."]
    if user:
        lines[-1] += (f" Accepted submissions on [LeetCode](https://leetcode.com/u/{user}/) are logged every night "
                      "at midnight (India time), so the list moves on by itself.")
    lines.append("")
    if picks:
        lines += ["| # | Problem | Difficulty | Why it is here |", "|---|---|---|---|"]
        lines += [f"| {n.number} | [{n.title}](https://leetcode.com/problems/{n.slug}/) | {n.difficulty} | "
                  f"{why(n, entries.get(str(n.number)), day)} |" for n in picks]
    else:
        lines.append("Nothing is due and nothing is new.")
    end = (day + timedelta(days=WEEK)).isoformat()
    upcoming = sum(1 for e in entries.values() if day.isoformat() < e["due"] <= end)
    reviews = sum(len(e["history"]) for e in entries.values())
    if core:
        logs = [entries.get(str(n.number), {}).get("history", []) for n in core]
        done = sum(any(review["grade"] != "fail" for review in log) for log in logs)
        lines += ["", f"**{CORE_SHEET}:** {done} of {len(core)} solved with a logged review. New problems come from it "
                  "first, topic by topic and easiest first."]
    lines += ["", f"**Next {WEEK} days:** {plural(upcoming, 'review')} due. **Logged so far:** "
              f"{plural(reviews, 'review')} of {plural(len(entries), 'note')}."]
    return "\n".join(lines) + "\n"


def write(out, pending=None):
    """Write the page into the staged site directory `out`."""
    from notebook.model import load_notes
    notes, _ = load_notes()
    state = progress(STATE_FILE, pending if pending is not None else os.environ.get("PRACTICE_STATE"))
    path = Path(out) / PAGE
    path.write_text(render(notes, state, practice_today()), encoding="utf-8", newline="\n")
    return path
