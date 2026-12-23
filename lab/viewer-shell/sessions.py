"""Each relay session of a run, with the visit it fell in: sessions.py ROWS.jsonl RELAY.log (rows with start and end)."""
import json
import re
import sys
from collections import defaultdict

rows = [json.loads(line) for line in open(sys.argv[1])]
sessions = defaultdict(lambda: {"opened": None, "ask": None, "from": set(), "to": set(), "asks": 0, "end": None})
for line in open(sys.argv[2]):
    m = re.match(r"([\d.]+) session (\d+) (.*)", line.rstrip())
    if not m:
        continue
    t, s, what = float(m[1]), sessions[int(m[2])], m[3]
    if what.startswith("opened"):
        s["opened"], s["ask"] = t, what.split("ask ", 1)[1]
    elif m2 := re.fullmatch(r"(from the server|to the page): frame (\d+)", what):
        s["from" if m2[1] == "from the server" else "to"].add(int(m2[2]))
    elif what.startswith("from the page"):
        s["asks"] += 1
    elif what.startswith("ended"):
        s["end"] = f"{t - s['opened']:.0f} s, {what[7:]}" if s["opened"] else what[7:]
for n, s in sorted(sessions.items()):
    visit = [f"{r['runtime']} round {r['round']} {r['visit']}" for r in rows
             if s["opened"] and r["start"] <= s["opened"] <= r["end"] + 1]
    missing = sorted(s["from"] - s["to"])
    print(f"{n}\t{', '.join(visit) or '?'}\task {s['ask']}\tfrom the server {len(s['from'])}\tto the page {len(s['to'])}"
          f"{f' (not forwarded: {missing})' if missing else ''}\tasks {s['asks']}\tended {s['end']}")
