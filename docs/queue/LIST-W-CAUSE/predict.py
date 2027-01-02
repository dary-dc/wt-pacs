"""Predicted frames ahead and wait per W arm and link, for LIST-W-ARMS (derived from page.md §1's rule).

A stop waits x + n × i: n the frames ahead, at most ceil(min(C, W) / F) + 1 and on average min(C, W) / F + 1 (the
frames in the network, then the one the loop is writing); i = max(F / R, F × m_e / W), m_e = m + 3 ms (fitted to f140's
L2 interval, 145 ms). C, the controller's window: each counted L6 visit's end `path.cwnd` (published BBR, measured), or
2 × R × m + 12 kB (PR 1108, the model's window in BBR-BANDWIDTH-SAMPLE-FIX and -FIX-2). x is left out: the same in
every arm to first order, which is what the check against the trial below tests.
"""
import json, sys, statistics as st
from collections import defaultdict

F = 2.15e6
MiB = 1 << 20
LINKS = {'r40': (20e6 / 8, 0.040), 'r150': (20e6 / 8, 0.150), 'c725': (103e6 / 8, 0.026), 'c55': (103e6 / 8, 0.055),
         'f230': (230e6 / 8, 0.010), 'f140': (230e6 / 8, 0.140)}
HANDSHAKE_CAP = 400e6 / 8


def arms(m):
    return {'2 MiB': 2 * MiB, '4 MiB': 4 * MiB, '6 MiB': 6 * MiB, 'rule 3': HANDSHAKE_CAP * (m + 0.025) + 128 * 1024}


def n_and_i(C, W, R, m):
    return min(C, W) / F + 1, max(F / R, F * (m + 0.003) / W)


cwnd = defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    if not r.get('void') and r['arm'] == 'L6' and r['cell'] in ('FLICK', 'JUMPS'):
        cwnd[r['link']].append(r['path']['cwnd'])

print('link  controller  arm: W MB, mean frames ahead, interval ms, n × i ms | minus 6 MiB\'s n × i')
for link, (R, m) in LINKS.items():
    for ctl in ['published', 'PR 1108']:
        Cs = cwnd[link] if ctl == 'published' else [2 * R * m + 12e3]
        out = {}
        for arm, W in arms(m).items():
            ns = [n_and_i(C, W, R, m) for C in Cs]
            n = st.mean(x[0] for x in ns); i = ns[0][1]
            out[arm] = (W, n, i, n * i)
        six = out['6 MiB'][3]
        print(f"{link:5} {ctl:10} " + ' | '.join(f"{a}: {W / 1e6:.2f}, {n:.2f}, {i * 1e3:.0f}, {w * 1e3:.0f} ({(w - six) * 1e3:+.0f})"
                                              for a, (W, n, i, w) in out.items()))

print('\nCheck against the trial (measured L6 − L2, median by round): the model\'s L6 − L2 n × i, published BBR')
for link, (R, m) in LINKS.items():
    a = arms(m)
    d = st.mean(n_and_i(C, a['6 MiB'], R, m)[0] * n_and_i(C, a['6 MiB'], R, m)[1] - n_and_i(C, a['2 MiB'], R, m)[0] * n_and_i(C, a['2 MiB'], R, m)[1] for C in cwnd[link])
    print(f"{link:5} {d * 1e3:+.0f} ms")
