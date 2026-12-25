"""The load visits of a hold run, per runtime, page, probe and phase (the medians of the rounds last): docs/app/evidence/viewer-scroll-hold.md §Protocol.

    python3 hold_read.py OUT/rows.jsonl
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "channels"))
from lean_read import held  # noqa: E402


def blamed(phase: dict) -> dict:
    """The phase's held time split by what ran in each long gap: the gap is the page's when a callback of the page's own
    scripts started in it, else the engine's; and each kind's own time, summed over the phase."""
    callbacks = phase.get("callbacks") or []
    page = engine = 0.0
    for start, gap in zip(phase["longStarts"], phase["longGaps"]):
        if any(start <= t < start + gap for t, _, _ in callbacks):
            page += gap
        else:
            engine += gap
    kinds: dict[str, float] = {}
    for _, length, kind in callbacks:
        kinds[kind] = kinds.get(kind, 0.0) + length
    span = phase["span"]
    js = sum(kinds.values())
    return {"page_share": page / span if span else None, "engine_share": engine / span if span else None,
            "js_share": js / span if span else None, "callbacks": len(callbacks), "js_ms": js,
            "kinds": dict(sorted(kinds.items(), key=lambda kv: -kv[1]))}


def read(rows: list[dict]) -> list[dict]:
    out = []
    for row in rows:
        result = row["result"]
        page = result.get("page", {}) if isinstance(result, dict) else {}
        if not page.get("painted"):
            out.append({"runtime": row["runtime"], "round": row["round"], "arm": row["arm"], "probe": row.get("probe", "channel"),
                        "phase": "none", "missed": str(result)[:200]})
            continue
        for phase in page["phases"]:
            out.append({"runtime": row["runtime"], "round": row["round"], "arm": row["arm"], "probe": row.get("probe", "channel"),
                        **held(phase), **blamed(phase)})
    return out


def main(path: str) -> None:
    phases = read([json.loads(line) for line in open(path) if line.strip()])
    fmt = lambda v: "—" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)
    print("| runtime | round | page | probe | phase | held share | page JS share | gaps with a callback | mean wait ms | gap max ms | > 50 ms | rAF p95 ms | largest kinds, ms |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in phases:
        if r["phase"] == "none":
            print(f"| {r['runtime']} | {r['round']} | {r['arm']} | {r['probe']} | missed: {r['missed']} |")
            continue
        top = ", ".join(f"{k} {v:.0f}" for k, v in list(r["kinds"].items())[:3])
        print(f"| {r['runtime']} | {r['round']} | {r['arm']} | {r['probe']} | {r['phase']} | {fmt(r['held_share'])} | {fmt(r['js_share'])} | "
              f"{fmt(r['page_share'])} | {fmt(r['mean_wait_ms'])} | {fmt(r['gap_max_ms'])} | {r['over_50']} | {fmt(r['frame_p95_ms'])} | {top} |")
    print("\n| runtime | page | probe | phase | rounds | held share | page JS share | mean wait ms | rAF p95 ms |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    cells: dict[tuple, list] = {}
    for r in phases:
        if r["phase"] != "none":
            cells.setdefault((r["runtime"], r["arm"], r["probe"], r["phase"]), []).append(r)
    for (runtime, arm, probe, phase), rs in sorted(cells.items()):
        med = lambda key: statistics.median(r[key] for r in rs if r[key] is not None)
        print(f"| {runtime} | {arm} | {probe} | {phase} | {len(rs)} | {med('held_share'):.2f} | {med('js_share'):.3f} | {med('mean_wait_ms'):.1f} | {med('frame_p95_ms'):.0f} |")


if __name__ == "__main__":
    main(sys.argv[1])
