"""Run race_run.py on every note in worker processes, for build_site.py.

Each worker takes one note at a time and sends back every part race_run.race_note yields as it comes. A note
still running after NOTE_SECONDS (a solution stuck inside C code, where a step limit cannot stop it) has its
worker killed and replaced; the parts it sent are kept. On Linux a worker may use at most WORKER_MEMORY bytes, so
a brute force building every permutation inside a built-in fails with MemoryError at once instead of filling the
machine's memory (which stalled the CI runner). After TOTAL_SECONDS every note still waiting is skipped, so the
site build can never hang here.
"""
import json
import multiprocessing
import os
import sys
import time
from multiprocessing.connection import wait

import race_run

NOTE_SECONDS = 10.0
TOTAL_SECONDS = 600.0
WORKER_MEMORY = 1_500_000_000


def limit_memory():
    if sys.platform == "win32":  # no resource module
        return
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (WORKER_MEMORY, WORKER_MEMORY))


def serve(conn):
    """Worker loop: receive (key, path, entry), send (key, part) for each part, then (key, None)."""
    limit_memory()
    while True:
        task = conn.recv()
        if task is None:
            return
        key, path, entry = task
        for part in race_run.race_note(path, entry, seed=int(key) if key.isdigit() else 0):
            conn.send((key, part))
        conn.send((key, None))


class Worker:
    def __init__(self, ctx):
        self.conn, child = ctx.Pipe()
        self.proc = ctx.Process(target=serve, args=(child,), daemon=True)
        self.proc.start()
        child.close()
        self.key, self.since = None, 0.0

    def give(self, task):
        self.key, self.since = task[0], time.monotonic()
        self.conn.send(task)


def run_all(tasks, jobs=None, note_seconds=NOTE_SECONDS, total_seconds=TOTAL_SECONDS):
    """{key: race} for [(key, note path, example entry)], run in `jobs` worker processes."""
    ctx = multiprocessing.get_context("spawn")
    pending, results = list(tasks), {}
    jobs = jobs or max(1, (os.cpu_count() or 2) // 2)  # one per core, not per hyperthread: steadier timings
    workers = [Worker(ctx) for _ in range(min(len(pending), jobs))]
    deadline = time.monotonic() + total_seconds
    while (pending or any(w.key for w in workers)) and time.monotonic() < deadline:
        for w in workers:
            if w.key is None and pending:
                w.give(pending.pop(0))
        busy = {id(w.conn): w for w in workers if w.key}
        for ready in wait([w.conn for w in busy.values()], timeout=0.2):
            w = busy[id(ready)]
            try:
                key, part = w.conn.recv()
            except (EOFError, OSError):  # the worker died: keep what it sent
                key, part = w.key, None
                workers[workers.index(w)] = w = Worker(ctx)
            if part is None:
                w.key = None
            else:
                results.setdefault(key, {}).update(part)
        for k, w in enumerate(workers):
            if w.key and time.monotonic() - w.since > note_seconds:
                w.proc.kill()
                workers[k] = Worker(ctx)
    for w in workers:
        if w.key:  # still busy at the deadline
            w.proc.kill()
            continue
        try:
            w.conn.send(None)
        except OSError:  # it died after its last note
            pass
        w.proc.join(timeout=5)
    return results


def all_races(repo, jobs=None):
    """{note path relative to `repo`: race} for every LeetCode note whose two solutions run on its input."""
    from notebook.model import load_notes
    examples = json.loads((race_run.VERIFY / "official_examples.json").read_text(encoding="utf-8"))
    notes, _ = load_notes()
    tasks = [(str(n.number), str(n.path), examples.get(str(n.number))) for n in notes]
    paths = {str(n.number): n.path.relative_to(repo) for n in notes}
    out = {paths[k]: v for k, v in run_all(tasks, jobs).items() if "same" in v}
    for race in out.values():
        if "points" in race and not (race_run.telling(race["points"]) and race_run.consistent(race["points"])):
            del race["points"]  # cut short by NOTE_SECONDS before it could tell, or misleading
            race.pop("mode", None)
    return out
