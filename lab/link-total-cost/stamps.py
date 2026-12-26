"""Where an asked frame's wait goes through the app's carrier: each ask's hops from the visits' stamps,
docs/native/evidence/carrier-ask-wait.md §What is read.

  python3 -I stamps.py OUT > stamps.jsonl 2> stamps-verdict.json
"""
import json
import statistics
import sys
from pathlib import Path

# The hops' numbers: viewer-shell's Stamps.kt and carrier/src/stamps.rs.
HOPS = [(1, "on_message"), (2, "native_send"), (3, "heard"), (4, "written"), (5, "first_byte"), (6, "whole"), (7, "next"), (8, "posted")]


def hops_of(ask: dict, stamps: list) -> dict | None:
    """The ask's stamps in its own window, each the first of its hop after the one before; None if the carrier saw none."""
    start, end = ask["at"] * 1000, (ask["at"] + ask["ms"]) * 1000
    times, after = {"page_post": start}, start
    for hop, name in HOPS:
        t = next((t for h, t in stamps if h == hop and after <= t <= end), None)
        if t is None:
            if hop < 7:
                return None
            break
        times[name] = after = t
    times["page_receipt"] = end
    return times


def segments(times: dict) -> dict:
    """Consecutive differences in ms; a post the page did not need (the reader awake) leaves its hops out."""
    names = list(times)
    return {f"{a}_to_{b}": round((times[b] - times[a]) / 1000, 3) for a, b in zip(names, names[1:])}


def visit_rows(d: Path) -> list:
    visit = json.loads((d / "visit.json").read_text())
    result = visit.get("result") or {}
    drops = visit.get("udp_rcvbuf_errors") or [None, None]
    page = result.get("page") or {}
    stamps = sorted(((s[0], s[1]) for s in result.get("stamps") or []), key=lambda s: s[1])
    rows = []
    for k, ask in enumerate(page.get("asks") or []):
        times = hops_of(ask, stamps) if "at" in ask else None
        row = {"visit": d.name, "arm": page.get("arm"), "decode": page.get("decode"), "ask": k, "ms": ask["ms"],
               "visit_drops": drops[1] - drops[0] if None not in drops else None}
        if times:
            seg = segments(times)
            row["hops"] = seg
            row["sum_ms"] = round(sum(seg.values()), 3)
        rows.append(row)
    return rows


def summary(rows: list) -> dict:
    """Per arm and decode: the median wait and the median of each hop over the asks the carrier stamped."""
    out = {}
    for key in sorted({(r["arm"], r["decode"]) for r in rows}, key=str):
        mine = [r for r in rows if (r["arm"], r["decode"]) == key]
        stamped = [r for r in mine if "hops" in r]
        hops = {}
        for s in dict.fromkeys(s for r in stamped for s in r["hops"]):
            v = [r["hops"][s] for r in stamped if s in r["hops"]]
            hops[s] = {"median": round(statistics.median(v), 3), "n": len(v)}
        out[f"{key[0]} d{int(bool(key[1]))}"] = {
            "asks": len(mine), "stamped": len(stamped), "visits_drops": list({r["visit"]: r["visit_drops"] for r in mine}.values()), "ask_ms_median": round(statistics.median(r["ms"] for r in mine), 1) if mine else None,
            "sums_match": all(abs(r["sum_ms"] - r["ms"]) < 0.01 for r in stamped),
            "out_of_order": sum(1 for r in stamped if any(v < 0 for v in r["hops"].values())), "hops": hops,
        }
    return out


def main(out: Path) -> None:
    rows = [r for d in sorted(p for p in out.iterdir() if (p / "visit.json").exists()) for r in visit_rows(d)]
    for r in rows:
        print(json.dumps(r))
    json.dump(summary(rows), sys.stderr, indent=1)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
