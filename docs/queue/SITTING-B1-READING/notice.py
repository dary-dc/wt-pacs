"""SITTING-B1-READING: the page's notice of mobile data against B2's app's, loss by loss, on the host's clock.
Usage: python3 notice.py <driver's lab/phone at 0863c6284> <the sitting's raw folder>. The app's onAvailable(LTE) is B2's own-request
switch line plus its `d_os_s`, moved to the host's clock by the nearest clock check of the phone's events (error: that check's half spread)."""
import json
import statistics
import sys

sys.path.insert(0, sys.argv[1])
import viewer_cells as v  # noqa: E402

raw = sys.argv[2].rstrip("/") + "/"
opens = [r for r in map(json.loads, open(raw + "rows-o.jsonl")) if r.get("cell") == "O"]
heard = [b for b in map(json.loads, open(raw + "b2-with-start.jsonl")) if b["heard"] and b.get("transports") == "CELLULAR"]
clocks = [e for e in map(json.loads, open(raw + "rows-o-phone-net-filtered.jsonl")) if e.get("source") == "clock"]
assert len(opens) == len(heard) == 28
gaps, errs = {"nearby": [], "on-demand": []}, []
for r, b in zip(opens, heard):
    app_phone = b["at_ms"] + b["d_os_s"] * 1000
    c = min(clocks, key=lambda c: abs(c["phone_ms"] - app_phone))
    app_host = app_phone - (c["phone_ms"] - (c["host_before_ms"] + c["host_after_ms"]) / 2)
    host_less_open, join_ms, _ = v.page_clock(r)
    online = next(at for at, cause, *_ in r["report"]["breaks"] if cause == "online") + host_less_open
    assert abs(online - app_host) < 1000, "pairs out of order"
    gaps[r["arm"]].append(online - app_host)
    errs.append((c["host_after_ms"] - c["host_before_ms"]) / 2 + join_ms)
for arm, g in gaps.items():
    print(f"{arm}: the page's `online` after the app's onAvailable, ms: median {statistics.median(g):.0f}, {min(g):.0f} to {max(g):.0f}, n={len(g)}")
print(f"error of each, ms: median ±{statistics.median(errs):.0f}, ±{min(errs):.0f} to ±{max(errs):.0f}")
