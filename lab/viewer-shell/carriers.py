"""The carrier of each visit, from the packets the host saw: carriers.py ROWS.jsonl DUMP.txt

DUMP is `tcpdump -nn -tt` of the server's ports. A connection is one client port to SERVER_PORT (UDP: QUIC; TCP: the
server's WebSocket, or WebKit's WebTransport over TCP, which the server refuses at TLS) or to the fallback's forwarder;
it carried frames when the server sent it CARRIED bytes or more. Each is counted in the visit its first packet falls in.
The forwarder's own leg to SERVER_PORT is a TCP connection too, so a direct one is those to SERVER_PORT less the
forwarder's. docs/native/evidence/viewer-over-its-own-webtransport.md §The visits and the passes.
"""
import json
import re
import sys
from collections import defaultdict

SERVER_PORT, FALLBACK_PORT = 4433, 4434
CARRIED = 64 * 1024
PACKET = re.compile(r"^(\d+\.\d+) .*?IP6? \S+?\.(\d+) > \S+?\.(\d+): (UDP|Flags \[([^\]]*)\])(?:.*length (\d+))?")


def connections(dump):
    """(first time, kind, server bytes) per connection; kind quic, unanswered (QUIC to the forwarder), tcp or forwarder."""
    first, sent = {}, defaultdict(int)
    for line in open(dump):
        m = PACKET.match(line)
        if not m:
            continue
        t, sport, dport, length = float(m[1]), int(m[2]), int(m[3]), int(m[6] or 0)
        proto = "udp" if m[4] == "UDP" else "tcp"
        if dport in (SERVER_PORT, FALLBACK_PORT):
            first.setdefault((proto, sport, dport), t)
        elif sport in (SERVER_PORT, FALLBACK_PORT):
            sent[(proto, dport, sport)] += length
    kind = {("udp", SERVER_PORT): "quic", ("udp", FALLBACK_PORT): "unanswered", ("tcp", SERVER_PORT): "tcp", ("tcp", FALLBACK_PORT): "forwarder"}
    return [(t, kind[(p, port)], sent[(p, client, port)]) for (p, client, port), t in first.items() if (p, port) in kind]


def main(rows_path, dump):
    found = connections(dump)
    table = defaultdict(lambda: defaultdict(int))
    for line in open(rows_path):
        row = json.loads(line)
        if "start" not in row:
            continue
        c = table[(row["system"], row["runtime"], row.get("link", "ws"), row["visit"])]
        c["visits"] += 1
        for t, kind, sent in found:
            if row["start"] <= t <= row["end"] + 1:
                c[kind] += 1
                c[kind + " carried"] += sent >= CARRIED
    print("| system | runtime | arm | visit | visits | QUIC: dialled, carried | TCP direct: dialled, carried | TCP via the forwarder: dialled, carried | QUIC unanswered |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for key in sorted(table):
        c = table[key]
        tcp, tcp_carried = c["tcp"] - c["forwarder"], c["tcp carried"] - c["forwarder carried"]
        print(f"| {' | '.join(key)} | {c['visits']} | {c['quic']}, {c['quic carried']} | {tcp}, {tcp_carried} | {c['forwarder']}, {c['forwarder carried']} | {c['unanswered']} |")


if __name__ == "__main__":
    main(*sys.argv[1:])
