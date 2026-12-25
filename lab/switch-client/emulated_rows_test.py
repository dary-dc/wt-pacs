#!/usr/bin/env python3
"""emulated_rows.py's claims on hand-made rows. Run: python3 lab/switch-client/emulated_rows_test.py"""

import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import emulated_rows  # noqa: E402

failed = False


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def one(rows):
    emulated_rows.server_hello_psk = lambda path: {}
    with tempfile.TemporaryDirectory() as tmp:
        run = Path(tmp)
        s = 1_000_000_000
        (run / "switch.tsv").write_text("".join(f"{m}\t{m}\t{name}\n" for m, name in (
            (1000 * s, "start lost-500 D1 pace settle_ms=800"), (1007_500_000_000, "wifi_lost"),
            (1008 * s, "default_cell"), (1008_002_000_000, "switched"), (1050 * s, "end"))))
        lines = ["\t".join(map(str, row)) for row in [(7_400_000, "netlink", "-", "-", "del_addr")] + rows]
        (run / "rows.tsv").write_text("t_us\tevent\tframe\tsize\tnote\n" + "\n".join(lines) + "\n")
        return emulated_rows.one(run, run / "server.log")


def a_reask_does_not_restart_the_wait():
    """A frame asked before a switch and asked again on the new connection waits from the switch, the later of the
    two: 690 ms to its last byte, not the 90 ms from its re-ask."""
    out = one([(7_300_000, "ask", 8, "-", "conn=0"), (7_902_000, "dial", "-", "-", "conn=1"),
               (8_000_000, "ask", 8, "-", "conn=1"), (8_080_000, "first_byte", 8, "-", "-"),
               (8_090_000, "last_byte", 8, 86803, "-"), (9_000_000, "end", "-", "-", "done conns=2")])
    check(out.get("frame") == 8, f"the frame asked before the switch is the one timed ({out.get('frame')})")
    check(out.get("a_ms") == -100, f"its ask is the first, 100 ms before the switch ({out.get('a_ms')})")
    check(out.get("wait_ms") == 690, f"the wait runs from the switch, 690 ms ({out.get('wait_ms')})")
    check(out.get("land_ms") == 690, f"it lands 690 ms after the switch ({out.get('land_ms')})")


def an_ask_after_the_switch_waits_from_itself():
    """A frame first asked 200 ms after the switch waits from that ask, 100 ms, and lands 300 ms after the switch."""
    out = one([(7_600_000, "ask", 9, "-", "conn=1"), (7_650_000, "ask", 9, "-", "conn=1"),
               (7_690_000, "first_byte", 9, "-", "-"), (7_700_000, "last_byte", 9, 83851, "-"),
               (9_000_000, "end", "-", "-", "done conns=1")])
    check(out.get("wait_ms") == 100, f"the wait runs from its first ask, 100 ms ({out.get('wait_ms')})")
    check(out.get("land_ms") == 300, f"it lands 300 ms after the switch ({out.get('land_ms')})")


def main():
    a_reask_does_not_restart_the_wait()
    an_ask_after_the_switch_waits_from_itself()
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
