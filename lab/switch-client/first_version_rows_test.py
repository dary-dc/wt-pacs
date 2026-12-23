#!/usr/bin/env python3
"""first_version_rows.py's claims on hand-made runs. Run: python3 lab/switch-client/first_version_rows_test.py"""

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import first_version_rows as fr  # noqa: E402

failed = False
S = 1_000_000_000
CLOCK = 1000 * S  # the client's start on CLOCK_MONOTONIC


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def one(cell, arm, steps, rows):
    """A run of `cell` from its switch steps (seconds from the client's start) and its rows (seconds, event, frame,
    bytes, note)."""
    with tempfile.TemporaryDirectory() as tmp:
        run = Path(tmp)
        lines = [f"{CLOCK}\t{CLOCK}\tstart {cell} {arm} phi_ms=0\n"]
        lines += [f"{CLOCK + int(t * S)}\t{CLOCK + int(t * S)}\t{name}\n" for t, name in steps]
        (run / "switch.tsv").write_text("".join(lines))
        body = [(0, "clock", "-", "-", f"monotonic_ns={CLOCK}")] + [(int(t * 1e6), e, f, b, n) for t, e, f, b, n in rows]
        (run / "rows.tsv").write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join(
            "\t".join(map(str, r)) + "\n" for r in body))
        return fr.one(run, cell, arm, 0)


# W-read, reconnect: frame 4 asked at 3.75 s, Wi-Fi lost at 4.5 s (phi 0.75 s), the new path at 4.7 s, the OS's word
# at 4.74 s, the new connection at 4.83 s; frame 5, due 5.62 s, whole at 5.75 s: late by 0.13 s.
w = one("W-read", "reconnect", [(4.5, "wifi_lost"), (4.7, "new_path"), (12, "end")], [
    (3.75, "ask", 4, "-", "conn=0"), (4.687, "due", 4, "-", "-"), (4.07, "last_byte", 4, fr.FRAME, "-"),
    (4.5, "change", "-", "-", "os no route: unreachable"),
    (4.74, "change", "-", "-", "os src=10.1.0.2->10.2.0.2"), (4.74, "in_flight", "-", "-", "5:303620"),
    (4.83, "handshake", "-", "-", "conn=1 1rtt"),
    (4.687, "ask", 5, "-", "conn=0"), (5.624, "due", 5, "-", "-"), (5.754, "last_byte", 5, fr.FRAME, "-"),
    (12, "end", "-", "-", "done twice=0"),
])
check(abs(w["phi_s"] - 0.75) < 1e-6, "phi is the switch less frame 4's ask")
check(abs(w["d_rt_s"] - 0.04) < 1e-6, "D_rt counts from the new path to the first change that names a source")
check(abs(w["ready_s"] - 0.33) < 1e-6, "a reconnect is ready at its new connection's handshake, from the switch")
check(w["late_n"] == 1 and abs(w["late_s"] - 0.13) < 1e-6, "a frame whole after its due time is late by the gap")
check(abs(w["dx_s"] - 303620 * 8 / 20e6) < 1e-9, "the bytes in flight at the change are what a reconnect asks again")
check(w["end"] == "done", "a run whose every due frame is whole ends done")

# B-jump, move: the jump at 3.3 s to frame 32, half of it at 3.6 s, Wi-Fi back at 3.6 s, frame 32 whole at 3.75 s.
b = one("B-jump", "move", [(3.6, "new_path"), (5.6, "old_path_ends"), (9, "end")], [
    (3.3, "jump", 32, "-", "from=3"), (3.3, "due", 32, "-", "-"), (3.3, "ask", 32, "-", "conn=0"),
    (3.6, "half", 32, fr.FRAME // 2 + 4, "-"), (3.65, "change", "-", "-", "os src=10.2.0.2->10.1.0.2"),
    (3.66, "move", "-", "-", "socket=1"), (3.75, "last_byte", 32, fr.FRAME, "-"),
    (3.3 + 0.937 * 2, "due", 33, "-", "-"), (4.6, "last_byte", 33, fr.FRAME, "-"), (9, "end", "-", "-", "done"),
])
check(abs(b["jump_wait_s"] - 0.45) < 1e-6, "a jump's wait is its frame's last byte less the jump")
check(b["late_n"] == 0, "the jumped-to frame is read as the wait, not as a late frame")
check(abs(b["half_f"] - 0.5) < 0.01, "the part of the jumped-to frame received at the switch is logged")
check(abs(b["ready_s"] - 0.06) < 1e-6, "a move is ready at its move row")

m = one("W-read", "move", [(4.5, "wifi_lost"), (4.7, "new_path")], [
    (3.75, "ask", 4, "-", "conn=0"), (5.624, "due", 5, "-", "-"), (30, "end", "-", "-", "timeout"),
])
check(m["end"] == "timeout", "a run that timed out is a miss by its end row")
n = one("W-read", "move", [(4.5, "wifi_lost"), (4.7, "new_path")], [
    (3.75, "ask", 4, "-", "conn=0"), (5.624, "due", 5, "-", "-"), (9, "end", "-", "-", "done"),
])
check(n["end"] == "frame-never-whole", "a due frame never whole is a miss even if the run ended done")
check(one("W-read", "move", [], [(9, "end", "-", "-", "done")])["end"] == "no-switch", "a run with no switch is a miss")

sys.exit(1 if failed else 0)
