# Cell T at 4x by its registered rule: docs/client/evidence/transferred-buffer-per-frame.md §Cell T at 4×
#   python3 lab/client-calls/cell_t_summary.py lab/viewer/rows/client-calls-t-4x.jsonl
import collections
import json
import statistics
import sys

T95 = {2: 12.71, 3: 4.30, 4: 3.18, 5: 2.78, 6: 2.57, 7: 2.45, 8: 2.36, 9: 2.31, 10: 2.26}
ARMS = {"t": "transfer", "s": "shared", "s2": "shared2", "ta": "transfer", "sa": "shared", "sa2": "shared2"}

rows = [json.loads(line) for line in open(sys.argv[1])]
cell = collections.defaultdict(dict)
bad = []
for r in rows:
    arm = ARMS[r["arm"]]
    cine = [s for s in r["samples"] if s["phase"] == "cine"]
    rate = (cine[-1]["decoded"] - r["fill"]) / (cine[-1]["s"] - r["samples"][0]["s"]) if cine else None
    cell[r["series"], r["round"]][arm] = dict(fill=r["fillMs"], first=r["firstPictureMs"], rate=rate, busy=r["samples"][0]["busy"])
    if r["error"] or r["capped"]:
        bad.append((r["series"], r["round"], arm, r["error"]))


def interval(xs):
    m = statistics.mean(xs)
    h = T95[len(xs)] * statistics.stdev(xs) / len(xs) ** 0.5 if len(xs) > 1 else float("nan")
    return f"mean {m:.3f}, 95 % {m - h:.3f}-{m + h:.3f}"


print(f"loads {len(rows)}, with an error or capped: {bad or 0}")
for series in sorted({k[0] for k in cell}):
    rs = [cell[k] for k in sorted(cell) if k[0] == series and len(cell[k]) == 3]
    ratio = lambda a, what: [r[a][what] / r["shared"][what] for r in rs]
    diff = lambda a, what: [r[a][what] - r["shared"][what] for r in rs]
    aa_fill, aa_first = statistics.median(ratio("shared2", "fill")), statistics.median(diff("shared2", "first"))
    tol_fill, tol_first = max(0.02, abs(aa_fill - 1)), max(16.7, abs(aa_first))
    t_fill, t_first = statistics.median(ratio("transfer", "fill")), statistics.median(diff("transfer", "first"))
    rate_t = statistics.median(r["transfer"]["rate"] for r in rs)
    rate_s = statistics.median(r["shared"]["rate"] for r in rs)
    busy = max(r["shared"]["busy"] or 0 for r in rs)
    holds = t_fill <= 1 + tol_fill and t_first <= tol_first and rate_t >= 0.95 * rate_s and not bad
    print(f"\n{series}: {len(rs)} rounds; shared median fill {statistics.median(r['shared']['fill'] for r in rs):.0f} ms, "
          f"first {statistics.median(r['shared']['first'] for r in rs):.0f} ms")
    print(f"  A/A shared2/shared fill median {aa_fill:.3f} ({interval(ratio('shared2', 'fill'))}); first diff median {aa_first:+.0f} ms")
    print(f"  tolerances: fill {tol_fill:.3f}, first {tol_first:.1f} ms")
    print(f"  transfer/shared fill median {t_fill:.3f} ({interval(ratio('transfer', 'fill'))}), faster in "
          f"{sum(x < 1 for x in ratio('transfer', 'fill'))} of {len(rs)}")
    print(f"  transfer-shared first median {t_first:+.0f} ms; ratio ({interval(ratio('transfer', 'first'))})")
    print(f"  cine decodes a second: transfer {rate_t:.2f}, shared {rate_s:.2f}; host busy at the fill, shared, max {busy}")
    print(f"  saturated: {busy > 0.9}; T at 4x {'holds' if holds else 'FAILS'}")
