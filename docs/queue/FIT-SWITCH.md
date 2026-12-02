state: blocked
started: 2026-12-02 02:06 UTC
heartbeat: 2026-12-02 03:01 UTC
by: THBMPNWc
outputs: claude/fit-switch 8a95e52c1 (11 commits on claude/eval-release 014822c5e); no PR yet: it could not be opened from this session; body FIT-SWITCH/pr-body.md
## Result

1. `?delivery=view|exact|level`; view the default, unchanged. level: a level series (`<exact>-level`, entry i < F
   frame i's smallest prefix holding level L, F + i its rest) shows each frame's resolution preview, then the whole
   frame checked by its digest; used where the frame shrinks onto the canvas by 2^L or more, else exact, said so.
2. Decoder build: decodeLevel(level), OpenJPH info off; rebuilt, manifest updated. Maker: scripts/level-series.mjs.
3. Tests: level.test.mjs (5/3 witness), downloader join, 4 controller/store, pair, screen, level-check.mjs (Chromium,
   page and worker, fallback; in run_check.sh); 17 mutants killed (mutants.log).
4. Timed (measured, time-rows.jsonl; ABBA 6 rounds, 1080 x 2100, link_impair.py): dbts_b1 first picture x0.59
   CLEAN, x0.92 LTE against the view; its fill (exact wholes) x1.58 / x5.18. a1, c1 fall back to exact there.
   Default path's decode x0.990 [0.954-1.003], a tie. Quality (b1, phone): 46.1 dB, SSIM 0.990, e_N/sigma 2.67.
5. Gate --quick OK in 563 s on 8a95e52c1, skips named in pr-body.md.
6. Fixtures and limits: three DBT volumes, one 4-core container, SwiftShader, Python relay, no phone, no real link;
   LTE goodput ~12 of 50 Mbit/s not explained; one level a series; the deploy image serves no level series.

For the owner: with ?delivery=level each slice arrives in two parts. The first, about a quarter of its bytes, is
already the slice at half its width and height, exactly as its own file holds it, and is shown at once, marked as a
preview; the rest follows and the full slice, checked bit for bit, replaces it. It applies only where the screen is at
most half the slice's size, so nothing is enlarged. On the largest volume the first picture came in 0.59x the view's
time; ending on lossless slices costs more than the view's lossy fill. View stays the default.

Owner action (the one blocker): open the draft PR, head claude/fit-switch, base claude/eval-release, title
"FIT-SWITCH: ?delivery=view|exact|level, the resolution preview from a level series", body FIT-SWITCH/pr-body.md.
This session's PR creation was refused by its permission policy and no create-PR tool is attached. Then append
FIT-SWITCH-REVIEW (a blind review of that PR, merged by the week's rule).

## Resume

Everything is pushed. Left: the PR above and its review row; then state: done.
