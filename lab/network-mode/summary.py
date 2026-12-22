#!/usr/bin/env python3
"""The counted rows of run.py, per arm, controller and link, and the matched comparison the evidence page's rule reads:
docs/transport/evidence/rootless-publish.md.

    summary.py ROWS.jsonl
"""
import json, statistics, sys
from collections import defaultdict

TICK = 100  # clock ticks a second (getconf CLK_TCK on the runner)


def tap(row):
    return sum(v["tx_dropped"] for n, v in row["interfaces"].items() if n not in ("lo", "vh"))


def pasta_core(row):
    return None if row["pasta_ticks"] is None else row["pasta_ticks"] / TICK / row["wall_s"]


def saturated(row):
    return (pasta_core(row) or 0) >= 0.9 or row["host_idle"] < 0.1


def main():
    rows = [r for r in map(json.loads, open(sys.argv[1])) if r.get("counted")]
    cells = defaultdict(list)
    for r in rows:
        cells[(r["link"], r["cc"], r["arm"])].append(r)
    print("| link | controller | arm | loads | fill ms, median [range] | loads with a tap drop | tap drops | server lost | "
          "netem drops | host SndbufErrors | pasta, share of a core, median | runner idle, median | saturated loads |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for (link, cc, arm), rs in sorted(cells.items()):
        ok = [r for r in rs if "fill" in r]
        fills = [r["fill"]["last_ms"] for r in ok]
        cores = [c for c in map(pasta_core, ok) if c is not None]
        core = f"{statistics.median(cores):.2f}" if cores else "—"
        print(f"| {link} | {cc} | {arm} | {len(ok)} of {len(rs)} | {statistics.median(fills):.0f} [{min(fills):.0f}–{max(fills):.0f}] | "
              f"{sum(tap(r) > 0 for r in ok)} | {sum(map(tap, ok))} | {sum(r['path']['lost'] for r in ok)} | "
              f"{sum(r['qdisc_dropped'] for r in ok)} | {sum(r['host_sndbuf_errors'] for r in ok)} | {core} | "
              f"{statistics.median(r['host_idle'] for r in ok):.2f} | {sum(map(saturated, ok))} |")
    print()
    for link in ("wifi", "open"):
        for cc in ("bbr", "cubic-restart"):
            by = {(r["arm"], r["round"], r["k"]): r for r in rows if r["link"] == link and r["cc"] == cc and "fill" in r}
            pairs = [(by[("rootless", n, k)], by[("host", n, k)]) for (a, n, k) in by if a == "host" and ("rootless", n, k) in by]
            slower = sum(p["fill"]["last_ms"] > h["fill"]["last_ms"] for p, h in pairs)
            ratio = statistics.median(p["fill"]["last_ms"] for p, _ in pairs) / statistics.median(h["fill"]["last_ms"] for _, h in pairs)
            print(f"{link} {cc}: rootless slower in {slower} of {len(pairs)} matched loads; median fill ratio {ratio:.3f}")


if __name__ == "__main__":
    main()
