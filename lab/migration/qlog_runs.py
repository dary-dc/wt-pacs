"""Each connection's received 1-RTT packet numbers in a qlog file, as unbroken runs with their times (ms): README.md."""
import gzip
import json
import sys


def runs(path):
    connections = {}
    with gzip.open(path, "rt") if path.endswith(".gz") else open(path) as f:
        for line in f:
            event = json.loads(line.lstrip("\x1e"))
            header = event.get("data", {}).get("header", {})
            if event.get("name") == "transport:packet_received" and header.get("packet_type") == "1RTT":
                connections.setdefault(event["group_id"], []).append((event["time"], header["packet_number"]))
    for connection, packets in connections.items():
        print(f"  connection {connection}: {len(packets)} 1-RTT packets received")
        first = last = packets[0]
        for packet in packets[1:] + [None]:
            if packet is None or packet[1] != last[1] + 1:
                print(f"    numbers {first[1]}..{last[1]} at {first[0]:.1f}..{last[0]:.1f} ms")
                first = packet
            last = packet

for path in sys.argv[1:]:
    print(path)
    runs(path)
