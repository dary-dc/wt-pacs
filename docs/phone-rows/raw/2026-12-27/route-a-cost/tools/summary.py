"""summary.py OUT: per-arm medians and ranges of the counted visits, paired ratios by round, and what surrounds them."""
import json, re, statistics as st, sys
from pathlib import Path
out = Path(sys.argv[1]); rows = [json.loads(l) for l in (out / "rows.jsonl").read_text().splitlines()]
arms = ["relay", "own", "chrome", "compose"]; good = [r for r in rows if r["counted"]]
def net(d, when, name):
    m = re.search(rf"^\s*{name}:\s*(\d+)", (d / f"netdev-{when}.txt").read_text(), re.M); return int(m.group(1)) if m else 0
def mm(v, n=1): return f"{round(st.median(v), n)} ({round(min(v), n)}-{round(max(v), n)})" if v else "-"
print("arm | counted | peak MiB | after MiB | cpu s | first ms | visit s | wifi x series | lo x series")
series = int(re.search(r"series_bytes=(\d+)", (out / "device-arms.txt").read_text()).group(1))
for a in arms:
    g = [r for r in good if r["arm"] == a]; ds = [out / f"{r['round']}-{a}" for r in g]
    rx = lambda n: [(net(d, "after", n) - net(d, "before", n)) / series for d in ds]
    print(a, len(g), mm([r["peak_kb"] / 1024 for r in g], 0), mm([r["after_kb"] / 1024 for r in g], 0), mm([r["cpu_ticks"] / 100 for r in g], 2),
          mm([r["first_ms"] for r in g if r["first_ms"]], 0), mm([r["visit_s"] for r in g]), mm(rx("wlan0"), 2), mm(rx("lo"), 2), sep=" | ")
by = {(r["round"], r["arm"]): r for r in good}
for x, y in [("relay", "chrome"), ("relay", "compose"), ("relay", "own"), ("own", "chrome")]:
    for k in ["peak_kb", "after_kb", "cpu_ticks"]:
        v = [by[n, x][k] / by[n, y][k] for n in range(1, 8) if (n, x) in by and (n, y) in by]
        print(f"{x}/{y} {k}: {mm(v, 3)} rounds={len(v)} {[round(i, 2) for i in v]}")
print("void", {f"{r['round']}-{r['arm']}": r["void"] for r in rows if r["void"]}, "killed", [r["killed"] for r in rows if r["killed"]])
print("dialog", {d.name: (d / "dialog.txt").read_text().strip() for d in sorted(out.glob("[0-9]-*")) if (d / "dialog.txt").exists()})
