#!/usr/bin/env python3
"""fill_moves_rows.py's claims on hand-made rows and captures. Run: python3 lab/switch-client/fill_moves_rows_test.py"""

import contextlib
import io
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fill_moves_rows  # noqa: E402

failed = False
LOST_S = 1_000_000.0
SERVER = "10.9.0.1"


def check(ok, what):
    global failed
    print(("ok   " if ok else "FAIL ") + what)
    failed |= not ok


def ip4(src, dst):
    addr = lambda a: bytes(map(int, a.split(".")))  # noqa: E731
    return b"\x45" + bytes(11) + addr(src) + addr(dst) + bytes(8)


def nflog_pcap(path, packets):
    """An NFLOG pcap as tcpdump -i nflog writes it: a prefix TLV, then the payload TLV, each padded to 4 bytes."""
    out = bytearray(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 239))
    for at_s, src, dst in packets:
        prefix = b"x\x00"
        payload = ip4(src, dst)
        record = b"\x02\x00\x00\x07" + struct.pack("<HH", 4 + len(prefix), 10) + prefix + bytes(2)
        record += struct.pack("<HH", 4 + len(payload), 9) + payload
        sec, usec = int(at_s), round((at_s - int(at_s)) * 1e6)
        out += struct.pack("<IIII", sec, usec, len(record), len(record)) + record
    path.write_bytes(bytes(out))


def run_files(run, end, packets, server_log=None):
    run.mkdir(parents=True)
    rows = [(1000, "netlink", "-", "-", "del_addr"), (2500, "netlink", "-", "-", "new_route"),
            (2500, "change", "-", "-", "os src=10.1.0.2->10.2.0.2"), (2_000_000, "end", "-", "-", end)]
    (run / "rows.tsv").write_text("t_us\tevent\tframe\tbytes\tnote\n" + "".join(
        "\t".join(map(str, r)) + "\n" for r in rows))
    (run / "switch.tsv").write_text(f"1\t{int((LOST_S - 5) * 1e9)}\tstart lost-0 C0 fill settle_ms=0\n"
                                    f"2\t{int(LOST_S * 1e9)}\twifi_lost\n3\t{int((LOST_S + 0.001) * 1e9)}\tdefault_cell\n")
    if packets is not None:
        nflog_pcap(run / "client.pcap", packets)
    if server_log is not None:
        (run / "server.log").write_text(server_log)


def table(out):
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        fill_moves_rows.main(out)
    return [line.split("\t") for line in printed.getvalue().splitlines()[1:]]


def test_capture_from_wifi_lost():
    """The client's first send from `cell` and first receipt on it are timed from emulated.py's `wifi_lost` step;
    sends before Wi-Fi lost or from Wi-Fi's address do not count, and the sends from `cell` before the first receipt do."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n0\tC0@new\t0\t0\n")
        run_files(out / "00-C0@new", "done twice=0 udp_rx=1 pings=4 conns=1", [
            (LOST_S - 0.5, "10.2.0.2", SERVER), (LOST_S + 0.010, "10.1.0.2", SERVER),
            (LOST_S + 0.0705, "10.2.0.2", SERVER), (LOST_S + 0.090, "10.2.0.2", SERVER),
            (LOST_S + 0.1505, SERVER, "10.2.0.2"), (LOST_S + 0.160, "10.2.0.2", SERVER)],
            "migration initiated\nnew path validated\n")
        got = table(out)
        check(got == [["0", "new", "C0", "done", "4", "0.0", "-", "-", "70.5", "150.5", "2", "1"]],
              f"one run, its build and arm apart, the capture from Wi-Fi lost: {got}")


def test_old_client_dead():
    """A client before the keep-alive writes no `pings=`, read as "-"; a run that never sends from `cell` reads "-" for
    both times and 0 sends; a run with no capture or server log reads "-" there and is not dropped."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        (out / "order.tsv").write_text("# seed 1\n0\tC0@old\t0\t0\n0\tC0@old-client\t0\t0\n")
        run_files(out / "00-C0@old", "timeout twice=0 udp_rx=702216 conns=1",
                  [(LOST_S + 0.2, "10.1.0.2", SERVER)], "")
        run_files(out / "00-C0@old-client", "timeout twice=0 udp_rx=1 conns=1", None)
        got = [row[1:5] + row[8:] for row in table(out)]
        check(got == [["old", "C0", "timeout", "-", "-", "-", "0", "0"],
                      ["old-client", "C0", "timeout", "-", "-", "-", "0", "-"]],
              f"an old client's dead run, then one with no capture: {got}")


test_capture_from_wifi_lost()
test_old_client_dead()
sys.exit(1 if failed else 0)
