# Per visit of streams.tsv: frames 1 and 2, each copy (fill streams 7-23, ask streams above), and the MB of it received after
# the frame was first held whole (derived: uniform rate within a stream). Usage: python3 copies.py <streams.tsv>
import csv, sys, collections
S = {2113288:0,2117346:1,2119162:2,2117274:3,2127860:4}
V = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t"): V[r["visit"]].append(r)
def frame(r):
    n = int(r["bytes"]); s = int(r["stream"])
    if r["fin"] == "True": return S.get(n)
    if r["reset_at"]: return S.get(int(r["reset_at"]))
    if s in (7,11,15,19,23) and n > 5000: return (s-7)//4
    return None
for v in sorted(V, key=lambda v:(v.split("-")[-1], v)):
    rs = V[v]; out=[]
    held = {}
    for r in rs:
        f = frame(r)
        if f is not None and r["fin"]=="True": held[f]=min(held.get(f,1e9),int(r["last"]))
    s7 = next(r for r in rs if r["stream"]=="7")
    tot = {"ask":0,"fill":0}
    for f in (1,2):
        for r in rs:
            if frame(r)!=f: continue
            a,b,n = int(r["first"]),int(r["last"]),int(r["bytes"]); s=int(r["stream"])
            kind = "fill" if s<=23 else "ask"
            ah = 0.0
            if f in held and b>held[f]: ah = n*(b-max(a,held[f]))/max(1,b-a)/1e6
            tot[kind]+=ah
            out.append(f"f{f} {kind} s{s} {n/1e6:.2f}{'W' if r['fin']=='True' else ''}{' stop'+r['stop'] if r['stop'] else ''} {a/1e3:.2f}-{b/1e3:.2f} ah{ah:.2f}")
    print(v[10:], "f0stop", s7["stop"] or "-", "f0last", s7["last"], "| ask·fill %.2f·%.2f"%(tot["ask"],tot["fill"]))
    for o in out: print("   ", o)
