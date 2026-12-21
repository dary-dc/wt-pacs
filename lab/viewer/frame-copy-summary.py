"""lab/viewer/frame-copy.mjs's rows by cell and arm: each arm over A paired within its round, the median and the rounds' range.
docs/client/evidence/copying-a-frame-out-of-the-decoder.md §3

    python3 lab/viewer/frame-copy-summary.py lab/viewer/rows/frame-copy-time.jsonl lab/viewer/rows/frame-copy-memory.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

AB = "partition_alloc/partitions/array_buffer"


def measures(r):
    """A load's numbers: the fill and the decodes' mean; with a cine, the renderer's peaks and their growth over the fill's end."""
    m = {"fill ms": r["fillMs"], "decode ms": r["decodeMs"]}
    cine = [s for s in r["samples"] if s["phase"] == "cine"]
    if cine:
        filled = r["samples"][0]
        ab = lambda s: s["allocators"].get("renderer", {}).get(AB)
        # A phone has no PSS: its renderer's private footprint from the dumps stands in.
        rss = lambda s: s["renderer"] if s["renderer"] is not None else s["allocators"].get("renderer", {}).get("footprint", 0)
        m["PSS peak MiB"] = max(rss(s) for s in cine)
        m["PSS growth MiB"] = m["PSS peak MiB"] - rss(filled)
        m["array_buffer peak MiB"] = max(ab(s) or 0 for s in cine)
        m["array_buffer growth MiB"] = m["array_buffer peak MiB"] - (ab(filled) or 0)
        malloc = lambda s: s["allocators"].get("renderer", {}).get("malloc") or 0
        m["malloc peak MiB"] = max(malloc(s) for s in cine)
        for s in r["samples"]:
            if s["phase"] == "gc":
                m["PSS after collection MiB"] = rss(s)
                m["malloc after collection MiB"] = malloc(s)
    return m


def main(paths):
    loads, digests = [], defaultdict(dict)
    for path in paths:
        for line in open(path):
            r = json.loads(line)
            if r.get("kind") == "digests":
                digests[r["series"]][r["arm"]] = (r["sha"], r["error"])
            else:
                loads.append((path, r))
    for series, arms in digests.items():
        shas = {json.dumps(sha, sort_keys=True) for sha, _ in arms.values()}
        errors = [a for a, (_, e) in arms.items() if e]
        print(f"{series}: digests of {sum(len(s) for s, _ in arms.values())} held frames over {len(arms)} arms: "
              f"{'the same' if len(shas) == 1 else 'DIFFER'}{'; errors in ' + ','.join(errors) if errors else ''}")
    errors = [(r["arm"], r["series"], r["error"]) for _, r in loads if r["error"]]
    print(f"loads {len(loads)}, with an error {len(errors)} {errors[:3]}")
    cells = defaultdict(lambda: defaultdict(dict))
    for path, r in loads:
        if not r["error"]:
            cells[(path, r["series"])][r["round"]][r["arm"]] = measures(r)
    for (path, series), rounds in cells.items():
        print(f"\n{path.split('/')[-1]} · {series} · {len(rounds)} rounds")
        arms = sorted({a for rd in rounds.values() for a in rd})
        names = list(next(iter(next(iter(rounds.values())).values())).keys())
        print(f"{'measure':26}" + "".join(f"{a + ' median':>16}" for a in arms) + "".join(f"{a + '/A':>22}" for a in arms if a != "A") + f"{'C/B':>22}")
        for n in names:
            med = lambda a: statistics.median(rd[a][n] for rd in rounds.values() if a in rd)

            def ratio(a, b):
                xs = sorted(rd[a][n] / rd[b][n] for rd in rounds.values() if a in rd and b in rd and rd[b][n])
                return f"{statistics.median(xs):.3f} [{xs[0]:.3f}–{xs[-1]:.3f}]" if xs else "–"
            print(f"{n:26}" + "".join(f"{med(a):>16.0f}" for a in arms) + "".join(f"{ratio(a, 'A'):>22}" for a in arms if a != "A") + f"{ratio('C', 'B'):>22}")


if __name__ == "__main__":
    main(sys.argv[1:])
