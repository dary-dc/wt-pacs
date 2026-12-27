#!/usr/bin/env python3
"""lab/scripts/long_cells.py's claims: the STEP-RATE trace, the visit order and seeds, and the readings parsed."""
import collections
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import link_impair  # noqa: E402
import long_cells  # noqa: E402
import order  # noqa: E402


def test_the_step_rate_trace_is_3_then_30_mbit():
    """The trace is 2 s at 3 Mbit/s, then 2 s at 30, looping at 4 s: a 16.5 Mbit/s mean as the relay reads it."""
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "t"
        stamps = long_cells.step_rate_trace(path)
        trace = link_impair.Trace(str(path), 0.0)
    slow = sum(1 for t in stamps if t <= 2000)
    assert abs(slow * 1500 * 8 / 2 / 1e6 - 3) < 0.01, slow
    assert abs((len(stamps) - slow) * 1500 * 8 / 2 / 1e6 - 30) < 0.01, len(stamps) - slow
    assert trace.period == 4000
    assert abs(trace.mean_bps / 1e6 - 16.5) < 0.01, trace.mean_bps


def test_every_round_runs_each_cell_and_arm_once():
    """A round is every link × every arm once, the links in order.py's order for the round and the arms in theirs."""
    cells = list(long_cells.CELLS)
    visits = long_cells.plan(6, 0, cells, long_cells.ARMS)
    assert len(visits) == 6 * len(cells) * 3
    for r in range(6):
        mine = [v for v in visits if v["round"] == r]
        links = list(dict.fromkeys(v["cell"] for v in mine))
        assert links == order.order(cells, r)
        for link in links:
            assert [v["arm"] for v in mine if v["cell"] == link] == order.order(long_cells.ARMS, r)


def test_the_arms_are_balanced_over_six_rounds():
    """Over six rounds each arm runs first, second and third twice: Williams with mirrors, period six."""
    visits = long_cells.plan(6, 0, ["CELL-LONG"], long_cells.ARMS)
    seat = collections.Counter((v["arm"], i % 3) for i, v in enumerate(visits))
    assert set(seat.values()) == {2}, seat


def test_a_round_and_link_share_one_seed():
    """The relay's seed is 20261227 + 100 × the round + the link's index in the table, the same for every arm and whichever cells run."""
    visits = long_cells.plan(6, 0, list(long_cells.CELLS), long_cells.ARMS)
    visits += long_cells.plan(2, 0, ["STEP-RATE", "NB500"], long_cells.ARMS)
    for v in visits:
        assert v["seed"] == 20261227 + 100 * v["round"] + list(long_cells.CELLS).index(v["cell"]), v


def test_resume_starts_at_the_first_round_asked():
    """--first k plans rounds k onward exactly as a full plan would."""
    full = long_cells.plan(6, 0, ["NB20", "WIFI-LONG"], long_cells.ARMS)
    assert long_cells.plan(6, 4, ["NB20", "WIFI-LONG"], long_cells.ARMS) == [v for v in full if v["round"] >= 4]


def test_the_cells_carry_the_protocols_relay():
    """The held-noise cells and the steps carry the protocol's numbers."""
    c = long_cells.CELLS
    assert c["CELL-HELD"]["relay"][-4:] == ["--jitter-ms", "2", "--jitter-hold-ms", "52"]
    assert c["WIFI-HELD"]["relay"][-4:] == ["--jitter-ms", "1.25", "--jitter-hold-ms", "20"]
    assert c["STEP-RTT"]["delay"] == (10.0, 39)
    assert c["NB20"].get("neighbour") and c["NB500"].get("neighbour")
    assert not any(c[k].get("neighbour") for k in c if not k.startswith("NB"))


WINDOW = "WINDOW flow client udp :%d 127.0.0.1:5%d packets 10 bytes %d sojourn p50 1.00 p99 2.00 ms"


def test_each_poll_reads_its_own_port():
    """A poll's rate is the bytes the port's WINDOW lines name over the poll's span; a poll with none is 0."""
    t0 = 100.0
    timed = [(100.25, [WINDOW % (7, 1, 250_000), WINDOW % (8, 2, 999)]), (100.5, [WINDOW % (8, 2, 5)])]
    assert long_cells.mbit(long_cells.windows(timed, 7, t0)) == [(0.25, 8.0), (0.5, 0.0)]


def test_the_exit_tally_is_not_a_window():
    """A flow line without WINDOW is the exit tally: its sojourn is read, it adds no bytes to a poll."""
    tally = "flow client udp :7 127.0.0.1:51 packets 10 bytes 123 sojourn p50 12.50 p99 80.25 ms"
    assert long_cells.flows([tally], 7) == [(False, 123, 12.5, 80.25)]
    assert long_cells.windows([(1.0, [tally])], 7, 0.0) == [(1.0, 1.0, 0)]


def test_the_mean_leaves_out_the_first_two_seconds():
    """The fill's mean rate counts only the windows that start at 2 s or later."""
    polls = [(k * 0.25, 0.25, (10_000_000 if k <= 8 else 250_000)) for k in range(1, 17)]
    assert abs(long_cells.mean_after(polls) - 8.0) < 1e-9


def test_only_drain_round_lines_are_kept():
    """The row keeps the server's drain round lines, without a terminal's colours, and nothing else of its log."""
    log = "a wt_url=x\n2026 INFO drain round controller=0 \x1b[3mverdict\x1b[0m=\"hold\"\nother\n"
    assert long_cells.drain_lines(log) == ['2026 INFO drain round controller=0 verdict="hold"']


if __name__ == "__main__":
    for name, test in sorted(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok", name)
