import json, sys, statistics as st
d = json.load(open(sys.argv[1]))
band = {"scheme": (0.30, 2.78, 38.5, 360.8), "replyProxy": (0.08, 0.87, 10.3, 113.7), "replyProxyBusy": (None, 10.87, None, None),
        "messagePort": None, "sharedBuffer": None}
def p90(x): x = sorted(x); return x[int(0.9 * (len(x) - 1))]
for link in band:
    vs = [v for v in d["visits"] if v["link"] == link and "frameMs" in v]
    fr = [f for v in vs for f in v["frameMs"]]; fills = [v["fillMs"] for v in vs]
    b = 0 if link == "scheme" else st.median([v["clock"]["bracketMs"] for v in vs])
    first = [round(v["frameMs"][0], 2) for v in vs]; rest = [round(st.median(v["frameMs"][1:]), 2) for v in vs]
    m = st.median(fr); bd = band[link]
    verdict = "" if not bd else ("over" if m - b / 2 > bd[1] else "inside/undecided")
    fv = "" if not bd or bd[3] is None else ("over" if st.median(fills) > bd[3] else ("under fast" if st.median(fills) < bd[2] else "inside"))
    print(f"{link}: visits {len(vs)} frames {len(fr)} median {m:.2f} p90 {p90(fr):.2f} b {b:.2f} frame {verdict}; fill median {st.median(fills):.1f} ({fv}) per-frame-in-fill {st.median(fills)/130:.2f}; first-of-visit {first} rest-median {rest}")
print("held:", [(round(h['chunks'][-1]['atMs'],1), round(h['endMs'])) for h in d["held"]])
print("ws visits:", sum(v['link']=='webSocket' for v in d['visits']), {v.get('error') for v in d['visits'] if v['link']=='webSocket'})
