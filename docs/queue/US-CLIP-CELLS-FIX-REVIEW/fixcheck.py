"""US-CLIP-CELLS-FIX-REVIEW: an independent reading of lab/clip-switch/rows/ (f0c984a26).
For each valid load: T0 fitted from frames >= 5 (median and least squares with free slope), the in-order T_sf from the
first ask, frame 0's lag in frame transfer times, and the zero-wait ratio (N - lag)/(N - 1).
  python3 -I fixcheck.py cell.jsonl rerun-void.jsonl"""
import json, sys, statistics as st

def stall_free(at, rate):
    return max(a - i * 1000 / rate for i, a in enumerate(at))

rows = []
for src, path in enumerate(sys.argv[1:]):
    for line in open(path):
        r = json.loads(line); r["src"] = src; rows.append(r)
void = {(r["src"], r["set"], r["k"]) for r in rows if r.get("kind") == "relay" and r["void"]}
loads = [r for r in rows if not r.get("kind") and (r["src"], r["set"], r["k"]) not in void
         and not r["errors"] and not r["inexact"]]

def per_load(r):
    n, g = len(r["bytes"]), r["kbit"]           # kbit/s == bit/ms
    at = [r["at"][str(i)] for i in range(n)]
    cum, s = [], 0
    for b in r["bytes"]: s += b; cum.append(s * 8 / g)   # ms of link time to deliver frames 0..i
    t0s = [at[i] - cum[i] for i in range(5, n)]
    t0 = st.median(t0s)
    # least squares a_i = t0 + c * cum_i over i >= 5: c is the goodput's share of the nominal rate's inverse
    xs, ys = cum[5:], at[5:]
    mx, my = st.mean(xs), st.mean(ys)
    c = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    t0_ls = my - c * mx
    model = [t0 + x for x in cum]
    tsf, tsf_m = stall_free(at, r["rate"]), stall_free(model, r["rate"])
    btime = cum[0]                              # frame 0's transfer time at the nominal rate
    mean_btime = cum[-1] / n
    lag = (at[0] - t0) / mean_btime
    return dict(set=r["set"], k=r["k"], arm=r["arm"], n=n, tsf=tsf, tsf_model=tsf_m, rel=tsf / tsf_m - 1,
                lag=lag, ratio=(n - lag) / (n - 1), slope=c, t0=t0, t0_ls=t0_ls, t0_spread=max(t0s) - min(t0s),
                wait=tsf - at[0], wait_pred=tsf_m - at[0], wait_inorder=tsf_m - (t0 + btime), a0=at[0],
                pre=(at[0] - (t0 + btime)))

out = [per_load(r) for r in loads]
cells = {}
for o in out: cells.setdefault((o["set"], o["k"], o["arm"]), []).append(o)
med = lambda xs: st.median(xs)
print("| clip | k | arm | n loads | T_sf meas | T_sf in-order (fit T0) | rel | lag (frames) | ratio | slope | T0 spread | wait meas | wait in-order less lag | frame0 late vs model |")
print("|---|--:|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
for key in sorted(cells):
    c = cells[key]
    f = lambda k: med([o[k] for o in c])
    print(f"| {key[0]} | {key[1]} | {key[2]} | {len(c)} | {f('tsf'):.0f} | {f('tsf_model'):.0f} | {100*f('rel'):+.1f}% "
          f"({100*min(o['rel'] for o in c):+.1f}..{100*max(o['rel'] for o in c):+.1f}) | {f('lag'):.2f} ({min(o['lag'] for o in c):.2f}..{max(o['lag'] for o in c):.2f}) "
          f"| {f('ratio'):.3f} | {f('slope'):.3f} | {f('t0_spread'):.0f} | {f('wait'):.0f} | {f('wait_pred'):.0f} | {f('pre'):.0f} |")

print("\nE, T_sf measured less the in-order T_sf from the same load's fit (ms), median (range):")
for key in sorted(cells):
    if key[2] != "E": continue
    d = [o["tsf"] - o["tsf_model"] for o in cells[key]]
    print(f"  {key[0]} {key[1]}: {st.median(d):.0f} ({min(d):.0f}..{max(d):.0f})")
