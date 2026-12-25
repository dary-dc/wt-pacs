# The I arm's frames written twice on BURST, from the rows: which copy the page handed on, and each visit's steps with
# the second copies' link time taken off. docs/design/evidence/list-without-a-hold.md §3, *Correction*
import json
import statistics
import sys

BYTES_A_MS = 20e6 / 8 / 1000
LAST_OF_STEP = [5 * b + 5 for b in range(6)]

rows = [json.loads(line) for line in open(sys.argv[1])]
for link in ("r40", "r150"):
    sums, slowest = [], []
    for r in rows:
        if (r["link"], r["cell"], r["arm"]) != (link, "BURST", "I"):
            continue
        t0 = r["asks"][0]["t"]
        first, second = {}, []
        for a in r["asks"]:
            if a["i"] in first:
                second.append(a)
            else:
                first[a["i"]] = a["t"]
        handed = {f["i"]: f for f in r["landed"]}
        steps = list(r["steps"])
        for c in second:
            f = handed[c["i"]]
            times = sum(1 for g in r["landed"] if g["i"] == c["i"])
            print(f"{link} round {r['round']} frame {c['i']}: written {(first[c['i']] - t0) / 1e3:.2f} and {(c['t'] - t0) / 1e3:.2f} s;"
                  f" handed on {times}×, named {(f['ask'] - t0) / 1e3:.2f}, last byte {(f['lastByte'] - t0) / 1e3:.2f} s")
            # Behind it on the link: the first step whose last frame the server wrote after the copy.
            k = next((k for k, i in enumerate(LAST_OF_STEP) if first.get(i, 0) > c["t"]), None)
            if k is not None:
                steps[k] -= f["bytes"] / BYTES_A_MS
        sums.append(sum(steps))
        slowest.append(max(steps))
    print(f"{link} BURST I, the copies' link time off (derived): median sum {statistics.median(sums):.0f} ms, slowest {statistics.median(slowest):.0f} ms")
