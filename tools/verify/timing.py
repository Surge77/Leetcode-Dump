"""The timed run at a problem's maximum constraints, shared by the checks in tests_*.py."""
import os
import time

from harness import NO_MAX_RUN, SHOWN


def timed_call(fn, limit):
    """Run fn once at max constraints; print the time, enforce `limit` only with VERIFY_TIMING=1."""
    if NO_MAX_RUN & SHOWN.keys():
        return
    t = time.perf_counter()
    fn()
    dt = time.perf_counter() - t
    print(f"    max-constraint run: {dt:.2f}s")
    if os.environ.get("VERIFY_TIMING") == "1" and not SHOWN:  # the limit belongs to the optimized solution
        assert dt < limit, dt
