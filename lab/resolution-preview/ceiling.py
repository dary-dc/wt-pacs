"""PREVIEW-BY-LINK: the ceiling of choosing the faster first picture per phone cell, from PREVIEW-RUN's rows."""
import json, sys, statistics as st, collections, math
rows = [json.loads(l) for l in open(sys.argv[1])][1:]
cells = collections.defaultdict(dict)
for x in rows:
    cells[(x['set'], x['screen'], x['link'])].setdefault(x['round'], {})[x['arm']] = x
# FRAME-PACK-DEFAULT (claude/frame-copy aab3de931, copying-a-frame-out-of-the-decoder.md 3.5), measured, WebCodecs:
# per-frame decode A ms and fill ratio D/A; dbts_c1 not measured: interpolated by pixels from dbts_a1 (derived).
PACK = {'dbts_b1': (251, 0.555, 0.587), 'dbts_a1': (64, 0.477, 0.502), 'usb_cine': (12, 0.564, 0.774),
        'dbts_c1': (64 * (976 * 2513) / (1142 * 1785), 0.477, 0.502)}
# One decoder's ms a view frame at G 8 on this host (measured K2, link-profiles.md 5); dbts_c1 by pixels (derived).
VIEW_DECODE = {'dbts_b1': 207.1, 'dbts_a1': 52.6, 'dbts_c1': 52.6 * (976 * 2513) / (1142 * 1785)}
VIEW_FRAMES = {'dbts_b1': 50, 'dbts_a1': 56, 'dbts_c1': 48, 'usb_cine': 64}
def fill_factor(s, basis):
    a, dr, fr = PACK[s]
    if basis == 'ratio' or s not in VIEW_DECODE: return fr
    return (VIEW_DECODE[s] - a * (1 - dr)) / VIEW_DECODE[s]
def faster_pack(v, s, basis='ratio'):
    a, dr, _ = PACK[s]
    fr = fill_factor(s, basis)
    save = a * (1 - dr)
    first = v['first'] - save
    share = min(1, math.ceil(v['w'] / 8) * 8 / VIEW_FRAMES[s])
    floor = v['firstByte'] + (v['lastByte'] - v['firstByte']) * share + a * dr
    view = max(first + (v['viewable'] - v['first']) * fr, floor)
    return first, view
def q(xs): xs = sorted(xs); return f"{st.median(xs):.2f} [{xs[0]:.2f}-{xs[-1]:.2f}]"
out = []
for (s, scr, link), rounds in sorted(cells.items()):
    if scr != 'phone': continue
    L = 'R' if not next(iter(rounds.values()))['R']['fellBack'] else 'E'
    res = {'cell': f"{s} {link}", 'level_arm': L}
    for clock in ('first', 'viewable'):
        lv = [r[L][clock] / r['V'][clock] for r in rounds.values()]
        aa = [r["V'"][clock] / r['V'][clock] for r in rounds.values()]
        per_load = [min(r['V'][clock], r[L][clock]) / r['V'][clock] for r in rounds.values()]
        noise = [min(r['V'][clock], r["V'"][clock]) / r['V'][clock] for r in rounds.values()]
        msV = st.median(r['V'][clock] for r in rounds.values()); msL = st.median(r[L][clock] for r in rounds.values())
        i = 0 if clock == 'first' else 1
        lvp = [r[L][clock] / faster_pack(r['V'], s)[i] for r in rounds.values()]
        msVp = st.median(faster_pack(r['V'], s)[i] for r in rounds.values())
        lvx = [r[L][clock] / faster_pack(r['V'], s, 'pixel')[i] for r in rounds.values()]
        msVx = st.median(faster_pack(r['V'], s, 'pixel')[i] for r in rounds.values())
        res[clock] = dict(L_over_V=q(lv), AA=q(aa), per_load_oracle=q(per_load), AA_oracle=q(noise),
                          V_ms=round(msV), L_ms=round(msL), cell_gain_ms=round(max(0, msV - msL)),
                          L_over_Vpack=q(lvp), Vpack_ms=round(msVp), cell_gain_pack_ms=round(max(0, msVp - msL)),
                          L_over_Vpixel=q(lvx), Vpixel_ms=round(msVx), cell_gain_pixel_ms=round(max(0, msVx - msL)))
    out.append(res)
for s in sorted(PACK):
    print(s, 'fill factor: ratio', round(fill_factor(s, 'ratio'), 3), 'pixel', round(fill_factor(s, 'pixel'), 3))
for r in out:
    print(r['cell'], 'level arm', r['level_arm'])
    for c in ('first', 'viewable'):
        print('  ', c, r[c])
