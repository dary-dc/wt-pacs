"""The page's frame loop beside the view worker's paints, per runtime, page and phase (the medians of the rounds last):
docs/app/evidence/viewer-scroll-frames.md §Read.

    python3 frames_read.py OUT/rows.jsonl
"""
import bisect
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "channels"))
from lean_read import held, nearest_rank  # noqa: E402


def frames(phase: dict) -> dict:
    """The loop's frames and the paints in one phase; a paint is superseded when a later one lands before the same next
    frame, so a picture that waited for the page's rendering update would never show it."""
    loop = phase["frames"]
    paints = phase.get("paints")
    out = {"frames": len(loop), "frame_p95_ms": nearest_rank(phase["frameGaps"], 95), "paints": None, "paint_p95_ms": None,
           "superseded": None}
    if paints is None:
        return out
    gaps = [b - a for a, b in zip(paints, paints[1:])]
    landed = [bisect.bisect_left(loop, t) for t in paints]
    return {**out, "paints": len(paints), "paint_p95_ms": nearest_rank(gaps, 95),
            "superseded": sum(a == b for a, b in zip(landed, landed[1:]))}


def read(rows: list[dict]) -> list[dict]:
    out = []
    for row in rows:
        result = row["result"]
        page = result.get("page", {}) if isinstance(result, dict) else {}
        key = {"runtime": row["runtime"], "round": row["round"], "arm": row["arm"], "probe": row["probe"]}
        if not page.get("painted"):
            out.append({**key, "phase": "none", "missed": str(result)[:200]})
            continue
        for phase in page["phases"]:
            out.append({**key, **held(phase), **frames(phase)})
    return out


def main(path: str) -> None:
    phases = read([json.loads(line) for line in open(path) if line.strip()])
    fmt = lambda v: "—" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)
    cols = ["held_share", "frames", "frame_p95_ms", "paints", "paint_p95_ms", "superseded", "shown"]
    print("| runtime | round | page | probe | phase | " + " | ".join(cols) + " |")
    print("| --- " * (5 + len(cols)) + "|")
    for r in phases:
        head = f"| {r['runtime']} | {r['round']} | {r['arm']} | {r['probe']} | "
        print(head + (f"missed: {r['missed']} |" if r["phase"] == "none" else f"{r['phase']} | " + " | ".join(fmt(r[c]) for c in cols) + " |"))
    print("\n| runtime | page | probe | phase | rounds | " + " | ".join(cols) + " |")
    print("| --- " * (5 + len(cols)) + "|")
    cells: dict[tuple, list] = {}
    for r in phases:
        if r["phase"] != "none":
            cells.setdefault((r["runtime"], r["arm"], r["probe"], r["phase"]), []).append(r)
    for key, rs in sorted(cells.items()):
        med = lambda c: (lambda v: statistics.median(v) if v else None)([r[c] for r in rs if r[c] is not None])
        print("| " + " | ".join(key) + f" | {len(rs)} | " + " | ".join(fmt(med(c)) for c in cols) + " |")


if __name__ == "__main__":
    main(sys.argv[1])
