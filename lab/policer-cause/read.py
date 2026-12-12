#!/usr/bin/env python3
"""POLICER-CAUSE's rule (lab/policer-cause/rule.md) applied to run.mjs's rows.

usage: read.py ROWS.jsonl [ROWS.jsonl ...]   prints step 1's verdict per arm, then step 2's readings per slow visit
"""
import json
import statistics
import sys


def load(paths):
    rows = []
    for p in paths:
        with open(p) as f:
            rows += [json.loads(line) for line in f if line.strip()]
    return rows


CENSOR_MS = 180000  # run.mjs's wait: a visit that timed out counts as this, slower than any it measured


def times(rows, label, form, cell="P"):
    """Cell P's first picture (a timeout censored at CENSOR_MS), else the fill."""
    out = []
    for r in rows:
        if r["label"] != label or r["form"] != form or r["cell"] != cell:
            continue
        if cell == "P" and "Timeout" in (r.get("error") or ""):
            out.append(CENSOR_MS)
        elif not r.get("error") and r.get("firstMs" if cell == "P" else "fillMs") is not None:
            out.append(r["firstMs" if cell == "P" else "fillMs"])
    return out


def reproduced(pol, sh):
    """Step 1: POL10's median at least x4 SH10's, and every POL10 round slower than the slowest SH10 round."""
    if not pol or not sh:
        return None
    return statistics.median(pol) >= 4 * statistics.median(sh) and min(pol) > max(sh)


def intervention(off, on):
    """Step 3: `holds` if off's median is at most half on's and every off round beats on's median; `refuted` within x0.8-1.25."""
    if not off or not on:
        return None
    m_on, ratio = statistics.median(on), statistics.median(off) / statistics.median(on)
    if ratio <= 0.5 and max(off) < m_on:
        return "holds"
    if 0.8 <= ratio <= 1.25:
        return "refuted"
    return "not decided"


def readings(r):
    """Step 2's readings for one visit, summed over its two sessions."""
    path = r.get("path") or []
    total = lambda k: sum(s.get(k, 0) for s in path)
    losses = r.get("losses") or []
    cc = r.get("cc") or []
    drops = r.get("drops") or {}
    return {
        "C1_lost_bytes": sum(x["lostBytes"] for x in losses), "C1_policed": drops.get("policer", {}).get("n", 0),
        "C3_persistent": sum(x["persistent"] for x in losses),
        "C3_window_after_min": min([x["windowAfterMin"] for x in losses if x["windowAfterMin"] is not None], default=None),
        "C4_black_holes": total("black_holes"),
        "C5_blocked": total("data_blocked_tx") + total("stream_data_blocked_tx"),
        "C6_gaps_over_1s": [g for x in cc for g in x["gapsOver1s"]],
        "longest_drop_run": drops.get("longestRun", 0),
    }


def main(paths):
    rows = load(paths)
    labels = sorted({r["label"] for r in rows})
    for label in labels:
        pol, sh = times(rows, label, "POL10"), times(rows, label, "SH10")
        med = lambda v: round(statistics.median(v)) if v else None
        errors = sum(1 for r in rows if r["label"] == label and r.get("error"))
        print(f"{label}: P POL10 n={len(pol)} median={med(pol)} {sorted(round(x) for x in pol)}; "
              f"SH10 n={len(sh)} median={med(sh)} {sorted(round(x) for x in sh)}; "
              f"ratio={round(statistics.median(pol) / statistics.median(sh), 2) if pol and sh else None}; "
              f"reproduced={reproduced(pol, sh)}; errors={errors}")
        policed_sh = sum((r.get("drops") or {}).get("policer", {}).get("n", 0) for r in rows if r["label"] == label and r["form"] == "SH10")
        print(f"  check: SH10 policed packets {policed_sh} (want 0)")
        slow = [r for r in rows if r["label"] == label and r["form"] == "POL10" and sh
                and (r.get("firstMs") or CENSOR_MS) > 4 * statistics.median(sh)]
        for r in slow:
            print(f"  slow round {r['round']} {r['cell']} first {round(r.get('firstMs') or CENSOR_MS)} ms: {json.dumps(readings(r))}")


if __name__ == "__main__":
    main(sys.argv[1:])
