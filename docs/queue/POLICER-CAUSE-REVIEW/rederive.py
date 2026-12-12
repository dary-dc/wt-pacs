"""POLICER-CAUSE's step 1 re-derived from its raw rows, without its reader: `python3 -I rederive.py rows-step1.jsonl`."""
import collections
import json
import re
import statistics as st
import sys

rows = [json.loads(line) for line in open(sys.argv[1])]
arms = collections.defaultdict(list)
for r in rows:
    tally = re.search(r"server->client sent (\d+) lost \d+ overflowed (\d+) codel \d+ policed (\d+)", " ".join(r["udp"]))
    passed, overflowed, policed = map(int, tally.groups())
    offered = passed + overflowed + policed
    path = r["path"][0]
    arms[(r["label"], r["form"])].append((r["firstMs"], policed / offered, overflowed / offered,
                                          path["datagrams_tx"] / path["sendmsg"]))
for (arm, form), v in sorted(arms.items()):
    print("%s %s n=%d P median %.0f ms [%s]; policed share %.2f; overflow share %.2f; datagrams per sendmsg %.1f" % (
        arm, form, len(v), st.median(x[0] for x in v), ", ".join("%.0f" % x[0] for x in sorted(v)),
        st.median(x[1] for x in v), st.median(x[2] for x in v), st.median(x[3] for x in v)))
for arm in ("AB", "R"):
    pol, sh = ([x[0] for x in arms[(arm, f)]] for f in ("POL10", "SH10"))
    ratio = st.median(pol) / st.median(sh)
    print("%s POL10/SH10 x%.2f; reproduced (x4 and every POL10 above the slowest SH10): %s" % (
        arm, ratio, ratio >= 4 and min(pol) > max(sh)))
print("rows", len(rows), "first", min(r["t"] for r in rows), "last", max(r["t"] for r in rows))
