"""The site's Today page (tools/site/today_page.py) and its place in the nav.

    python -m unittest discover -s tools/tests
"""
import json
import random
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "tools" / "site"))

import nav  # noqa: E402
import today_page  # noqa: E402
from build_index import Note  # noqa: E402
from drill import picks, schedule as sched, state as st  # noqa: E402

D1, D2 = date(2026, 12, 15), date(2026, 12, 16)


class TodayPageTest(unittest.TestCase):
    def setUp(self):
        self.notes = [Note(REPO / "DP" / f"{n}.X.md", n, f"P{n}", "Medium", "review", ("dp-1d",), f"p-{n}")
                      for n in range(1, 8)]

    def test_lists_the_terminal_picks_with_links_and_no_folder(self):
        state = st.empty()
        state["notes"]["3"] = sched.schedule(None, "ok", date(2026, 12, 14))
        state["leetcode"] = {"user": "me"}
        with mock.patch.object(today_page, "learning_order", return_value=self.notes[4:6]):
            page = today_page.render(self.notes, state, D1)
        expected = picks.pick(self.notes, state["notes"], D1, picks.DEFAULT_PICKS, random.Random(D1.toordinal()),
                              self.notes[4:6])
        self.assertEqual(len(expected), 3)
        for note in expected:
            self.assertIn(f"| {note.number} | [P{note.number}](https://leetcode.com/problems/p-{note.number}/) |",
                          page)
        self.assertIn("| 3 | [P3](https://leetcode.com/problems/p-3/) | Medium | review, due 2026-12-15 |", page)
        self.assertIn("Tuesday 15 December 2026", page)
        self.assertIn("https://leetcode.com/u/me/", page)
        self.assertNotIn("DP", page, "the folder names the pattern")
        self.assertIn("**NeetCode 150:** 0 of 2 solved with a logged review.", page)

    def test_core_progress_counts_what_the_reviews_leave_solved(self):
        def after(*grades):
            entry = None
            for k, grade in enumerate(grades):
                entry = sched.schedule(entry, grade, date(2026, 12, 1 + k))
            return entry

        state = st.empty()
        state["notes"] = {"1": after("ok"), "2": after("ok", "ok"), "3": after("ok", "ok", "fail"),
                          "4": sched.schedule(None, "ok", D1, solved_before=True)}
        with mock.patch.object(today_page, "learning_order", return_value=self.notes[:5]):
            self.assertIn("**NeetCode 150:** 2 of 5 solved", today_page.render(self.notes, state, D1))

    def test_premium_problems_say_how_to_log_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "253.Meeting_Rooms_II.md"
            path.write_text("# 253. Meeting Rooms II\n\n> LeetCode Premium: practise the free copy.\n", encoding="utf-8")
            premium = Note(path, 253, "Meeting Rooms II", "Medium", "review", (), "meeting-rooms-ii")
            self.assertEqual(today_page.why(premium, None, D1), "new; Premium, so the sync cannot see it: solve the "
                             "free copy, then `review.py log 253 ok`")
            self.assertEqual(today_page.why(self.notes[0], None, D1), "new", "a note file that is not there: no flag")

    def test_the_pending_sync_state_wins_when_it_has_more_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            main, pending = Path(tmp) / "main.json", Path(tmp) / "pending.json"
            base = st.empty()
            base["notes"]["1"] = sched.schedule(None, "ok", D1)
            st.save_state(base, main)
            newer = json.loads(json.dumps(base))
            newer["notes"]["1"] = sched.schedule(base["notes"]["1"], "ok", D2)
            newer["notes"]["2"] = sched.schedule(None, "fail", D2)
            newer["leetcode"] = {"user": "me", "last_submission": 9}
            st.save_state(newer, pending)
            merged = today_page.progress(main, pending)
            self.assertEqual(merged["notes"], newer["notes"])
            self.assertEqual(today_page.progress(main, Path(tmp) / "missing.json")["notes"], base["notes"])

    def test_a_divergent_pending_history_never_hides_a_newer_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            main, pending = Path(tmp) / "main.json", Path(tmp) / "pending.json"
            shared = sched.schedule(None, "ok", D1)
            here, there = st.empty(), st.empty()
            here["notes"]["1"] = sched.schedule(shared, "fail", date(2026, 12, 18))
            there["notes"]["1"] = sched.schedule(sched.schedule(shared, "ok", D2), "ok", date(2026, 12, 17))
            st.save_state(here, main)
            st.save_state(there, pending)
            self.assertEqual(today_page.progress(main, pending)["notes"]["1"], here["notes"]["1"])

    def test_the_today_page_comes_right_after_the_home_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            for name in ("index.md", "today.md", "SHEETS.md"):  # not INDEX.md: Windows folds case
                (out / name).write_text("# x\n", encoding="utf-8")
            self.assertEqual(nav.build_nav(out, REPO)[:3], ["index.md", "today.md", "SHEETS.md"])



if __name__ == "__main__":
    unittest.main()
