state: done
started: 2026-12-28 02:11 UTC
heartbeat: 2026-12-28 02:15 UTC
by: HDvDuPwy
outputs: claude/iphone-scheme-check-stall, 46fc6ec148, PR 1084

## Resume

2026-12-28 02:13 UTC: m1 done b3658d6848 (runs/52195231955-01ec13a03-ios27). Next: B1 and m2 edits in the page's §Why the bytes slow: results and §Results; numbers from scratch visit9.py (to be pasted in status file).
2026-12-28 02:11 UTC: claimed; on claude/iphone-scheme-check-stall at 09b9163989 (another row's protocol section on top: leave it). Next: script recomputing visit 9 from runs/52200230052 rows, then correct §Why the bytes slow: results; m1 artifact 18011947406; m2.
2026-12-28 02:11 UTC: claimed. Next: the brief.

## Check

Every new number on the page, recomputed from the committed rows of run 52200230052 (`claude/iphone-scheme-check-stall` 46fc6ec148), run inside `docs/app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/` with `python3 -I visit9.py`:

```python
# Recompute visit 9's figures (run 52200230052) from the committed rows; run inside the run's directory.
import json, collections, statistics, datetime, re
P = collections.defaultdict(list)
for l in open('host/path.jsonl'):
    r = json.loads(l); P[r['session_id']].append(r)
def gaps(rs): return [(b['unix_ms'] - a['unix_ms']) / 1000 for a, b in zip(rs, rs[1:])]
print('per-session median sample gap, sessions carrying frames (>2 MB):')
med = {s: statistics.median(gaps(rs)) for s, rs in P.items() if rs[-1]['sent_bytes'] > 2e6}
print(' range', min(med.values()), max(med.values()), ' session 8:', med[8])
others = [v for s, v in med.items() if s != 8]; print(' range without 8', min(others), max(others))
s8 = P[8]
print('session 8 samples (unix, t_s, MB, cwnd MB, rtt ms, lost, cong):')
for r in s8:
    print(' %.3f %.2f %.2f %.2f %d %d %d' % (r['unix_ms']/1000, r['t_ms']/1000, r['sent_bytes']/1e6, r['cwnd']/1e6, r['rtt_us']/1000, r['lost_packets'], r['congestion_events']))
print(' gaps', [round(g, 2) for g in gaps(s8)])
span = (s8[-1]['unix_ms'] - s8[0]['unix_ms']) / 1000
w = [r for r in s8 if 11.2e6 <= r['sent_bytes']]
a, b = w[0], w[-1]
print(' slow window %.2f..%.2f s: %.2f..%.2f MB = %.3f MB/s over %.2f s' % (a['t_ms']/1000, b['t_ms']/1000, a['sent_bytes']/1e6, b['sent_bytes']/1e6, (b['sent_bytes']-a['sent_bytes'])/1e6/((b['t_ms']-a['t_ms'])/1000), (b['t_ms']-a['t_ms'])/1000))
print(' cwnd/rtt in window MB/s', [round(r['cwnd']/(r['rtt_us']/1e6)/1e6, 1) for r in w])
print(' whole span rate MB/s', round(s8[-1]['sent_bytes']/1e6/((s8[-1]['t_ms'])/1000), 2))
def iso(s): return datetime.datetime.strptime(s[:26], '%Y-%m-%dT%H:%M:%S.%f').replace(tzinfo=datetime.timezone.utc).timestamp()
print('ask written in 1798421415..1798421420:')
for l in open('host/server.out'):
    m = re.match(r'(\S+Z) .*ask written (.*)', l)
    if m and 1798421415 <= iso(m.group(1)) <= 1798421420.2: print(' %.3f %s' % (iso(m.group(1)), m.group(2)))
print('cpu samples 1798421412..1798421421:')
for l in open('host/cpu.log'):
    t = l.split()
    if t and t[0].isdigit() and 1798421412 <= int(t[0]) <= 1798421421: print(' ', l[:60].rstrip())
print('ask to ask written, every relay ask in the run (first ask written of that frame within 5 s after):')
W = collections.defaultdict(list)
for l in open('host/server.out'):
    m = re.match(r'(\S+Z) .*ask written frame=(\d+)', l)
    if m: W[int(m.group(2))].append(iso(m.group(1)))
d, d10, miss = [], [], 0
for l in open('host/relay.log'):
    m = re.match(r'([\d.]+) session (\d+) from the page: \{"op":"request_frame","frame":(\d+)\}', l)
    if not m: continue
    t, rs, f = float(m.group(1)), int(m.group(2)), int(m.group(3))
    c = [x - t for x in W[f] if 0 <= x - t < 5]
    if not c: miss += 1; continue
    d.append(c[0]); (d10.append(c[0]) if rs == 10 else None)
q = statistics.quantiles(d, n=20)
print(' n %d unmatched %d median %.3f p95 %.3f max %.3f over 0.5 s: %d' % (len(d), miss, statistics.median(d), q[-1], max(d), sum(x > 0.5 for x in d)))
print(' relay session 10: n %d median %.3f max %.3f' % (len(d10), statistics.median(d10), max(d10)))
print('frame size MB, series/56:', round(67.81 / 56, 2))
print('per visit: server sent (sum of last sent_bytes by visit), schemeBytes, sent/series(67.81 MB), sent/schemeBytes')
rows = [json.loads(l) for l in open('rows.jsonl')]
loads = [int(r['result']['native']['events'][0].split()[0]) / 1000 for r in rows]
sent = [0] * len(rows)
for s, rs in P.items():
    start = rs[0]['unix_ms'] / 1000 - rs[0]['t_ms'] / 1000
    v = max(i for i, t in enumerate(loads) if t <= start); sent[v] += rs[-1]['sent_bytes']
kept = [r['result']['native']['carried']['schemeBytes'] for r in rows]
rs_ = [s / 67.81e6 for s in sent]; rk = [s / k for s, k in zip(sent, kept)]
print(' sent %.2f..%.2f MB  schemeBytes %.2f..%.2f MB  /series %.2f..%.2f (median %.2f)  /schemeBytes %.3f..%.3f' % (min(sent)/1e6, max(sent)/1e6, min(kept)/1e6, max(kept)/1e6, min(rs_), max(rs_), statistics.median(rs_), min(rk), max(rk)))
print(' visit 9 (index 8): sent %.2f MB schemeBytes %.2f MB' % (sent[8]/1e6, kept[8]/1e6))
```

Its output:

```
per-session median sample gap, sessions carrying frames (>2 MB):
 range 0.259 0.525  session 8: 0.525
 range without 8 0.259 0.3365
session 8 samples (unix, t_s, MB, cwnd MB, rtt ms, lost, cong):
 1798421415.526 0.38 1.48 0.07 4 0 0
 1798421415.779 0.63 9.46 0.33 2 0 0
 1798421416.242 1.10 10.00 0.40 5 0 0
 1798421416.663 1.52 11.28 0.40 94 0 0
 1798421417.797 2.65 11.99 0.31 67 0 0
 1798421418.384 3.24 12.03 0.31 45 0 0
 1798421419.761 4.62 12.14 0.31 249 0 0
 gaps [0.25, 0.46, 0.42, 1.13, 0.59, 1.38]
 slow window 1.52..4.62 s: 11.28..12.14 MB = 0.277 MB/s over 3.10 s
 cwnd/rtt in window MB/s [4.2, 4.6, 6.8, 1.2]
 whole span rate MB/s 2.63
ask written in 1798421415..1798421420:
 1798421416.644 frame=6 cwnd=397928 rtt_us=94171
cpu samples 1798421412..1798421421:
  1798421413 total 179.4; 31.9 mds_stores;19.0 provjobd1468893
  1798421414 total 194.6; 76.8 com.apple.WebKit.WebContent;22.
ask to ask written, every relay ask in the run (first ask written of that frame within 5 s after):
 n 1260 unmatched 3 median 0.293 p95 1.956 max 4.425 over 0.5 s: 445
 relay session 10: n 48 median 0.039 max 0.804
frame size MB, series/56: 1.21
per visit: server sent (sum of last sent_bytes by visit), schemeBytes, sent/series(67.81 MB), sent/schemeBytes
 sent 72.32..84.91 MB  schemeBytes 68.87..82.96 MB  /series 1.07..1.25 (median 1.18)  /schemeBytes 1.023..1.050
 visit 9 (index 8): sent 72.32 MB schemeBytes 68.87 MB
```

## Result

Done on `claude/iphone-scheme-check-stall` 46fc6ec148 (PR 1084, draft, into `claude/iphone-named-buffer-link`); no new run.
B1: `docs/app/evidence/scheme-check-stops-short.md` §Why the bytes slow: results corrected in place (old lines struck, dated). Visit 9's path session 8 read per the protocol (*measured*, run 52200230052): the page got nothing for 3.05 s and redialled; `ask written frame=6` 0.51 s after the ask, for a frame the page already had; 0.28 MB/s for 3.1 s (0.86 MB, under one 1.21 MB frame) while cwnd/RTT was 1.2 to 6.8 MB/s, 0 lost; the server's samples 1.13, 0.59, 1.38 s apart. Outcome S at its edge, P3 not refuted, n = 1. The sample-gap range is now 259 to 525 ms; the verdict reads "one stall to read", still not settled.
New, *derived*: over all 1 260 asks the write began a median 0.29 s after the ask, 445 over 0.5 s, so W's "control within 0.1 s" premise does not hold in this run. No `ps` sample fell inside the stall (413, 414, then 441). The duplicate going ahead of frame 8 stays *theory*: the order of their bytes on the wire is not logged.
m1: run 52195231955's artifact committed as `runs/52195231955-01ec13a03-ios27/` and linked. m2: both ratios name their denominator (`schemeBytes` counts a frame passed twice twice: 1.02× to 1.05× against 1.07× to 1.25× over the series).
Checked: a script in this status file (§Check) recomputes every new number; only the page and `docs/lines/app.md` changed (outside the raw rows); comment budget ok; line docs within 12 288 bytes on the merge with the PR's base; links 3 unresolved, the base's. The gate was not run (docs only); CI not read.
Fixtures: `dbts_a1`, the iOS 27.2 simulator on one 3-core `xcode-27` runner, the loopback relay. Behaviour only, no iPhone's time.
In plain words: the rerun did have one stall. The server was slow to send while the network had room, and its own clock ticked late. That is the same pattern as before, seen once, so it points at the server being scheduled late on a busy runner but proves nothing yet. The run in flight on this branch counts these stalls properly.
