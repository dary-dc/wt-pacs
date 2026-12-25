#!/usr/bin/env python3
"""The C0 fill cell of docs/native/evidence/c0-fill-moves.md: one line per run of emulated.py's `--builds` round.

  fill_moves_rows.py OUT   prints runs.tsv: round, build, arm, keep_alive_rows.py's columns, then from the client's
  capture the first send from `cell` and the first datagram received on it, in ms after Wi-Fi lost, and the client's
  sends from `cell` before that receipt; then the server's `migration initiated` lines
"""
import struct
import sys
from pathlib import Path

import keep_alive_rows

CELL = "10.2.0.2"
NFULA_PAYLOAD = 9


def nflog(path):
    """(realtime s, source, destination) per IPv4 datagram of an NFLOG pcap (linktype 239)."""
    data = path.read_bytes() if path.exists() else b""
    out, at = [], 24
    while at + 16 <= len(data):
        sec, usec, cap, _ = struct.unpack_from("<IIII", data, at)
        record = data[at + 16:at + 16 + cap]
        at += 16 + cap
        tlv = 4
        while tlv + 4 <= len(record):
            length, kind = struct.unpack_from("<HH", record, tlv)
            if length < 4:
                break
            if kind & 0x7FFF == NFULA_PAYLOAD and length >= 24:
                ip = record[tlv + 4:tlv + length]
                out.append((sec + usec / 1e6, ".".join(map(str, ip[12:16])), ".".join(map(str, ip[16:20]))))
            tlv += (length + 3) & ~3
    return out


def wifi_lost(switch_tsv):
    """CLOCK_REALTIME in s of emulated.py's `wifi_lost` step."""
    return next(int(r) / 1e9 for _, r, name in (line.split("\t", 2) for line in switch_tsv.read_text().splitlines())
                if name == "wifi_lost")


def capture(run):
    lost = wifi_lost(run / "switch.tsv")
    after = [p for p in nflog(run / "client.pcap") if p[0] >= lost]
    sent = [t for t, src, _ in after if src == CELL]
    received = [t for t, _, dst in after if dst == CELL]
    ms = lambda ts: f"{(ts[0] - lost) * 1000:.1f}" if ts else "-"  # noqa: E731
    before = sum(t < received[0] for t in sent) if received else len(sent)
    return ms(sent), ms(received), str(before)


def migrations(run):
    log = run / "server.log"
    return str(log.read_text().count("migration initiated")) if log.exists() else "-"


def main(out):
    print("round\tbuild\tarm\tend\tpings\troute_ms\tresume_ms\tresume_from_lost_ms"
          "\tfirst_cell_send_ms\tfirst_cell_receipt_ms\tcell_sends_before_receipt\tserver_migrations")
    for round_, name, run in keep_alive_rows.runs(out):
        arm, build = name.split("@")
        print(round_, build, arm, *keep_alive_rows.read(run / "rows.tsv"), *capture(run), migrations(run), sep="\t")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
