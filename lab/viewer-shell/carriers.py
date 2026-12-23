"""The carrier of each visit, from the packets the host saw: carriers.py ROWS.jsonl DUMP.txt

DUMP is `tcpdump -nn -tt` of the server's ports: a QUIC dial is a new UDP source to SERVER_PORT, a WebSocket dial a
SYN to SERVER_PORT or to the fallback's forwarder, counted between each row's start and end. The forwarder's own leg is
a SYN to SERVER_PORT too, so a direct WebSocket dial is one to SERVER_PORT less those through the forwarder.
docs/native/evidence/viewer-over-its-own-webtransport.md §The visits and the passes.
"""
import json
import re
import sys
from collections import defaultdict

SERVER_PORT, FALLBACK_PORT = 4433, 4434
PACKET = re.compile(r"^(\d+\.\d+) .*?IP6? (\S+)\.(\d+) > \S+\.(\d+): (UDP|Flags \[S\],)")


def dials(dump):
    """Each dial once: (time, carrier) at its first packet."""
    seen, out = set(), []
    for line in open(dump):
        m = PACKET.match(line)
        if not m:
            continue
        t, src, sport, dport, kind = float(m[1]), m[2], m[3], int(m[4]), m[5]
        carrier = {("UDP", SERVER_PORT): "quic", ("Flags [S],", SERVER_PORT): "ws", ("Flags [S],", FALLBACK_PORT): "ws via forwarder"}.get((kind, dport))
        if carrier and (src, sport, dport, kind) not in seen:
            seen.add((src, sport, dport, kind))
            out.append((t, carrier))
    return out


def main(rows_path, dump):
    found = dials(dump)
    table = defaultdict(lambda: defaultdict(int))
    for line in open(rows_path):
        row = json.loads(line)
        if "start" not in row:
            continue
        key = (row["system"], row["runtime"], row.get("link", "ws"), row["visit"])
        table[key]["visits"] += 1
        for t, carrier in found:
            if row["start"] <= t <= row["end"] + 1:
                table[key][carrier] += 1
    print("| system | runtime | arm | visit | visits | QUIC dials | WebSocket dials, direct | WebSocket dials via the forwarder |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for key in sorted(table):
        c = table[key]
        print(f"| {' | '.join(key)} | {c['visits']} | {c['quic']} | {c['ws'] - c['ws via forwarder']} | {c['ws via forwarder']} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
