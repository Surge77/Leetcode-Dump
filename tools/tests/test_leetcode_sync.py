"""LeetCode sync (drill/leetcode.py, review.py sync), its state settings and the README practice row.

    python -m unittest discover -s tools/tests
"""
import argparse
import json
import sys
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))

import review  # noqa: E402
from build_index import Note  # noqa: E402
from drill import leetcode as lc, schedule as sched, state as st  # noqa: E402
from notebook import render  # noqa: E402

NOTE_TEXT = ("# 1. Two Sum\n\n**Link:** [LeetCode 1](https://leetcode.com/problems/two-sum/)\n\n"
             "**Status:** Needs review\n\n## My Attempts\n\n*One line per attempt, e.g. ...*\n")


def ts(day, hour=10):
    """Epoch seconds of `hour`:00 India time on `day`."""
    return int(datetime(day.year, day.month, day.day, hour, tzinfo=lc.PRACTICE_TZ).timestamp())


def answer(*rows):
    """An API answer listing (id, slug, day, lang) newest first, as LeetCode sends them."""
    subs = [{"id": i, "titleSlug": slug, "timestamp": str(ts(day)), "lang": lang} for i, slug, day, lang in rows]
    return {"data": {"recentAcSubmissionList": sorted(subs, key=lambda s: -int(s["timestamp"]))}}


D1, D2 = date(2026, 12, 15), date(2026, 12, 16)


class ParseTest(unittest.TestCase):
    def test_oldest_first_with_india_dates(self):
        subs = lc.parse(answer(("2", "two-sum", D2, "python3"), ("1", "two-sum", D1, "")))
        self.assertEqual([(s.id, s.day, s.lang) for s in subs], [("1", D1, ""), ("2", D2, "python3")])
        late = lc.Submission("3", "x", int(datetime(2026, 12, 15, 20, 0, tzinfo=timezone.utc).timestamp()))
        self.assertEqual(late.day, D2, "20:00 UTC is already 01:30 the next day in India")

    def test_api_errors_and_unknown_users_stop_the_sync(self):
        for payload in ({"errors": [{"message": "That user does not exist."}]},
                        {"data": {"recentAcSubmissionList": None}}, {}):
            with self.assertRaises(SystemExit):
                lc.parse(payload)


class PlanTest(unittest.TestCase):
    def kinds(self, subs, entries=None, last=0, cold=()):
        return [(a.kind, a.sub.id) for a in lc.plan(lc.parse(subs), {"two-sum": 1}, entries or {}, last, cold)]

    def test_reviews_cold_solves_and_the_watermark(self):
        payload = answer(("1", "two-sum", D1, ""), ("2", "big-countries", D1, ""), ("3", "two-sum", D2, ""))
        self.assertEqual(self.kinds(payload), [("review", "1"), ("cold", "2"), ("review", "3")])
        self.assertEqual(self.kinds(payload, last=ts(D1)), [("review", "3")], "older submissions were synced")

    def test_one_review_per_note_per_day_and_no_backdating(self):
        same_day = answer(("1", "two-sum", D1, ""), ("2", "two-sum", D1, ""))
        self.assertEqual(self.kinds(same_day), [("review", "1"), ("skip", "2")])
        logged = {"1": sched.schedule(None, "ok", D2)}
        self.assertEqual(self.kinds(answer(("1", "two-sum", D2, "")), logged), [("skip", "1")], "logged by hand")
        self.assertEqual(self.kinds(answer(("1", "two-sum", D1, "")), logged), [("skip", "1")], "before D2's review")
        cold = [{"date": D1.isoformat(), "problem": "big-countries", "result": "pass"}]
        self.assertEqual(self.kinds(answer(("9", "big-countries", D1, "")), cold=cold), [("skip", "9")])


class RunTest(unittest.TestCase):
    def test_run_logs_reviews_records_cold_solves_and_is_idempotent(self):
        notes = [Note(REPO / "Arrays" / "1.X.md", 1, "Two Sum", "Easy", "review", (), "two-sum")]
        state, logged = st.empty(), []
        payload = answer(("1", "two-sum", D1, "python3"), ("2", "big-countries", D2, "mysql"))
        actions = lc.run(state, notes, payload, lambda *call: logged.append(call))
        self.assertEqual(logged, [(1, D1, "accepted on LeetCode (python3)")])
        self.assertEqual(state["cold"], [{"date": "2026-12-16", "problem": "big-countries", "result": "pass",
                                          "source": "leetcode"}])
        self.assertEqual(state["leetcode"]["last_submission"], ts(D2))
        text = lc.report(actions, {1: "Two Sum"}, "me")
        self.assertIn("- 2026-12-15 LC 1 Two Sum (python3): review logged", text)
        self.assertNotIn("#", text, "'#1' would link issue 1 in a GitHub commit or PR")
        self.assertEqual(lc.run(state, notes, payload, lambda *call: logged.append(call)), [])
        self.assertEqual(len(logged), 1)
        self.assertEqual(lc.report([], {}, "me"), "LeetCode sync for me: nothing new.")


class FetchTest(unittest.TestCase):
    def test_posts_the_query_and_retries_network_errors(self):
        calls = []

        class Response:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def read(self):
                return b'{"data": {"recentAcSubmissionList": []}}'

        def urlopen(request, timeout):
            calls.append(json.loads(request.data))
            if len(calls) == 1:
                raise OSError("connection reset")
            return Response()

        self.assertEqual(lc.fetch("me", urlopen=urlopen, sleep=lambda s: None),
                         {"data": {"recentAcSubmissionList": []}})
        self.assertEqual(calls[1]["variables"], {"username": "me", "limit": lc.LIMIT})

        def down(request, timeout):
            raise OSError("down")

        with self.assertRaises(SystemExit):
            lc.fetch("me", urlopen=down, sleep=lambda s: None)


class SyncCommandTest(unittest.TestCase):
    def test_two_accepted_days_mark_the_note_solved(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, saved = Path(tmp) / "1.Two_Sum.md", Path(tmp) / "state.json"
            path.write_text(NOTE_TEXT, encoding="utf-8")
            notes = [Note(path, 1, "Two Sum", "Easy", "review", (), "two-sum")]
            source = Path(tmp) / "answer.json"
            source.write_text(json.dumps(answer(("1", "two-sum", D1, "python3"), ("2", "two-sum", D2, ""))))
            args = argparse.Namespace(user="me", from_json=str(source), report=str(Path(tmp) / "report.md"))
            state = st.empty()
            with mock.patch.object(review, "save_state", lambda s: st.save_state(s, saved)), \
                    mock.patch.object(review, "write_index", lambda: 2), mock.patch("builtins.print"):
                review.cmd_sync(notes, state, args)
            text = path.read_text(encoding="utf-8")
            self.assertIn("**Status:** Solved", text)
            self.assertIn("- 2026-12-15 · ok · accepted on LeetCode (python3)\n- 2026-12-16 · ok · accepted on "
                          "LeetCode\n", text)
            self.assertNotIn("*One line per attempt", text)
            entry = st.load_state(saved)["notes"]["1"]
            self.assertEqual([h["source"] for h in entry["history"]], ["leetcode", "leetcode"])
            self.assertEqual(st.load_state(saved)["leetcode"], {"user": "me", "last_submission": ts(D2)})
            self.assertIn("LC 1 Two Sum", (Path(tmp) / "report.md").read_text(encoding="utf-8"))

    def test_another_user_starts_without_the_old_watermark(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "answer.json"
            source.write_text(json.dumps(answer(("7", "big-countries", D1, "mysql"))))
            state = st.empty()
            state["leetcode"] = {"user": "old", "last_submission": ts(D2)}
            args = argparse.Namespace(user="new", from_json=str(source), report=None)
            with mock.patch.object(review, "save_state", lambda s: None), \
                    mock.patch.object(review, "write_index", lambda: 0), mock.patch("builtins.print"):
                review.cmd_sync([], state, args)
            self.assertEqual(state["leetcode"], {"user": "new", "last_submission": ts(D1)})
            self.assertEqual([c["problem"] for c in state["cold"]], ["big-countries"])

    def test_without_a_user_it_says_how_to_set_one(self):
        args = argparse.Namespace(user=None, from_json=None, report=None)
        with self.assertRaises(SystemExit) as raised:
            review.cmd_sync([], st.empty(), args)
        self.assertIn("--user", str(raised.exception))


class StateAndReadmeTest(unittest.TestCase):
    def test_sync_settings_survive_a_save_and_a_review_keeps_its_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            state = st.empty()
            state["leetcode"] = {"user": "me", "last_submission": 5}
            state["notes"]["1"] = sched.schedule(None, "ok", D1, source="leetcode")
            st.save_state(state, path)
            self.assertEqual(st.load_state(path), state)
            self.assertIn('\n "leetcode": {"user": "me", "last_submission": 5},\n', path.read_text(encoding="utf-8"))
            self.assertEqual(state["notes"]["1"]["history"], [{"date": "2026-12-15", "grade": "ok",
                                                               "source": "leetcode"}])
            self.assertEqual(render.practice_summary(path), "1 review of 1 note (1 from LeetCode), the latest on "
                             "2026-12-15; accepted submissions on [LeetCode](https://leetcode.com/u/me/) are "
                             "logged nightly")
            self.assertEqual(render.practice_summary(Path(tmp) / "none.json"), "no reviews logged yet")


if __name__ == "__main__":
    unittest.main()
