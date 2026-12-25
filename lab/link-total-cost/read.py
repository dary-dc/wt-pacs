"""Each visit's processor time a GiB, peak memory and main threads' busy time from its samples, and the verdict against
the page's own WebTransport: docs/app/evidence/link-total-cost.md §What is read and §The verdict.

  python3 -I read.py OUT SERIES.sbnd > rows.jsonl 2> verdict.json
  OUT holds device-arms.txt (clk_tck=) and <round>-<arm>-d<decode>/{before,samples}.jsonl and visit.json
"""
import json
import statistics
import struct
import sys
from pathlib import Path

GIB = 1 << 30
# Within this of the page's own WebTransport, a link is no reason against the route (the brief's 10 %).
WITHIN = 1.10
NOT_COUNTED = {"series-server"}
MAIN_THREADS = {"CrRendererMain"}


def series_bytes(sbnd: Path) -> int:
    """The frames' bytes of one fill, from the bundle's index: `[offset u64][length u32]` a frame after a 16-byte head."""
    with open(sbnd, "rb") as f:
        head = f.read(16)
        assert head[:4] == b"SBND", "not a series bundle"
        (count,) = struct.unpack("<I", head[12:16])
        return sum(struct.unpack("<QI", f.read(12))[1] for _ in range(count))


def lines(path: Path) -> list:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


def ticks_at(samples: list, device_ms: int | None) -> dict:
    """Each pid's process and thread ticks at the last sample not after `device_ms` (None: the last sample)."""
    seen = {}
    for s in samples:
        if device_ms is not None and s.get("device_ms") is not None and s["device_ms"] > device_ms:
            break
        for p in s["procs"]:
            if "ticks" not in p:
                continue
            q = seen.setdefault(p["pid"], {"name": p["name"], "ticks": 0, "threads": {}})
            q["ticks"] = max(q["ticks"], p["ticks"])
            for tid, (comm, t) in p.get("threads", {}).items():
                q["threads"][tid] = [comm, max(t, q["threads"].get(tid, [comm, 0])[1])]
    return seen


def spent(start: dict, end: dict) -> dict:
    """end − start per pid: a pid absent at the start counts from zero (it started after)."""
    out = {}
    for pid, e in end.items():
        s = start.get(pid, {"ticks": 0, "threads": {}})
        threads = {tid: [c, t - s["threads"].get(tid, [c, 0])[1]] for tid, (c, t) in e["threads"].items()}
        out[pid] = {"name": e["name"], "ticks": e["ticks"] - s["ticks"], "threads": threads}
    return out


def main_ticks(pid: int, proc: dict, package: str) -> int:
    """The app's UI thread (its tid is its pid) and every renderer's main thread."""
    return sum(t for tid, (comm, t) in proc["threads"].items()
               if (proc["name"] == package and int(tid) == pid) or comm in MAIN_THREADS)


def visit_row(d: Path, clk_tck: int, series_bytes: int, package: str) -> dict:
    round_, arm, decode = d.name.split("-")
    visit = json.loads((d / "visit.json").read_text())
    page = ((visit.get("result") or {}).get("page")) or {}
    before, samples = lines(d / "before.jsonl"), lines(d / "samples.jsonl")
    start = ticks_at(before, None)
    window = {"visit": spent(start, ticks_at(samples, None))}
    if page.get("startedAt") and page.get("endedAt"):
        window["window_fills"] = spent(ticks_at(samples, page["startedAt"]), ticks_at(samples, page["endedAt"]))
    fills = page.get("fills") or []
    exact = page.get("exact") or {}
    miss = (page.get("error") or (page.get("failed") or 0) > 0 or not fills
            or any(f["bytes"] != series_bytes for f in fills)
            or any(n.get("false", 0) > 0 for n in exact.values()))
    row = {"round": int(round_), "arm": arm, "decode": decode == "d1", "order": visit.get("order"), "visit_s": visit.get("visit_s"),
           "bytes": page.get("bytes"), "fills": len(fills), "fill_ms": [f["ms"] for f in fills], "exact": exact,
           "miss": bool(miss), "error": page.get("error"), "failed": page.get("failed")}
    gib = (page.get("bytes") or 0) / GIB
    for name, procs in window.items():
        counted = {pid: p for pid, p in procs.items() if p["name"] not in NOT_COUNTED}
        s = sum(p["ticks"] for p in counted.values()) / clk_tck
        row[name] = {
            "cpu_s": round(s, 2),
            "cpu_s_per_gib": round(s / gib, 3) if gib else None,
            "main_s": round(sum(main_ticks(pid, p, package) for pid, p in counted.items()) / clk_tck, 2),
            "by_process": {p["name"]: round(p["ticks"] / clk_tck, 2) for p in procs.values()},
            "okhttp_s": round(sum(t for p in counted.values() for c, t in p["threads"].values() if c.startswith("OkHttp")) / clk_tck, 2),
        }
    peaks = [sum(p.get("pss_kb") or 0 for p in s["procs"] if p["name"] not in NOT_COUNTED) for s in samples]
    row["peak_pss_mib"] = round(max(peaks) / 1024, 1) if peaks else None
    row["processes"] = sorted({p["name"] for s in samples for p in s["procs"]})
    return row


def verdict(rows: list) -> dict:
    """Per decode and arm: the median over rounds of processor s a GiB, and of its ratio to the same round's `wt`."""
    out = {}
    for decode in (False, True):
        here = [r for r in rows if r["decode"] == decode and not r["miss"]]
        wt = {r["round"]: r for r in here if r["arm"] == "wt"}
        for arm in sorted({r["arm"] for r in here}):
            mine = [r for r in here if r["arm"] == arm]
            per = [r["visit"]["cpu_s_per_gib"] for r in mine]
            ratios = [r["visit"]["cpu_s_per_gib"] / wt[r["round"]]["visit"]["cpu_s_per_gib"] for r in mine if r["round"] in wt]
            out[f"{arm} decode {'on' if decode else 'off'}"] = {
                "visits": len(mine), "misses": sum(1 for r in rows if r["decode"] == decode and r["arm"] == arm and r["miss"]),
                "cpu_s_per_gib": statistics.median(per) if per else None,
                "ratio_to_wt": round(statistics.median(ratios), 3) if ratios else None,
                "ratio_range": [round(min(ratios), 3), round(max(ratios), 3)] if ratios else None,
                "within": (statistics.median(ratios) <= WITHIN) if ratios else None,
                "peak_pss_mib": statistics.median([r["peak_pss_mib"] for r in mine if r["peak_pss_mib"] is not None] or [0]),
                "main_s_per_gib": statistics.median([r["visit"]["main_s"] / (r["bytes"] / GIB) for r in mine]) if mine else None,
            }
    return out


def main(out: str, sbnd: str, package: str = "net.wtpacs.viewershell") -> None:
    root = Path(out)
    clk_tck = next((int(l.split("=")[1]) for l in (root / "device-arms.txt").read_text().splitlines() if l.startswith("clk_tck=")), 100)
    fill = series_bytes(Path(sbnd))
    rows = [visit_row(d, clk_tck, fill, package) for d in sorted(root.glob("*-*-d[01]")) if (d / "visit.json").exists()]
    for r in rows:
        print(json.dumps(r))
    json.dump(verdict(rows), sys.stderr, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])
