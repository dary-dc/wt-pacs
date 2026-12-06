# Rule (3) of dav1d fetched on need, re-read on the failed route's rows: docs/client/evidence/dav1d-fetched-on-need.md
#   git show origin/claude/proposals:lab/proposals/rows/r5-failed.jsonl > r5f.jsonl && python3 rule3_reread.py r5f.jsonl
import itertools
import json
import sys

rows = [json.loads(line) for line in open(sys.argv[1])]
stale, outcome = {}, {}
for r in rows:
    run, routes = r["run"], r["run"].get("routes", [])
    key = (run["id"], r["round"], r["arm"])
    # As r5_summary.py: a step that shows the same route as the one before it showed no new picture.
    stale[key] = frozenset(int(f[0]) for i, f in enumerate(routes) if i and f[1] == routes[i - 1][1])
    outcome[key] = (run["cold"]["status"].split(" · ")[3], run["cold"]["decoders"])

series, rounds = sorted({k[0] for k in stale}), sorted({k[1] for k in stale})
holds = True
for s in series:
    ref = [len(stale[s, a, "today"] ^ stale[s, b, "today"]) for a, b in itertools.combinations(rounds, 2)]
    for arm in ("probe", "lazy"):
        diff = [len(stale[s, r, arm] ^ stale[s, r, "today"]) for r in rounds]
        same = all(outcome[s, r, arm] == outcome[s, r, "today"] for r in rounds)
        ok = same and max(diff) <= max(ref)
        holds &= ok or arm == "lazy"
        print(f"{s} {arm}: counts and routes as today's {same}; difference a round {diff}; today's spread {ref}; holds {ok}")
        for r in rounds:
            print(f"    round {r}: {arm} {sorted(stale[s, r, arm])}  today {sorted(stale[s, r, 'today'])}")
print("rule (3) re-read for (c):", "holds" if holds else "fails")
