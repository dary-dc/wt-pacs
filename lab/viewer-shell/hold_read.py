"""The load visits of a hold run, per runtime, arm and phase: docs/app/evidence/viewer-scroll-hold.md §Protocol.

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
    return {"page_share": page / span if span else None, "engine_share": engine / span if span else None,
            "callbacks": len(callbacks), "js_ms": sum(kinds.values()), "kinds": dict(sorted(kinds.items(), key=lambda kv: -kv[1]))}


def read(rows: list[dict]) -> list[dict]:
    out = []
    for row in rows:
        result = row["result"]
        page = result.get("page", {}) if isinstance(result, dict) else {}
        if not page.get("painted"):
            out.append({"runtime": row["runtime"], "round": row["round"], "arm": row["arm"], "phase": "none", "missed": str(result)[:200]})
            continue
        for phase in page["phases"]:
            out.append({"runtime": row["runtime"], "round": row["round"], "arm": row["arm"], **held(phase), **blamed(phase)})
    return out


def main(path: str) -> None:
    phases = read([json.loads(line) for line in open(path) if line.strip()])
    fmt = lambda v: "—" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)
    print("| runtime | round | arm | phase | held share | page's | engine's | mean wait ms | gap max ms | > 50 ms | page JS ms | largest kinds, ms |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in phases:
        if r["phase"] == "none":
            print(f"| {r['runtime']} | {r['round']} | {r['arm']} | missed: {r['missed']} |")
            continue
        top = ", ".join(f"{k} {v:.0f}" for k, v in list(r["kinds"].items())[:3])
        print(f"| {r['runtime']} | {r['round']} | {r['arm']} | {r['phase']} | {fmt(r['held_share'])} | {fmt(r['page_share'])} | "
              f"{fmt(r['engine_share'])} | {fmt(r['mean_wait_ms'])} | {fmt(r['gap_max_ms'])} | {r['over_50']} | {r['js_ms']:.0f} | {top} |")
    print("\n| runtime | arm | phase | rounds | held share, median | page's, median | mean wait ms, median |\n| --- | --- | --- | --- | --- | --- | --- |")
    cells: dict[tuple, list] = {}
    for r in phases:
        if r["phase"] != "none":
            cells.setdefault((r["runtime"], r["arm"], r["phase"]), []).append(r)
    for (runtime, arm, phase), rs in sorted(cells.items()):
        med = lambda key: statistics.median(r[key] for r in rs if r[key] is not None)
        print(f"| {runtime} | {arm} | {phase} | {len(rs)} | {med('held_share'):.2f} | {med('page_share'):.2f} | {med('mean_wait_ms'):.1f} |")


if __name__ == "__main__":
    main(sys.argv[1])
