"""The trial's rule, form by form: docs/client/evidence/one-connection-for-both-series.md §5. For each ruled reading, E's
round-paired median Δ, its 95 % bootstrap interval, n, the margin (10 % of the reference's median), and the verdict; then
whether the form is decided, or needs rounds (an interval against PR wider than twice its margin), or is short of 8 pairs.

    python3 lab/one-bundle/rule.py rows.jsonl [more.jsonl ...]
    ARM=PRS REF=E python3 lab/one-bundle/rule.py rows.jsonl   # another arm, against another arm in PR's place
    FIRST=E ...                                                # the first picture against another arm than REL
"""
import json
import os
import random
import statistics
import sys

BOOT = 10000
ARM, REF, FIRST = os.environ.get("ARM", "E"), os.environ.get("REF", "PR"), os.environ.get("FIRST", "REL")
# (reading, cells pooled, reference, ruled against a margin); link bytes: not above the reference beyond the interval.
RULED = [("xMs", ("X",), REF, True), ("jumpMs", ("XJ",), REF, True), ("firstShown", ("X", "XJ"), FIRST, True),
         ("linkBytes", ("X",), REF, False)]


def value(row, key):
    if key == "linkBytes" and (row.get("refillCapped") or not row.get("fillDone")):
        return None
    return row.get(key)


def interval(deltas, rng):
    meds = sorted(statistics.median(rng.choices(deltas, k=len(deltas))) for _ in range(BOOT))
    return meds[int(0.025 * BOOT)], meds[int(0.975 * BOOT) - 1]


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if not r.get("error") and not r.get("void")]
    rng = random.Random(1223)
    for form in sorted({r["form"] for r in rows}):
        verdicts, wide, short = [], False, False
        for key, cells, ref, margined in RULED:
            here = [r for r in good if r["form"] == form and r["cell"] in cells]
            base = {(r["cell"], r["round"]): r for r in here if r["label"] == ref}
            pairs = [(value(r, key), value(base[(r["cell"], r["round"])], key)) for r in here
                     if r["label"] == ARM and (r["cell"], r["round"]) in base]
            pairs = [(e, b) for e, b in pairs if e is not None and b is not None]
            if len(pairs) < 2:
                print(f"{form} {key} vs {ref}: n {len(pairs)}")
                short = True
                continue
            deltas = [e - b for e, b in pairs]
            lo, hi = interval(deltas, rng)
            med_ref = statistics.median(b for _, b in pairs)
            margin = 0.1 * med_ref
            ok = hi < margin if margined else lo <= 0
            if margined and ref == REF and hi - lo > 2 * margin:
                wide = True
            short |= len(pairs) < 8
            verdicts.append(ok)
            m = f" margin {margin:.0f} width {hi - lo:.0f}" if margined else ""
            print(f"{form} {key} vs {ref}: n {len(pairs)} ref median {med_ref:.0f} Δ {statistics.median(deltas):.0f} [{lo:.0f}, {hi:.0f}]{m} {'pass' if ok else 'FAIL'}")
        state = "short of 8 pairs" if short else "wide: add rounds" if wide else (f"{ARM} passes" if all(verdicts) else f"{ARM} fails")
        print(f"{form}: {state}; kept {sum(1 for r in good if r['form'] == form)} of {sum(1 for r in rows if r['form'] == form)}")


if __name__ == "__main__":
    main(sys.argv[1:])
