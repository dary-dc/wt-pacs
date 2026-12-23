#!/usr/bin/env python3
"""phone_rows.py's claims on a hand-made phone.py output directory. Run: python3 lab/switch-client/phone_rows_test.py"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import phone_rows  # noqa: E402

failed = False

CYCLES = [
    (0, "pace", 1, "D1", 1, [(7_000_000, "netlink", "-", "-", "new_route"), (7_900_000, "ask", 8, "-", "conn=0"),
                             (8_000_000, "switch", "-", "-", "svc wifi disable"),
                             (8_050_000, "netlink", "-", "-", "del_addr"), (8_300_000, "dial", "-", "-", "conn=1"),
                             (8_400_000, "ask", 8, "-", "conn=1"), (8_500_000, "first_byte", 8, "-", "-"),
                             (8_620_000, "last_byte", 8, 600_000, "-"),
                             (20_000_000, "switch", "-", "-", "svc wifi enable"), (20_100_000, "ask", 21, "-", "conn=1"),
                             (20_200_000, "first_byte", 21, "-", "-"), (20_250_000, "last_byte", 21, 600_000, "-"),
                             (30_000_000, "end", "-", "-", "done twice=0 conns=2")]),
    (0, "pace", 1, "E-os", 1, [(7_950_000, "ask", 8, "-", "conn=0"), (8_000_000, "switch", "-", "-", "svc wifi disable"),
                               (8_100_000, "move", "-", "-", "socket=1"), (8_380_000, "last_byte", 8, 600_000, "-"),
                               (20_000_000, "switch", "-", "-", "svc wifi enable"), (20_030_000, "ask", 21, "-", "conn=0"),
                               (20_130_000, "last_byte", 21, 600_000, "-"),
                               (30_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (0, "fill", 1, "D1", 1, [(1_000_000, "ask", 7, "-", "conn=0"), (1_000_000, "ask", 8, "-", "conn=0"),
                             (1_200_000, "last_byte", 7, 600_000, "-"), (1_300_000, "switch", "-", "-", "svc wifi disable"),
                             (1_350_000, "last_byte", 8, 600_000, "-"),
                             (2_000_000, "end", "-", "-", "done twice=0 conns=2")]),
    (0, "fill", 1, "D1", 2, [(1_000_000, "ask", 7, "-", "conn=0"), (1_000_000, "ask", 8, "-", "conn=0"),
                             (1_100_000, "first_byte", 7, "-", "-"), (1_101_000, "switch", 7, "-", "svc wifi disable"),
                             (1_400_000, "broken", 7, 150_000, "conn=0 connection lost"),
                             (1_500_000, "ask", 7, "-", "conn=1"), (1_900_000, "last_byte", 7, 600_000, "-"),
                             (2_000_000, "last_byte", 8, 600_000, "-"),
                             (3_000_000, "end", "-", "-", "done twice=150000 conns=2")]),
    (0, "fill", 1, "E-os", 1, [(1_000_000, "ask", 7, "-", "conn=0"), (1_100_000, "first_byte", 7, "-", "-"),
                               (1_101_000, "switch", 7, "-", "svc wifi disable"), (1_200_000, "move", "-", "-", "socket=1"),
                               (1_500_000, "last_byte", 7, 600_000, "-"),
                               (2_000_000, "end", "-", "-", "done twice=0 conns=1")]),
]


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def out_dir(tmp):
    (tmp / "rows").mkdir()
    log = [{"event": "start", "seed": 7}, {"event": "settle", "always_on": 1}]
    for n, (block, ask, on, arm, attempt, cells) in enumerate(CYCLES, 1):
        name = f"rows/{n:03d}-{ask}-{on}-{arm}.tsv"
        (tmp / name).write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join("\t".join(map(str, c)) + "\n" for c in cells))
        log.append({"event": "cycle", "cycle": n, "block": block, "ask": ask, "always_on": on, "arm": arm,
                    "attempt": attempt, "exit": 0, "rows": name})
    (tmp / "rounds.jsonl").write_text("".join(json.dumps(r) + "\n" for r in log))
    return tmp


def by(found, cycle, switch):
    return next(line for line in found if line["cycle"] == cycle and line.get("switch") == switch)


def each_switch_waits_from_the_later_of_its_first_ask_and_the_switch():
    """A pace's two switches give a line each: D1's frame asked 100 ms before the loss and re-asked on the new
    connection waits 620 ms from the switch, not 220 ms from its re-ask; the frame first asked 100 ms after Wi-Fi's
    return waits 150 ms from that ask and lands 250 ms after the switch; the OS's first word after it, 50 ms, not one before it."""
    with tempfile.TemporaryDirectory() as t:
        d = out_dir(Path(t))
        found = [line for c in phone_rows.cycles(d) for line in phone_rows.lines(d, c)]
    lost, back = by(found, 1, "lost"), by(found, 1, "back")
    check((lost["frame"], lost["a_ms"], lost["wait_ms"], lost["land_ms"]) == (8, -100, 620, 620),
          f"D1 at the loss: frame 8, asked -100 ms, waits 620 ms ({lost})")
    check(lost["os_ms"] == 50 and lost["conns"] == "2" and lost["end"] == "done", f"the OS's word at 50 ms, two conns ({lost})")
    check((back["frame"], back["a_ms"], back["wait_ms"], back["land_ms"]) == (21, 100, 150, 250),
          f"D1 at Wi-Fi's return: frame 21 asked at 100 ms, waits 150 ms, lands at 250 ms ({back})")
    check(by(found, 2, "lost")["wait_ms"] == 380, f"E-os at the loss waits 380 ms ({by(found, 2, 'lost')})")


def the_part_in_flight_is_given_only_where_a_broken_row_holds_it():
    """A fill's frame broken at the loss after 150,000 of its 600,000 bytes gives part 0.250 (D1); a moved session
    writes no broken row, so its part is absent, not zero (E-os)."""
    with tempfile.TemporaryDirectory() as t:
        d = out_dir(Path(t))
        found = [line for c in phone_rows.cycles(d) for line in phone_rows.lines(d, c)]
    d1, eos = by(found, 4, "lost"), by(found, 5, "lost")
    check((d1["frame"], d1["wait_ms"], d1["part_bytes"], d1["frame_bytes"], d1["part"]) == (7, 799, 150_000, 600_000, "0.250"),
          f"D1: frame 7 waits 799 ms, part 0.250 ({d1})")
    check(eos["wait_ms"] == 399 and "part" not in eos and "part_bytes" not in eos, f"E-os: waits 399 ms, no part ({eos})")


def the_summary_pairs_each_blocks_last_attempt():
    """D1 − E-os by block takes the fill's second attempt (799 − 399 = 400 ms), not the first (50 ms); the pace's loss
    gives 240 ms and its return 50 ms, each positive."""
    with tempfile.TemporaryDirectory() as t:
        d = out_dir(Path(t))
        ran = subprocess.run([sys.executable, str(HERE / "phone_rows.py"), str(d)], capture_output=True, text=True)
    paired = [line.split("\t") for line in ran.stderr.split("D1_minus_E-os")[-1].splitlines()[1:]]
    check(["fill-1", "lost", "1", "400", "1"] in paired, f"fill-1 lost: 400 ms over one block ({paired})")
    check(["pace-1", "lost", "1", "240", "1"] in paired and ["pace-1", "back", "1", "50", "1"] in paired,
          f"pace-1: 240 ms at the loss, 50 ms at the return ({paired})")
    check(len(ran.stdout.splitlines()) == 1 + 7, f"one line per switch, seven ({len(ran.stdout.splitlines()) - 1})")


def main():
    each_switch_waits_from_the_later_of_its_first_ask_and_the_switch()
    the_part_in_flight_is_given_only_where_a_broken_row_holds_it()
    the_summary_pairs_each_blocks_last_attempt()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
