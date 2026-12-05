state: done
started: 2026-12-05 22:48 UTC
heartbeat: 2026-12-05 23:35 UTC
by: kPPA9UpH
outputs: claude/held-writes 6dfa74729 (from claude/release-2026-12-04 abc59e2c7): docs/client/evidence/held-writes.md (protocol pre-registered fdab5caf9, amended a09c01469 before any counted row; results and verdict §2; the phone command §3), lab/held-writes/ (run.mjs, summary.mjs, rows/), cache-plan.md §11.15 corrected in place, docs/lines/client.md. No PR: the brief names none, and its base claude/release-2026-12-04 takes no more merges. Not merged.
## Resume
Done 2026-12-05 23:35 UTC. Nothing left to resume. Next: HELD-WRITES-REVIEW.

## Result

1. **Verdict: one write at a time from each `done` passes adopt-when-no-regression on every cell**: first picture and fill within the A/A on loopback and `LTE`, view and exact (12 interleaved rounds, every A/A under 0.15, the bound 0.10).
2. One consistent shift under the bound: loopback's exact fill +6.5 % (499 to 532 ms), slower in 11 of 12 rounds (A/A 5 of 12), the one CPU-bound cell where writes queue behind decodes; on `LTE` the same series ×1.024 against an A/A of ×1.024.
3. Gains (*measured*): memory waiting for writes 0.5-0.9 MB (view) and 2.2-11 MB (exact) instead of the fill's 7.4 and 32 MB; a tab closed at a quarter, half or three quarters of the fill keeps every frame it decoded (4-14) instead of 0 (on `LTE`, all 18 closes).
4. Not built: the product change (drop `quiet` from cache.js and downloader.js, a simplification); no row carries it yet. The coordinator's call, after HELD-WRITES-REVIEW.
5. Fixtures and limits: `dbts_b1-q8-g8` (23 MB) and its exact series (107 MB), the window's fill only (16/15 frames); one cloud host, 4 vCPUs, headless Chromium, SwiftShader, CPU-bound on loopback; the exact fill on `LTE` bound by the transport (~22 s). No phone (command in §3), no Firefox, no ultrasound clip, no large series, no busy reader past the fill.
6. Gate: `scripts/gate.sh --quick` OK on the tip, its named skips (stacks end to end, the two ingests, cross-codec and Firefox, nginx). Comment budget ok.

**For the owner, in plain words.** When the viewer keeps a downloaded slice for next time, it has held the disk write until the whole download went quiet, because writing at once slowed a first open by half on a viewer we have since removed. I timed it again on today's viewer, the old way against writing each slice as soon as it is decoded, one at a time, taking turns and against the old way run twice to see the noise. On a simulated mobile link and on the machine itself, the first picture and the time to fill did not change beyond that noise, though on the machine itself the exact series filled about 33 ms (6 %) slower fairly consistently, inside the agreed margin. What writing at once buys: the memory parked waiting to be written falls from the whole fill (7 to 32 MB here, up to 107 MB) to one or a few slices, and a reader who closes the tab halfway through a download keeps the slices already shown instead of losing them all. So the rule says adopt; the review checks it, and a phone run (a one-command script in the doc) would confirm it where decoding is slower.
