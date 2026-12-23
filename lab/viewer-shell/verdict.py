"""Each pass of docs/native/evidence/viewer-in-app-shell.md per system and runtime, from rows.jsonl: verdict.py ROWS..."""
import json
import sys
from collections import defaultdict


def page(row):
    r = row["result"]
    return r.get("page") if isinstance(r, dict) and isinstance(r.get("page"), dict) else {}


def drove(row):
    r = row["result"]
    if not isinstance(r, dict):
        return {}, {}
    before = r.get("before") if isinstance(r.get("before"), dict) else {}
    back = r.get("return") if isinstance(r.get("return"), dict) else {}
    return before.get("page", {}) or {}, back.get("after", {}) or {}


def exact_fill(p):
    n = p.get("n")
    reads = p.get("readbacks") or []
    return (bool(n) and not p.get("error") and p.get("received") == n and p.get("exact") == n and p.get("inexact") == 0
            and not p.get("errors") and len(reads) == 4 and all(b.get("worst") == 0 and not b.get("error") for b in reads))


PASSES = {
    "first frame": ("first", lambda r: not page(r).get("error") and isinstance(page(r).get("firstShownMs"), (int, float))),
    "fill, painted = decoded": ("first", lambda r: exact_fill(page(r))),
    "jump": ("return", lambda r: (drove(r)[0].get("jump") or {}).get("painted") is True),
    "scroll": ("return", lambda r: len(drove(r)[0].get("scroll") or []) == 5 and all(s.get("painted") for s in drove(r)[0]["scroll"])),
    "second visit from the cache": ("again", lambda r: exact_fill(page(r))
                                    and len((page(r).get("cache") or {}).get("read", [])) == page(r).get("n")),
    "back from the background, a frame asked": ("return", lambda r: (drove(r)[1].get("asked") or {}).get("painted") is True),
}


def main(paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    by = defaultdict(list)
    for row in rows:
        by[(row["system"], row["runtime"], row["visit"])].append(row)
    systems = sorted({(r["system"], r["runtime"]) for r in rows})
    print("| pass | " + " | ".join(f"{s} {rt}" for s, rt in systems) + " |")
    print("| --- |" + " --- |" * len(systems))
    for name, (visit, rule) in PASSES.items():
        cells = []
        for s, rt in systems:
            got = by[(s, rt, visit)]
            cells.append(f"{sum(map(rule, got))} of {len(got)}")
        print(f"| {name} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
