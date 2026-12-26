"""The bench's rows to each arm's price in seconds a GiB of its own bytes, beside the plain copy of the same bytes.

    python3 -I read.py rows.jsonl > table.md      exit 1 if any frame was not exact
"""
import json
import statistics
import sys

CODED = {"copy-coded", "slice-coded", "D", "decode"}
GIB = 2**30


def prices(rows):
    """Per arm: the median over rounds of each round's median price, s a GiB, and the rounds' range."""
    by = {}
    for r in rows:
        if r.get("kind") != "frame":
            continue
        for arm, ms in r["ms"].items():
            size = r["codedBytes"] if arm in CODED else r["decodedBytes"]
            by.setdefault(arm, {}).setdefault(r["round"], []).append(ms / 1000 * GIB / size)
    out = {}
    for arm, rounds in by.items():
        medians = [statistics.median(v) for v in rounds.values()]
        out[arm] = (statistics.median(medians), min(medians), max(medians))
    return out


def inexact(rows):
    frames = [r for r in rows if r.get("kind") == "frame"]
    return [r["index"] for r in frames if r["exact"] is False or not r["copyExact"] or r.get("uploadExact") is False]


def main(path):
    rows = [json.loads(line) for line in open(path)]
    p = prices(rows)
    for arm in sorted(p):
        mid, lo, hi = p[arm]
        base = p["copy-coded" if arm in CODED else "copy-kept"][0]
        print(f"| `{arm}` | {mid:.3f} ({lo:.3f}–{hi:.3f}) | {mid / base:.2f} |")
    bad = inexact(rows)
    frames = sum(r.get("kind") == "frame" for r in rows)
    print(f"\n{frames - len(bad)} of {frames} frames exact")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
