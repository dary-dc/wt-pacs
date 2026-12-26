#!/usr/bin/env python3
"""From a jump's gesture to its frame's begin, per visit and arm (docs/design/evidence/list-jump-begin.md §2):
the page's write, the server's read, the begin, and where the walk was at the read: in a frame's open, or in the bound's wait.

  python3 lab/want-message/begin_line.py ROWS.jsonl [--visits]
"""
import json, statistics, sys

NONE = 4294967295


def visit(r):
    g, head = r["stepAt"][0], r["gestures"][0]
    at = {}
    for s in r["stamps"]:
        at.setdefault((s[2], s[1]), []).append(s[0] - g)
    first = lambda key, lo: min((t for t in at.get(key, []) if t >= lo), default=None)
    begins = r["begins"]
    k = next(i for i, b in enumerate(begins) if b[1] == head)
    read = first((head, "m"), -5)
    before = begins[k - 1][1]
    began, opened = begins[k - 1][0] - g, first((before, "o"), begins[k - 1][0] - g)
    bound = [(s[0] - g, s[1]) for s in r["stamps"] if s[2] == NONE and s[1] in "qe"]
    last = [kind for t, kind in bound if t <= read][-1:]
    ends = [t for t, kind in bound if kind == "e" and t >= read]
    in_open = began <= read < opened
    in_bound = last == ["q"]
    return {
        "arm": f'{r["link"]} {r["arm"]}', "wait": r["steps"][0], "written": min((t - g for t, _ in r.get("up", []) if t >= g - 5), default=None),
        "read": read, "begun": begins[k][0] - g, "walk": "open" if in_open else "bound" if in_bound else "free",
        "released": opened if in_open else ends[0] if in_bound and ends else None,
    }


def main(path, show):
    rows = [json.loads(l) for l in open(path)]
    void = [r for r in rows if r.get("void") or r.get("error") or not r.get("stepAt")]
    seen = [visit(r) for r in rows if r not in void]
    print(f"{len(rows)} visits, {len(void)} voided or failed")
    for arm in dict.fromkeys(v["arm"] for v in seen):
        vs = [v for v in seen if v["arm"] == arm]
        med = lambda key: statistics.median(v[key] for v in vs if v[key] is not None)
        where = {w: sum(v["walk"] == w for v in vs) for w in ("open", "bound", "free")}
        lag = [v["begun"] - v["released"] for v in vs if v["released"] is not None]
        print(f"{arm:14} n={len(vs):2} wait {med('wait'):6.0f}  written {med('written'):4.0f}  read {med('read'):4.0f} (max {max(v['read'] for v in vs)})"
              f"  begun {med('begun'):5.0f} ({min(v['begun'] for v in vs)}-{max(v['begun'] for v in vs)})  walk at the read {where}"
              f"  begun after the release {min(lag, default='-')}-{max(lag, default='-')} ms")
        for v in vs if show else []:
            print("   ", v)


if __name__ == "__main__":
    main(sys.argv[1], "--visits" in sys.argv)
