"""What the server saw in the change visit: each source address of the datagrams sent to it, in the order they first
came, with how many came before and after the runner turned Wi-Fi off.
  python3 saw.py SERVER-SAW.txt     tcpdump -nn -q lines, '--- wifi off' marking the change"""
import json
import re
import sys

sources, after = {}, False
for line in open(sys.argv[1]):
    if line.startswith("--- wifi off"):
        after = True
        continue
    found = re.search(r"IP6? (\S+) > \S+: UDP", line)
    if found:
        counts = sources.setdefault(found.group(1), {"before": 0, "after": 0})
        counts["after" if after else "before"] += 1
print(json.dumps([{"source": s, **c} for s, c in sources.items()]))
