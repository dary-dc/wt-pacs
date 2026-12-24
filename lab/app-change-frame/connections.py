"""The server's bytes to each connection of each visit, from a capture of the server's leg: one JSON line per visit.
  connections.py LEG.pcap OUT      OUT/<visit number>-<visit>/changes.jsonl as compose_change.sh leaves them
A connection is one client port; its bytes are IP-level, as the bucket counts them. Each connection's bytes are split
at the visit's marks: before the change, on cellular, and after Wi-Fi's return."""
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

ETHERNET = 14


def packets(pcap):
    with open(pcap, "rb") as f:
        magic, = struct.unpack("<I", f.read(24)[:4])
        nano = magic == 0xA1B23C4D
        while head := f.read(16):
            sec, frac, kept, length = struct.unpack("<IIII", head)
            frame = f.read(kept)
            ip = frame[ETHERNET:]
            if len(ip) < 20 or ip[9] != 17:
                continue
            port, = struct.unpack(">H", ip[(ip[0] & 15) * 4 + 2:][:2])
            yield sec * 1000 + frac / (1e6 if nano else 1e3), port, length - ETHERNET


def main(pcap, out):
    visits = sorted(Path(out).glob("*-*/"), key=lambda d: int(d.name.split("-")[0]))
    marks = {d.name: {m["event"]: m["at_ms"] for m in map(json.loads, open(d / "changes.jsonl"))} for d in visits}
    seen = defaultdict(lambda: {"bytes": 0, "first_ms": None, "last_ms": None, "phases": defaultdict(int)})
    for at, port, length in packets(pcap):
        visit = next((v for v, m in marks.items() if m["open"] <= at <= m["done"]), None)
        if visit is None:
            continue
        m = marks[visit]
        phase = ("after_wifi_back" if at >= m.get("wifi-enabled", float("inf")) else
                 "on_cellular" if at >= m.get("wifi-disabled", float("inf")) else "before_change")
        c = seen[(visit, port)]
        c["bytes"] += length
        c["first_ms"] = c["first_ms"] or at
        c["last_ms"] = at
        c["phases"][phase] += length
    for d in visits:
        m = marks[d.name]
        conns = sorted((c for (v, _), c in seen.items() if v == d.name), key=lambda c: c["first_ms"])
        print(json.dumps({"visit": d.name, "connections": [
            {"bytes": c["bytes"], "from_open_s": round((c["first_ms"] - m["open"]) / 1e3, 1),
             "to_open_s": round((c["last_ms"] - m["open"]) / 1e3, 1), **c["phases"]} for c in conns]}))


if __name__ == "__main__":
    main(*sys.argv[1:])
