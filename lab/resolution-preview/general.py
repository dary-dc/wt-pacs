"""PREVIEW-MODEL-GENERAL: where the AV1 view (V) or the HTJ2K level (R) gives the first picture and the fill sooner.

Theory only: preview-vs-preview.md section 14 states each input's source and label. Run from the repository root:
    python3 lab/resolution-preview/general.py > lab/resolution-preview/general.txt
"""
import json, math, collections

RESULTS = "lab/av1/profiles/results/"
LINKS = [5, 10, 20, 50, 100, 200, 500, 1000]
RTT = 0.020
SLOW_START_WINDOW = 12_000
LEVEL1 = (0.258, 0.271, 0.290)

# (rows, columns) of the fixtures, docs/FIXTURES.md; first, by the cells' own order.
MATRIX = {
    "dbts_a1": (1785, 1142), "dbts_a2": (2046, 1014), "dbts_a3": (2041, 712), "dbts_a4": (2223, 1131),
    "dbts_a5": (2241, 845), "dbts_b1": (3328, 2560), "dbts_b2": (2457, 1890), "dbts_b3": (2457, 1996),
    "dbts_b4": (2457, 1996), "dbts_b5": (2457, 1890), "dbts_c1": (2513, 976), "dbts_c2": (2227, 757),
    "dbts_c3": (2585, 1147), "dbts_c4": (2227, 662), "dbts_c5": (2100, 955), "dbt12_c": (2124, 931),
    "dbt10_d": (2336, 757), "dbt10_ea1141": None, "dbt12_ea1141": None,
}
# Largest volume of each system in the dataset (FIXTURES.md), its bits a pixel assumed from its system's fixtures.
LARGEST = {"dbts_a_max": ((2761, 1215), "a"), "dbts_b_max": ((4096, 3328), "b"), "dbts_c_max": ((2971, 1833), "c")}

# Reconstructed-plane matrices (rows, columns) in vendors' technical evaluations, section 14.1; bits a pixel not known.
VENDORS = {
    # Selenia Dimensions: no plane matrix reported; its large detector, 233 x 287 mm, at about 100 um (derived).
    "3Dimensions 18x24": (3328, 2560), "Selenia Dimensions derived": (2870, 2330), "Pristina": (2850, 2394),
    "Revelation": (3584, 2816), "Inspiration, up to": (3480, 2728), "Clarity 3D": (3138, 2445),
}

SCREENS = {"phone 1080x2100": (2100, 1080), "desktop 1920x1080": (1080, 1920), "desktop 2560x1440": (1440, 2560)}

# ms a megapixel, one decoder; n view decoders and n_exact HTJ2K decoders share a fill. Labels and sources: section 14.1.
# n_exact 3 with a hardware view: the downloader's ceiling, min(3, cores), client/transport/downloader.js.
DECODE = {
    "host, before the faster pack": dict(view=24.3, exact=5.42, n=2, n_exact=2),
    "host, faster pack": dict(view=11.2, exact=5.42, n=2, n_exact=2),
    "phone, software (measured fill)": dict(view=11.3, exact=8.2, n=2, n_exact=2),
    "phone, software warm": dict(view=17.6, exact=8.2, n=3, n_exact=3),
    "phone, hardware at level 5.0's floor": dict(view=3.65, exact=8.2, n=1, n_exact=3),
    "phone, hardware as declared": dict(view=0.50, exact=8.2, n=1, n_exact=3),
}
SOFTWARE_TODAY = ("host, faster pack", "phone, software (measured fill)", "phone, software warm")
FIXED_MS = 2.0


def shares():
    lossless = {}
    for line in open(RESULTS + "lossless.jsonl"):
        s, codec, sizes = json.loads(line)[:3]
        if codec == "htj2k":
            lossless[s] = sum(sizes) / len(sizes)
    view = collections.defaultdict(dict)
    mp = {}
    for line in open(RESULTS + "cells.jsonl"):
        r = json.loads(line)
        s = r["set"]
        if s not in MATRIX or r["whole"] or r["q"] != 8:
            continue
        if r["form"] not in ("top10", "10bit"):
            continue
        frames = len(r["lossy"])
        view[s][r["g"]] = sum(r["lossy"]) / frames / lossless[s]
        mp[s] = r["mpx"] / r["frames"]
    return {s: dict(mp=mp[s], bits=8 * lossless[s] / (mp[s] * 1e6), v1=view[s][1], v8=view[s][8]) for s in view}


def wire(bytes_, g, rtt):
    rate = 8 * bytes_ / (g * 1e6)
    start = rtt * math.log2(1 + bytes_ / SLOW_START_WINDOW)
    return max(rate, start)


def first(vol, dec, g, level, rtt=RTT):
    p = vol["mp"]
    b = vol["bits"] * p * 1e6 / 8
    v = wire(vol["v1"] * b, g, rtt) + (FIXED_MS + dec["view"] * p) / 1e3
    share, decode = (LEVEL1[1], dec["exact"] / 4) if level else (1.0, dec["exact"])
    r = rtt + wire(share * b, g, rtt) + (FIXED_MS + decode * p) / 1e3
    return v, r


def fill_crossovers(vol, dec, share):
    """Mbit/s above which V's fill is decode-bound (G_V) and R's fill beats V's (G_R, None when R's own decode is slower
    than V's at any rate); no frame count enters."""
    per_mp = dec["view"] / dec["n"]
    level_per_mp = dec["exact"] / 4 / dec["n_exact"]
    gr = share * vol["bits"] / per_mp * 1e3 if level_per_mp < per_mp else None
    return vol["v8"] * vol["bits"] / per_mp * 1e3, gr


def mbits(g):
    return f"{g:7.0f}" if g is not None else "   none"


def main():
    vols = shares()
    print("## Inputs per volume (derived from the rows): MP a frame, exact bits a pixel, view share at Q 8 G 1 and G 8")
    for s, x in sorted(vols.items()):
        print(f"{s:14s} {x['mp']:5.2f} MP  {x['bits']:.2f} bit/px  v1 {x['v1']:.3f}  v8 {x['v8']:.3f}")
    print("\n## Shrink and level per screen (R applies at shrink >= 2; level 2 at >= 4, not built)")
    rows = {s: MATRIX[s] for s in vols if MATRIX[s]}
    rows.update({s: m for s, (m, _) in LARGEST.items()})
    rows.update(VENDORS)
    applies = collections.defaultdict(list)
    for s, (h, w) in sorted(rows.items()):
        cells = []
        for name, (sh, sw) in SCREENS.items():
            shrink = max(h / sh, w / sw)
            level = 2 if shrink >= 4 else 1 if shrink >= 2 else 0
            cells.append(f"{name}: {shrink:.2f} L{level}")
            if level:
                applies[name].append(s)
        print(f"{s:26s} {h}x{w}  " + " | ".join(cells))
    print("\n## Fill crossovers, Mbit/s (G_V: V decode-bound above; G_R: R's fill beats V's above), per decode profile")
    for s in sorted(vols):
        for name, dec in DECODE.items():
            gv, gr = fill_crossovers(vols[s], dec, LEVEL1[1])
            print(f"{s:14s} {name:38s} G_V {gv:7.0f}  G_R {mbits(gr)}  wire-bound R/V {LEVEL1[1] / vols[s]['v8']:.2f}")
    print("\n## First picture, R/V (or E/V where R does not apply), RTT 20 ms, a fresh session")
    for screen, names in SCREENS.items():
        for s in sorted(vols):
            if not MATRIX.get(s):
                continue
            level = s in applies[screen]
            profiles = ("phone, software warm", "phone, hardware as declared") if "phone" in screen else ("host, faster pack",)
            for name in profiles:
                ratios = " ".join(f"{r / v:4.2f}" for v, r in (first(vols[s], DECODE[name], g, level) for g in LINKS))
                print(f"{screen:18s} {s:14s} {'R' if level else 'E'} {name:30s} {ratios}")
    print("   links, Mbit/s:", LINKS)
    print("\n## First picture R/V on dbts_b1, phone software warm, by round trip (ms)")
    for rtt in (0.005, 0.020, 0.060):
        cells = (first(vols["dbts_b1"], DECODE["phone, software warm"], g, True, rtt) for g in LINKS)
        print(f"RTT {rtt * 1e3:3.0f}  " + " ".join(f"{r / v:4.2f}" for v, r in cells))
    print("\n## Sensitivity of G_R (fill) about dbts_b1, phone software (measured fill): each input across its range")
    b1 = vols["dbts_b1"]
    fill = DECODE["phone, software (measured fill)"]
    bits = sorted(x["bits"] for x in vols.values())
    ranges = {
        "level-1 share": [fill_crossovers(b1, fill, share)[1] for share in (LEVEL1[0], LEVEL1[2])],
        "exact bits a pixel": [fill_crossovers(dict(b1, bits=b), fill, LEVEL1[1])[1] for b in (bits[0], bits[-1])],
        "view decode, software today": [fill_crossovers(b1, DECODE[n], LEVEL1[1])[1] for n in SOFTWARE_TODAY],
        "view decode, before the faster pack (superseded)": [
            fill_crossovers(b1, DECODE[n], LEVEL1[1])[1] for n in SOFTWARE_TODAY + ("host, before the faster pack",)],
        "view decode, with hardware": [
            fill_crossovers(b1, DECODE[n], LEVEL1[1])[1]
            for n in SOFTWARE_TODAY + ("phone, hardware at level 5.0's floor", "phone, hardware as declared")],
    }
    for label, values in ranges.items():
        finite = sorted(g for g in values if g is not None)
        none = ", and none (R's decode bound)" if None in values else ""
        lo, hi = finite[0], finite[-1]
        print(f"{label:48s} G_R {lo:6.0f} to {hi:6.0f} Mbit/s (x{hi / lo:.2f}){none}")

main()
