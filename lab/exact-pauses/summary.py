"""Each arm against the release, round-paired, per cell and reading: n, the median Δ, its 95 % bootstrap interval, and the
release's median. docs/design/exact-behind-fill.md §5 *The interval*; lab/exact-pauses/README.md.

    python3 summary.py rows.jsonl [more.jsonl ...]       each arm against REL
    REF=P python3 summary.py rows.jsonl                   each arm against P: whether B, R or P' adds to P
"""
import json
import os
import random
import statistics
import sys

READINGS = [("xMs", "press to lossless, ms"), ("jumpMs", "J1 during the pause, ms"), ("refillMs", "refill end after the press, ms"),
            ("firstShown", "first picture, ms"), ("twiceBytes", "bytes sent twice"),
            ("linkBytes", "server-to-page bytes on the link, X cells, refill not capped"), ("cpuServers", "the servers' CPU, s"),
            ("cpuWithRelay", "the servers' and C's relay's CPU, s")]
BOOT = 10000
REF = os.environ.get("REF", "REL")


def reading(row, key):
    if key == "twiceBytes":
        return row.get("server", {}).get("twiceBytes")
    cpu = row.get("cpu")
    if key in ("cpuServers", "cpuWithRelay"):
        return cpu and sum(v for k, v in cpu.items() if k != "one" or key == "cpuWithRelay")
    if key == "linkBytes" and (row["cell"] == "XJ" or row.get("refillCapped") or not row.get("fillDone")):
        return None
    return row.get(key)


def interval(deltas, rng):
    n = len(deltas)
    meds = sorted(statistics.median(rng.choices(deltas, k=n)) for _ in range(BOOT))
    return meds[int(0.025 * BOOT)], meds[int(0.975 * BOOT) - 1]


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if not r.get("error") and not r.get("void")]
    print(f"rows {len(rows)}, kept {len(good)}, errors {sum(1 for r in rows if r.get('error'))}, void {sum(1 for r in rows if r.get('void'))}")
    for r in rows:
        if r.get("error"):
            print(f"  miss: round {r['round']} {r['form']} {r['preset']} {r['cell']} {r['label']}: {r['error']}")
    cells = sorted({(r["preset"], r["cell"], r["form"]) for r in good}, key=lambda c: (c[0] != "nearby", c[1], c[2]))
    rng = random.Random(1222)
    print(f"preset cell form reading arm n {REF}_median delta_median lo hi beyond")
    for preset, cell, form in cells:
        here = [r for r in good if (r["preset"], r["cell"], r["form"]) == (preset, cell, form)]
        ref = {r["round"]: r for r in here if r["label"] == REF}
        for key, _ in READINGS:
            base = [reading(r, key) for r in ref.values() if reading(r, key) is not None]
            if not base:
                continue
            for arm in sorted({r["label"] for r in here} - {REF}):
                deltas = [reading(r, key) - reading(ref[r["round"]], key) for r in here
                          if r["label"] == arm and r["round"] in ref and reading(r, key) is not None and reading(ref[r["round"]], key) is not None]
                if len(deltas) < 2:
                    continue
                lo, hi = interval(deltas, rng)
                beyond = "faster" if hi < 0 else "slower" if lo > 0 else "tie"
                f = ".2f" if key.startswith("cpu") else ".0f"
                print(f"{preset} {cell} {form} {key} {arm} {len(deltas)} {statistics.median(base):{f}} "
                      f"{statistics.median(deltas):{f}} {lo:{f}} {hi:{f}} {beyond}")


if __name__ == "__main__":
    main(sys.argv[1:])
