"""The stop's rule, form by form: docs/client/evidence/exact-stream-stopped-on-leaving.md §The rule. For each ruled reading,
PRS's round-paired median Δ against PR, its 95 % bootstrap interval, n, the margin (10 % of PR's median), and the verdict;
then the form's state; then the bytes the stop sent for nothing.

    python3 lab/stop-on-leave/rule.py rows.jsonl [more.jsonl ...]
"""
import json
import random
import statistics
import sys

BOOT = 10000
ARM, REF = "PRS", "PR"


def value(row, key):
    if key == "linkBytes" and (row.get("refillCapped") or not row.get("fillDone")):
        return None
    return row.get(key)


def interval(deltas, rng):
    meds = sorted(statistics.median(rng.choices(deltas, k=len(deltas))) for _ in range(BOOT))
    return meds[int(0.025 * BOOT)], meds[int(0.975 * BOOT) - 1]


def paired(good, form, cell, key):
    here = [r for r in good if r["form"] == form and r["cell"] == cell]
    base = {r["round"]: r for r in here if r["label"] == REF}
    pairs = [(value(r, key), value(base[r["round"]], key)) for r in here if r["label"] == ARM and r["round"] in base]
    return [(a, b) for a, b in pairs if a is not None and b is not None]


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if not r.get("error") and not r.get("void")]
    rng = random.Random(1223)
    for form in sorted({r["form"] for r in rows}):
        got, wide, short = {}, False, False
        for key, cell in (("xMs", "X"), ("jumpMs", "XJ"), ("linkBytes", "XJ")):
            pairs = paired(good, form, cell, key)
            short |= len(pairs) < 8
            if len(pairs) < 2:
                print(f"{form} {key} ({cell}): n {len(pairs)}")
                continue
            deltas = [a - b for a, b in pairs]
            lo, hi = interval(deltas, rng)
            med_ref = statistics.median(b for _, b in pairs)
            margin = 0.1 * med_ref
            if key == "linkBytes":
                got[key] = "pass" if lo <= 0 else "FAIL"
                extra = ""
            else:
                wide |= hi - lo > 2 * margin
                if key == "xMs":
                    got[key] = "pass" if hi < margin else "FAIL"
                else:
                    got[key] = "below" if hi < 0 else "slower" if lo > margin else "no gain"
                extra = f" margin {margin:.0f} width {hi - lo:.0f}"
            print(f"{form} {key} ({cell}): n {len(pairs)} PR median {med_ref:.0f} Δ {statistics.median(deltas):.0f} [{lo:.0f}, {hi:.0f}]{extra} {got[key]}")
        if short or len(got) < 3:
            state = "short of 8 pairs"
        elif wide:
            state = "wide: add rounds"
        else:
            state = f"J1 {got['jumpMs']}, press {got['xMs']}, link bytes {got['linkBytes']}"
        print(f"{form}: {state}; kept {sum(1 for r in good if r['form'] == form)} of {sum(1 for r in rows if r['form'] == form)}")
        stopped = [r["exactUdpTxBytes"] for r in good if r["form"] == form and r["label"] == ARM and r["cell"] == "XJ" and r.get("exactStops")]
        whole = [r["exactUdpTxBytes"] for r in good if r["form"] == form and r["label"] == REF and r["cell"] == "XJ" and r.get("exactUdpTxBytes")]
        if stopped:
            print(f"{form} sent for nothing: {len(stopped)} of the stop's XJ visits stopped the exact stream, its session's median {statistics.median(stopped):.0f} B; PR's exact session {statistics.median(whole) if whole else 0:.0f} B")


if __name__ == "__main__":
    main(sys.argv[1:])
