import json, sys, statistics as st
rows=[json.loads(l) for l in open(sys.argv[1])]
by={}
for r in rows:
    s=r["server"]; d=s["udp_tx_bytes"]-s["lost_bytes"]
    by.setdefault((r["label"],r["cell"]),[]).append((d/s["bytes"], (s["bytes"]-d)/1e6, len(s["ahead"]), s["aheadBytes"]/1e6, s["udp_tx_bytes"]/1e6, s["ended"], r["fillMs"] is not None and r["fillMs"]>0, s["bytes"]))
for k in sorted(by):
    v=by[k]; ra=[x[0] for x in v]; nd=[x[1] for x in v]
    print(k, len(v), "ratio med %.3f [%.3f-%.3f]"%(st.median(ra),min(ra),max(ra)), "notdeliv med %.2f [%.2f-%.2f]"%(st.median(nd),min(nd),max(nd)),
          "ahead", sorted(set(x[2] for x in v)), "aheadMB %.3f"%v[0][3], "tx med %.3f"%st.median(x[4] for x in v), "ended", all(x[5] for x in v), "fill", all(x[6] for x in v), "written", sorted(set(x[7] for x in v)))
for c in ("J1","J3"):
    v=by[("AB",c)]; nd=st.median(x[1] for x in v); print(c,"crossed frames %.1f"%((7.378-nd)/(7.378/16)))
    # overhead-corrected: frame bytes delivered ~ delivered/1.019
    r2=[ (x[7]-(x[0]*x[7])/1.0186)/1e6 for x in v]; print(c,"not delivered, overhead-corrected med %.2f -> crossed %.1f"%(st.median(r2),(7.378-st.median(r2))/(7.378/16)))
print("6 MiB =",6*2**20/1e6)
