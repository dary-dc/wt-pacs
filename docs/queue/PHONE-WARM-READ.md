state: done
started: 
heartbeat: 2026-12-03 16:58 UTC
by: VskHDx72
outputs: claude/view-feel 886cf44f6 (docs/phone-rows/view-feel.md §5, docs/lines/client.md); docs/queue/PHONE-WARM-READ/ (per_open.py, per-open.txt, feel.py, warm.py, feel-162.txt)
## Resume
Done. Nothing owed. Ran nothing on a device: the phone's rows (claude/view-feel dc9d5ed16, raw/round-3-feel/) read, arithmetic and SCROLL-UX's model.
## Result
1. Not the store or the cache (wiped every open; fromCache 76-78 / 49-54 and waitingPeak flat every round), not the link (RSSI, goodput flat),
   not memory (available rose). Heat and time are confounded in these rows; the change is a step in decode time in all three views within
   round 8 (between 8.8 and 9.1 min, battery 37.6-37.9 C) after ten flat minutes: heat likely (a clock limit), not shown. Measured.
2. Three decoders keep a 25/s scroll only at D <= 3T = 120 ms. Want = 7 each side, 17 held at the turn: the first late step is
   10 + t*/T, t* = [3(7T-D)/D] / (1/T - 3/D): step 37 at 136 ms, 18.4 at 162; within 49 steps it falls behind from D ~ 131 ms.
   Rows: cool g1 26-44 or never, warm 17-19. Derived, fitted after the data. G 1 falls off a cliff because nearest-first decodes take
   D/T = 4 steps and serve slices already passed; groups decode upward and a scroll back needs their lower frames last, so they degrade.
   SCROLL-BACKLOG (in the measured code) does not act on the cliff; only on what follows the stop (229-515 ms, no parent arm here).
3. SCROLL-UX's model at 162 ms, 17 held, the round's scroll back: newest 0.59 painted, every-held 1.00 (0.90 of the hand's steps),
   trailing 0.32 s after the stop, close 0.80, nearest 0.94. Checked for newest: cool 0.73 vs phone 1.00, warm 0.59 vs 0.47: a ranking only.
4. Smallest cell (designed, not built): g1 alone, cool to warm until two opens decode > 150 ms, 10 min rest, 4 opens, cpufreq limits and
   thermal zones logged per 5 s; the kit needs an arm filter and the limits in state(). About 15 minutes of phone time.
5. view-feel.md §5 filled: the phone beside the cloud, §3's predictions checked, the split named as made after the data.
Fixtures: dbts_b1 only (50 slices, 107 MB exact); one phone, one Wi-Fi link, charging, 12 rounds in 14 minutes; no mobile network, no desktop.

For the owner: all three views open in about a second. The fast scroll back is where they part. Three decoders keep up with 25
slices a second only at 120 ms or less a slice; the cool phone took about 136 ms and what it had decoded ahead lasted the scroll, so
the every-frame-alone view showed every slice. Nine minutes in, every decode got about a fifth slower, most likely the phone warming;
then that view ran dry after 17 steps and each decoder worked on a slice the hand had already left, so the picture froze up to 1.4 s.
Groups of 8 lose a few slices per group but never freeze; the coarse Q 24 view stays fast enough warm or cool. Open first, for feel:
the coarse view, cool and warm (it costs about 7 dB of picture and a slow jump into an undecoded group). At Q 8: every frame alone
while cool, groups of 8 once warm. The scroll's rule, not the view, is what fails warm; holding every slice (SCROLL-UX) would not.
No owner decision is asked.
