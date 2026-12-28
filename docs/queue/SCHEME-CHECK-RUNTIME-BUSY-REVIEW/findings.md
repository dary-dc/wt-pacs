# SCHEME-CHECK-RUNTIME-BUSY-REVIEW: findings (2026-12-28, session WxrpjcU1, blind)

Reviewed: `claude/iphone-scheme-check-stall` at `21e8f00af6` (PR 1084, draft, into `claude/iphone-named-buffer-link`),
the row's commits 40c5f73fcf to 21e8f00af6; `docs/app/evidence/scheme-check-stops-short.md` §The runtime's busy time.
Recount: [`recount.py`](recount.py), written for this review (not `busy_windows.py`), on the committed logs of the setup
run 52228379303 and the counted run 52233365271.

**Verdict: no blocker. Ready to merge: claude/iphone-scheme-check-stall, 21e8f00af6.**

## Checks (each a pass)

* **Order (measured, GitHub's activity API for the branch).** Protocol 40c5f73fcf pushed 04:59:03, the setup code
  50517b66eb 04:59:17 (its run 52228089939 cancelled), bd8c3db96f 05:01:33 → setup run 52228379303. Fallback 312601201e
  (docs only) pushed 05:40:01, its code 622aea94f0 05:40:10 → counted run 52233365271. Each protocol before its run's code.
* **The reference's background first (recomputed).** Setup: reference 2 039 wakes, median 163.3 ms late, on time 0.5 %,
  not asleep 81.2 %; thread 164.5 ms, 0.6 %, 81.7 %; task 31.3 ms, 25.9 %, 60.1 %; `qos` 0. Counted: 10 973 stalls,
  median 13.7 ms, p90 162, max 2 909 ms, 5 284 of 10–15 ms, covering 96.8 % of the busy reads' span (their sum 616.1 s
  of 636.1 s, so they do not overlap). Page's figures hold (its "1 %" on time is 0.5 % rounded).
* **Each late window (recomputed against `path.jsonl`'s gaps).** Paths 2, 3, 4, 5, 7, 9: reference stalled 100 % in
  each; thread 91–98 %, task 81–91 % not asleep; `append_row` 269 rows, median 0.8 ms, 27 at ≥100 ms, p99 782, max
  1 050 ms; workers busy 10.0, 9.2, 9.6 % of the run. As the page says.
* **The change under `telemetry` only.** The row touches `server/` only in `server/telemetry/src/{ticks,path}.rs`;
  `main.rs`'s `ticks::start()` is behind `#[cfg(feature = "telemetry")]` (an earlier row); `cargo build -p
  series-server` without the feature builds. `cargo test -p server-telemetry ticks`: 3 pass.
* **Mutants redone.** Stall never logged, busy reads dropped, `note` dropped, lateness 0: each fails a ticks test.
* **The reading mutated.** Reference always on time (no stall lines) in `busy_windows.py`: the run moves from
  "decides nothing" to **runtime** (long write 2, neither named 4); in `recount.py`, per window runner 6/6 → runtime 6/6.
* Merges clean onto `claude/iphone-named-buffer-link` (`git merge-tree`). Stop at visit 3 with 6 slow sessions, as the
  stop rule (six slow or 24 visits) gives; VISITS is 24 on the counted run.

## Major (none blocks)

* **M1. The yielding reference lost to its build, now sourced, not theory.** Apple's libpthread `sched_yield`, verbatim:
  `if (os_likely(pthread_yield_to_zero)) {` / `swtch_pri(0);`. XNU `osfmk/kern/syscall_subr.c` `swtch_pri`, verbatim:
  `if (!SCHED(thread_should_yield)(myprocessor, current_thread())) {` … `thread_depress_abstime(thread_depress_time);`;
  `osfmk/kern/sched_prim.c`: `thread_depress_time = 1 * std_quantum;`, `std_quantum_us = (1000 * 1000) /
  default_preemption_rate;`, `#define DEFAULT_PREEMPTION_RATE 100`. So (source, read 2026-12-28 from the
  apple-oss-distributions `main` branches): each yield while anything else is runnable depresses the reference's
  priority for 10 ms, whatever its QoS: it measures the yield, not a hold. Corroborated (measured): `series-server`
  appears in `cpu.log`'s list in 9 of 117 samples, mean 15 % when listed, not the ~100 % a running spinner costs.
  The page's "(*theory*, not shown)" can carry these sources. **The next reference the page names skips the simplest
  one:** the same thread spinning on the clock *without* `yield_now` (it stalls only when preempted), before
  `THREAD_TIME_CONSTRAINT_POLICY`. Recommended for the coordinator as the next row on this question (CLAUDE.md:
  "re-check each loser once for losing to its implementation").
* **M2. `busy_windows.py`'s `busiest_worker` spreads each busy read over a fixed 250 ms**, but the reads are taken by
  the reference: interval median 314 ms, 883 of 1 714 over 300 ms, max 2 911 ms (measured). Spread over the time since
  the previous read, path 4's busiest worker is 73 %, not 93 % (over the 80 % "busy worker" line by the code, under it
  by the time), path 5 70 % not 63 %. No verdict moves here (the run decides nothing; path 4 is a long write first),
  and with a usable reference the reads are ~250 ms apart; fix with the next reading that uses the tool.

## Minor

* m1. "busy 20 to 43 % in three of the six gaps with no write over 3 ms": four gaps have none over 3 ms (2, 5, 7, 9);
  path 5's busiest worker was 63 %. And path 3 holds a 300 ms write (≥ the 250 ms "long write" line), unstated.
* m2. The fallback's cost on 3 cores (brief: "named") is predicted, not reported; M1's `cpu.log` count gives it.
* m3. `ticks.rs`'s reference sets `last = now` with the `now` taken before the busy reads and the send, so that work
  is counted in the next stall (microseconds, theory; nothing moves).
* m4. No test that `append_row` notes its time: dropping `ticks::note` in `path.rs` passes all 36 telemetry tests
  (mutant run here). SCHEME-CHECK-SAMPLER-WRITE rewrites this call; its review should hold the test.

Fixtures: as the page, `dbts_a1`, iOS 27.2 simulator on one `xcode-27` runner (3 cores), the loopback relay; setup 2
visits, counted 3 visits; behaviour only, no iPhone's time. Not run here: the whole gate (no CI gate on a PR into
`claude/iphone-named-buffer-link`), the iOS job.
