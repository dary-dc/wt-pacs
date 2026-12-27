"""page-paint-on-iphone.md §3's table from the shell's rows: table.py ROWS.jsonl"""
import json
import sys
from collections import defaultdict


def check(p):
    reads = p.get("readbacks") or []
    exact = (p.get("n") and p.get("received") == p["n"] == p.get("exact") and p.get("inexact") == 0 and not p.get("errors")
             and not p.get("error") and len(reads) == 4 and all(b.get("worst") == 0 for b in reads))
    return bool(exact), p.get("cine")


def main(path):
    cells = defaultdict(list)
    agents = set()
    for line in open(path):
        r = json.loads(line)
        x = r["result"] if isinstance(r["result"], dict) else {}
        if r["visit"] == "return":
            before = (x.get("before") or {}).get("page") or {}
            after = (x.get("return") or {}).get("after") or {}
            cells[(r["runtime"], "return")].append(
                (bool((before.get("jump") or {}).get("painted")), bool((after.get("asked") or {}).get("painted")), before.get("status", "")[:60]))
        else:
            agents.add((x.get("native") or {}).get("userAgent"))
            cells[(r["runtime"], r["visit"])].append(check(x.get("page") or {}))
    for (runtime, visit), got in sorted(cells.items()):
        if visit == "return":
            print(f"{runtime} return: jump painted {sum(g[0] for g in got)} of {len(got)}, back and asked painted "
                  f"{sum(g[1] for g in got)} of {len(got)}; {sorted({g[2] for g in got if not g[0]})}")
        else:
            cine = [g[1] for g in got if g[1] is not None]
            print(f"{runtime} {visit}: exact and read back 0 in {sum(g[0] for g in got)} of {len(got)}" + (f", cine frames {cine}" if cine else ""))
    for a in sorted(filter(None, agents)):
        print("user agent:", a, "| holdsAtRead:", "AppleWebKit" in a and "Chrome/" not in a)


if __name__ == "__main__":
    main(sys.argv[1])
