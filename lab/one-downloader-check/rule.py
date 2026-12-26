"""The final check's rule, form by form: docs/client/evidence/exact-frames-as-further-indexes.md §The final check. For each
reading, OD's round-paired median Δ against REL, its 95 % bootstrap interval, n, the margin and the verdict; then whether
the form is decided (every margined interval at most twice its margin wide) and, if so, whether OD is fine on it.

    python3 lab/one-downloader-check/rule.py rows.jsonl [more.jsonl ...]
"""
import json
import random
import statistics
import sys

BOOT = 10000
FRAME_MS = 17  # one paint at 60 Hz: a margin under it is below what a reader can see
# (reading, cells pooled, margined); sent per needed: a tie or better is OD not above REL beyond its interval.
RULED = [("firstShown", ("X", "XJ"), True), ("stepMs", ("X", "S"), True), ("xMs", ("X",), True), ("jumpMs", ("XJ",), True),
         ("sentPerNeeded", ("X",), False)]


def value(row, key):
    if key == "sentPerNeeded" and (row.get("refillCapped") or not row.get("fillDone")):
        return None
    return row.get(key)


def interval(deltas, rng):
    meds = sorted(statistics.median(rng.choices(deltas, k=len(deltas))) for _ in range(BOOT))
    return meds[int(0.025 * BOOT)], meds[int(0.975 * BOOT) - 1]


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if not r.get("error") and not r.get("void")]
    rng = random.Random(1225)
    for form in sorted({r["form"] for r in rows}):
        verdicts, wide = [], False
        for key, cells, margined in RULED:
            if not any(r["form"] == form and r["cell"] in cells for r in rows):
                continue
            here = [r for r in good if r["form"] == form and r["cell"] in cells]
            base = {(r["cell"], r["round"]): r for r in here if r["label"] == "REL"}
            pairs = [(value(r, key), value(base[(r["cell"], r["round"])], key)) for r in here
                     if r["label"] == "OD" and (r["cell"], r["round"]) in base]
            pairs = [(o, b) for o, b in pairs if o is not None and b is not None]
            if len(pairs) < 2:
                print(f"{form} {key}: n {len(pairs)}, not decided")
                wide = True
                continue
            deltas = [o - b for o, b in pairs]
            lo, hi = interval(deltas, rng)
            med_ref = statistics.median(b for _, b in pairs)
            margin = max(0.1 * med_ref, FRAME_MS) if margined else 0
            ok = hi < margin if margined else lo <= 0
            wide |= margined and hi - lo > 2 * margin
            verdicts.append(ok)
            fmt = ".0f" if margined else ".4f"
            m = f" margin {margin:.0f} width {hi - lo:.0f}" if margined else ""
            print(f"{form} {key}: n {len(pairs)} REL median {med_ref:{fmt}} OD−REL {statistics.median(deltas):{fmt}} [{lo:{fmt}}, {hi:{fmt}}]{m} {'tie or better' if ok else 'WORSE'}")
        state = "not decided: rounds owed" if wide else ("fine" if all(verdicts) else "not fine")
        print(f"{form}: {state}")


if __name__ == "__main__":
    main(sys.argv[1:])
