"""CLIENT 4 recomputed from lab/redial-after-drop/rows/counted-fix/rows.jsonl at 9c7399ff8: the owed frame's paint from the restore, by arm and cut.
    python3 c4.py <release-v0 tree>"""
import json, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1] + "/lab/redial-after-drop/rows/counted-fix/rows.jsonl") if l.strip()]
t = {}
for r in rows:
    t.setdefault((r["cut"], r["arm"]), []).append(((r["paintedAt"] - r["restoredAt"]) / 1000, r["order"]))
for cut in ("none", "removed-3s", "removed-20s"):
    f, c = sorted(t[(cut, "fix")]), sorted(t[(cut, "current")])
    print(cut, "fix", f, "current", c, "median fix - current %+.2f s" % (st.median(x for x, _ in f) - st.median(x for x, _ in c)),
          "extremes %+.2f..%+.2f" % (min(x for x, _ in f) - max(x for x, _ in c), max(x for x, _ in f) - min(x for x, _ in c)))
