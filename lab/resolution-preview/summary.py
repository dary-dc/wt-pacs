#!/usr/bin/env python3
"""The run's paired ratios per cell (arm ÷ V within a round), read by the verdict rule written before the run: a ratio
decides where its rounds' range excludes 1 and its median lies outside V' ÷ V's range on that cell, else it ties.
docs/client/evidence/preview-vs-preview.md §7

    python3 lab/resolution-preview/summary.py rows.jsonl [predictions.json]    the phone's rows have no predictions file
"""
import json
import statistics
import sys
from collections import defaultdict


LINKS = ["CLEAN", "LTE", "LOSS"]


def void(r):
    """A load no median or ratio reads: failed, capped, or hidden at any moment (§13.6)."""
    return bool(r["errors"] or r["capped"] or r.get("hidden"))


def main(rows_path, predictions_path=None):
    rows = [json.loads(l) for l in open(rows_path) if l.strip()]
    run = [r for r in rows if r.get("kind") == "run"]
    loads = [r for r in rows if "arm" in r and not r.get("calibration")]
    pred = {(c["set"], c["screen"], c["link"]): c for c in json.load(open(predictions_path))["cells"]} if predictions_path else {}
    by = defaultdict(dict)
    for r in loads:
        by[(r["set"], r["screen"], r["link"], r["round"])][r["arm"]] = r
    cells = sorted({k[:3] for k in by}, key=lambda c: (LINKS.index(c[2]) if c[2] in LINKS else len(LINKS), c[2], c[1], c[0]))
    print(f"runs: {[(x.get('commit', '')[:9], x.get('chromium'), x.get('guard')) for x in run]}")
    bad = [r for r in loads if void(r) or r.get("saturated")]
    print(f"loads: {len(loads)}; with an error, capped, saturated or hidden: {len(bad)}")
    for r in bad:
        print(f"  {r['link']} {r['set']} {r['screen']} r{r['round']} {r['arm']}: capped={r['capped']} saturated={r.get('saturated')} hidden={bool(r.get('hidden'))} {'; '.join(r['errors'])[:160]}")
    out = []
    for cell in cells:
        rounds = [by[k] for k in sorted(by) if k[:3] == cell]

        def ratios(arm, clock, ref="V", ref_clock=None):
            v = []
            for g in rounds:
                a, b = g.get(arm), g.get(ref)
                if not a or not b or void(a) or void(b):
                    continue
                x, y = a.get(clock), b.get(ref_clock or clock)
                if x and y:
                    v.append(x / y)
            return v

        aa = {c: ratios("V'", c) for c in ("first", "viewable")}

        def read(v, clock):
            if len(v) < 2:
                return {"n": len(v), "verdict": "unread"}
            med, lo, hi = statistics.median(v), min(v), max(v)
            band = aa.get(clock) or []
            outside = not band or med < min(band) or med > max(band)
            verdict = "tie"
            if (hi < 1 or lo > 1) and outside:
                verdict = "below 1" if hi < 1 else "above 1"
            return {"n": len(v), "median": round(med, 3), "min": round(lo, 3), "max": round(hi, 3), "verdict": verdict}

        row = {"cell": "/".join(cell)}
        for clock in ("first", "viewable"):
            row[f"V'/V {clock}"] = read(aa[clock], clock)
            row[f"R/V {clock}"] = read(ratios("R", clock), clock)
            row[f"E/V {clock}"] = read(ratios("E", clock), clock)
        row["R/E exact"] = read(ratios("R", "exact", "E"), "exact")
        row["R/E bytes"] = read(ratios("R", "bytes", "E"), "bytes")
        for arm in ("V", "E", "R"):
            ms = {c: [g[arm][c] for g in rounds if arm in g and g[arm].get(c) and not void(g[arm])] for c in ("first", "viewable", "exact")}
            row[f"{arm} ms"] = {c: (round(statistics.median(v)) if v else None) for c, v in ms.items()}
        p = pred.get(cell)
        if p:
            row["predicted"] = p["predicted"] | {"side": p["viewableSide"], "G_Mbit": p["calibrated"]["G_Mbit"]}
        received = {g[a]["received"] for g in rounds for a in ("E", "R") if a in g and not void(g[a])}
        row["E/R received"] = sorted(received)
        dials = sorted(g[a]["dialMs"] for g in rounds for a in g if g[a].get("dialMs") is not None and not void(g[a]))
        if dials:
            row["dial ms"] = {"n": len(dials), "min": dials[0], "median": statistics.median(dials), "max": dials[-1]}
        out.append(row)
        print(json.dumps(row))
    return out


if __name__ == "__main__":
    main(*sys.argv[1:3])
