#!/usr/bin/env python3
"""lab/fast-link/floors.py: the model meets the 20 Mbit/s rows it is checked against, and each limit binds where the page says."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import floors  # noqa: E402

CLEAN_FILL_MEDIANS = {0.040: {"WT": 14.4, "H3": 14.5, "H2": 14.7, "WS": 14.7},
                      0.150: {"WT": 15.0, "H3": 15.1, "H2": 15.7, "WS": 15.8}}


def fill(arm, link, rtt, receive_end=0):
    return floors.floors(arm, link, rtt, floors.ARMS[arm][1][receive_end])


def test_fill_within_five_percent_of_the_clean_relay_medians():
    """At 20 Mbit/s the model's fill is within 5 % of every arm's measured clean median at 40 and 150 ms."""
    for rtt, medians in CLEAN_FILL_MEDIANS.items():
        for arm, measured in medians.items():
            ratio = fill(arm, 20e6, rtt)[2] / measured
            assert 0.95 <= ratio <= 1.05, (arm, rtt, ratio)


def test_every_arm_is_link_bound_up_to_300_mbit():
    """At 100 and 300 Mbit/s and every round trip, each arm at its best is held by the link alone."""
    for link in (100e6, 300e6):
        for rtt in floors.RTTS:
            for arm in ("WT", "H3", "H2", "WS"):
                assert fill(arm, link, rtt)[1] == "link", (arm, link, rtt)


def test_the_stream_window_holds_one_stream_arms_at_a_gigabit_and_150_ms():
    """At 1 Gbit/s and 150 ms, H3 and H2 are held by Chromium's 6 MiB stream window, near 336 Mbit/s."""
    for arm in ("H3", "H2"):
        bps, why, *_ = fill(arm, 1000e6, 0.150)
        assert why.startswith("window 6.3") and 330e6 < bps < 340e6, (arm, bps, why)


def test_linux_default_send_buffer_holds_tcp_below_the_link():
    """With Linux's default 4 MiB send buffer, a TCP arm at 300 Mbit/s and 150 ms is held near 224 Mbit/s."""
    bps, why, *_ = fill("WS at Linux's default buffers", 300e6, 0.150)
    assert why.startswith("window 4.2") and 220e6 < bps < 228e6, (bps, why)


def test_slow_start_doubles_and_then_streams():
    """With no window to grow, bytes arrive at the rate; from a small one, each round trip doubles what is sent."""
    assert floors.arrivals(1e6, 8e6, 0.1, 1e9, [1e6]) == [1.0]
    t = floors.arrivals(1_023_000, 8e12, 1.0, 1_000, [1_000, 3_000, 1_023_000])
    assert [round(x, 3) for x in t] == [0.0, 1.0, 9.0], t


def test_a_fill_counts_its_setup_round_trips():
    """Where both are link-bound, WS's fill is H2's plus its one extra round trip to the first byte."""
    gap = fill("WS", 300e6, 0.150)[2] - fill("H2", 300e6, 0.150)[2]
    assert abs(gap - 0.150) < 1e-9, gap


def test_a_fetch_jump_is_one_round_trip_and_the_frame():
    """A fetch arm's jump waits behind nothing: one round trip, then the frame at the arm's rate."""
    bps, _, _, (lo, hi), _ = fill("H2", 300e6, 0.040)
    assert lo == hi and abs(lo - (0.040 + floors.FRAME * 8 / bps)) < 1e-9, (lo, hi)


def test_wt_jump_reproduces_its_20_mbit_medians():
    """WT's jump at 20 Mbit/s spans the measured clean medians, 1.81 s at 40 ms and 3.18 s at 150 ms."""
    for rtt, measured in ((0.040, 1.81), (0.150, 3.18)):
        lo, hi = fill("WT", 20e6, rtt)[3]
        assert lo * 0.95 <= measured <= hi * 1.05, (rtt, lo, hi)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
