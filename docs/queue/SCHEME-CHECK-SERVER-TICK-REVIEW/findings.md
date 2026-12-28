# SCHEME-CHECK-SERVER-TICK-REVIEW: findings (2026-12-28)

Reviewed blind: `claude/iphone-scheme-check-stall` at `0f0ac5afe7` (PR 1084, draft, into `claude/iphone-named-buffer-link`),
run 52218094606 at `f34edd7573`, against the brief and `docs/app/evidence/scheme-check-stops-short.md` §The server's own
tickers. Fixtures as the work's: `dbts_a1`, iOS 27.2 simulator, one `xcode-27` runner (3 cores), the loopback relay, one
run of 9 visits; behaviour only, no iPhone's time. Scripts beside this file, run with `python3 -I <script> <run>/host
lab/viewer-shell/ios`.

## What holds

* **The addendum came first (*measured*).** The branch's push log (`repos/.../activity`): `2b001fe80b..798e1efbe3` pushed
  03:36:10 UTC alone, `798e1efbe3..f34edd7573` 03:36:26, run 52218094606 created 03:36:28 on `f34edd7573`. The protocol
  section is unchanged since (no line removed `798e1efbe3..0f0ac5afe7`); `tick_windows.py`, `ticks.rs` and the workflow
  unchanged since `f34edd7573`. The reading's script came with the run's push, not before it: fixed before any row existed.
* **Every number recomputed (*derived*, `recheck.py`, its own gap search and interval union, not `stalled`).** The seven
  windows' longest gaps (3137, 3821, 1180, 453, 6133, 4932, 3374 ms) and both tickers' shares (thread 37, 73, 54, 78, 43,
  97, 45 %; task 92, 100, 70, 79, 92, 98, 85 %) as the page; thread 3 100 wakes in 798 s, median 152.3 ms, p90 322.5,
  under 5 ms 0.65 %, past due 76.7 %; task 7 089, median 19.2, under 5 ms 31.6 %, past due 55.3 %; 250 3 s spans outside
  the windows, medians 75.7 % and 53.9 %; the task's 10 296.9 ms at 1798430231.699, the thread's 6 057.9 ms. `rows.jsonl`'s
  `probe_stall_s` 0.48 to 5.29; `progress.txt` 7 slow sessions at visit 9, none short.
* **The reading moves with its input (`mut.py`).** Thread always on time: runtime 6 of 6; both on time: sampler 6 of 6; task
  on time: unsettled as before (the thread's 37–45 % sits between the rule's 20 and 50 %). The pre-run checks redone on
  run 52212068537 with the probe's log standing in: runner 11, runtime 11, sampler 11, as the page.
* **Built only with `telemetry` (*measured*).** `ticks::start` is called under `#[cfg(feature = "telemetry")]` and lives in
  the optional `server-telemetry`; a default `series-server` build has no `WTPACS_TICKS_PATH` string and no
  `server-telemetry` in its tree; the `telemetry` build has it.
* **Tests.** `cargo test` in `server/` passes with and without `telemetry` (193 and 199 in the main suite, 4 ignored); the
  ticker test fails on the task's lines dropped, the task renamed, the thread's period tripled. Comment budget ok. The
  branch merges clean onto `claude/iphone-named-buffer-link`; `docs/lines/app.md` 12 287 of 12 288 bytes. The whole gate
  not run here (no wasm-pack); CI's gate does not run on a PR into that branch.

## B1 (blocker): the reading counts the thread's time outside its sleep as on time

`tick_windows.py` takes a wake's past due as [due, wake] only. The thread sets `due` after writing its own line and every
task line queued since its last wake, so the time from one wake to the next sleep is invisible to the reading: a thread
blocked or held there reads as on time. In the log (*derived*, `unaccounted.py`: wake gap less 50 ms less the lateness)
that time is a median 0.2 ms but 61 times over 100 ms, up to 2 248 ms, and **1 840, 2 249 and 1 540 ms of the three
unsettled gaps** (paths 0, 13, 16), 638, 104 and 0 ms of the runner ones. Counting [previous wake, due − 50 ms] with
[due, wake], the thread is past due or outside its sleep **95, 90, 87, 97, 99, 93 %** of the six late gaps against 81 %
of the run (path 12, on time, 78 %). By the pre-registered thresholds on that share every late window is runner-shaped
(not a pre-registered reading). So the page's derived claim that in three windows "the server's runtime was late while a
thread of the same process was held no more than usual", and the verdict's "points to the runtime, provisionally", do not
hold; the prediction (runner, the thread over 80 % in every late gap) holds on this share.

Not shown (*derived*, `inside.py`): in seven of the eight longest such spans the task woke inside them (up to 1.4 s late),
so the process was not frozen whole there: the thread was itself blocked, most likely in its own `write` (*theory*; a
stalled write would also stall `append_row` on a runtime worker and so the task and the sampler together). The run cannot
tell a write stall from the runner descheduling one thread; the time of each write decides it.

**Fix row:** SCHEME-CHECK-SERVER-TICK-FIX (appended): the reading counts the thread's time outside its sleep, the page's
results corrected in place (§Docs of `CLAUDE.md`, the retraction kept), the next row's premise named. A note under
SCHEME-CHECK-RUNTIME-BUSY's brief carries the instrument change (the reference's own write timed or moved off it).

## Minors

* **m1:** the ticker test passes with the lateness always 0 and with the thread's `due` taken after its sleep: nothing checks
  that a late wake logs its lateness. For SCHEME-CHECK-RUNTIME-BUSY, which changes `ticks.rs`.
