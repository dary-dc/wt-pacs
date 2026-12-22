"""The medians of docs/transport/evidence/send-window-held.md §Results, from rows/window-*.jsonl.

    python3 lab/transport-waste/window_summary.py
"""
import glob
import json
import os
import statistics

ROWS = os.path.join(os.path.dirname(__file__), "rows")
ARMS = {"L-on": "D", "L-cwnd": "W"}
SIZES = json.load(open(os.path.join(os.path.dirname(__file__), "sizes.json")))
ASKED_FIRST = {*range(16), 25}


def cell(values):
    return f"{statistics.median(values):g} ({min(values):g}–{max(values):g})"


def main():
    for path in sorted(glob.glob(f"{ROWS}/window-*.jsonl")):
        rows = [json.loads(line) for line in open(path)]
        misses = [r for r in rows if r["session"].get("failed") or r["session"].get("unique") != 50]
        print(f"## {rows[0]['form']}  relay: {rows[0]['relay']}  misses: {len(misses)}")
        for series in ("exact", "view"):
            for arm, name in ARMS.items():
                got = [r for r in rows if r["series"] == series and r["arm"] == arm and r not in misses]
                if not got:
                    continue
                s = [r["session"] for r in got]
                p = [r["path"] for r in got]
                mb = lambda kb: round(kb / 1000, 1)
                filled = sum(n for i, n in enumerate(SIZES[series]) if i not in ASKED_FIRST)
                mbit = [round(filled * 8 / x["fill_ms"] / 1000, 1) for x in s]
                print(
                    f"{series:5} {name}  memory MB {cell([mb(r['hwm_rise_kb']) for r in got])}"
                    f" | fill ms {cell([x['fill_ms'] for x in s])}"
                    f" | ask ms {cell([statistics.median(x['asks']) for x in s])}"
                    f" | fill ask ms {cell([max(x['fill_asks']) for x in s])}"
                    f" | cwnd MB {cell([round(x['cwnd'] / 1e6, 2) for x in p])}"
                    f" | rtt ms {cell([round(x['rtt_us'] / 1000) for x in p])}"
                    f" | lost % {cell([round(100 * x['lost'] / x['sent']) for x in p])}"
                    f" | mtu {sorted({x['mtu'] for x in p})}"
                    f" | fill Mbit/s {cell(mbit)}"
                )


if __name__ == "__main__":
    main()
