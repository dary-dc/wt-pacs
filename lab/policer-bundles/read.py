"""The rule of rule.md §Predictions applied to the rows: medians a link and arm, the comparisons V1-V3, H, A/A.

  python3 -I read.py rows.jsonl
"""
import json, statistics, sys

BYTES, CAP_MS = 467_835, 150_000


def readings(rows):
    """totalMs by (link, arm) for the visits that count; capped ones at the cap; the misses by reason."""
    out, misses = {}, []
    for r in rows:
        key = (r["link"], r["arm"])
        if r.get("capped"):
            out.setdefault(key, []).append(CAP_MS)
            misses.append((key, r["round"], "capped"))
        elif r.get("error") or r.get("bytes") != BYTES or (r["arm"] in ("H", "HH") and r.get("protocol") != "h2"):
            misses.append((key, r["round"], r.get("error") or f"bytes {r.get('bytes')} protocol {r.get('protocol')}"))
        else:
            out.setdefault(key, []).append(r["totalMs"])
    return out, misses


def compare(a, b):
    """'collapse' (a ≥ 4 × b's median, a's min above b's max), 'tie' (0.67-1.5), else 'not decided'; with the ratio."""
    if not a or not b:
        return "missing", None
    ratio = statistics.median(a) / statistics.median(b)
    if ratio >= 4 and min(a) > max(b):
        return "collapse", ratio
    return ("tie" if 0.67 <= ratio <= 1.5 else "not decided"), ratio


def verdicts(t):
    """Each verdict True or False; 'not run' when the cell ran none of its arms."""
    c = lambda a, b: compare(t.get(a, []), t.get(b, []))
    ran = lambda pairs: any(k in t for pair in pairs for k in pair)
    held = lambda *pairs: all(c(a, b)[0] == "collapse" for a, b in pairs) if ran(pairs) else "not run"
    either = lambda *pairs: any(c(a, b)[0] == "collapse" for a, b in pairs) if ran(pairs) else "not run"
    return {
        "V1 BUNDLE offload collapses": held((("BUNDLE", "Wb"), ("BUNDLE", "Wbo")), (("BUNDLE", "Wr"), ("BUNDLE", "Wro"))),
        "V3 HOST offload collapses": either((("HOST", "Wb"), ("HOST", "Wbo")), (("HOST", "Wr"), ("HOST", "Wro"))),
        "V2 WIRE W collapses against H": either((("WIRE", "Wb"), ("WIRE", "H")), (("WIRE", "Wr"), ("WIRE", "H"))),
        "H refuted (BUNDLE or HOST >= x2 WIRE)": any((c((l, "H"), ("WIRE", "H"))[1] or 0) >= 2 for l in ("BUNDLE", "HOST"))
        if ran(((("BUNDLE", "H"), ("HOST", "H")),)) else "not run",
        "A/A HH ties H": c(("HOST", "HH"), ("HOST", "H"))[0] == "tie" if ("HOST", "HH") in t else "not run",
    }


def police(rows):
    """On WIRE, the police's decisions against the packets it saw, summed over the visits: equal when it judges each one."""
    q = [x for r in rows if r["link"] == "WIRE" for x in r.get("qdisc") or [] if x["kind"] == "police" and "hits" in x]
    return sum(x["hits"] for x in q), sum(x["sent"] for x in q)


def main(path):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    t, misses = readings(rows)
    print("| link | arm | n | median ms | min | max |\n| --- | --- | --- | --- | --- | --- |")
    for (l, a), v in sorted(t.items()):
        print(f"| {l} | {a} | {len(v)} | {statistics.median(v):.0f} | {min(v):.0f} | {max(v):.0f} |")
    print()
    for l in ("BUNDLE", "HOST", "WIRE"):
        for a, b in (("Wb", "Wbo"), ("Wr", "Wro"), ("Wb", "H"), ("Wr", "H"), ("Wbo", "H"), ("Wro", "H")):
            v, r = compare(t.get((l, a), []), t.get((l, b), []))
            print(f"* {l} {a} / {b}: {v}" + (f" (x{r:.2f})" if r else ""))
    print()
    for k, v in verdicts(t).items():
        print(f"* **{k}**: {v}")
    hits, sent = police(rows)
    if sent:
        print(f"\n* WIRE police decisions / packets: {hits} / {sent}")
    print(f"\nmisses: {len(misses)}" + "".join(f"\n* {k[0]} {k[1]} round {n}: {why}" for k, n, why in misses))


if __name__ == "__main__":
    main(sys.argv[1])
