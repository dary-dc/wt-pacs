"""Per visit: the view connection's cwnd and losses at the exact frame's write (the press) and at 48's (the jump), and PRS's exact connection over the jump.

    python3 press.py lab/one-bundle/rows/tail-trace-1224.jsonl lab/one-bundle/rows/tail-check-1224.jsonl
"""
import json
import sys


def last_before(events, t):
    before = [e for e in events if e["t"] <= t]
    return before[-1] if before else None


def visit(r):
    s = r["serial"]
    stats = sorted((e for e in s.get("written", []) + s.get("acked", []) if "cwnd" in e), key=lambda e: e["t"])
    jump = next(e for e in s["written"] if e["frame"] == 48 and e["ask"])
    acked = [a for a in s.get("acked", []) if a["frame"] in (48, 49)]
    end = max(acked, key=lambda a: a["t"])
    out = {"arm": r["label"], "round": r["round"], "j1": round(r["jumpMs"]),
           "cwnd_jump": jump["cwnd"], "lost_jump": end["lost"] - jump["lost"]}
    exact = [e for e in s["written"] if e["frame"] >= 50 and e["t"] < jump["t"]]
    if exact:
        press = last_before(stats, exact[0]["t"])
        out.update(cwnd_press=press["cwnd"], lost_press_to_jump=jump["lost"] - press["lost"])
    x = r.get("serialExact")
    if x:
        xs = sorted((e for e in x.get("written", []) + x.get("acked", []) if "cwnd" in e), key=lambda e: e["t"])
        a, b = last_before(xs, jump["t"]), last_before(xs, end["t"])
        out.update(exact_conn_cwnd=a and a["cwnd"], exact_conn_lost_over_jump=a and b and b["lost"] - a["lost"])
    return out


for path in sys.argv[1:]:
    for line in open(path):
        r = json.loads(line)
        if r.get("void") or "jumpMs" not in r:
            continue
        try:
            print(path.rsplit("/", 1)[-1], json.dumps(visit(r)))
        except (StopIteration, ValueError):
            print(path.rsplit("/", 1)[-1], json.dumps({"arm": r["label"], "round": r["round"], "unread": True}))
