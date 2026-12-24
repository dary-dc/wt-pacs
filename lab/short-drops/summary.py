"""Each cell's rounds read from the rows: closed (when, from the cut), the first ask served after the cut (from the restore, its own wait, its connection reused), failures.
docs/transport/evidence/short-drops.md §Results. Usage: summary.py ROWS_DIR..."""
import json
import sys
from collections import defaultdict
from pathlib import Path


def span(xs):
    return "-" if not xs else f"{min(xs):.2f}" if min(xs) == max(xs) else f"{min(xs):.2f}–{max(xs):.2f}"


def read(row):
    cut, back = row.get("removedAt"), row.get("restoredAt") or row.get("removedAt")
    frames = [f for f in row.get("frames", []) if cut and f["asked"] >= cut]
    served = [f for f in frames if f.get("exact")]
    failed = [f for f in frames if "error" in f]
    closed = row.get("closed")
    last = max(row.get("frames", []), key=lambda f: f["at"], default=None)
    if closed and last and closed["at"] >= last["at"] and "closed" not in last.get("error", ""):
        closed = None  # the page's own, after its last ask ended for a reason other than the close
    return {
        "closed_s": (closed["at"] - cut) / 1000 if closed and cut and closed["at"] >= cut else None,
        "first_s": (served[0]["at"] - back) / 1000 if served else None,
        "wait_s": (served[0]["at"] - served[0]["asked"]) / 1000 if served else None,
        "served": len(served),
        "failed": [f["error"][:40] for f in failed],
        "reused": [served[0].get("connectMs") == 0] if served and "connectMs" in served[0] else [],
        "proto": sorted({f.get("proto") for f in served if f.get("proto")}),
        "error": row.get("error"),
    }


def main():
    cells = defaultdict(list)
    for d in sys.argv[1:]:
        for line in (Path(d) / "rows.jsonl").read_text().splitlines():
            row = json.loads(line)
            cells[(Path(d).name, row["arm"], row["cut"], "quiet" if row.get("quiet") else "asking")].append(read(row))
    for (job, arm, cut, mode), rs in sorted(cells.items()):
        closed = [r["closed_s"] for r in rs if r["closed_s"] is not None]
        first = [r["first_s"] for r in rs if r["first_s"] is not None]
        wait = [r["wait_s"] for r in rs if r["wait_s"] is not None]
        fails = sorted({e for r in rs for e in r["failed"]})
        errs = [r["error"] for r in rs if r["error"]]
        reused = sum(all(r["reused"]) and bool(r["reused"]) for r in rs)
        protos = sorted({p for r in rs for p in r["proto"]})
        print(f"{job:22} {arm} {cut:11} {mode:6} n={len(rs)} closed={len(closed)}@{span(closed)} "
              f"served>=1={len(first)} first={span(first)} wait={span(wait)} served3={sum(r['served'] >= 3 for r in rs)}"
              f"{f' reused={reused}' if protos else ''}{f' proto={protos}' if protos else ''}"
              f"{f' fails={fails}' if fails else ''}{f' ERR={errs}' if errs else ''}")


main()
