"""Sync accepted LeetCode submissions into the drill: `python tools/review.py sync`.

LeetCode's public GraphQL API lists a user's 20 most recent accepted submissions, without a login. Each new
one becomes an `ok` review of the note with the same slug, recorded exactly as `review.py log N ok` records
it, so the drill's rules apply unchanged: one review per note per day, and two passing reviews in a row
mark a note Solved. An accepted problem with no drill note (an SQL problem, or one the repo lacks) is logged
as a cold solve. review_state.json keeps the username and the newest timestamp already synced, so every
submission counts once. More than 20 accepted submissions between two syncs: the oldest are not seen.

Days are India Standard Time (UTC+5:30, no daylight saving): the author's day, while the nightly GitHub
Action runs on UTC machines.
"""
import json
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

API = "https://leetcode.com/graphql/"
LIMIT = 20  # the most the public API returns
PRACTICE_TZ = timezone(timedelta(hours=5, minutes=30), "IST")
QUERY = ("query recent($username: String!, $limit: Int!) { "
         "recentAcSubmissionList(username: $username, limit: $limit) { id titleSlug timestamp lang } }")
HEADERS = {"Content-Type": "application/json", "Referer": "https://leetcode.com/",
           "User-Agent": "Mozilla/5.0 (compatible; leetcode-dump-sync)"}


def practice_today():
    return datetime.now(PRACTICE_TZ).date()


@dataclass(frozen=True)
class Submission:
    id: str
    slug: str
    timestamp: int
    lang: str = ""

    @property
    def day(self):
        return datetime.fromtimestamp(self.timestamp, PRACTICE_TZ).date()


@dataclass(frozen=True)
class Action:
    kind: str  # "review" (log it), "cold" (no drill note) or "skip"
    sub: Submission
    number: int | None = None
    reason: str = ""


def fetch(username, urlopen=urllib.request.urlopen, sleep=time.sleep, tries=3):
    """The API's JSON answer for `username`'s recent accepted submissions; retries network errors."""
    body = json.dumps({"query": QUERY, "variables": {"username": username, "limit": LIMIT}}).encode()
    request = urllib.request.Request(API, data=body, headers=HEADERS)
    for attempt in range(1, tries + 1):
        try:
            with urlopen(request, timeout=30) as response:
                return json.loads(response.read().decode("utf-8"))
        except (OSError, ValueError) as err:  # URLError and HTTPError are OSErrors; ValueError: not JSON
            if attempt == tries:
                raise SystemExit(f"LeetCode API failed {tries} times, last with: {err}")
            sleep(10 * attempt)
    raise AssertionError("unreachable")


def parse(payload):
    """The submissions in an API answer, oldest first; SystemExit on an API error or an unknown user."""
    if payload.get("errors"):
        raise SystemExit("LeetCode API error: " + "; ".join(str(e.get("message", e)) for e in payload["errors"]))
    rows = (payload.get("data") or {}).get("recentAcSubmissionList")
    if rows is None:
        raise SystemExit("LeetCode API answered without a submission list: is the username right?")
    subs = [Submission(str(r["id"]), r["titleSlug"], int(r["timestamp"]), r.get("lang") or "") for r in rows]
    return sorted(subs, key=lambda s: (s.timestamp, s.id))


def plan(subs, numbers, entries, last, cold=()):
    """What to do with each submission newer than timestamp `last`.

    `numbers` maps a slug to its drill note's number, `entries` is the state's notes and `cold` its cold
    solves. A note gets at most one review per day, and none dated before its latest review (the drill's
    history stays in date order even if a sync runs late).
    """
    actions, days = [], {}
    cold_seen = {(c["problem"], c["date"]) for c in cold}
    for sub in subs:
        if sub.timestamp <= last:
            continue
        day, number = sub.day.isoformat(), numbers.get(sub.slug)
        if number is None:
            if (sub.slug, day) in cold_seen:
                actions.append(Action("skip", sub, reason="cold solve already logged that day"))
            else:
                cold_seen.add((sub.slug, day))
                actions.append(Action("cold", sub))
            continue
        if number not in days:
            entry = entries.get(str(number))
            days[number] = {h["date"] for h in entry["history"]} if entry else set()
        seen = days[number]
        if day in seen:
            actions.append(Action("skip", sub, number, "already logged that day"))
        elif seen and day < max(seen):
            actions.append(Action("skip", sub, number, f"older than its last review ({max(seen)})"))
        else:
            seen.add(day)
            actions.append(Action("review", sub, number))
    return actions


def run(state, notes, payload, log):
    """Apply an API answer to `state` and return the plan. `log(number, day, text)` records one review the
    way `review.py log` does (status line, My Attempts line, state); cold solves and the watermark are
    written here."""
    subs = parse(payload)
    sync = state["leetcode"]
    last = sync.get("last_submission", 0)
    actions = plan(subs, {n.slug: n.number for n in notes}, state["notes"], last, state["cold"])
    for action in actions:
        sub = action.sub
        if action.kind == "review":
            log(action.number, sub.day, "accepted on LeetCode" + (f" ({sub.lang})" if sub.lang else ""))
        elif action.kind == "cold":
            state["cold"].append({"date": sub.day.isoformat(), "problem": sub.slug, "result": "pass",
                                  "source": "leetcode"})
    if subs:
        sync["last_submission"] = max(last, subs[-1].timestamp)
    return actions


def report(actions, titles, user):
    """Markdown summary for the terminal, the commit message and the Action's job summary."""
    if not actions:
        return f"LeetCode sync for {user}: nothing new."
    lines = [f"LeetCode sync for {user}: {len(actions)} new accepted submission(s).", ""]
    for action in actions:
        sub = action.sub
        name = f"LC {action.number} {titles.get(action.number, sub.slug)}" if action.number else sub.slug
        what = {"review": "review logged", "cold": "no drill note, logged as a cold solve"}.get(action.kind,
                                                                                               action.reason)
        lines.append(f"- {sub.day.isoformat()} {name}" + (f" ({sub.lang})" if sub.lang else "") + f": {what}")
    return "\n".join(lines)
