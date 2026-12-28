"""Each visit's dials, bytes sent for each byte needed, the ring's waits and its fill, from links.sh's rows.

    python3 lab/page-whole/android/redials.py OUT/rows.jsonl [NEEDED]    NEEDED, the series' envelope bytes (67 815 143)
docs/app/evidence/redial-while-the-page-holds-the-memory.md §Protocol.
"""

import json
import sys


def line(row, needed):
    wire = row.get("wire") or {}
    dials = (wire.get("alpn") or {}).get("wt-pacs/1", 0)
    sent = sum(n for _, n in wire.get("server_udp_bytes_by_s") or [])
    result = row.get("result") or {}
    ring = (result.get("carried") or {}).get("ringCounts") or {}
    page = result.get("page") or {}
    fill = page.get("result") if isinstance(page, dict) else None
    exact = f"{fill.get('exact')} of {fill.get('n')}" if isinstance(fill, dict) else "no result"
    return f"{row['visit']:10} dials {dials}  sent/needed {sent / needed:.3f}  waits {ring.get('waits')}  exact {exact}"


if __name__ == "__main__":
    needed = int(sys.argv[2]) if len(sys.argv) > 2 else 67_815_143
    for text in open(sys.argv[1]):
        print(line(json.loads(text), needed))
