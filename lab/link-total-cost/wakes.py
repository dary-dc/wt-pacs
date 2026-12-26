"""The journal's question from the same visits: each main thread apart, the messages posted to the page and the wait
of one asked frame, a GiB, beside read.py's processor time: docs/native/evidence/ring-fewer-notices.md §What is read.

  python3 -I wakes.py OUT SERIES.sbnd > wakes.jsonl 2> wakes-verdict.json
"""
import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import read  # noqa: E402

PACKAGE = "net.wtpacs.viewershell"
# The local socket is the bar: the journal is kept as Android's first link only within this of it, a GiB.
WITHIN = 1.10
BAR = "ws"


def threads_apart(procs: dict, clk_tck: int) -> dict:
    """The app's UI thread (its tid is its pid) and the renderers' main threads, in s."""
    ui = sum(t for pid, p in procs.items() if p["name"] == PACKAGE for tid, (_, t) in p["threads"].items() if int(tid) == pid)
    renderer = sum(t for p in procs.values() for comm, t in p["threads"].values() if comm in read.MAIN_THREADS)
    return {"ui_s": round(ui / clk_tck, 2), "renderer_main_s": round(renderer / clk_tck, 2)}


def visit_row(d: Path, clk_tck: int, fill: int) -> dict:
    row = read.visit_row(d, clk_tck, fill, PACKAGE)
    result = json.loads((d / "visit.json").read_text()).get("result") or {}
    page = result.get("page") or {}
    gib = (row["bytes"] or 0) / read.GIB
    if page.get("startedAt") and page.get("endedAt"):
        samples = read.lines(d / "samples.jsonl")
        window = read.spent(read.ticks_at(samples, page["startedAt"]), read.ticks_at(samples, page["endedAt"], after=True))
        row["fills_window"].update(threads_apart(window, clk_tck))
    posted = result.get("posted") or {}
    row["texts_per_gib"] = round(posted["texts"] / gib) if gib and "texts" in posted else None
    asks = [a["ms"] for a in page.get("asks") or []]
    row["ask_ms"] = statistics.median(asks) if asks else None
    row["asks"] = asks
    row["miss"] = row["miss"] or len(asks) != (page.get("asksWanted") or len(asks)) or any(a["bytes"] <= 0 for a in page.get("asks") or [])
    return row


def verdict(rows: list) -> dict:
    """Per decode and arm, medians over rounds; the journal and the notices against the local socket, round by round."""
    out = {"bar": BAR}
    for decode in (False, True):
        here = [r for r in rows if r["decode"] == decode and not r["miss"] and "fills_window" in r]
        bar = {r["round"]: r for r in here if r["arm"] == BAR}
        for arm in sorted({r["arm"] for r in rows if r["decode"] == decode}):
            mine = [r for r in here if r["arm"] == arm]
            med = lambda f: round(statistics.median(vals), 3) if (vals := [v for r in mine if (v := f(r)) is not None]) else None
            ratios = [r["fills_window"]["cpu_s_per_gib"] / bar[r["round"]]["fills_window"]["cpu_s_per_gib"] for r in mine if r["round"] in bar]
            k = f"{arm} decode {'on' if decode else 'off'}"
            out[k] = {
                "visits": len(mine),
                "misses": sum(1 for r in rows if r["decode"] == decode and r["arm"] == arm and r["miss"]),
                "cpu_s_per_gib": med(lambda r: r["fills_window"]["cpu_s_per_gib"]),
                "ratio_to_bar": round(statistics.median(ratios), 3) if ratios else None,
                "ratio_range": [round(min(ratios), 3), round(max(ratios), 3)] if ratios else None,
                "ui_s_per_gib": med(lambda r: r["fills_window"]["ui_s"] / (r["bytes"] / read.GIB)),
                "renderer_main_s_per_gib": med(lambda r: r["fills_window"]["renderer_main_s"] / (r["bytes"] / read.GIB)),
                "texts_per_gib": med(lambda r: r["texts_per_gib"]),
                "ask_ms": med(lambda r: r["ask_ms"]),
                "peak_pss_mib": med(lambda r: r["peak_pss_mib"]),
            }
            out[k]["within"] = out[k]["ratio_to_bar"] <= WITHIN if out[k]["ratio_to_bar"] else None
    return out


def main(out: str, sbnd: str) -> None:
    root = Path(out)
    clk_tck = next((int(l.split("=")[1]) for l in (root / "device-arms.txt").read_text().splitlines() if l.startswith("clk_tck=")), 100)
    fill = read.series_bytes(Path(sbnd))
    rows = [visit_row(d, clk_tck, fill) for d in sorted(root.glob("*-*-d[01]")) if (d / "visit.json").exists()]
    for r in rows:
        print(json.dumps(r))
    json.dump(verdict(rows), sys.stderr, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
