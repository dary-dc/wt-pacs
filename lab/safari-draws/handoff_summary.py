"""Each image's rows, before and after the hand-off: the check, the reader's waits, the stand-in, Chrome's paint cost.
Usage: handoff_summary.py ROWS_DIR (one directory an image). docs/client/evidence/bitmap-hand-off.md §5"""
import json
import statistics
import sys
from pathlib import Path

PACE_MS = {"step-2": 2000, "step-3": 2000, "step-4": 2000, "jump": 0, "back-home": 10000, "back-step": 0}
LONG_MS = 10000


def waits(row):
    """The ms each point after the first waited past its pace: the time since the point before, less the 2 s or 10 s."""
    pts = row.get("points") or []
    return [(b["point"], b["shownMs"] - a["shownMs"] - PACE_MS[b["point"]]) for a, b in zip(pts, pts[1:])]


def median(xs):
    xs = [x for x in xs if x is not None]
    return round(statistics.median(xs), 2) if xs else None


for image in sorted(p for p in Path(sys.argv[1]).iterdir() if (p / "rows.jsonl").exists()):
    rows = [json.loads(line) for line in (image / "rows.jsonl").open()]
    print(f"## {image.name}")
    for arm in sorted({r["arm"] for r in rows}):
        mine = [r for r in rows if r["arm"] == arm]
        line = f"| {arm} | {sum(r['pass'] for r in mine)} of {len(mine)} |"
        if "-reader-" in arm:
            w = [ms for r in mine for _, ms in waits(r)]
            lost = sum(1 for r in mine for p in r.get("points", []) if "context was lost" in (p.get("status") or ""))
            shown = sum(1 for r in mine for p in r.get("points", []) if p["number"] == f"{p['frame']} / 80")
            line += f" shown {shown} of {sum(len(r.get('points', [])) for r in mine)}; over 10 s {sum(ms > LONG_MS for ms in w)} of {len(w)}, longest {max(w) / 1000:.2f} s; points with a lost context {lost} |"
        elif "-standin-" in arm:
            line += f" silence {min(r['silenceMs'] for r in mine) / 1000:.2f}–{max(r['silenceMs'] for r in mine) / 1000:.2f} s; lost in {sum(bool(r['lostMs']) for r in mine)} |"
        elif "-cost-" in arm:
            steps = [s for r in mine for s in r["steps"]]
            cine = [c for r in mine for c in r["cine"]]
            line += f" canvas {mine[0]['canvas']}; step screen median {median(steps)} ms of {len(steps)}; cine paint median {median(cine)} ms of {len(cine)} |"
        else:
            line += " " + "; ".join(sorted({f[:90] for r in mine for f in r.get("fails", [])})) + " |"
        print(line)
