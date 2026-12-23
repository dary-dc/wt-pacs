#!/usr/bin/env python3
"""phone_rows.py's claims on a hand-made phone.py output directory. Run: python3 lab/switch-client/phone_rows_test.py"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import phone  # noqa: E402
import phone_rows  # noqa: E402

failed = False

FILL = (1_000_000, "fill", 0, "-", "conn=0")
CYCLES = [
    (0, "pace", 1, True, "D1", 1, [(7_000_000, "netlink", "-", "-", "new_route"), (7_900_000, "ask", 8, "-", "conn=0"),
                                   (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                   (8_050_000, "netlink", "-", "-", "del_addr"), (8_300_000, "dial", "-", "-", "conn=1"),
                                   (8_400_000, "ask", 8, "-", "conn=1"), (8_500_000, "first_byte", 8, "-", "-"),
                                   (8_620_000, "last_byte", 8, 600_000, "-"),
                                   (20_000_000, "switch", "-", "-", "svc wifi enable"),
                                   (20_100_000, "ask", 21, "-", "conn=1"), (20_200_000, "first_byte", 21, "-", "-"),
                                   (20_250_000, "last_byte", 21, 600_000, "-"),
                                   (30_000_000, "end", "-", "-", "done twice=0 conns=2")]),
    (0, "pace", 1, True, "E-os", 1, [(7_950_000, "ask", 8, "-", "conn=0"),
                                     (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                     (8_100_000, "move", "-", "-", "socket=1"), (8_380_000, "last_byte", 8, 600_000, "-"),
                                     (20_000_000, "switch", "-", "-", "svc wifi enable"),
                                     (20_030_000, "ask", 21, "-", "conn=0"), (20_130_000, "last_byte", 21, 600_000, "-"),
                                     (30_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (0, "fill", 1, True, "D1", 1, [FILL, (1_050_000, "first_byte", 7, "-", "-"), (1_100_000, "first_byte", 8, "-", "-"),
                                   (1_150_000, "switch", "-", "-", "svc wifi disable"), (1_150_000, "first_byte", 10, "-", "-"),
                                   (1_200_000, "last_byte", 7, 600_000, "-"), (1_250_000, "last_byte", 8, 600_000, "-"),
                                   (1_300_000, "last_byte", 10, 600_000, "-"),
                                   (1_260_000, "first_byte", 9, "-", "-"), (1_400_000, "last_byte", 9, 600_000, "-"),
                                   (2_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (0, "fill", 1, True, "D1", 2, [FILL, (1_050_000, "first_byte", 7, "-", "-"), (1_080_000, "first_byte", 8, "-", "-"),
                                   (1_101_000, "switch", "-", "-", "svc wifi disable"),
                                   (1_400_000, "broken", 7, 40_000, "conn=0 connection lost"),
                                   (1_400_000, "broken", 8, 150_000, "conn=0 connection lost"),
                                   (1_500_000, "fill", 7, "-", "conn=1"), (1_700_000, "last_byte", 7, 600_000, "-"),
                                   (1_900_000, "last_byte", 8, 600_000, "-"),
                                   (3_000_000, "end", "-", "-", "done twice=190000 conns=2")]),
    (0, "fill", 1, True, "E-os", 1, [FILL, (1_050_000, "first_byte", 7, "-", "-"), (1_080_000, "first_byte", 8, "-", "-"),
                                     (1_101_000, "switch", "-", "-", "svc wifi disable"),
                                     (1_200_000, "move", "-", "-", "socket=1"), (1_300_000, "last_byte", 7, 600_000, "-"),
                                     (1_500_000, "last_byte", 8, 600_000, "-"),
                                     (2_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (0, "fill", 1, True, "C0", 1, [FILL, (1_000_000, "first_byte", 8, "-", "-"),
                                   (1_100_000, "switch", "-", "-", "svc wifi disable"),
                                   (9_000_000, "end", "-", "-", "failed twice=0 conns=1")]),
    (1, "fill", 1, True, "D1", 1, [FILL, (1_000_000, "first_byte", 8, "-", "-"),
                                   (1_100_000, "switch", "-", "-", "svc wifi disable"),
                                   (1_300_000, "broken", 8, 60_000, "conn=0 connection lost"),
                                   (1_600_000, "last_byte", 8, 600_000, "-"),
                                   (2_000_000, "end", "-", "-", "done twice=60000 conns=2")]),
    (1, "fill", 1, True, "E-os", 1, [FILL, (1_000_000, "first_byte", 8, "-", "-"),
                                     (1_100_000, "switch", "-", "-", "svc wifi disable"),
                                     (1_600_000, "last_byte", 8, 600_000, "-"),
                                     (2_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (1, "pace", 1, True, "E-os", 1, [(7_950_000, "ask", 8, "-", "conn=0"),
                                     (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                     (8_050_000, "last_byte", 8, 600_000, "-"),
                                     (9_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (1, "pace", 0, True, "D1", 1, [(7_900_000, "ask", 8, "-", "conn=0"), (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                   (8_300_000, "last_byte", 8, 600_000, "-"),
                                   (9_000_000, "end", "-", "-", "done twice=0 conns=2")]),
    (1, "pace", 0, True, "E-os", 1, [(7_950_000, "ask", 8, "-", "conn=0"),
                                     (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                     (8_200_000, "last_byte", 8, 600_000, "-"),
                                     (9_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (2, "pace", 1, True, "D1", 1, [(7_900_000, "ask", 8, "-", "conn=0"), (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                   (8_400_000, "last_byte", 8, 600_000, "-"),
                                   (9_000_000, "end", "-", "-", "done twice=0 conns=2")]),
    (2, "pace", 1, False, "E-os", 1, [(7_950_000, "ask", 8, "-", "conn=0"),
                                      (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                      (8_300_000, "last_byte", 8, 600_000, "-"),
                                      (9_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    (0, "pace", 1, True, "C0", 1, [(7_900_000, "ask", 8, "-", "conn=0"), (8_000_000, "switch", "-", "-", "svc wifi disable"),
                                   (8_500_000, "last_byte", 8, 600_000, "-"),
                                   (9_000_000, "end", "-", "-", "done twice=0 conns=1")]),
    *[(2, "fill", 1, True, "D1", attempt, [FILL, (1_000_000, "first_byte", 7, "-", "-"),
                                           (1_090_000, "last_byte", 7, 600_000, "-"),
                                           (1_100_000, "switch", "-", "-", "svc wifi disable"),
                                           (1_400_000, "first_byte", 8, "-", "-"),
                                           (1_600_000, "last_byte", 8, 600_000, "-"),
                                           (2_000_000, "end", "-", "-", "done twice=0 conns=2")]) for attempt in (1, 2)],
    (2, "fill", 1, True, "E-os", 1, [FILL, (1_000_000, "first_byte", 8, "-", "-"),
                                     (1_100_000, "switch", "-", "-", "svc wifi disable"),
                                     (1_300_000, "last_byte", 8, 600_000, "-"),
                                     (2_000_000, "end", "-", "-", "done twice=0 conns=1")]),
]


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def out_dir(tmp):
    (tmp / "rows").mkdir()
    log = [{"event": "start", "seed": 7}, {"event": "settle", "always_on": 1}]
    for n, (block, ask, on, cellular, arm, attempt, cells) in enumerate(CYCLES, 1):
        name = f"rows/{n:03d}-{ask}-{on}-{arm}.tsv"
        text = "t_us\tevent\tframe\tbytes\tnote\n" + "".join("\t".join(map(str, c)) + "\n" for c in cells)
        (tmp / name).write_text(text)
        log.append({"event": "cycle", "cycle": n, "block": block, "ask": ask, "always_on": on,
                    "cellular_present": cellular, "arm": arm, "attempt": attempt, "exit": 0, "rows": name,
                    "straddles": phone.straddled(text) if ask == "fill" else None})
    (tmp / "rounds.jsonl").write_text("".join(json.dumps(r) + "\n" for r in log))
    return tmp


def by(found, cycle, switch):
    return next(line for line in found if line["cycle"] == cycle and line.get("switch") == switch)


def each_switch_waits_from_the_later_of_its_first_ask_and_the_switch():
    """A pace's two switches give a line each: D1's frame asked 100 ms before the loss and re-asked on the new
    connection waits 620 ms from the switch, not 220 ms from its re-ask; the frame first asked 100 ms after Wi-Fi's
    return waits 150 ms from that ask and lands 250 ms after the switch; the OS's first word after it, 50 ms, not one before it."""
    found = found_lines()
    lost, back = by(found, 1, "lost"), by(found, 1, "back")
    check((lost["frame"], lost["a_ms"], lost["wait_ms"], lost["land_ms"]) == (8, -100, 620, 620),
          f"D1 at the loss: frame 8, asked -100 ms, waits 620 ms ({lost})")
    check(lost["os_ms"] == 50 and lost["conns"] == "2" and lost["end"] == "done", f"the OS's word at 50 ms, two conns ({lost})")
    check((back["frame"], back["a_ms"], back["wait_ms"], back["land_ms"]) == (21, 100, 150, 250),
          f"D1 at Wi-Fi's return: frame 21 asked at 100 ms, waits 150 ms, lands at 250 ms ({back})")
    check(by(found, 2, "lost")["wait_ms"] == 380, f"E-os at the loss waits 380 ms ({by(found, 2, 'lost')})")


def found_lines():
    with tempfile.TemporaryDirectory() as t:
        d = out_dir(Path(t))
        return [line for c in phone_rows.cycles(d) for line in phone_rows.lines(d, c)]


def summary():
    with tempfile.TemporaryDirectory() as t:
        ran = subprocess.run([sys.executable, str(HERE / "phone_rows.py"), str(out_dir(Path(t)))],
                             capture_output=True, text=True)
    arms, paired = ran.stderr.split("D1_minus_E-os")
    return ran.stdout, table(arms.split("median_land_ms\treported")[1]), table(paired.split("\n", 1)[1])


def table(text):
    return [line.split("\t") for line in text.splitlines() if line and not line.startswith("#")]


def a_fill_waits_for_the_last_frame_in_flight_at_the_switch():
    """A fill writes one fill row and no ask: with frames 7 and 8 in flight at the switch, landing 50 and 100 ms after
    it, frame 9 begun after it and frame 10 begun at its very microsecond, the wait is frame 8's 100 ms from the
    switch, not 7's, 9's nor 10's: "before" is strict, as phone.py's straddled() has it."""
    line = by(found_lines(), 3, "lost")
    check((line["frame"], line["a_ms"], line["wait_ms"], line["land_ms"]) == (8, 0, 100, 100),
          f"frame 8, waits 100 ms from the switch ({line})")


def the_part_in_flight_is_given_only_where_a_broken_row_holds_it():
    """A fill's frame broken at the loss after 150,000 of its 600,000 bytes gives part 0.250 (D1), whatever another
    frame's broken row holds; a moved session writes no broken row, so its part is absent, not zero (E-os)."""
    found = found_lines()
    d1, eos = by(found, 4, "lost"), by(found, 5, "lost")
    check((d1["frame"], d1["wait_ms"], d1["part_bytes"], d1["frame_bytes"], d1["part"]) == (8, 799, 150_000, 600_000, "0.250"),
          f"D1: frame 8 waits 799 ms, part 0.250 ({d1})")
    check(eos["wait_ms"] == 399 and "part" not in eos and "part_bytes" not in eos, f"E-os: waits 399 ms, no part ({eos})")


def the_summary_pairs_each_rounds_last_attempt():
    """D1 − E-os by round takes the fill's second attempt (799 − 399 = 400 ms), not the first (300 ms), and pairs each
    block apart: with block 1's tie (0 ms) the fill gives two rounds, median 200 ms, one positive; the pace's return
    gives 50 ms; a C0 that never lands counts as a cycle and not as a wait; a pace C0 that lands beside an E-os is
    no round."""
    stdout, arms, paired = summary()
    check(["fill", "1", "lost", "1", "2", "200.0", "1", "1"] in paired, f"fill lost: two rounds, 200 ms, one positive ({paired})")
    check(["pace", "1", "back", "1", "1", "50", "1", "0"] in paired, f"pace back: 50 ms over one round ({paired})")
    check(["fill", "1", "lost", "D1", "1", "2", "2", "2", "649.5", "649.5", "1"] in arms,
          f"fill D1 at the loss: two cycles, two waits, median 649.5 ms ({arms})")
    check(["fill", "1", "lost", "C0", "1", "1", "0", "0", "", "", "0"] in arms, f"fill C0: one cycle, no wait ({arms})")
    check(len(stdout.splitlines()) == 1 + 19, f"one line per switch, nineteen ({len(stdout.splitlines()) - 1})")


def rounds_are_grouped_by_the_cellular_presence_their_cycles_logged_not_by_the_setting():
    """A pace round run with mobile data off (setting 0) whose cycles found the cellular network up joins the rounds
    with it up: D1 − E-os over 240 and 100 ms is two rounds from settings 0 and 1, median 170 ms; a round whose D1 and
    E-os differ in presence is paired apart, as mixed, and never with another setting's E-os of its block; each line
    carries its setting and its presence; the land median is the land's, not the wait's."""
    stdout, arms, paired = summary()
    check(["pace", "1", "lost", "0,1", "2", "170.0", "2", "0"] in paired, f"pace, cellular up: two rounds, 170 ms ({paired})")
    check(["pace", "mixed", "lost", "1", "1", "100", "1", "0"] in paired, f"pace, mixed: one round, 100 ms ({paired})")
    check(["pace", "1", "lost", "D1", "0,1", "3", "3", "3", "400", "400", "0"] in arms,
          f"pace D1 with cellular up: three cycles from both settings ({arms})")
    check(["pace", "0", "lost", "E-os", "1", "1", "1", "1", "300", "300", "0"] in arms, f"pace E-os with it absent ({arms})")
    check(["pace", "1", "back", "D1", "1", "1", "1", "1", "150", "250", "0"] in arms, f"pace D1 back lands at 250 ms ({arms})")
    line = by(found_lines(), 10, "lost")
    check((line["setting"], line["cellular"]) == (0, 1), f"cycle 10: setting 0, cellular 1 ({line})")


def a_fill_round_with_no_frame_in_flight_at_the_switch_is_reported_not_counted():
    """NM §5.3: a fill whose second attempt again logged no frame straddling the switch (frame 7 landed 10 ms before
    it, frame 8 began 300 ms after) gives a line with the note and no wait, not frame 8's 500 ms; it stays out of D1's
    cycles, waits and median and out of D1 − E-os, each table counting it apart as reported."""
    found = found_lines()
    line = next(g for g in found if g["block"] == 2 and g["ask"] == "fill" and g["arm"] == "D1" and g["attempt"] == 2)
    check(line.get("note") == phone_rows.UNSTRADDLED and "wait_ms" not in line, f"attempt 2: the note, no wait ({line})")
    stdout, arms, paired = summary()
    check(["fill", "1", "lost", "D1", "1", "2", "2", "2", "649.5", "649.5", "1"] in arms,
          f"fill D1: its two counted cycles and one reported ({arms})")
    check(["fill", "1", "lost", "1", "2", "200.0", "1", "1"] in paired, f"fill rounds: two paired, one reported ({paired})")


def main():
    each_switch_waits_from_the_later_of_its_first_ask_and_the_switch()
    a_fill_waits_for_the_last_frame_in_flight_at_the_switch()
    the_part_in_flight_is_given_only_where_a_broken_row_holds_it()
    the_summary_pairs_each_rounds_last_attempt()
    rounds_are_grouped_by_the_cellular_presence_their_cycles_logged_not_by_the_setting()
    a_fill_round_with_no_frame_in_flight_at_the_switch_is_reported_not_counted()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
