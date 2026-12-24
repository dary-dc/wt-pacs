# Timeline of one traced session around the client's close: python3 analyze.py <server trace dir> <client trace> <t_close>
import glob, re, sys
d, ctrace, tc = sys.argv[1], sys.argv[2], float(sys.argv[3])
cw = [float(l.split()[0]) for l in open(ctrace) if "TCP:" in l and l.split()[0] > str(tc - 0.001) and float(l.split()[0]) >= tc and ", 30) = 30" in l]
t_wire = cw[0] if cw else None
ev = []
for f in glob.glob(d + "/t.*"):
    tid = f.rsplit(".", 1)[1]
    pend = {}
    for l in open(f):
        m = re.match(r"(\d+\.\d+) (.*)", l)
        if not m: continue
        t, x = float(m[1]), m[2]
        if x.endswith("<unfinished ...>"): pend[tid] = (t, x[:-16]); continue
        r = re.match(r"<\.\.\. (\w+) resumed>(.*)", x)
        if r and tid in pend: t0, h = pend.pop(tid); x = h + r[2]; t = t0
        ev.append((t, tid, x))
ev.sort()
sock = [e for e in ev if "TCP:" in e[2]]
reads = [e for e in sock if re.match(r"(read|recvfrom)\(", e[2])]
writes = [e for e in sock if e[2].startswith("writev") or e[2].startswith("write(")]
pre = [e for e in ev if e[2].startswith(("pread64", "preadv2")) and ".sbnd>" in e[2] and not re.search(r"= -1", e[2])]
rd_after = [e for e in reads if e[0] >= tc]
first_data = next((e for e in rd_after if re.search(r"= [1-9]\d*$", e[2])), None)
print("client close() js", tc, "close write on client socket", t_wire)
print("server socket reads before close (last 3):")
for e in [e for e in reads if e[0] < tc][-3:]: print("  ", round((e[0]-tc)*1e3, 2), "ms", e[1], e[2][:120])
print("server socket reads after close (first 6):")
for e in rd_after[:6]: print("  ", round((e[0]-tc)*1e3, 2), "ms", e[1], e[2][:120])
print("first read with data after close:", first_data and round((first_data[0]-tc)*1e3, 2), "ms")
print("last frame write:", writes and round((writes[-1][0]-tc)*1e3, 2), "ms; writes after close:", sum(1 for e in writes if e[0] >= tc))
print("bundle reads after close:", sum(1 for e in pre if e[0] >= tc), "last at", pre and round((pre[-1][0]-tc)*1e3, 2), "ms")
print("threads: writer", sorted({e[1] for e in writes}), "socket readers", sorted({e[1] for e in reads}))
