"""Per opening event of every cubic-classify visit: does the window hold exactly when the trace's rtt_latest says the
loss met no queue (RFC 9406 q*)? Run from the directory holding cls.jsonl and arms.jsonl (the row's gunzipped rows)."""
import json
def opens(ev):
    rec, o = -1, []
    for e in sorted((x for x in ev if not x["persistent"]), key=lambda x: x["now_ns"]):
        if e["sent_ns"] > rec: rec = e["now_ns"]; o.append(e)
    return o
for f in ("cls.jsonl", "arms.jsonl"):
    agree, dis = 0, []
    for l in open(f):
        r = json.loads(l)
        if r.get("cc") != "cubic-classify" and r.get("label") != "C": continue
        for e in opens(r["losses"]):
            q = max(4000, e["min_rtt_us"] // 8)
            if (e["rtt_latest_us"] < e["min_rtt_us"] + q) == (e["window_after"] >= e["window_before"]): agree += 1
            else: dis.append((r.get("cell"), e))
    print(f, "agree", agree, "disagree", len(dis), dis)
