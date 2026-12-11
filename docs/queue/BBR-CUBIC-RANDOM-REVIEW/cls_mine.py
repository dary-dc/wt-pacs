"""Independent re-derivation of BBR-CUBIC-RANDOM step 1: truth from the relay's drop log, opening events by QUIC's
recovery rule (a loss opens a congestion event when its packet was sent after the last opening event's time), the
verdict at RFC 9406's q* = max(4 ms, min_rtt/8) without the 16 ms ceiling."""
import json, sys, collections, bisect
rows = [json.loads(l) for l in open(sys.argv[1])]
WIN = int(float(sys.argv[2]) * 1e6) if len(sys.argv) > 2 else 5_000_000  # drop must follow send within this
out = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # cong, C->R, rand, R->C, unmatched, events
kinds = collections.Counter()
for r in rows:
    drops = sorted((int(t), k, int(b)) for t, k, b in r["drops"])
    ts = [d[0] for d in drops]
    for d in drops: kinds[d[1]] += 1
    rec = -1
    key = (r["cell"], r["cc"])
    for e in sorted((x for x in r["losses"] if not x["persistent"]), key=lambda x: x["now_ns"]):
        if e["sent_ns"] <= rec:
            continue
        rec = e["now_ns"]
        o = out[key]; o[5] += 1
        i = bisect.bisect_left(ts, e["sent_ns"])
        if i == len(ts) or ts[i] - e["sent_ns"] > WIN:
            o[4] += 1; continue
        truth = "cong" if drops[i][1] != "loss" else "rand"
        q = max(4000, e["min_rtt_us"] // 8)
        said = "cong" if e["rtt_latest_us"] > e["min_rtt_us"] + q else "rand"
        if truth == "cong":
            o[0] += 1; o[1] += said == "rand"
        else:
            o[2] += 1; o[3] += said == "cong"
print("drop kinds", dict(kinds))
print("cell    cc              events unmatched  cong C->R   rand R->C")
for k in sorted(out):
    c, cr, ra, rc, um, ev = out[k]
    print("%-7s %-15s %6d %9d %5d %4d %6d %4d (%.0f%%)" % (k[0], k[1], ev, um, c, cr, ra, rc, 100 * rc / ra if ra else 0))
