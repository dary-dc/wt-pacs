"""The press's wire floor, s, for option C beside A's, on the cells of lab/exact-levers: lab/exact-race/README.md §Floors.
Derived, not measured, by lab/exact-levers/floors.py's model. C at rest rides the window the view's download grew;
during a download, ranked, only the bytes in flight stand in front (the link's rate times the loaded round trip);
unranked, it shares the rate half and half with the view's backlog until that drains, its window already grown.

usage: python3 floors.py EXACT_BYTES BACKLOG_BYTES IN_FLIGHT_BYTES
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "exact-levers"))
from floors import CELLS, during, row  # noqa: E402

GROWN = float("inf")


def c_row(f, backlog, mbit, rtt_ms, queue_ms):
    rate, rtt, loaded = mbit * 1e6 / 8, rtt_ms / 1e3, (rtt_ms + queue_ms) / 1e3
    return {
        "C rest": rtt + f / rate,
        "C during, ranked": loaded + f / rate,
        "C during, unranked": during(f, backlog, rate, loaded, GROWN),
    }


if __name__ == "__main__":
    f, backlog, in_flight = (float(a) for a in sys.argv[1:4])
    a_cols = ["rest, first", "during, first", "during, paused"]
    c_cols = list(c_row(f, backlog, *CELLS[0]))
    print("| Mbit/s | RTT ms | queue ms | A " + " | A ".join(a_cols) + " | " + " | ".join(c_cols) + " |")
    print("|" + " ---: |" * (3 + len(a_cols) + len(c_cols)))
    for c in CELLS:
        a, v = row(f, backlog, in_flight, *c), c_row(f, backlog, *c)
        print(f"| {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f"{a[k]:.2f}" for k in a_cols) + " | "
              + " | ".join(f"{v[k]:.2f}" for k in c_cols) + " |")
