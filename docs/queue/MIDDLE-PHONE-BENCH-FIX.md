state: done
started: 2026-12-06 12:41 UTC
heartbeat: 2026-12-06 12:51 UTC
by: 4nvtBv91
outputs: claude/middle-phone-bench db85e8bad (PR 489, draft, its body §Fix); docs/queue/MIDDLE-PHONE-BENCH-FIX/split-common-window.txt; nothing merged
## Resume
Done 2026-12-06 12:51 UTC. Nothing to resume; MIDDLE-PHONE-BENCH-FIX-REVIEW is due (blind, by a session that is not 4nvtBv91).
Claimed 2026-12-06 12:41 UTC. Next: check out claude/middle-phone-bench (3347c14a5), read PR 489's §Review (B1, S1, S2, S3, m1, m2), fix in lab/ static-bench-plan.mjs and the page, tests and mutants, re-derive the split reading from docs/queue/MIDDLE-PHONE-BENCH/dbts_b1-cloud.json, round_headless.sh --static.

Progress 2026-12-06 12:43 UTC: ee0b8c825 pushed: B1 (static-bench-plan.mjs effectiveMs over the common window), S1 (better needs both rates to hold), S2 (save live from the first row), S3 (WARMUP: each codec once at 1 decoder before the clock, rows in result.warmup), m2 (copies before the clocks); tests green, 5 mutants killed. Next: ingest/tools.sh into /home/user/ingest-build (running, background; a resume re-runs `BUILD=/home/user/ingest-build ingest/tools.sh`), then `BUILD=/home/user/ingest-build lab/devices/round_headless.sh --static`; re-derive split from docs/queue/MIDDLE-PHONE-BENCH/dbts_b1-cloud.json; m1 (platformVersion added to round-2.md and README lists); PR 489 body.
Progress 2026-12-06 12:44 UTC: 8cc7b623d (m1: the OS version on round-2.md's and the README's recorded lists; README's reading rewritten), 5a96d4ec7 (comment budget ok). Split re-derived (split-common-window.txt): split-2's view 9.2/9.2/9.1 fps common window against 10.9/10.9/11.3 own span, verdicts unchanged (partial at 1 and 2, both runs). Next: tools build (background, /home/user/ingest-build), then round_headless.sh --static, then PR 489 body and finish.
Progress 2026-12-06 12:45 UTC: db85e8bad (docs/lines/client.md entry). ingest/tools.sh needed meson (pip install meson); building again with cargo in the background. Next: `BUILD=/home/user/ingest-build lab/devices/round_headless.sh --static`, PR 489 body, finish.

## Result

* **B1 closed** (`static-bench-plan.mjs` `effectiveMs`): a split arm read over the window both sets decode in, the later `t0` to the earlier set's last `end`; test with sets that start and end apart; 4 mutants killed.
* **S1 closed**: *better* only when the view's and HTJ2K's rates each hold within 10 %; mutant killed. **S2**: save live from the first row (read, not tested). **S3**: `WARMUP`, each codec once at one decoder before the clock, kept out of the rows; the dry run's new claim, mutant killed. **m1**: the OS version added to the recorded lists. **m2**: copies before the clocks.
* *Derived* from the PR's and the review's rows: split-2's view together 9.2 / 9.2 / 9.1 and 9.2 / 7.8 / 7.8 fps (own span 10.9 / 10.9 / 11.3 and 11.1 / 9.5 / 9.6); every verdict still *partial*. `split-common-window.txt`.
* `round_headless.sh --static` green (9 claims), every `lab/devices` test green, comment budget ok. Not run: the docker decoders' rebuild, the whole gate, the real fixtures again (so S3's warm-up is checked for its place, not its size: *not measured*).
* Fixtures and limits: the synthetic 10-bit pair (64 × 48, 20 frames); the earlier `dbts_b1` rows from headless Chromium 158 on a 4-core host (saturated at 4, a split runs 4-5 decoders): method only, no phone number.

**For the owner.** The page for a rented mid-priced phone timed the "preview and lossless together" case wrongly: the side that finished second ran alone at the end and looked faster than it was together. Both sides are now counted only while both run; on our cloud machine the preview's together speed drops from about 11 to about 9 frames a second, and the conclusion (*partial*) holds. A result is now called "better" only if both sides keep their speed, the page warms up before timing, and results can be saved mid-run. No owner decision needed.
