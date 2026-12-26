"""Each visit's processor time a GiB, peak memory, and the busy time of the app's UI thread and of the renderers' main
threads apart, from its samples, and the verdict against the page's own WebTransport:
docs/app/evidence/link-total-cost.md §What is read and §The verdict.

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
RENDERER_MAIN = {"CrRendererMain"}
# OkHttp names a WebSocket's reader thread after its URL, and the kernel keeps its last 15 characters: the relay's port.
RELAY_READER = ":47100"


def series_bytes(sbnd: Path) -> int:
    """The frames' bytes of one fill, from the bundle's index: `[offset u64][length u32]` a frame after a 16-byte head."""
    with open(sbnd, "rb") as f:
        head = f.read(16)
        assert head[:4] == b"SBND", "not a series bundle"
        (count,) = struct.unpack("<I", head[12:16])
        return sum(struct.unpack("<QI", f.read(12))[1] for _ in range(count))


def lines(path: Path) -> list:
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()] if path.exists() else []


def ticks_at(samples: list, device_ms: int | None = None, after: bool = False) -> dict:
    """Each pid's process and thread ticks at the last sample not after `device_ms`, or with `after` the first sample
    not before it (None: the last sample)."""
    if device_ms is not None:
        timed = [s for s in samples if s.get("device_ms") is not None]
        if after:
            later = [s for s in timed if s["device_ms"] >= device_ms]
            samples = [s for s in timed if s["device_ms"] <= later[0]["device_ms"]] if later else timed
        else:
            samples = [s for s in timed if s["device_ms"] <= device_ms]
    seen = {}
    for s in samples:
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


def ui_thread_ticks(pid: int, proc: dict, package: str) -> int:
    """The app's UI thread: the app's thread whose tid is its pid."""
    return proc["threads"].get(str(pid), [None, 0])[1] if proc["name"] == package else 0


def renderer_main_ticks(proc: dict) -> int:
    return sum(t for comm, t in proc["threads"].values() if comm in RENDERER_MAIN)


def visit_row(d: Path, clk_tck: int, series_bytes: int, package: str) -> dict:
    round_, arm, decode = d.name.split("-")
    visit = json.loads((d / "visit.json").read_text())
    page = ((visit.get("result") or {}).get("page")) or {}
    before, samples = lines(d / "before.jsonl"), lines(d / "samples.jsonl")
    window = {"visit": spent(ticks_at(before), ticks_at(samples))}
    window_starts_without_app = False
    if page.get("startedAt") and page.get("endedAt"):
        start = ticks_at(samples, page["startedAt"])
        window_starts_without_app = not any(p["name"] == package for p in start.values())
        window["fills_window"] = spent(start, ticks_at(samples, page["endedAt"], after=True))
    fills = page.get("fills") or []
    exact = page.get("exact") or {}
    miss = (page.get("error") or window_starts_without_app or (page.get("failed") or 0) > 0 or not fills
            or any(f["bytes"] != series_bytes for f in fills)
            or any(n.get("false", 0) > 0 for n in exact.values()))
    row = {"round": int(round_), "arm": arm, "decode": decode == "d1", "order": visit.get("order"), "visit_s": visit.get("visit_s"),
           "bytes": page.get("bytes"), "fills": len(fills), "fill_ms": [f["ms"] for f in fills], "exact": exact,
           "miss": bool(miss), "error": page.get("error"), "failed": page.get("failed"),
           "window_starts_without_app": window_starts_without_app}
    gib = (page.get("bytes") or 0) / GIB
    for name, procs in window.items():
        counted = {pid: p for pid, p in procs.items() if p["name"] not in NOT_COUNTED}
        s = sum(p["ticks"] for p in counted.values()) / clk_tck
        row[name] = {
            "cpu_s": round(s, 2),
            "cpu_s_per_gib": round(s / gib, 3) if gib else None,
            "ui_thread_s": round(sum(ui_thread_ticks(pid, p, package) for pid, p in counted.items()) / clk_tck, 2),
            "renderer_main_s": round(sum(renderer_main_ticks(p) for p in counted.values()) / clk_tck, 2),
            "by_process": {p["name"]: round(p["ticks"] / clk_tck, 2) for p in procs.values()},
            "relay_reader_s": round(sum(t for p in counted.values() for c, t in p["threads"].values() if RELAY_READER in c) / clk_tck, 2),
        }
    peaks = [sum(p.get("pss_kb") or 0 for p in s["procs"] if p["name"] not in NOT_COUNTED) for s in samples]
    row["peak_pss_mib"] = round(max(peaks) / 1024, 1) if peaks else None
    row["processes"] = sorted({p["name"] for s in samples for p in s["procs"]})
    return row


def verdict(rows: list) -> dict:
    """Per decode and arm, in each window: the median over rounds of processor s a GiB, and of its ratio to the same
    round's base arm (`wt`, the page's own WebTransport; on iOS, which has none, `ws`)."""
    base = "wt" if any(r["arm"] == "wt" for r in rows) else "ws"
    out = {"base": base}
    for decode in (False, True):
        here = [r for r in rows if r["decode"] == decode and not r["miss"] and "fills_window" in r]
        for arm in sorted({r["arm"] for r in rows if r["decode"] == decode}):
            mine = [r for r in here if r["arm"] == arm]
            k = f"{arm} decode {'on' if decode else 'off'}"
            out[k] = {"visits": len(mine), "misses": sum(1 for r in rows if r["decode"] == decode and r["arm"] == arm and r["miss"])}
            for window in ("fills_window", "visit"):
                of = {r["round"]: r[window]["cpu_s_per_gib"] for r in here if r["arm"] == base}
                ratios = [r[window]["cpu_s_per_gib"] / of[r["round"]] for r in mine if of.get(r["round"])]
                out[k][window] = {
                    "cpu_s_per_gib": round(statistics.median([r[window]["cpu_s_per_gib"] for r in mine]), 3) if mine else None,
                    "ratio": round(statistics.median(ratios), 3) if ratios else None,
                    "ratio_range": [round(min(ratios), 3), round(max(ratios), 3)] if ratios else None,
                    **{f"{thread}_per_gib": round(statistics.median([r[window][thread] / (r["bytes"] / GIB) for r in mine]), 3) if mine else None
                       for thread in ("ui_thread_s", "renderer_main_s")},
                }
            out[k]["within"] = out[k]["fills_window"]["ratio"] <= WITHIN if out[k]["fills_window"]["ratio"] else None
            out[k]["peak_pss_mib"] = statistics.median([r["peak_pss_mib"] for r in mine if r["peak_pss_mib"] is not None] or [0])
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
