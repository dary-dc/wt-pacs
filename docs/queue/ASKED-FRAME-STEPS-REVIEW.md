state: started
started: 2026-12-26 05:34 UTC
heartbeat: 2026-12-26 05:38 UTC
by: xu8jEk7J
outputs: (none yet)

## Plan

Blind review of ASKED-FRAME-STEPS (claude/ring-fewer-notices cd1853763, PR 940; by u9uc6tBe, not this session).
1. Pre-registration: `docs/native/evidence/asked-frame-steps.md`'s protocol commit precedes every counted run (run head SHAs vs commit times).
2. Rows: download each run's artifact; the page's numbers recomputed from them with the page's own scripts (losses.py, read.py) and by hand for a sample.
3. Per-ask windows: the counts are read before and after each ask, inside its window (code of the sampling, and the rows' timestamps).
4. Runner: the A/B (bbr vs bbr-bound) arms interleaved in one job on one runner; the protocol reruns not compared across runners.
5. Code: the change's diff stays in the brief; tests rerun and mutated; the simpler form looked for.
6. Claims inside fixtures (one emulator, loopback, rmem_max 262 144); any arm below its best.
Outcome: "ready to merge: branch, commit" or fix rows (-FIX, -FIX-REVIEW) appended, with rows needing this review re-pointed.

## Resume

2026-12-26 05:38 UTC: rows recomputed (losses.py reproduces all four counted files byte for byte); found: sent-a-byte-needed is a median of medians (totals 1.15-1.23 under bbr-bound, S2 refuted by totals); /proc/net/udp per-ask counts bleed into the previous ask (t stamped before cat); next: tests rerun and mutated, then findings
2026-12-26 05:35 UTC: pre-registration checked (every prediction set pushed in the commit its run ran on, none changed after); next: losses.py rerun on the two counted runs' visits, windows, runner
2026-12-26 05:34 UTC: claimed. Next: the brief.

## Result
