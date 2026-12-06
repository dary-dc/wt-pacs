#!/usr/bin/env python3
"""The tables and the rule of lab/av1/colour-view/protocol.md, from the rows of forms.py, the exact series and decode.mjs.

usage: summary.py FORMS.jsonl EXACT.jsonl DECODE.jsonl
"""
import json
import sys
from collections import defaultdict
from statistics import median

SOUND = ["usrgb_apollo", "usrgb_crc", "usrgb_aml", "usrgb_mel", "usrgb_lca", "usrgb_stad"]


def load(path):
    return [json.loads(line) for line in open(path)]


def med(rows, key):
    vals = [r[key] for r in rows if key in r]
    return median(vals) if vals else None


def f(x, d=1):
    return "—" if x is None else f"{x:.{d}f}"


def main(forms_path, exact_path, decode_path):
    forms, exact, decode = load(forms_path), load(exact_path), load(decode_path)
    exact_bytes = defaultdict(int)
    for r in exact:
        exact_bytes[r["set"]] += r["bytes"]
    cells = defaultdict(list)
    for r in forms:
        cells[(r["set"], r["form"], r.get("q"))].append(r)
    sets = SOUND + ["us_liver"]

    print("## Bytes against the exact series (HTJ2K), and form a against the grey view g\n")
    print("| set | exact B | Q | a / exact | b / exact | g / exact | a / g | b / a |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sets:
        for q in (8, 16, 24):
            b = {k: sum(r["bytes"] for r in cells[(s, k, q)]) for k in "abg"}
            e = exact_bytes[s]
            print(f"| {s} | {e} | {q} | {b['a'] / e:.4f} | {b['b'] / e:.4f} | {b['g'] / e:.4f} | {b['a'] / b['g']:.3f} | {b['b'] / b['a']:.3f} |")

    print("\n## The picture, median frame: PSNR (dB) on R, G, B whole and inside the colour region; g's on luma\n")
    print("| set | Q | form | R | G | B | SSIM R/G/B | region R | region G | region B | g luma | region share |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sets:
        for q in (8, 16, 24, None):
            for k in ("a", "b") if q else ("a-uncoded",):
                rows = cells[(s, k, q)]
                if not rows:
                    continue
                ssim = "/".join(f(med(rows, f"ssim_{c}"), 4) for c in "rgb")
                g = f(med(cells[(s, "g", q)], "psnr_y")) if q else "—"
                print(f"| {s} | {q or '—'} | {k} | " + " | ".join(f(med(rows, f"psnr_{c}")) for c in "rgb") + f" | {ssim} | "
                      + " | ".join(f(med(rows, f"region_psnr_{c}")) for c in "rgb") + f" | {g} | {f(med(rows, 'region_share'), 3)} |")

    print("\n## Thin coloured marks (1-2 px), median frame: p99 and largest error over R, G, B, share over 16 levels\n")
    print("| set | Q | thin px | a p99 | a max | a >16 | b p99 | b max | b >16 | uncoded a p99 |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sets:
        for q in (8, 16, 24):
            a, b, u = cells[(s, "a", q)], cells[(s, "b", q)], cells[(s, "a-uncoded", None)]
            print(f"| {s} | {q} | {f(med(a, 'thin_pixels'), 0)} | {f(med(a, 'thin_p99'), 0)} | {f(med(a, 'thin_max'), 0)} | "
                  f"{f(med(a, 'thin_over16'), 3)} | {f(med(b, 'thin_p99'), 0)} | {f(med(b, 'thin_max'), 0)} | "
                  f"{f(med(b, 'thin_over16'), 3)} | {f(med(u, 'thin_p99'), 0)} |")

    print("\n## Decode, WebCodecs software, ms a frame (median, p90 over rounds and frames after warm-up)\n")
    print("| browser | form | set | frames | median ms | p90 ms | output format | refused |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    groups = defaultdict(list)
    for r in decode:
        groups[(r["browser"], r["form"], r["set"])].append(r)
    decodes = {}
    for key in sorted(groups):
        rows = groups[key]
        ms = sorted(r["ms"] for r in rows if "ms" in r)
        refused = sorted({r["refused"] for r in rows if "refused" in r})
        decodes[key] = bool(ms) and not refused
        p90 = ms[int(.9 * (len(ms) - 1))] if ms else None
        fmt = sorted({r.get("format") for r in rows if "ms" in r})
        print(f"| {key[0]} {rows[0]['version']} | {key[1]} | {key[2]} | {len(ms)} | {f(median(ms) if ms else None, 2)} | "
              f"{f(p90, 2)} | {','.join(map(str, fmt)) or '—'} | {'; '.join(refused) or '—'} |")

    print("\n## The rule at Q 8 (protocol.md §The rule)\n")
    near, colour, thin = 0, 0, 0
    with_region = 0
    for s in SOUND:
        a, b, g = (cells[(s, k, 8)] for k in "abg")
        r1 = sum(r["bytes"] for r in a) <= 1.25 * sum(r["bytes"] for r in g)
        gy = med(g, "psnr_y")
        reg = [med(a, f"region_psnr_{c}") for c in "rgb"]
        has = all(x is not None for x in reg)
        r2 = has and all(x >= gy - 1 for x in reg)
        ap99, bp99 = med(a, "thin_p99"), med(b, "thin_p99")
        r3 = ap99 is not None and bp99 is not None and ap99 > 16 and ap99 > 2 * bp99
        near += r1
        with_region += has
        colour += r2
        thin += r3
        print(f"* {s}: 1 bytes a ≤ 1.25 g: {r1}; 2 region ≥ g luma − 1 dB: {r2 if has else 'no region'}"
              f" (R/G/B {', '.join(f(x) for x in reg)} against {f(gy)}); 3 thin marks fail in a: {r3} (p99 a {f(ap99, 0)}, b {f(bp99, 0)})")
    r4 = all(v for (br, form, _), v in decodes.items() if form == "a")
    b_both = all(v for (br, form, _), v in decodes.items() if form == "b")
    rule1, rule2 = near >= 5, colour >= min(5, with_region)
    print(f"\n1 holds on {near} of 6; 2 on {colour} of {with_region} with a region; 3 (a fails) on {thin} of 6; "
          f"4 a decodes in both browsers: {r4}; b in both: {b_both}")
    if not (rule1 and rule2):
        verdict = "not worth building (1 or 2 fails)"
    elif not r4:
        verdict = "not worth building as form a (4 fails)"
    elif thin <= 1:
        verdict = "worth building, form a"
    elif b_both:
        verdict = "form b instead"
    else:
        verdict = "form a, with thin marks soft, named"
    print(f"\n**Verdict by the rule: {verdict}.**")


if __name__ == "__main__":
    main(*sys.argv[1:])
