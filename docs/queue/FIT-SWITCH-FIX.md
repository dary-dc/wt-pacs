state: done
started: 2026-12-02 21:52 UTC
heartbeat: 2026-12-02 22:25 UTC
by: pNP1nvK5
outputs: claude/fit-switch 18b9189f2 (merge of claude/eval-release 8233112a7 at b06b10e48), draft PR 474 into claude/eval-release; rows, mutants and harness in FIT-SWITCH-FIX/
## Resume

Done. Nothing left for this row; FIT-SWITCH-FIX-REVIEW is due (a blind review of PR 474).
## Result

1. Merged claude/eval-release 8233112a7 into claude/fit-switch (b06b10e48), 11 conflicts resolved in the tip's shape:
   the page view's half of the switch removed with it; README §Deliveries and the glossary brought to the release.
2. The cache under a level series: its own directory (transport URL); entry i the prefix, F+i the joined whole, both
   kept once their decode did not fail; a prefix read from the cache now joins a rest from the wire (a fix, tested).
   Each prefix is on disk twice: ~27 % over the exact series' bytes (derived). ?window=v0 under level: refused by name.
3. A level picture decoded after its whole is let go (a race of parallel decoders, seen in the browser check; fixed).
4. Tests: level-check.mjs on the one view, 24 frames, a revisit read wholly from the cache, v0 refused; mutants 24,
   23 killed, C2 equivalent (mutants.log, mutants.py).
5. Timed (measured, ab-rows.jsonl, summary.txt): default delivery, dbts_b1 view, tip vs branch with an A/A, 24 rounds,
   loopback: fill B/A x0.931 [0.851-1.018] vs A/A x0.961 [0.904-1.073]: a tie, no slowdown. level vs view (level-rows):
   first picture x0.55 CLEAN, x0.86 LTE; fill x1.38 CLEAN, x2.54 [1.99-6.16] LTE. Quality unchanged (46.1 dB, SSIM 0.990).
6. Gate: full, green; the decoders' rebuild by hand from mirror.gcr.io at the pinned digest (Docker Hub 429).
7. Fixtures and limits: dbts_b1 only (107 MB exact, the largest), one 4-core container, SwiftShader, Python relay, no
   phone, no real link, no Firefox; LTE goodput unexplained (~12 of 50 Mbit/s).

For the owner: `?delivery=level` now sits on the release as it is. On a phone-sized screen each slice first arrives as
its half-size version, a quarter of its bytes, then the full slice replaces it, checked bit for bit. The device cache
keeps both parts, so a second visit asks the server for nothing. On the largest volume the first picture came in about
half the view's time on a clean link; reaching lossless everywhere takes longer than the view's lossy fill. The default
(`view`) did not get slower. PR 474 is a draft; its review is the next row.
