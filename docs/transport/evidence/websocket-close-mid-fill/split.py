# Frames read after close(), split at the Close's write on the client and at the server's read of it.
import glob, re, sys
d, ctrace, tc = sys.argv[1], sys.argv[2], float(sys.argv[3])
tw = next(float(l.split()[0]) for l in open(ctrace) if "TCP:" in l and float(l.split()[0]) >= tc and ", 30) = 30" in l)
ev = []
for f in glob.glob(d + "/t.*"):
    pend = None
    for l in open(f):
        m = re.match(r"(\d+\.\d+) (.*)", l)
        if not m: continue
        t, x = float(m[1]), m[2]
        if x.endswith("<unfinished ...>"): pend = (t, x[:-16]); continue
        r = re.match(r"<\.\.\. \w+ resumed>(.*)", x)
        if r and pend: t, x = pend[0], pend[1] + r[1]; pend = None
        ev.append((t, x))
tr = min(t for t, x in ev if t >= tw and re.match(r"recvfrom\(.*TCP:.*= [1-9]", x))
pre = [t for t, x in ev if t >= tc and x.startswith(("pread64", "preadv2")) and ".sbnd>" in x and re.search(r"= [1-9]\d{3,}$", x)]
print(f"close write +{(tw-tc)*1e3:.2f} ms, server read +{(tr-tc)*1e3:.2f} ms; frame reads: before the Close left {sum(t < tw for t in pre)}, "
      f"in flight to the read {sum(tw <= t < tr for t in pre)}, after the read {sum(t >= tr for t in pre)}")
