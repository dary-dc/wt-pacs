"""LIST-SMALL-FRAMES-FIX-REVIEW: each figure the fix changed, recomputed from the SMALL rows.

Usage: python3 -I recheck.py A.jsonl B.jsonl
A = lab/want-message/rows/against-today.jsonl at 44aaa7deb7 (T, TS, D),
B = lab/want-message/rows/lists-only-against-today.jsonl at 382e57a91e (T, L6, L2).
bbr-bound arms only; VOID visits left out. Written without reading check.py.
"""
import json, statistics, sys

F = 50_000
RATE = {"r40": 2.5e6, "r150": 2.5e6, "c725": 12.875e6, "c55": 12.875e6, "f20": 12.5e6}  # bytes/s
LIST = {"D", "L6", "L2"}


def visits():
    for tag, path in zip("AB", sys.argv[1:3]):
        for line in open(path):
            r = json.loads(line)
            if r["cell"] != "SMALL" or r["link"] not in RATE or r["void"] or "bbr-bound" not in r["flags"]:
                continue
            r["trial"] = tag
            yield r


def first_landing(r):
    out = {}
    for x in r["landed"]:
        out[x["i"]] = min(out.get(x["i"], 9e18), x["lastByte"])
    return out


def measures(r):
    land = first_landing(r)
    t_in, t599 = r["stepAt"][0], land[599]
    ahead = sum(1 for i, t in land.items() if t_in < t < t599)
    jump = r["steps"][0]
    rest_excl = jump - ahead * F / RATE[r["link"]] * 1000
    rest_incl = jump - (ahead + 1) * F / RATE[r["link"]] * 1000
    copies = sum(1 for x in r["landed"] if r["gesturesAt"] <= x["lastByte"] < t599)
    rest_copies = jump - copies * F / RATE[r["link"]] * 1000
    drop_at_jump = any(s <= t599 and e >= t_in - 200 for s, e, *_ in r["drops"])
    every = max(land.values()) - min(land.values())
    return dict(ahead=ahead, jump=jump, rest_excl=rest_excl, rest_incl=rest_incl, rest_copies=rest_copies, copies=copies,
                drop_at_jump=drop_at_jump, any_drop=bool(r["drops"]), every=every,
                cwnd=r["path"]["cwnd"], n_landed=len(land))


def med(xs):
    return statistics.median(xs) if xs else float("nan")


def q(xs):
    a = statistics.quantiles(xs, n=4)
    return f"{a[0]:.0f}-{a[2]:.0f}"


rows = [(r, measures(r)) for r in visits()]
print("incomplete visits (fewer than 600 frames landed):", sum(1 for _, m in rows if m["n_landed"] < 600))

print("\nm1 rest = jump - ahead x F/R, median ms (distinct frames ahead, 599 excl. | incl. | every copy landed from gesturesAt, as fit.py)")
for link in RATE:
    for side, arms in (("list", LIST), ("today", {"T", "TS"})):
        g = [m for r, m in rows if r["link"] == link and r["arm"] in arms]
        if not g:
            continue
        ex = [m["rest_excl"] for m in g]
        print(f"  {link:5} {side:5} n={len(g):2} rest {med(ex):6.1f} (q {q(ex)}) | {med([m['rest_incl'] for m in g]):6.1f} | {med([m['rest_copies'] for m in g]):6.1f} (q {q([m['rest_copies'] for m in g])})"
              f"  drops@jump {sum(m['drop_at_jump'] for m in g)}/{len(g)}  any {sum(m['any_drop'] for m in g)}/{len(g)}")
    for arm in ("T", "TS"):
        g = [m for r, m in rows if r["link"] == link and r["arm"] == arm]
        if link == "r40" and g:
            print(f"        r40 {arm}: rest {med([m['rest_excl'] for m in g]):.1f} | copies {med([m['rest_copies'] for m in g]):.1f}")

print("\nm2 every-frame time (first landed to last), median s, today's arms")
for link in RATE:
    for arm in ("T", "TS"):
        for tr in "AB":
            g = [m["every"] / 1000 for r, m in rows if r["link"] == link and r["arm"] == arm and r["trial"] == tr]
            if g:
                print(f"  {link:5} {arm:2} trial {tr}: n={len(g):2} {med(g):.2f}")
        g = [m["every"] / 1000 for r, m in rows if r["link"] == link and r["arm"] == arm]
        if g:
            print(f"  {link:5} {arm:2} pooled : n={len(g):2} {med(g):.2f}")
MODEL_T = {"r40": 14.4, "r150": 27.6, "c725": 4.0, "c55": 6.8, "f20": 3.7}  # page §1's model column, T
print("  model T over pooled rows T:", {l: f"{(MODEL_T[l] / med([m['every'] / 1000 for r, m in rows if r['link'] == l and r['arm'] == 'T']) - 1) * 100:+.0f}%" for l in RATE})
print("  model T over the page's T rows:", {l: f"{(MODEL_T[l] / v - 1) * 100:+.0f}%" for l, v in
      {"r40": 13.2, "r150": 24.9, "c725": 3.6, "c55": 5.9, "f20": 3.3}.items()})

print("\nm3 F < R x RTT / 3 (derived from 4F < R (RTT + F/R))")
for name, R, rtt in (("r150", 2.5e6, 0.150), ("c55", 12.875e6, 0.055), ("230 Mbit/s 140 ms", 230e6 / 8, 0.140)):
    print(f"  {name}: /3 {R * rtt / 3 / 1000:.0f} KB   (/4 was {R * rtt / 4 / 1000:.0f} KB)")

print("\nm4 r150 list arms: end-of-visit C (median MB) against R x m + B")
for arm in ("D", "L6", "L2"):
    g = [m["cwnd"] / 1e6 for r, m in rows if r["link"] == "r150" and r["arm"] == arm]
    print(f"  {arm}: {med(g):.2f}  n={len(g)}")
g = [m for r, m in rows if r["link"] == "r150"]
print(f"  r150 SMALL visits with drops at the jump: {sum(m['drop_at_jump'] for m in g)} of {len(g)}")

print("\nm5 today's T: frames ahead (median) x F against end-of-visit C, MB")
for link in RATE:
    g = [m for r, m in rows if r["link"] == link and r["arm"] == "T"]
    a = med([m["ahead"] for m in g])
    c = med([m["copies"] for m in g])
    print(f"  {link:5} n={len(g):2} ahead {a:.0f} = {a * F / 1e6:.2f} MB (every copy: {c:.1f} = {c * F / 1e6:.2f}) vs C {med([m['cwnd'] for m in g]) / 1e6:.2f}")
g = [m for r, m in rows if r["link"] == "r40" and r["arm"] == "T"]
slow = [m for m in g if m["jump"] >= 900]
print(f"  r40 T slow (jump >= 900 ms) {len(slow)} of {len(g)}, without drops at the jump {sum(not m['drop_at_jump'] for m in slow)}")
for link in ("c725", "c55"):
    g = [m for r, m in rows if r["link"] == link]
    print(f"  {link}: SMALL visits with any drop {sum(m['any_drop'] for m in g)} of {len(g)}")

print("\nnit: the list's every-frame time, s, and per frame (/599) against F/R")
for link in RATE:
    for arm in ("D", "L6", "L2"):
        g = [m["every"] for r, m in rows if r["link"] == link and r["arm"] == arm]
        if g:
            e = med(g)
            fr = F / RATE[link] * 1000
            print(f"  {link:5} {arm:2} {e / 1000:.2f} s, {e / 599:.2f} ms a frame vs {fr:.2f} ({(e / 599 / fr - 1) * 100:+.1f}%)")

print("\nm6: today T every-frame, median s, lists-only trial (B) and first (A); link time 599 F / R")
for link in ("r150", "c55"):
    for tr in "AB":
        for arm in ("T", "L6", "L2", "D"):
            g = [m["every"] / 1000 for r, m in rows if r["link"] == link and r["arm"] == arm and r["trial"] == tr]
            if g:
                print(f"  {link} {tr} {arm}: {med(g):.2f} n={len(g)}")
    print(f"  {link} link 599 F/R = {599 * F / RATE[link]:.2f} s, 600 F/R = {600 * F / RATE[link]:.2f} s")

print("\nnit: L + F =", (65_536 + F) / 1000, "KB; L/F + 1 at 5 KB =", round(65_536 / 5_000 + 1, 1))
