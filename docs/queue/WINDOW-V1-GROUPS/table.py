"""sizes.jsonl as the answer's tables: G 1 ÷ G 8 bytes per (set, Q), and G 8's keyframe ÷ its median inter frame.

usage: python3 table.py sizes.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

rows = defaultdict(dict)
for line in open(sys.argv[1]):
    r = json.loads(line)
    rows[r["set"]][(r["q"], r["g"])] = r

for s, cells in rows.items():
    qs = sorted({q for q, _ in cells})
    parts = []
    for q in qs:
        one, eight = cells.get((q, 1)), cells.get((q, 8))
        if not (one and eight):
            continue
        sizes = eight["sizes"]
        keys = [b for i, b in enumerate(sizes) if i % 8 == 0]
        inter = [b for i, b in enumerate(sizes) if i % 8]
        parts.append(f"Q {q}: x{one['bytes'] / eight['bytes']:.3f} ({one['bytes'] / 1e6:.3f} / {eight['bytes'] / 1e6:.3f} MB,"
                     f" K/P {statistics.median(keys) / statistics.median(inter):.2f})")
    print(f"{s} ({len(next(iter(cells.values()))['sizes'])} frames): " + "; ".join(parts))
