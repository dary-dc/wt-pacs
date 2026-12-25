"""The https and load visits of a lean run, per runtime: docs/app/evidence/leanest-link-on-the-iphone.md §Protocol.

    python3 lean_read.py OUT/rows.jsonl
"""
import json
import math
import sys


def nearest_rank(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    return ordered[max(0, math.ceil(p / 100 * len(ordered)) - 1)]


def held(phase: dict) -> dict:
    """The main thread's holds in one phase: a task posted at a moment chosen at random waits, on average, the sum of
    each gap's square over twice the span (a gap of g ms is landed in with chance g / span and leaves g / 2 on average)."""
    gaps = phase["longGaps"]
    span = phase["span"]
    return {
        "phase": phase["name"],
        "shown": phase["shown"],
        "held_share": sum(gaps) / span if span else None,
        "mean_wait_ms": sum(g * g for g in gaps) / (2 * span) if span else None,
        "gap_p95_ms": nearest_rank(gaps, 95),
        "gap_max_ms": max(gaps, default=0),
        "over_16": sum(g > 16 for g in gaps),
        "over_50": sum(g > 50 for g in gaps),
        "frame_p50_ms": nearest_rank(phase["frameGaps"], 50),
        "frame_p95_ms": nearest_rank(phase["frameGaps"], 95),
    }


def read(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    https, load = [], []
    for row in rows:
        result = row["result"]
        if row["visit"] == "https":
            page = result.get("page", {}) if isinstance(result, dict) else {}
            https.append({"runtime": row["runtime"], "round": row["round"], "isolated": page.get("isolated"),
                          "page": page.get("page"), "worker": page.get("worker"),
                          "probes": result.get("probes") if isinstance(result, dict) else None,
                          "trust": result.get("native", {}).get("trustEvaluated") if isinstance(result, dict) else None})
        elif isinstance(result, dict) and result.get("page", {}).get("painted"):
            for phase in result["page"]["phases"]:
                load.append({"runtime": row["runtime"], "round": row["round"], **held(phase)})
        else:
            load.append({"runtime": row["runtime"], "round": row["round"], "phase": "none", "missed": str(result)[:200]})
    return https, load


def main(path: str) -> None:
    https, load = read([json.loads(line) for line in open(path) if line.strip()])
    for h in https:
        print(json.dumps(h))
    print("| runtime | round | phase | slices shown | held share | mean wait ms | gap p95 ms | gap max ms | > 16 ms | > 50 ms | rAF p50 / p95 ms |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    fmt = lambda v: "—" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)
    for r in load:
        if r["phase"] == "none":
            print(f"| {r['runtime']} | {r['round']} | missed: {r['missed']} |")
            continue
        print(f"| {r['runtime']} | {r['round']} | {r['phase']} | {r['shown']} | {fmt(r['held_share'])} | {fmt(r['mean_wait_ms'])} | "
              f"{fmt(r['gap_p95_ms'])} | {fmt(r['gap_max_ms'])} | {r['over_16']} | {r['over_50']} | {fmt(r['frame_p50_ms'])} / {fmt(r['frame_p95_ms'])} |")


if __name__ == "__main__":
    main(sys.argv[1])
