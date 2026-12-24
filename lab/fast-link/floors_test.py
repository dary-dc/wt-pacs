#!/usr/bin/env python3
"""lab/fast-link/floors.py: the model meets the 20 Mbit/s rows it is checked against, and each limit binds where the page says."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import floors  # noqa: E402

CLEAN_FILL_MEDIANS = {0.040: {"WT": 14.4, "H3": 14.5, "H2": 14.7, "WS": 14.7},
                      0.150: {"WT": 15.0, "H3": 15.1, "H2": 15.7, "WS": 15.8}}


def fill(arm, link, rtt, receive_end=0, setup_end=0, packet=floors.ETHERNET_PACKET):
    _, _, receive, _, setups = floors.ARMS[arm]
    return floors.floors(arm, link, rtt, receive[receive_end], setups[setup_end], packet)


def test_fill_within_five_percent_of_the_clean_relay_medians():
    """At 20 Mbit/s, counting IP packets as the relay does, the model's fill is within 5 % of every arm's measured clean
    median at 40 and 150 ms, at both ends of WT's round trips to the first byte."""
    for rtt, medians in CLEAN_FILL_MEDIANS.items():
        for arm, measured in medians.items():
            for setup_end in (0, 1):
                ratio = fill(arm, 20e6, rtt, setup_end=setup_end, packet=floors.IP_PACKET)[2] / measured
                assert 0.95 <= ratio <= 1.05, (arm, rtt, setup_end, ratio)


def test_every_arm_is_link_bound_up_to_300_mbit():
    """At 100 and 300 Mbit/s and every round trip, each arm at its best is held by the link alone."""
    for link in (100e6, 300e6):
        for rtt in floors.RTTS:
            for arm in ("WT", "H3", "H2", "WS"):
                assert fill(arm, link, rtt)[1] == "link", (arm, link, rtt)


def test_quic_carries_less_of_the_link_than_tcp():
    """Link-bound at 100 Mbit/s, a QUIC arm's goodput is 1 420 B and a TCP arm's 1 448 B of each 1 538-B Ethernet packet."""
    assert round(fill("WT", 100e6, 0.040)[0] / 1e5) == 923 and round(fill("H2", 100e6, 0.040)[0] / 1e5) == 941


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


def test_wt_jump_fits_its_20_mbit_medians():
    """A fit, not a check: WT's bytes ahead were taken from these rows, so its jump at 20 Mbit/s spans the clean
    medians it came from, 1.81 s at 40 ms and 3.18 s at 150 ms."""
    for rtt, measured in ((0.040, 1.81), (0.150, 3.18)):
        lo, hi = fill("WT", 20e6, rtt, packet=floors.IP_PACKET)[3]
        assert lo * 0.95 <= measured <= hi * 1.05, (rtt, lo, hi)



def test_quic_arms_start_at_quinn_bbr_initial_window():
    """The QUIC arms run quinn's BBR, whose first flight is 200 datagrams of 1 200 B, not Cubic's 12 000 B: at 300 · 40
    H3's fill is 1.14 s, where the 12 000-B start gave 1.31 s."""
    for arm in ("WT", "H3"):
        assert floors.ARMS[arm][3] == 240_000, arm
    assert abs(fill("H3", 300e6, 0.040)[2] - 1.144) < 0.001


def test_the_receive_path_holds_every_arm_at_a_gigabit_on_short_paths():
    """At 1 Gbit/s and 5 or 40 ms, each arm is held by its browser receive path: QUIC's 478 and 816 Mbit/s at its two
    ends, TCP's 900 at both."""
    for rtt in (0.005, 0.040):
        for arm, expected in (("WT", (478e6, 816e6)), ("H3", (478e6, 816e6)), ("H2", (900e6, 900e6)), ("WS", (900e6, 900e6))):
            for end in (0, 1):
                bps, why, *_ = fill(arm, 1000e6, rtt, receive_end=end)
                assert why == "receive path" and bps == expected[end], (arm, rtt, end, bps, why)


def test_tcp_arms_fill_sooner_where_the_quic_receive_path_is_slow():
    """At 1000 · 5 with QUIC's receive path at its 478 Mbit/s end, H2 and WS fill in under ×0.6 of WT's time; at its
    816 end, in ×0.97–1.00."""
    wt_slow, wt_fast = (fill("WT", 1000e6, 0.005, receive_end=e)[2] for e in (0, 1))
    for arm in ("H2", "WS"):
        f = fill(arm, 1000e6, 0.005)[2]
        assert f / wt_slow < 0.6 and 0.97 <= f / wt_fast <= 1.00, (arm, f / wt_slow, f / wt_fast)


def test_quinn_send_window_holds_wt_at_a_gigabit_and_150_ms():
    """At 1000 · 150 with QUIC's receive path at 816 Mbit/s, WT is held by quinn's 10 MB send window, near 533 Mbit/s."""
    bps, why, *_ = fill("WT", 1000e6, 0.150, receive_end=1)
    assert why == "window 10.0 MB" and 530e6 < bps < 536e6, (bps, why)


def test_the_gap_is_the_largest_wait_between_frames():
    """Streaming at the link, G is one frame at the ceiling; at 1000 · 150, where slow start still runs during the fill,
    G is a ramp's wait, over twice a frame at the ceiling."""
    bps, _, _, _, gap = fill("H2", 100e6, 0.005)
    assert abs(gap - floors.FRAME * 8 / bps) < 1e-9, gap
    bps, _, _, _, gap = fill("WT", 1000e6, 0.150)
    assert gap > 2 * floors.FRAME * 8 / bps, (gap, floors.FRAME * 8 / bps)


def test_wt_reaches_its_first_byte_in_two_to_two_and_a_half_round_trips():
    """Where both are link-bound, WT's fill is H3's at its low end and half a round trip more at its high end."""
    h3 = fill("H3", 300e6, 0.040)[2]
    assert abs(fill("WT", 300e6, 0.040, setup_end=0)[2] - h3) < 1e-9
    assert abs(fill("WT", 300e6, 0.040, setup_end=1)[2] - h3 - 0.020) < 1e-9


def test_a_measured_receive_cost_replaces_the_range():
    """9.8 ms of IO-thread CPU per MB is 816 Mbit/s, and the table given an arm's cost uses it alone."""
    assert abs(floors.receive_rate(9.8) - 816.3e6) < 0.1e6
    row = next(r for r in floors.table({"WT": 16.0}).splitlines() if r.startswith("| 1000 | 5 | WT |"))
    assert row.split(" | ")[3] == "500", row


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
