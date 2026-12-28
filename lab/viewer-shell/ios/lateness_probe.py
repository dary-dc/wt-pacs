"""Sleeps 50 ms in a loop and logs each wake's lateness: docs/app/evidence/scheme-check-stops-short.md §The runner's stalls."""
import sys, time

PERIOD = 0.05

with open(sys.argv[1], "w", buffering=1) as out:
    while True:
        due = time.monotonic() + PERIOD
        time.sleep(PERIOD)
        # unix ms of the wake, then ms past its due time
        out.write(f"{time.time_ns() // 1_000_000} {(time.monotonic() - due) * 1000:.1f}\n")
