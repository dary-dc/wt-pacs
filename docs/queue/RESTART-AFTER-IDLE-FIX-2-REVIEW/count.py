"""Own reader: the restart is the first datagram after the LONGEST silence in the down queue log that 300+ datagrams
follow within 1 s (a flight; not the first silence over 1 s);
counts from the drops log the overflow drops in the 400 ms and 2 s after it, the datagrams sent in the 400 ms, the time to
the first drop, and from the rows the stop (steps[-1]); slow = under 535 datagrams in 400 ms; late = stop > 1590 ms."""
import gzip, json, os, sys, collections
ROWS = sys.argv[1]
agg = collections.defaultdict(lambda: collections.Counter())
lines = []
for v in ("m-par", "m-fix"):
    for l in open(os.path.join(ROWS, f"{v}.jsonl")):
        r = json.loads(l)
        loss = r["loss"].split("--loss ")[1].split()[0] if r["loss"] else "0"
        raw = os.path.join(ROWS, "raw", f"{r['cell']}-{r['link']}-{loss}-{r['round']}-{r['arm']}-{v}")
        ts = [int(x.split()[0]) for x in gzip.open(raw + "/queue.log.gz", "rt") if x.strip()]
        import bisect
        flight = lambda i: bisect.bisect_left(ts, ts[i] + 1e9) - i >= 300
        g = max((i for i in range(1, len(ts)) if flight(i)), key=lambda i: ts[i] - ts[i - 1])
        t0, gap = ts[g], (ts[g] - ts[g - 1]) / 1e9
        sent = sum(1 for t in ts[g:] if t < t0 + 4e8)
        dr = sorted(int(x.split()[0]) for x in open(raw + "/drops.log") if "overflow" in x)
        d400 = sum(t0 <= d < t0 + 4e8 for d in dr); d2 = sum(t0 <= d < t0 + 2e9 for d in dr)
        first = next(((d - t0) / 1e6 for d in dr if d >= t0), None)
        stop = r["steps"][-1] if r.get("steps") and not r.get("error") else None
        k = (r["link"], r["cell"], loss, r["arm"], v); a = agg[k]
        a["n"] += 1; a["ovf400"] += d400 > 0; a["drop2s"] += d2 > 0; a["late"] += (stop or 0) > 1590; a["slow"] += sent < 535
        a["err"] += stop is None
        lines.append((v, r["round"], loss, r["arm"], round(gap, 2), sent, d400, d2, None if first is None else round(first), stop))
print("link cell loss arm variant | n | overflow<400ms | drop<2s | late>1590 | slow<535 pkts | errors")
tot = collections.defaultdict(collections.Counter)
for k in sorted(agg):
    a = agg[k]; tot[k[4]].update(a)
    print(" ".join(k), "|", a["n"], "|", a["ovf400"], "|", a["drop2s"], "|", a["late"], "|", a["slow"], "|", a["err"])
for v, a in tot.items():
    print("pooled", v, "| n", a["n"], "| ovf400", a["ovf400"], "| drop2s", a["drop2s"], "| late", a["late"], "| slow", a["slow"], "| err", a["err"])
print("\nvariant round loss arm | idle s | datagrams in 400 ms | drops 400ms | drops 2s | first drop ms | stop ms")
for x in sorted(lines): print(*x)
