#!/usr/bin/env python3
"""nearby_depth_rows.py's claims on hand-made runs. Run: python3 lab/switch-client/nearby_depth_rows_test.py"""

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import nearby_depth_rows as nd  # noqa: E402

failed = False
S = 1_000_000_000
CLOCK = 1000 * S


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def write_run(run, lost_s, rows):
    """A run whose Wi-Fi is lost at `lost_s` (seconds from the client's start), from its rows (seconds, event, frame)."""
    run.mkdir(parents=True)
    t = CLOCK + int(lost_s * S)
    (run / "switch.tsv").write_text(f"{CLOCK}\t{CLOCK}\tstart\n{t}\t{t}\twifi_lost\n")
    body = [(0, "clock", "-", "-", f"monotonic_ns={CLOCK}")] + [(int(s * 1e6), e, f, "-", "done" if e == "end" else "-")
                                                                for s, e, f in rows]
    (run / "rows.tsv").write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join(
        "\t".join(map(str, r)) + "\n" for r in body))


def owed(ask, phi, wait, due_after=0.937):
    """Frame 4 asked at `ask`, Wi-Fi lost `phi` later, asked again and whole `wait` after the loss."""
    return ask + phi, [(ask, "ask", 4), (ask + due_after, "due", 4), (ask + phi + 0.287, "ask", 4),
                       (ask + phi + wait, "last_byte", 4), (9, "end", "-")]


with tempfile.TemporaryDirectory() as tmp:
    out = Path(tmp)
    cases = {  # (depth, round, arm): (φ, wait, due after the ask)
        (1, 0, "reconnect"): (0.320, 0.627, 0.937),  # inside the band: late by 0.010 s
        (1, 1, "reconnect"): (0.250, 0.627, 0.937),  # before it: on time
        (1, 2, "reconnect"): (0.200, 0.900, 0.937),  # late outside the band
        (1, 3, "make-before-break"): (0.325, 0.600, 0.937),  # on time inside the sure band
        (1, 4, "reconnect"): (0.500, 0.900, 0.937),  # late after the band
        (1, 5, "reconnect"): (0.330, 0.600, 0.937),  # on time inside the sure band
        (2, 0, "reconnect"): (0.320, 0.627, 1.874),
    }
    orders = {}
    for (k, r, arm), (phi, wait, due) in cases.items():
        cell = out / f"k{k}" / "W-read"
        lost, rows = owed(3.75, phi, wait, due)
        write_run(cell / f"{r:02d}-{arm}", lost, rows)
        orders.setdefault(cell, []).append(f"{r}\t{arm}\t{phi * 1000:.0f}\t0")
    for cell, entries in orders.items():
        (cell / "order.tsv").write_text("# seed\n" + "\n".join(entries) + "\n")
    lines = {(x["depth"], x["round"], x["arm"]): x for x in nd.load(out)}
    inside = lines[(1, 0, "reconnect")]
    check(abs(inside["phi_s"] - 0.320) < 1e-6, "phi is Wi-Fi lost less frame 4's first ask")
    check(abs(inside["owed_wait_s"] - 0.627) < 1e-6, "the owed frame's wait runs from Wi-Fi lost to its last byte")
    check(abs(inside["owed_slack_s"] + 0.010) < 1e-6 and inside["late_n"] == 1,
          "the owed frame's slack is its due less its last byte, negative when late")
    check(abs(lines[(2, 0, "reconnect")]["owed_slack_s"] - 0.927) < 1e-6, "a depth's runs are read under kK")
    said = "\n".join(nd.summary(list(lines.values())))
    check("N1 k2: late in 0 runs" in said, "k = 2 on time is not counted against N1")
    check("late outside phi (0.304, 0.342): 2;" in said, "a k = 1 frame late outside the band refutes N2")
    check("on time inside (0.314, 0.332): 2 " in said, "a k = 1 frame on time inside the sure band refutes N3")

sys.exit(1 if failed else 0)
