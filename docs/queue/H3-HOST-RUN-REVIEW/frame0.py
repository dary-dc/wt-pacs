import json, random, statistics as st, sys
for f in sys.argv[1:]:
    o = {(r["round"], r["arm"], r["cell"]): r for r in map(json.loads, open(f)) if r["round"] > 0}
    x = [o[(r, "Sf", "C1")]["C1f"]["frame0Ms"] / o[(r, "W", "C1")]["C1f"]["frame0Ms"] - 1 for r in range(1, 17)]
    rng = random.Random(1); b = sorted(st.median(rng.choices(x, k=16)) for _ in range(10000))
    print(f, "C1f frame 0 (16 028 B) S/W-1 median %+.1f%% [%+.1f, %+.1f]" % (100 * st.median(x), 100 * b[250], 100 * b[9749]))
