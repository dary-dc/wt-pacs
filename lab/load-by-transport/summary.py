#!/usr/bin/env python3
"""The rows of docs/server/evidence/load-by-transport.md §5 as its tables and its rule's verdicts: per order, link, N
and cell, each reading's median a visit by arm, its round-paired ratio to WS, and `aa_rule.py --bar 0.05` per run with
WS′ the A/A copy; a cost matches when tie or better in both runs, loses when worse in both.

    python3 lab/load-by-transport/summary.py ROWS_DIR_OR_FILE... [--json OUT]
"""
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import aa_rule  # noqa: E402

MB = 1e6
READINGS = {
    "cpu_ms_mb": lambda r, mb: (r["server"]["user_ms"] + r["server"]["sys_ms"]) / mb,
    "sys_ms_mb": lambda r, mb: r["server"]["sys_ms"] / mb,
    "softirq_ms_mb": lambda r, mb: 10 * sum(r["softirq_ticks"]) / mb,
    "hwm_mb_session": lambda r, mb: r["server"]["hwm_rise_kb"] / 1024 / r["sessions"],
    "kmem_peak_mb_session": lambda r, mb: r["kernel_mem"]["peak"] / MB / r["sessions"],
    "kmem_mean_mb_session": lambda r, mb: r["kernel_mem"]["mean"] / MB / r["sessions"],
    "memory_mb_session": lambda r, mb: (r["server"]["hwm_rise_kb"] * 1024 + r["kernel_mem"]["peak"]) / MB / r["sessions"],
    "sent_per_needed": lambda r, mb: r["link_counts"]["from_server_bytes"] / r["needed"],
    "packets_out_mb": lambda r, mb: r["link_counts"]["from_server_packets"] / mb,
    "packets_in_mb": lambda r, mb: r["link_counts"]["from_client_packets"] / mb,
    "switches_mb": lambda r, mb: (r["server"]["voluntary"] + r["server"]["involuntary"]) / mb,
    "fds_session": lambda r, mb: r["server"]["fds_peak"] / r["sessions"],
    "fill_ms": lambda r, mb: r["fill_ms"],
}
VERDICT = {"main": ["cpu_ms_mb", "softirq_ms_mb", "hwm_mb_session", "kmem_peak_mb_session", "memory_mb_session",
                    "sent_per_needed", "packets_in_mb"]}
VERDICT["second"] = VERDICT["main"]


def load(paths):
    rows = []
    for p in map(Path, paths):
        for f in sorted(p.rglob("*.jsonl")) if p.is_dir() else [p]:
            rows += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    return rows


def counted(row):
    """A visit that read every frame exact and did not saturate the machine; anything else is reported, not claimed."""
    whole = row.get("exact") == row["sessions"] * 50 and "crash" not in row
    return whole and not row.get("saturation", {}).get("saturated")


def reading(row, name):
    try:
        return READINGS[name](row, row["needed"] / MB)
    except (KeyError, TypeError, ZeroDivisionError):
        return None


def cells(rows):
    """(order, link, N, cell) → run → arm → round → row."""
    out = defaultdict(lambda: defaultdict(lambda: defaultdict(dict)))
    for r in rows:
        if r.get("order") in ("main", "second", "hold", "tunnel"):
            out[(r["order"], r["link"], r["sessions"], r["cell"])][r["run"]][r["arm"]][r["round"]] = r
    return out


def judge(runs, arm, name):
    """§5's rule for one cost: aa_rule per run, WS the reference and WS′ the A/A copy, strict on rounds missing."""
    verdicts = []
    for run in sorted(runs):
        by = runs[run]
        rounds = sorted(set(by.get("WS", {})) & set(by.get("WS'", {})) & set(by.get(arm, {})))
        ok = [k for k in rounds if all(counted(by[a][k]) for a in ("WS", "WS'", arm))]
        col = lambda a: [reading(by[a][k], name) for k in ok]
        if len(ok) < 5:
            verdicts.append(f"run {run}: {len(ok)} rounds unsaturated and whole")
            continue
        verdicts.append(aa_rule.judge({"c": {"ref": col("WS"), "aa": col("WS'"), "arm": col(arm)}}, None, 0.05)["c"]["verdict"])
    kinds = [v if v in ("worse", "better", "tie") else "open" for v in verdicts]
    if len(kinds) == 2 and all(k in ("tie", "better") for k in kinds):
        return "matches", verdicts
    if len(kinds) == 2 and all(k == "worse" for k in kinds):
        return "loses", verdicts
    return "not decided", verdicts


def summarise(rows):
    out = []
    for key, runs in sorted(cells(rows).items(), key=lambda kv: (kv[0][0], ["clean", "r1", "bursts", "police"].index(kv[0][1]), kv[0][2], kv[0][3])):
        order, link, n, cell = key
        arms = sorted({a for by in runs.values() for a in by}, key=lambda a: ["WS", "WS'"].index(a) if a in ("WS", "WS'") else 2)
        entry = {"order": order, "link": link, "sessions": n, "cell": cell, "arms": {}}
        for arm in arms:
            visits = [r for by in runs.values() for r in by.get(arm, {}).values()]
            ok = [r for r in visits if counted(r)]
            a = {"visits": len(visits), "counted": len(ok), "saturated": sum(bool(r.get("saturation", {}).get("saturated")) for r in visits),
                 "saturated_by": sorted({r["saturation"]["by"] for r in visits if r.get("saturation", {}).get("by")})}
            for name in READINGS:
                vals = [v for v in (reading(r, name) for r in ok) if v is not None]
                a[name] = round(statistics.median(vals), 4) if vals else None
                ratios = [reading(r, name) / reading(runs[run]["WS"][k], name)
                          for run, by in runs.items() for k, r in by.get(arm, {}).items()
                          if k in by.get("WS", {}) and counted(r) and counted(by["WS"][k]) and reading(by["WS"][k], name)]
                a[name + "_vs_ws"] = round(statistics.median(ratios), 3) if ratios else None
            if order in VERDICT and arm != "WS":
                a["verdicts"] = {name: judge(runs, arm, name) for name in VERDICT[order]}
            if cell in ("idle", "killed", "vanished", "vanished-idle", "reconnect"):
                a["places_back_ms"] = [max(r.get("places_returned_ms") or [None]) if len(r.get("places_returned_ms") or []) == n else None for r in visits]
                a["places_open_after"] = [r.get("places_open_after") for r in visits]
                a["survived"] = [sum(bool(s.get("survived")) for s in r["clients"]) if isinstance(r.get("clients"), list) else None for r in visits]
                if any("nginx" in r for r in visits):
                    a["tunnels_closed_ms"] = [r["nginx"].get("tunnels_closed_ms") for r in visits]
                    a["tunnels_open_after"] = [r["nginx"].get("tunnels_open_after") for r in visits]
            entry["arms"][arm] = a
        out.append(entry)
    return out


def main(argv):
    paths = [a for a in argv if not a.startswith("--") and (argv.index(a) == 0 or argv[argv.index(a) - 1] != "--json")]
    result = summarise(load(paths))
    if "--json" in argv:
        Path(argv[argv.index("--json") + 1]).write_text(json.dumps(result, indent=1) + "\n")
    show = ["cpu_ms_mb", "softirq_ms_mb", "memory_mb_session", "kmem_peak_mb_session", "sent_per_needed", "packets_in_mb", "fill_ms"]
    for e in result:
        print(f"\n{e['order']} {e['link']} N={e['sessions']} {e['cell']}")
        print("  arm         n/sat  " + "  ".join(f"{s:>20}" for s in show))
        for arm, a in e["arms"].items():
            vals = "  ".join(f"{_fmt(a[s]):>10} ×{_fmt(a[s + '_vs_ws']):>8}" for s in show)
            print(f"  {arm:<11} {a['counted']:>2}/{a['saturated']:<2} {vals}")
            for name, (v, per_run) in a.get("verdicts", {}).items():
                print(f"      {name}: {v} ({'; '.join(per_run)})")
            if "places_back_ms" in a:
                print(f"      places back ms {a['places_back_ms']} open after {a['places_open_after']} survived {a['survived']}")
            if "tunnels_closed_ms" in a:
                print(f"      nginx's tunnels closed ms {a['tunnels_closed_ms']} open after {a['tunnels_open_after']}")


def _fmt(v):
    return "-" if v is None else f"{v:.3g}"


if __name__ == "__main__":
    main(sys.argv[1:])
