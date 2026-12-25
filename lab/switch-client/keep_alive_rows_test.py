#!/usr/bin/env python3
"""keep_alive_rows.py's claims on hand-made rows. Run: python3 lab/switch-client/keep_alive_rows_test.py"""

import contextlib
import io
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import keep_alive_rows  # noqa: E402

failed = False


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def run_rows(run, end, resumed, change=1300):
    run.mkdir(parents=True)
    rows = [(500, "netlink", "-", "-", "new_link"), (1000, "netlink", "-", "-", "del_addr"),
            (2000, "netlink", "-", "-", "del_route"), (1300, "netlink", "-", "-", "new_route"),
            (change, "change", "-", "-", "os src=10.1.0.2->10.2.0.2"), (900, "last_byte", "7", "1", "-")]
    rows += [(change + 1_500_000, "last_byte", "8", "1", "-")] if resumed else []
    rows += [(2_000_000, "end", "-", "-", f"{end} twice=0 udp_rx=1 pings=5 conns=1")]
    (run / "rows.tsv").write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join(
        "\t".join(map(str, r)) + "\n" for r in rows))


def table(out):
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        keep_alive_rows.main(out)
    return [line.split("\t") for line in printed.getvalue().splitlines()[1:]]


def test_emulated_layout():
    """emulated.py's order.tsv (one run per line: round, arm, settle_ms, exit code) is read run by run, from the
    zero-padded run directories, in the order run; a run's end, pings, route and resume are its own."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n0\tC0-ka\t0\t0\n0\tC0\t0\t1\n")
        run_rows(out / "00-C0-ka", "done", True)
        run_rows(out / "00-C0", "timeout", False)
        got = table(out)
        check(got == [["0", "C0-ka", "done", "5", "0.0", "1500", "1500"], ["0", "C0", "timeout", "5", "0.0", "-", "-"]],
              f"emulated.py's layout, two runs in order: {got}")


def test_resume_from_lost():
    """Each arm's resume is also timed from one origin, the client's netlink del_addr (Wi-Fi lost), not a warm-up
    netlink row before it: a change 90 ms after Wi-Fi lost resumes 90 ms later on that clock than on its own."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n0\tE-err\t0\t0\n")
        run_rows(out / "00-E-err", "done", True, change=91_000)
        got = table(out)[0][5:]
        check(got == ["1500", "1590"], f"resume from the change, then from Wi-Fi lost: {got}")


def test_killed_run():
    """A run killed by a signal (exit code -9) is still read as emulated.py's layout."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n2\tC0\t0\t-9\n")
        run_rows(out / "02-C0", "timeout", False)
        got = [row[:3] for row in table(out)]
        check(got == [["2", "C0", "timeout"]], f"a killed run in emulated.py's layout: {got}")


def test_cell_layout():
    """keep_alive_cell.sh's order.tsv (a round's arms on one line) is read as before, one line per arm."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n3\tE-err\tC0\n")
        run_rows(out / "3-E-err", "done", True)
        run_rows(out / "3-C0", "done", False)
        got = [row[:3] for row in table(out)]
        check(got == [["3", "E-err", "done"], ["3", "C0", "done"]], f"keep_alive_cell.sh's layout: {got}")


test_emulated_layout()
test_cell_layout()
test_resume_from_lost()
test_killed_run()
sys.exit(1 if failed else 0)
