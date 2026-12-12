#!/usr/bin/env python3
"""BBR-FILTER-FIX's rule, as its status file wrote it before any row: check 1, the firm differences, AF against AB per form and cell;
with --arms I12,I38, BBR-FILTER-FIX-FIX's rule for the initial-window arms, as its status file wrote it before any row."""
import json, math, random, re, statistics as st, sys

MB = 1_000_000
LINK = {"CLEAN": 11_250_000, "LOSS": 2_500_000, "DEEP18": 2_250_000, "JIT": 2_500_000}
TIMES = {"J1": ["fillMs", "jumpMs"], "J3": ["fillMs", "jumpMs"], "K": ["fillMs", "jumpMs", "refillMs"], "X": ["fillMs", "exactMs"]}
med = st.median


def blown(r):
    return r["server"].get("lost_bytes", 0) > MB


def overflow(r):
    return int(re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"][0]).group(1))


def ratio_ci(a, b, n=2000):
    rnd = random.Random(1)
    rs = sorted(med(rnd.choices(a, k=len(a))) / med(rnd.choices(b, k=len(b))) for _ in range(n))
    return med(a) / med(b), rs[int(0.025 * n)], rs[int(0.975 * n) - 1]


def fisher_fewer(k_a, n_a, k_b, n_b):
    """One-sided p that arm a's rate (k_a of n_a) is this far below b's by chance: the hypergeometric lower tail."""
    total, k = n_a + n_b, k_a + k_b
    p = lambda x: math.comb(k, x) * math.comb(total - k, n_a - x) / math.comb(total, n_a)
    return sum(p(x) for x in range(0, k_a + 1))


def reading(test, ab, aa, key):
    """The rule's reading of `test` against AB; with no kept visit in either arm, the two counts alone (unreadable)."""
    kept = lambda v: [x[key] for x in v if not x.get("void") and x.get(key) is not None]
    a, b, c = kept(test), kept(ab), kept(aa)
    if not a or not b:
        return {"unreadable": (len(a), len(b))}
    r, lo, hi = ratio_ci(a, b)
    floor = max(30 / med(b), 0.05, abs(med(c) / med(b) - 1) if len(c) >= 2 else 0)
    word = "helps" if r < 1 - floor and hi < 1 else "costs" if r > 1 + floor and lo > 1 else "tie"
    return {"r": r, "lo": lo, "hi": hi, "floor": floor, "word": word, "n": (len(a), len(b)), "ab": med(b)}


def fisher_more(k_a, n_a, k_b, n_b):
    """One-sided p that arm a's rate is this far above b's by chance: the hypergeometric upper tail."""
    total, k = n_a + n_b, k_a + k_b
    p = lambda x: math.comb(k, x) * math.comb(total - k, n_a - x) / math.comb(total, n_a)
    return sum(p(x) for x in range(k_a, min(k, n_a) + 1))


def main(path):
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end")
    void = False
    print("\n== check 1: under AB and AA, a blown visit's estimate above 2x the link, a calm one's not")
    for form in LINK:
        base = [r for r in rows if r["form"] == form and r["label"] in ("AB", "AA")]
        over = lambda r: r["trace"][0]["estMax"] > 2 * LINK[form]
        b = [r for r in base if blown(r)]
        c = [r for r in base if not blown(r)]
        miss_b, miss_c = sum(not over(r) for r in b), sum(over(r) for r in c)
        print(f"{form:6} blown {len(b):2}: {len(b) - miss_b} over 2x (a) {'holds' if miss_b <= 1 else 'FAILS'}; "
              f"calm {len(c):2}: {miss_c} over 2x (b) {'holds' if miss_c == 0 else 'FAILS'}")
    print("\n== firm differences")
    for r in rows:
        t, arm = r["trace"][0], r["label"]
        if arm in ("AB", "AA") and t["decreases"]:
            void = True
            print(f"VOID: {arm} {r['form']} {r['cell']} round {r['round']}: the estimate fell {t['decreases']} times")
        if arm == "AF" and r.get("fillMs", 0) > 1500 and not t["decreases"]:
            void = True
            print(f"VOID: AF {r['form']} {r['cell']} round {r['round']}: a {r['fillMs']:.0f} ms fill and the estimate never fell")
    print("none broken" if not void else "the run is void by its rule")
    print("\n== wire, per form, every visit (blown: lost_bytes > 1 MB)")
    for form in LINK:
        by = {a: [r for r in rows if r["form"] == form and r["label"] == a] for a in ("AB", "AA", "AF")}
        nb = {a: sum(map(blown, v)) for a, v in by.items()}
        p = fisher_fewer(nb["AF"], len(by["AF"]), nb["AB"] + nb["AA"], len(by["AB"]) + len(by["AA"]))
        print(f"{form:6} blown AB {nb['AB']}/{len(by['AB'])}  AA {nb['AA']}/{len(by['AA'])}  AF {nb['AF']}/{len(by['AF'])}  "
              f"one-sided Fisher p {p:.4f} -> {'fewer blown visits' if p < 0.05 else 'not fewer'}")
        for a, v in by.items():
            if v:
                ts = [r["trace"][0] for r in v]
                print(f"   {a}: lost MB med {med(r['server']['lost_bytes'] for r in v) / MB:6.2f} max {max(r['server']['lost_bytes'] for r in v) / MB:6.2f}"
                      f"  tx MB med {med(r['server']['udp_tx_bytes'] for r in v) / MB:6.2f}  overflow med {med(map(overflow, v)):6.0f}"
                      f"  est max/link med {med(t['estMax'] for t in ts) / LINK[form]:5.1f} max {max(t['estMax'] for t in ts) / LINK[form]:5.1f}"
                      f"  ms over 2x med {med(t['over2xMs'] for t in ts):6.0f}  window max kB med {med(t['windowMax'] for t in ts) / 1000:6.0f}")
    print_times(rows, ("AF",), TIMES)


def print_times(rows, tests, times):
    """Every reading the rule defines, per test arm, form and cell: the unreadable and the provisional named."""
    counts = {}
    for arm in tests:
        print(f"\n== time, {arm} / AB per form and cell (kept visits); floor = max(30 ms, 5 %, |AA/AB - 1|); "
              "provisional under 4 kept visits, unreadable with none")
        for form in LINK:
            for cell, keys in times.items():
                by = {a: [r for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a] for a in ("AB", "AA", arm)}
                if not by[arm]:
                    continue
                for key in keys:
                    g = reading(by[arm], by["AB"], by["AA"], key)
                    if "unreadable" in g:
                        word = "unreadable"
                        print(f"{form:6} {cell:2} {key:11} unreadable: kept visits {arm} {g['unreadable'][0]}, AB {g['unreadable'][1]}")
                    else:
                        n = min(g["n"])
                        word = g["word"] + (" (one visit)" if n == 1 else " (provisional)" if n < 4 else "")
                        print(f"{form:6} {cell:2} {key:11} AB {g['ab']:7.0f} ms  {arm}/AB {g['r']:.3f} [{g['lo']:.3f}-{g['hi']:.3f}] "
                              f"floor {g['floor']:.3f}  {word}  (kept {arm} {g['n'][0]}, AB {g['n'][1]})")
                    counts[(arm, word)] = counts.get((arm, word), 0) + 1
        got = {w: n for (a, w), n in counts.items() if a == arm}
        print(f"\n{arm}: {sum(got.values())} readings: " + ", ".join(f"{n} {w}" for w, n in sorted(got.items())))

IW = {"AB": 240_000, "AA": 240_000, "I12": 12_000, "I38": 38_400}


def main_iw(path, tests):
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end")
    print("\n== firm difference: the first batch's window within [W0, 2 W0] where that batch lost nothing")
    broken = 0
    for arm in ("AB", "AA", *tests):
        v = [r["trace"][0] for r in rows if r["label"] == arm and r["trace"][0]["lostFirst"] == 0]
        out = [t["windowFirst"] for t in v if not IW[arm] <= t["windowFirst"] <= 2 * IW[arm]]
        broken += len(out)
        print(f"{arm:3} W0 {IW[arm]:7}: {len(v)} visits read, {len(out)} outside{': ' + str(sorted(out)[:8]) if out else ''}; "
              f"first windows {min(t['windowFirst'] for t in v) if v else '-'}-{max(t['windowFirst'] for t in v) if v else '-'}")
    print("none broken" if not broken else "the run is void by its rule")
    print("\n== wire, per form, every visit (blown: lost_bytes > 1 MB)")
    for form in LINK:
        by = {a: [r for r in rows if r["form"] == form and r["label"] == a] for a in ("AB", "AA", *tests)}
        nb = {a: sum(map(blown, v)) for a, v in by.items()}
        base_k, base_n = nb["AB"] + nb["AA"], len(by["AB"]) + len(by["AA"])
        print(f"{form:6} blown " + "  ".join(f"{a} {nb[a]}/{len(by[a])}" for a in by))
        for a in tests:
            fewer, more = fisher_fewer(nb[a], len(by[a]), base_k, base_n), fisher_more(nb[a], len(by[a]), base_k, base_n)
            word = "fewer blown visits" if fewer < 0.05 else "more blown visits" if more < 0.05 else "neither"
            print(f"   {a} against AB+AA: one-sided Fisher p fewer {fewer:.4f}, more {more:.4f} -> {word}")
        for a, v in by.items():
            if v:
                print(f"   {a:3}: lost MB med {med(r['server']['lost_bytes'] for r in v) / MB:6.2f}  tx MB med {med(r['server']['udp_tx_bytes'] for r in v) / MB:6.2f}"
                      f"  overflow med {med(map(overflow, v)):6.0f}  first loss ms med "
                      f"{med([r['trace'][0]['firstLossMs'] for r in v if r['trace'][0]['firstLossMs'] is not None] or [float('nan')]):7.0f}")
    print_times(rows, tests, {cell: ["firstShown", *keys] for cell, keys in TIMES.items()})


BANNER = {"AB": "congestion=bbr", "AA": "congestion=bbr", "AR": "bbr_delivery_rate", "R": "congestion=cubic-restart",
          "C": "congestion=cubic-classify"}


def rate_firm(rows, banners):
    """Every firm difference of BBR-RATE-SAMPLE's rule that the banners or the rows break."""
    broken = []
    for arm, want in BANNER.items():
        got = banners.get(arm, "")
        if not (want in got and (arm == "AR" or "bbr_delivery_rate" not in got)):
            broken.append(f"banner {arm}: {got!r} lacks {want!r}")
    for r in rows:
        t, arm, form = r["trace"][0], r["label"], r["form"]
        where = f"{arm} {form} {r['cell']} round {r['round']}"
        if arm in ("AB", "AA") and t["decreases"]:
            broken.append(f"{where}: the estimate fell {t['decreases']} times")
        if arm == "AR" and t.get("takenMax") is None:
            broken.append(f"{where}: no taken sample in the trace")
        if arm == "AR" and form in ("LOSS", "DEEP18") and (t.get("takenMax") or 0) > 3 * LINK[form]:
            broken.append(f"{where}: a taken sample {t['takenMax'] / LINK[form]:.2f}x the link")
    return broken


def main_rate(path, banners):
    """BBR-RATE-SAMPLE's rule, as its status file wrote it before any row: AR, R and C against AB."""
    tests = ("AR", "R", "C")
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end")
    print("\n== firm differences")
    broken = rate_firm(rows, banners)
    print("\n".join(broken) or "none broken")
    print("the run is void by its rule" if broken else "")
    print("== readings against the link (bytes/s over the form's link), per arm and form")
    for form in LINK:
        for a in ("AB", "AA", "AR"):
            ts = [r["trace"][0] for r in rows if r["form"] == form and r["label"] == a]
            if ts:
                tk = [t["takenMax"] for t in ts if t.get("takenMax") is not None]
                print(f"{form:6} {a}: estimate peak med {med(t['estMax'] for t in ts) / LINK[form]:5.2f} max {max(t['estMax'] for t in ts) / LINK[form]:5.2f}"
                      f"  ms over 2x med {med(t['over2xMs'] for t in ts):6.0f}"
                      + (f"  taken peak med {med(tk) / LINK[form]:5.2f} max {max(tk) / LINK[form]:5.2f}  taken over 2x, visits {sum(t['takenOver2x'] > 0 for t in ts)}/{len(ts)}" if a == "AR" and tk else ""))
    print("\n== wire, per form, every visit (blown: lost_bytes > 1 MB)")
    for form in LINK:
        by = {a: [r for r in rows if r["form"] == form and r["label"] == a] for a in ("AB", "AA", *tests)}
        nb = {a: sum(map(blown, v)) for a, v in by.items()}
        base_k, base_n = nb["AB"] + nb["AA"], len(by["AB"]) + len(by["AA"])
        print(f"{form:6} blown " + "  ".join(f"{a} {nb[a]}/{len(by[a])}" for a in by))
        for a in tests:
            fewer, more = fisher_fewer(nb[a], len(by[a]), base_k, base_n), fisher_more(nb[a], len(by[a]), base_k, base_n)
            word = "fewer blown visits" if fewer < 0.05 else "more blown visits" if more < 0.05 else "neither"
            print(f"   {a} against AB+AA: one-sided Fisher p fewer {fewer:.4f}, more {more:.4f} -> {word}")
        for a, v in by.items():
            if v:
                print(f"   {a:2}: lost MB med {med(r['server']['lost_bytes'] for r in v) / MB:6.2f} max {max(r['server']['lost_bytes'] for r in v) / MB:6.2f}"
                      f"  tx MB med {med(r['server']['udp_tx_bytes'] for r in v) / MB:6.2f}  overflow med {med(map(overflow, v)):6.0f}")
    times = {cell: ["firstShown", *keys] for cell, keys in TIMES.items()}
    print_times(rows, tests, times)
    print("\n== AR beside C (reported, not ruled): median ms of kept visits, AR / C")
    for form in LINK:
        for cell, keys in times.items():
            for key in keys:
                v = {a: [r[key] for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a and not r.get("void") and r.get(key) is not None] for a in ("AR", "C")}
                if v["AR"] and v["C"]:
                    print(f"{form:6} {cell:2} {key:11} AR {med(v['AR']):7.0f}  C {med(v['C']):7.0f}  AR/C {med(v['AR']) / med(v['C']):.3f}  (kept {len(v['AR'])}, {len(v['C'])})")


START = [("LOSS", "J1", "firstShown"), ("LOSS", "X", "firstShown"), ("DEEP18", "J1", "firstShown"), ("DEEP18", "X", "firstShown"),
         ("LOSS", "X", "exactMs"), ("DEEP18", "X", "exactMs")]


def rate2_firm(rows, banners):
    """Every firm difference of BBR-RATE-SAMPLE-FIX's rule that the banners, the binaries or the rows break."""
    broken = []
    for arm in ("AB", "AR", "AR2"):
        got = banners.get(arm, {}).get("banner", "")
        if "congestion=bbr" not in got or ("bbr_delivery_rate" in got) != (arm != "AB"):
            broken.append(f"banner {arm}: {got!r}")
    sha = {a: banners.get(a, {}).get("sha256") for a in ("AB", "AR", "AR2")}
    if not sha["AR2"] or sha["AR2"] in (sha["AB"], sha["AR"]):
        broken.append(f"binaries: AR2's {sha['AR2']} is not its own")
    if not banners.get("AR2", {}).get("strict"):
        broken.append("AR2's source does not carry `s.sent_time < p.sent_time`")
    for r in rows:
        t, arm, form = r["trace"][0], r["label"], r["form"]
        where = f"{arm} {form} {r['cell']} round {r['round']}"
        if arm in ("AR", "AR2") and t.get("takenMax") is None:
            broken.append(f"{where}: no taken sample in the trace")
        if arm == "AR2" and (t.get("takenMax") or 0) > 3 * LINK[form]:
            broken.append(f"{where}: a taken sample {t['takenMax'] / LINK[form]:.2f}x the link")
    return broken


def estimate_at(t, ms):
    """BBR's estimate at `ms` into the visit's first connection: the trace series' last change at or before it."""
    return ([e for at, e in t["series"] if at <= ms] or [0])[-1]


def rate2_verdict(words):
    """The rule's verdict from the start readings' words per arm: {"AR": [...], "AR2": [...]} in START's order."""
    ar = [w.startswith("costs") for w in words["AR"]]
    ar2 = [w.startswith("costs") for w in words["AR2"]]
    if sum(ar) < 2:
        return "the run did not reproduce the start cost: nothing said of its cause"
    if not any(ar2):
        return "the start cost goes with the departure"
    if all(b for a, b in zip(ar, ar2) if a):
        return "the start cost stays"
    return "partly: " + ", ".join(f"{f} {c} {k} AR {'costs' if a else 'no cost'}, AR2 {'costs' if b else 'no cost'}"
                                  for (f, c, k), a, b in zip(START, ar, ar2) if a != b)


def main_rate2(path, banners):
    """BBR-RATE-SAMPLE-FIX's rule, as its status file wrote it before any row: AR and AR2 against AB, AR2 against AR."""
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end; "
          f"void (kept for bytes) {sum(1 for r in rows if r.get('void'))}")
    print("\n== firm differences")
    broken = rate2_firm(rows, banners)
    print("\n".join(broken) or "none broken")
    if broken:
        print("the run is void by its rule")
    forms = ("LOSS", "DEEP18")
    print("\n== the start: estimate over the link at 250, 500, 1000 ms (median), new samples in the first 250 ms (median)")
    for form in forms:
        for a in ("AB", "AR", "AR2"):
            ts = [r["trace"][0] for r in rows if r["form"] == form and r["label"] == a]
            if ts:
                at = "  ".join(f"{ms} ms {med(estimate_at(t, ms) for t in ts) / LINK[form]:5.2f}" for ms in (250, 500, 1000))
                print(f"{form:6} {a:3}: {at}  new samples {med(t.get('takenFirst250', 0) for t in ts):5.1f}  (visits {len(ts)})")
    print("\n== readings against the link and the wire, per arm and form (not ruled)")
    for form in forms:
        for a in ("AB", "AR", "AR2"):
            v = [r for r in rows if r["form"] == form and r["label"] == a]
            if v:
                ts = [r["trace"][0] for r in v]
                print(f"{form:6} {a:3}: estimate peak med {med(t['estMax'] for t in ts) / LINK[form]:5.2f} max {max(t['estMax'] for t in ts) / LINK[form]:5.2f}"
                      f"  blown {sum(map(blown, v))}/{len(v)}  lost MB med {med(r['server']['lost_bytes'] for r in v) / MB:5.2f}"
                      f"  tx MB med {med(r['server']['udp_tx_bytes'] for r in v) / MB:5.2f}")
    times = {"J1": ["firstShown", "fillMs", "jumpMs"], "X": ["firstShown", "fillMs", "exactMs"]}
    words = {}
    for arm in ("AR", "AR2"):
        print(f"\n== time, {arm} / AB (kept visits); floor = max(30 ms, 5 %), no AA arm in this run")
        for form in forms:
            for cell, keys in times.items():
                by = {a: [r for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a] for a in ("AB", arm)}
                for key in keys:
                    g = reading(by[arm], by["AB"], [], key)
                    word = "unreadable" if "unreadable" in g else g["word"] + (" (provisional)" if min(g["n"]) < 4 else "")
                    words.setdefault(arm, {})[(form, cell, key)] = word
                    print(f"{form:6} {cell:2} {key:11} " + (f"unreadable {g['unreadable']}" if "unreadable" in g else
                          f"AB {g['ab']:7.0f} ms  {arm}/AB {g['r']:.3f} [{g['lo']:.3f}-{g['hi']:.3f}] floor {g['floor']:.3f}  {word}  (kept {g['n'][0]}, {g['n'][1]})"))
    print("\n== the start readings, AR2 / AR (kept visits); floor = max(30 ms, 5 %)")
    for form, cell, key in START:
        by = {a: [r for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a] for a in ("AR", "AR2")}
        g = reading(by["AR2"], by["AR"], [], key)
        print(f"{form:6} {cell:2} {key:11} " + (f"unreadable {g['unreadable']}" if "unreadable" in g else
              f"AR {g['ab']:7.0f} ms  AR2/AR {g['r']:.3f} [{g['lo']:.3f}-{g['hi']:.3f}] floor {g['floor']:.3f}  {g['word']}  (kept {g['n'][0]}, {g['n'][1]})"))
    print("\n== verdict")
    print(rate2_verdict({a: [words[a][k] for k in START] for a in ("AR", "AR2")}))
    cost = [" ".join(k) for k, w in words["AR2"].items() if w.startswith("costs")]
    print("AR2 is the sample fix worth carrying to the host plan" if not cost else "AR2 is not the sample fix to carry: it costs on " + ", ".join(cost))


def start_firm(rows, banners):
    """Every firm difference of BBR-START's rule that the banners or the rows break."""
    want = {"AB": ("congestion=bbr", None), "AR": ("bbr_delivery_rate", "bbr_upstream_sample_rounds"),
            "AH": ("bbr_upstream_sample_rounds=10", None)}
    broken = []
    shas = {banners.get(a, {}).get("sha256") for a in want}
    if len(shas) != 1 or None in shas:
        broken.append(f"binaries: {shas} is not one")
    for arm, (has, lacks) in want.items():
        got = banners.get(arm, {}).get("banner", "")
        if "congestion=bbr" not in got or has not in got or (lacks and lacks in got) or (arm == "AB" and "bbr_delivery_rate" in got):
            broken.append(f"banner {arm}: {got!r}")
    for r in rows:
        t, arm, form = r["trace"][0], r["label"], r["form"]
        if arm in ("AR", "AH") and t.get("takenMax") is None:
            broken.append(f"{arm} {form} {r['cell']} round {r['round']}: no taken sample in the trace")
    for form in sorted({r["form"] for r in rows}):
        ah = [estimate_at(r["trace"][0], 250) / LINK[form] for r in rows if r["form"] == form and r["label"] == "AH"]
        if ah and med(ah) < 1.2:
            broken.append(f"{form}: AH's estimate at 250 ms {med(ah):.2f}x the link at the median, under 1.2x: the hold did not take")
    return broken


def start_verdict(words):
    """The rule's verdict from the start readings' words: {"AR/AB": [...], "AH/AR": [...]} in START's order (four first
    pictures, then two exact frames)."""
    if sum(w.startswith("costs") for w in words["AR/AB"]) < 2:
        return "the run did not reproduce the start cost: nothing said of its cause"
    helps = [w.startswith("helps") for w in words["AH/AR"][:4]]
    named = ", ".join(" ".join(k) for k, h in zip(START[:4], helps) if h)
    if not any(helps):
        return "refuted: holding the release's early reading does not move the first picture"
    if sum(helps) >= 2 and not any(w.startswith("costs") for w in words["AH/AR"]):
        return f"holds: the release's early reading carries the start cost (AH helps against AR on {named})"
    return f"partly: AH helps against AR on {named} only" + (
        ", and costs on " + ", ".join(" ".join(k) for k, w in zip(START, words["AH/AR"]) if w.startswith("costs"))
        if any(w.startswith("costs") for w in words["AH/AR"]) else "")


def main_start(path, banners):
    """BBR-START's rule, as its status file wrote it before any row: AR and AH against AB, AH against AR."""
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end; "
          f"void (kept for bytes) {sum(1 for r in rows if r.get('void'))}")
    print("\n== firm differences")
    broken = start_firm(rows, banners)
    print("\n".join(broken) or "none broken")
    if broken:
        print("the run is void by its rule")
    forms, arms = ("LOSS", "DEEP18"), ("AB", "AR", "AH")
    print("\n== the start: estimate over the link at 250, 500, 1000 ms; most bytes in flight, the lossy connection's first 500 ms and the exact one's whole (medians)")
    for form in forms:
        for a in arms:
            v = [r for r in rows if r["form"] == form and r["label"] == a]
            if v:
                ts = [r["trace"][0] for r in v]
                at = "  ".join(f"{ms} ms {med(estimate_at(t, ms) for t in ts) / LINK[form]:5.2f}" for ms in (250, 500, 1000))
                x = [r["trace"][1]["flightMax"] for r in v if r["cell"] == "X" and r["trace"][1]["rows"]]
                print(f"{form:6} {a:3}: {at}  in flight kB {med(t['flightFirst500'] for t in ts) / 1000:6.0f}"
                      f"  exact {med(x) / 1000 if x else float('nan'):6.0f}  (visits {len(v)})")
    print("\n== the wire, per arm and form (not ruled)")
    for form in forms:
        for a in arms:
            v = [r for r in rows if r["form"] == form and r["label"] == a]
            if v:
                ts = [r["trace"][0] for r in v]
                print(f"{form:6} {a:3}: estimate peak med {med(t['estMax'] for t in ts) / LINK[form]:5.2f} max {max(t['estMax'] for t in ts) / LINK[form]:5.2f}"
                      f"  blown {sum(map(blown, v))}/{len(v)}  lost MB med {med(r['server']['lost_bytes'] for r in v) / MB:5.2f}"
                      f"  tx MB med {med(r['server']['udp_tx_bytes'] for r in v) / MB:5.2f}")
    times = {"J1": ["firstShown", "fillMs", "jumpMs"], "X": ["firstShown", "fillMs", "exactMs"]}
    words = {}
    for test, base in (("AR", "AB"), ("AH", "AB"), ("AH", "AR")):
        pair = f"{test}/{base}"
        print(f"\n== time, {pair} (kept visits); floor = max(30 ms, 5 %), no AA arm in this run")
        for form in forms:
            for cell, keys in times.items():
                by = {a: [r for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a] for a in (test, base)}
                for key in keys:
                    g = reading(by[test], by[base], [], key)
                    word = "unreadable" if "unreadable" in g else g["word"] + (" (provisional)" if min(g["n"]) < 4 else "")
                    words.setdefault(pair, {})[(form, cell, key)] = word
                    print(f"{form:6} {cell:2} {key:11} " + (f"unreadable {g['unreadable']}" if "unreadable" in g else
                          f"{base} {g['ab']:7.0f} ms  {pair} {g['r']:.3f} [{g['lo']:.3f}-{g['hi']:.3f}] floor {g['floor']:.3f}  {word}  (kept {g['n'][0]}, {g['n'][1]})"))
    print("\n== verdict")
    print(start_verdict({p: [words[p][k] for k in START] for p in ("AR/AB", "AH/AR")}))


FORMS2 = ("CLEAN", "LOSS", "DEEP18", "JIT")
TIMES2 = {"J1": ["firstShown", "fillMs", "jumpMs"], "J3": ["firstShown", "fillMs", "jumpMs"],
          "K": ["firstShown", "fillMs", "jumpMs", "refillMs"], "X": ["firstShown", "fillMs", "exactMs"]}
START2 = [(f, c, "firstShown") for f in FORMS2 for c in TIMES2] + [(f, "X", "exactMs") for f in FORMS2]


def start2_firm(rows, banners):
    """Every firm difference of BBR-START step 2's rule that the banners or the rows break."""
    want = {"AB": ("congestion=bbr", "bbr_delivery_rate"), "AR": ("bbr_delivery_rate", "bbr_nominal_start_rounds"),
            "AS": ("bbr_nominal_start_rounds=10", "bbr_upstream_sample_rounds")}
    broken = []
    shas = {banners.get(a, {}).get("sha256") for a in want}
    if len(shas) != 1 or None in shas:
        broken.append(f"binaries: {shas} is not one")
    for arm, (has, lacks) in want.items():
        got = banners.get(arm, {}).get("banner", "")
        if "congestion=bbr" not in got or has not in got or lacks in got:
            broken.append(f"banner {arm}: {got!r}")
    for r in rows:
        t, arm, form = r["trace"][0], r["label"], r["form"]
        where = f"{arm} {form} {r['cell']} round {r['round']}"
        if arm in ("AR", "AS") and t.get("takenMax") is None:
            broken.append(f"{where}: no taken sample in the trace")
        if arm == "AS" and form != "JIT" and (t.get("takenMax") or 0) > 3 * LINK[form]:
            broken.append(f"{where}: a taken sample {t['takenMax'] / LINK[form]:.2f}x the link")
    return broken


def start2_verdict(words, blown_counts):
    """Step 2's verdict. `words`: {"AR/AB", "AS/AB", "AS/AR"} -> {(form, cell, key): word}; `blown_counts`:
    {(arm, form): (blown, visits)} for LOSS and JIT."""
    costs_ar = [k for k in START2 if words["AR/AB"][k].startswith("costs")]
    lines = []
    if not costs_ar:
        lines.append("the patch alone cost no start reading in this run: the start's recovery is not read")
    else:
        back = [k for k in costs_ar if words["AS/AR"][k].startswith("helps")]
        worse = [k for k in START2 if words["AS/AB"][k].startswith("costs")]
        word = "recovers the start cost" if 2 * len(back) >= len(costs_ar) and not worse else "does not recover the start cost"
        lines.append(f"the start {word}: AS helps against AR on {len(back)} of the {len(costs_ar)} start readings AR costs on"
                     + (f"; AS costs against AB on {', '.join(' '.join(k) for k in worse)}" if worse else ""))
    cost = [" ".join(k) for k, w in words["AS/AB"].items() if w.startswith("costs")]
    fewer = all(fisher_fewer(*blown_counts[("AS", f)], *blown_counts[("AB", f)]) < 0.05 for f in ("LOSS", "JIT"))
    if not cost and fewer:
        lines.append("AS is the start worth carrying to the host plan: no reading costs against the release, fewer blown visits on LOSS and JIT")
    else:
        lines.append("AS is not the start to carry" + (f": it costs on {', '.join(cost)}" if cost else "")
                     + ("" if fewer else "; blown visits not fewer than the release's on LOSS and JIT"))
    return "\n".join(lines)


def main_start2(path, banners):
    """BBR-START step 2's rule, as its status file wrote it before any row: AR and AS against AB, AS against AR."""
    every = [json.loads(l) for l in open(path)]
    rows = [r for r in every if not r.get("error") and r.get("server", {}).get("ended")]
    print(f"{len(every)} visits; left out: {sum(1 for r in every if r.get('error'))} errors, "
          f"{sum(1 for r in every if not r.get('error') and not r.get('server', {}).get('ended'))} without the session's end; "
          f"void (kept for bytes) {sum(1 for r in rows if r.get('void'))}")
    print("\n== firm differences")
    broken = start2_firm(rows, banners)
    print("\n".join(broken) or "none broken")
    if broken:
        print("the run is void by its rule")
    arms = ("AB", "AR", "AS")
    print("\n== the start and the wire, per arm and form (medians; not ruled)")
    blown_counts = {}
    for form in FORMS2:
        for a in arms:
            v = [r for r in rows if r["form"] == form and r["label"] == a]
            if not v:
                continue
            ts = [r["trace"][0] for r in v]
            blown_counts[(a, form)] = (sum(map(blown, v)), len(v))
            at = " ".join(f"{med(estimate_at(t, ms) for t in ts) / LINK[form]:4.2f}" for ms in (250, 500, 1000))
            print(f"{form:6} {a:3}: estimate at 250/500/1000 ms {at}  peak {med(t['estMax'] for t in ts) / LINK[form]:5.2f}"
                  f"  in flight 500 ms kB {med(t['flightFirst500'] for t in ts) / 1000:5.0f}"
                  f"  blown {blown_counts[(a, form)][0]}/{len(v)}  lost MB {med(r['server']['lost_bytes'] for r in v) / MB:5.2f}"
                  f"  tx MB {med(r['server']['udp_tx_bytes'] for r in v) / MB:5.2f}")
    words = {}
    for test, base in (("AR", "AB"), ("AS", "AB"), ("AS", "AR")):
        pair = f"{test}/{base}"
        print(f"\n== time, {pair} (kept visits); floor = max(30 ms, 5 %), no AA arm in this run")
        for form in FORMS2:
            for cell, keys in TIMES2.items():
                by = {a: [r for r in rows if r["form"] == form and r["cell"] == cell and r["label"] == a] for a in (test, base)}
                for key in keys:
                    g = reading(by[test], by[base], [], key)
                    word = "unreadable" if "unreadable" in g else g["word"] + (" (provisional)" if min(g["n"]) < 4 else "")
                    words.setdefault(pair, {})[(form, cell, key)] = word
                    print(f"{form:6} {cell:2} {key:11} " + (f"unreadable {g['unreadable']}" if "unreadable" in g else
                          f"{base} {g['ab']:7.0f} ms  {pair} {g['r']:.3f} [{g['lo']:.3f}-{g['hi']:.3f}] floor {g['floor']:.3f}  {word}  (kept {g['n'][0]}, {g['n'][1]})"))
    print("\n== verdict")
    print(start2_verdict(words, blown_counts))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "--start2":
        main_start2(sys.argv[1], json.load(open(sys.argv[3])))
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "--start":
        main_start(sys.argv[1], json.load(open(sys.argv[3])))
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "--rate2":
        main_rate2(sys.argv[1], json.load(open(sys.argv[3])))
        sys.exit()
    if len(sys.argv) > 2 and sys.argv[2] == "--rate":
        main_rate(sys.argv[1], json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {})
    elif len(sys.argv) > 3 and sys.argv[2] == "--arms":
        main_iw(sys.argv[1], sys.argv[3].split(","))
    else:
        main(sys.argv[1])
