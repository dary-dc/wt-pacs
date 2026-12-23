"""The WebView's own QUIC migration events, counted from a Chromium net log (h3_switch.sh keeps the last round's).

Usage: python3 netlog_migration.py NETLOG.json.gz
"""
import collections, gzip, json, sys

raw = gzip.open(sys.argv[1], "rt").read().rstrip()
# A WebView killed mid-write leaves the log's last event and its closing brackets off.
log = json.loads(raw if raw.endswith("}") else raw.rstrip(",") + "]}")
names = {v: k for k, v in log["constants"]["logEventTypes"].items()}
offset = int(log["constants"]["timeTickOffset"])
seen = collections.Counter(names[e["type"]] for e in log["events"] if names[e["type"]].startswith("QUIC_CONNECTION_MIGRATION"))
times = [offset + int(e["time"]) for e in log["events"]]
print(f"events {len(times)} from unix_ms {min(times)} to {max(times)}")
for name, n in sorted(seen.items()):
    print(n, name)
