"""EXACT-RACE-RUN's floors, s: each arm's wire stage on each cell of the race, lab/exact-race/README.md §The race.
Derived, not measured, by lab/exact-levers/floors.py's model and this directory's floors.py. A at its best is the pause
and the 38 400 B start (the four asks in flight drain beside it); C at its best is C ranked with the pause, whose floor
is C ranked's. A deep queue's figures charge each round the full queue, a bound; its floor is the same cell, queue 0.
Loss is outside the model: a loss cell's floor is its loss-free cell's.

usage: python3 race_floors.py EXACT_BYTES IN_FLIGHT_BYTES
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "exact-levers"))
from floors import IW, WIDE, during, transfer  # noqa: E402

CELLS = [(18, 46, 20), (18, 46, 800), (18, 46, 0), (103, 46, 5), (103, 46, 20), (103, 46, 360), (103, 46, 0),
         (103, 92, 20), (218, 10, 5), (218, 10, 240), (600, 2, 5)]


def race_row(f, in_flight, mbit, rtt_ms, queue_ms):
    rate, rtt, loaded = mbit * 1e6 / 8, rtt_ms / 1e3, (rtt_ms + queue_ms) / 1e3
    return {
        "A rest, first": rtt + transfer(f, rate, rtt, IW),
        "A best rest, first": rtt + transfer(f, rate, rtt, WIDE),
        "A best during, first": during(f, in_flight, rate, loaded, WIDE),
        "C rest": rtt + f / rate,
        "C best during": loaded + f / rate,
        "F / R": f / rate,
    }


if __name__ == "__main__":
    f, in_flight = (float(a) for a in sys.argv[1:3])
    cols = list(race_row(f, in_flight, *CELLS[0]))
    print("| Mbit/s | RTT ms | queue ms | " + " | ".join(cols) + " |")
    print("|" + " ---: |" * (3 + len(cols)))
    for c in CELLS:
        v = race_row(f, in_flight, *c)
        print(f"| {c[0]} | {c[1]} | {c[2]} | " + " | ".join(f"{v[k]:.2f}" for k in cols) + " |")
