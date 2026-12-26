"""SITTING-B1-READING-REVIEW: the reading's figures recomputed from the committed rows, sharing with read.py only the driver's `void` (the valid set).
Usage: python3 recompute.py <driver's lab/phone at 0863c6284> <the sitting's raw folder>. Loss, page clock and rises are reimplemented here."""
import json
import math
import statistics as st
import sys

sys.path.insert(0, sys.argv[1])
import viewer_cells as v  # noqa: E402

raw = sys.argv[2].rstrip("/") + "/"
P_MS = 937


def m(xs):
    return f"{st.median(xs):.0f} ({min(xs):.0f} to {max(xs):.0f}), n={len(xs)}"


def read(r):
    lo, hi = r["loss"]["hostMs"]
    best = min(r["polls"], key=lambda p: p["hostMs"][1] - p["hostMs"][0])
    host_less_open = (best["hostMs"][0] + best["hostMs"][1]) / 2 - best["openMs"]
    loss_page = (lo + hi) / 2 - host_less_open
    seen = [p for p in r["polls"] if (p.get("view") or {}).get("at") is not None]
    base = [p for p in seen if p["hostMs"][1] <= lo][-1]["view"]["bytes"]
    rises, last, prev = [], base, None
    for p in seen:
        if p["view"]["bytes"] > last and p["hostMs"][1] > lo:
            rises.append((p["view"]["at"] - loss_page, prev, p["hostMs"][1] - (lo + hi) / 2))
            last = p["view"]["bytes"]
        prev = p["view"]["at"] - loss_page
    br = [(at - loss_page, c if c != "type" else f"type {d}") for at, c, d, *_ in r["report"]["breaks"]]
    first = lambda k: next((a for a, c in br if c == k), None)  # noqa: E731
    return rises, first, br


opens = [r for r in map(json.loads, open(raw + "rows-o.jsonl")) if r.get("cell") == "O"]
valid = [r for r in opens if v.void(r) is None]
ks = []
for arm in ("nearby", "on-demand"):
    rows = [read(r) for r in valid if r["arm"] == arm]
    print(f"== {arm}: {len(rows)} valid of {sum(1 for r in opens if r['arm'] == arm)}")
    fr = [x[0][0][0] for x in rows]
    nx = [next(z for z in x[0] if z[0] >= 200) for x in rows]
    ended = [min(a for a, c in x[2] if c in ("closed", "silent")) for x in rows]
    closed_first = [x[1]("closed") for x in rows]
    print("first rise read (page)", m(fr), "| host-clock poll return", m([x[0][0][2] for x in rows]))
    print("next rise read (page)", m([z[0] for z in nx]), "| poll before", m([z[1] for z in nx]),
          "| host-clock poll return", m([z[2] for z in nx]))
    print("old session closed before 1 s", m([c for c in closed_first if c < 1000]), "silent:", [round(x[1]("silent")) for x in rows if x[1]("silent") is not None])
    for k in ("offline", "online", "type cellular"):
        print(k, m([x[1](k) for x in rows]))
    print("first rise before online", sum(f < x[1]("online") for f, x in zip(fr, rows)), "| no later than old end", sum(f <= e for f, e in zip(fr, ended)))
    print("rises between the first and 200 ms:", sum(1 for x in rows for z in x[0][1:] if z[0] < 200))
    print("next rise's poll-before after old end", sum(z[1] >= e for z, e in zip(nx, ended)), "| after type cellular", sum(z[1] >= x[1]("type cellular") for z, x in zip(nx, rows)))
    print("next rise less type cellular", m([z[0] - x[1]("type cellular") for z, x in zip(nx, rows)]))
    print("second rise after next", m([x[0][x[0].index(z) + 1][0] - z[0] for z, x in zip(nx, rows)]))
    ks += [math.ceil(z[2] / P_MS) for z in nx]
    ks_page = [math.ceil(z[0] / P_MS) for z in nx]
    print("k by the page clock read", {k: ks_page.count(k) for k in sorted(set(ks_page))})
print("k = ceil(next rise, host clock / 937 ms), 24 opens:", {k: ks.count(k) for k in sorted(set(ks))})

b2 = [json.loads(line) for line in open(raw + "b2-with-start.jsonl")]
own, gap52, lost52 = [], [], []
for i, b in enumerate(b2):
    if b["heard"] and b.get("transports") == "CELLULAR":
        own.append(b)
        p = b2[i - 1]
        if p["to"] == "52" and not p["heard"]:
            gap52.append((b["at_ms"] - p["at_ms"]) / 1000)
            lost52.append((b["at_ms"] - p["at_ms"]) / 1000 + b["wifi_lost_s"])
d = [b["d_os_s"] for b in own]
print(f"own-request lines to CELLULAR {len(own)}, each after a 'to 52': {len(gap52)}")
print(f"D_os own line s: {st.median(d):.3f} ({min(d):.3f} to {max(d):.3f})")
f52 = [g + b["d_os_s"] for g, b in zip(gap52, own)]
print(f"to 52 line to own line s: {st.median(gap52):.3f} ({min(gap52):.3f} to {max(gap52):.3f}); D_os from to-52 {st.median(f52):.3f} ({min(f52):.3f} to {max(f52):.3f}); over 0.197: {sum(x > 0.197 for x in f52)}")
print(f"onLost less to-52 line s: {st.median(lost52):.3f} ({min(lost52):.3f} to {max(lost52):.3f})")
ag = [-b["wifi_address_gone_s"] for b in own if b.get("wifi_address_gone_s") is not None]
av = [-b["wifi_address_gone_s"] + b["d_os_s"] for b in own if b.get("wifi_address_gone_s") is not None]
print(f"address gone to own line s: {st.median(ag):.3f} ({min(ag):.3f} to {max(ag):.3f}), to onAvailable {st.median(av):.3f} ({min(av):.3f} to {max(av):.3f}), n={len(ag)}")

print("== checks of single claims")
for arm in ("nearby", "on-demand"):
    for r in (r for r in valid if r["arm"] == arm):
        rises, first, br = read(r)
        lo = r["loss"]["hostMs"][0]
        nx = next(z for z in rises if z[0] >= 200)
        mid = sum(r["loss"]["hostMs"]) / 2
        print(f"{arm:9} first rise host less earliest removal {rises[0][2] + mid - lo:5.0f} | next less type cellular {nx[0] - first('type cellular'):5.0f}"
              f" | silent {first('silent')} | causes {sorted({c for _, c in br})}")
