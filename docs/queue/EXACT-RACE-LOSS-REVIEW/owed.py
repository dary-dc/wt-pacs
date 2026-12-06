"""Per arm, load and press: the press's time after its jump, the view's refill end, the loads whose refill was still owed
at the press, and the view frames counted in the jump's window. EXACT-RACE-LOSS-REVIEW, findings M1 and M2.

usage: python3 owed.py ROWS.jsonl ...   (rows of lab/exact-levers/run.mjs, as on claude/exact-race-run)
"""
import json
import statistics as st
import sys

for path in sys.argv[1:]:
    rows = [r for r in map(json.loads, open(path)) if "error" not in r]
    print(path)
    for arm in dict.fromkeys(r["arm"] for r in rows):
        for when in ("during", "rest"):
            for order in (1, 2):
                rs = [r for r in rows if (r["arm"], r["when"], r["order"]) == (arm, when, order)]
                at = [r["press"] - r["step"] for r in rs]
                done = [r["viewDoneMs"] for r in rs if r["viewDoneMs"] is not None]
                owed = sum(1 for r, a in zip(rs, at) if (r["viewDoneMs"] or 0) > a)
                print(f"  {arm:8} {when:6} {order}  press at {st.median(at):6.0f} ms  view done {st.median(done):6.0f} ms"
                      f"  owed at the press {owed}/{len(rs)}  view frames {st.median(r['viewFrames'] for r in rs):4.1f}")
