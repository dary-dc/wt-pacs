"""The keep-ahead depth's medians per cell and arm, each against N, and the rule's reading. docs/client/evidence/keep-ahead-depth.md §4, §6, §9

    python3 lab/keep-ahead-depth/summary.py ROWS.jsonl [...]
"""
import json
import statistics
import sys

ONE_STEP = {"JUMP", "JUMPMOVE", "RETURN"}
JUMPS = {"JUMP", "JUMPMOVE"}
SLOW_MS = 900  # the jump's two modes: none of §6 and §7.1's jumps falls between 877 and 1 028 ms
FRAME_MB = 23_206_924 / 50 / 1e6  # dbts_b1-q8-g8: the bundle's frame bytes, mean
CANDIDATES = ("W", "WS", "K2S", "WC", "K2C", "K2O")
SHOWN = {"SCROLL": 50, "SIL17": 50, "SIL30": 50, "JUMP": 2, "JUMPMOVE": 14, "RETURN": 31}  # distinct frames each path shows, frame 0 included


def wait(row):
    return row["steps"][-1] if row["cell"] in ONE_STEP else sum(row["steps"])


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    kept = [r for r in rows if not r.get("error") and not r.get("void") and r.get("steps")]
    print(f"{len(rows)} visits, {len(kept)} kept, {len(rows) - len(kept)} void or failed")
    cells = sorted({r["cell"] for r in kept}, key=["SCROLL", "SIL17", "SIL30", "JUMP", "JUMPMOVE", "RETURN"].index)
    arms = [a for a in ("N", "N2", "W", "NS", "WS", "K2S", "WC", "K2C", "K2O") if any(r["label"] == a for r in kept)]
    med = {}
    print("\n| cell | arm | n | wait ms | − N | steps ≥ 100 ms | MB | − N MB | never shown MB |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for c in cells:
        for a in arms:
            got = [r for r in kept if r["cell"] == c and r["label"] == a]
            if not got:
                continue
            w = statistics.median(wait(r) for r in got)
            slow = statistics.median(sum(s >= 100 for s in r["steps"]) for r in got)
            mb = statistics.median((r.get("arrivals") or {}).get("bytes", 0) / 1e6 for r in got)
            unseen = mb - SHOWN[c] * FRAME_MB
            med[c, a] = (w, mb)
            n_w, n_mb = med.get((c, "N"), (w, mb))
            print(f"| {c} | {a} | {len(got)} | {w:.0f} | {w - n_w:+.0f} | {slow:.0f} | {mb:.1f} | {mb - n_mb:+.1f} | {unseen:.1f} |")
    print(f"\n| jump cell | arm | in the slow mode (≥ {SLOW_MS} ms) | the fast mode's median ms |\n| --- | --- | --- | --- |")
    for c in [c for c in cells if c in JUMPS]:
        for a in arms:
            jumps = [wait(r) for r in kept if r["cell"] == c and r["label"] == a]
            fast = [j for j in jumps if j < SLOW_MS]
            if jumps:
                print(f"| {c} | {a} | {len(jumps) - len(fast)} of {len(jumps)} | {statistics.median(fast) if fast else '—'} |")
    print("\nThe rule (§1): a wait of 100 ms or more removed in a cell, no jump more than 50 ms later, beyond the noise floor.")
    for a in CANDIDATES:
        if a not in arms:
            continue
        gains, costs = [], []
        for c in cells:
            if (c, a) not in med or (c, "N") not in med:
                continue
            floor = max(30, abs(med.get((c, "N2"), med[c, "N"])[0] - med[c, "N"][0]))
            d = med[c, a][0] - med[c, "N"][0]
            if d <= -100 and -d > floor:
                gains.append(f"{c} {d:+.0f}")
            if c in ONE_STEP and d > 50 and d > floor:
                costs.append(f"{c} {d:+.0f}")
        verdict = "passes" if gains and not costs else "fails"
        print(f"{a}: {verdict}; removes {', '.join(gains) or 'nothing'}; costs {', '.join(costs) or 'nothing'}")


if __name__ == "__main__":
    main(sys.argv[1:])
