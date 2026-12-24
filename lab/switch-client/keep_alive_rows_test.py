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


def run_rows(run, end, resumed):
    run.mkdir(parents=True)
    rows = [(1000, "netlink", "-", "-", "del_addr"), (1300, "netlink", "-", "-", "new_route"),
            (1300, "change", "-", "-", "os src=10.1.0.2->10.2.0.2"), (900, "last_byte", "7", "1", "-")]
    rows += [(1300 + 1_500_000, "last_byte", "8", "1", "-")] if resumed else []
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
        check(got == [["0", "C0-ka", "done", "5", "0.0", "1500"], ["0", "C0", "timeout", "5", "0.0", "-"]],
              f"emulated.py's layout, two runs in order: {got}")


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
sys.exit(1 if failed else 0)
