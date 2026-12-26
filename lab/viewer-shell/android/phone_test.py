#!/usr/bin/env python3
"""phone.py's reading of a visit from made-up rows, no device: a step from its first and its last present, a part left
out for its void visits or its missing ones, the verdict given only where both readings agree and against the refresh
read in the swipe, the swipe's period read between two moves, the kit refused on any file's digest, the nearest-rank p90.
Run: python3 lab/viewer-shell/android/phone_test.py"""

import hashlib
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone  # noqa: E402

MS = 1_000_000


def row(part, visit, arm, step_ms, swipe_period=16_666_667, latency_period=16_666_667, void_steps=0):
    """A visit whose step k presents at each of `step_ms` (ms after its move); its first `void_steps` show no slice."""
    moves = [10**9 + k * 600 * MS for k in range(phone.STEPS + 1)]
    touches = [[phone.ACTION_MOVE, t] for t in moves]
    frames = []
    for k, at in enumerate(moves[1:]):
        frames += [[0, at + round(ms * MS), 0] for ms in step_ms]
    timeline = [[0, 0, 0, True, k + 2] for k in range(void_steps, phone.STEPS)]
    return {"part": part, "visit": visit, "arm": arm, "picture": "layer", "swipe period": swipe_period,
            "timed": {"native": {"touches": touches}, "page": {"timeline": timeline}},
            "latency": {"layer": {"period": latency_period, "frames": frames}}}


def part(n, app_ms, page_ms, **kw):
    return [row(n, i, arm, app_ms if arm == "app" else page_ms, **kw) for i, arm in enumerate(phone.ORDER, 1)]


def table(rows):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        return phone.table(Path(d))


def test_step_read_from_first_and_last_present():
    """A step with two presents is read to the first and to the last; three presents void it."""
    got = phone.steps(row(1, 1, "page", [20, 50]))
    assert (got[0]["first ms"], got[0]["last ms"], got[0]["void"]) == (20, 50, None), got[0]
    assert phone.steps(row(1, 1, "page", [20, 50, 70]))[0]["void"] == "3 presents"


def test_part_left_out_for_void_or_missing_visits():
    """A part with 3 void visits, or with 7 of its 8 visits, is left out and named; a whole part is counted."""
    bad = part(2, [30], [20])
    for r in bad[:3]:
        r["timed"]["page"]["timeline"] = []
    short = part(3, [30], [20])[:7]
    got = table(part(1, [30], [20]) + bad + short)
    assert got["parts counted"] == [1], got
    assert got["parts left out"] == {2: "3 void visits", 3: "7 of 8 visits"}, got
    assert got["app"]["visits"] == 4, got["app"]


def test_verdict_only_where_both_readings_agree():
    """Within a refresh from both presents is P; past it from the first and within it from the last is no verdict."""
    assert table(part(1, [30], [20, 25]))["verdict"] == "P"
    split = table(part(1, [40], [20, 30]))
    assert (split["app less page, median ms, from the first present"], split["app less page, median ms, from the last present"]) == (20, 10)
    assert split["verdict"] is None, split


def test_verdict_against_the_refresh_read_in_the_swipe():
    """A gap of 20 ms is Q against the swipe's 16.67 ms, though the period read after the finger lifted is 33.3 ms."""
    got = table(part(1, [40], [20], latency_period=33_333_333))
    assert got["the verdict's refresh ms"] == 16.67 and got["verdict"] == "Q", got


def test_swipe_reads_the_period_between_two_moves():
    """The swipe's one shell command reads the period after a move and before the next, and returns it."""
    said, shell = [], phone.shell
    phone.shell = lambda command, check=True: said.append(command) or "period 8333333\n"
    try:
        assert phone.swipe(1080, 2400, 2.625) == 8333333
    finally:
        phone.shell = shell
    parts = said[0].split("; ")
    at = next(i for i, c in enumerate(parts) if "dumpsys SurfaceFlinger --latency" in c)
    assert "MOVE" in parts[at - 2] and "MOVE" in parts[at + 1] and "UP" in parts[-1], parts[at - 2:at + 2]


def test_kit_refused_on_any_file():
    """Every file SHA256SUMS lists is checked, phone.py itself included, and a kit without the APK listed is refused."""
    with tempfile.TemporaryDirectory() as d:
        kit = Path(d)
        for name in ("viewer-shell.apk", "phone.py"):
            (kit / name).write_bytes(name.encode())
        sums = "".join(f"{hashlib.sha256(n.encode()).hexdigest()}  {n}\n" for n in ("viewer-shell.apk", "phone.py"))
        (kit / "SHA256SUMS").write_text(sums)
        assert phone.checked_kit(kit)[1] == hashlib.sha256(b"viewer-shell.apk").hexdigest()
        (kit / "phone.py").write_bytes(b"changed")
        refused(lambda: phone.checked_kit(kit))
        (kit / "SHA256SUMS").write_text(sums.splitlines()[1] + "\n")
        (kit / "phone.py").write_bytes(b"phone.py")
        refused(lambda: phone.checked_kit(kit))


def refused(f):
    try:
        f()
    except SystemExit:
        return
    raise AssertionError("not refused")


def test_p90_nearest_rank():
    """At n = 288 the nearest-rank 90th percentile is the 260th value."""
    assert phone.p90(list(range(1, 289))) == 260


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f()
            print("ok", name)
