state: done
started: 2026-12-28 06:16 UTC
heartbeat: 2026-12-28 06:31 UTC
by: MDqUe5Hf
outputs: claude/fill-frames-sent-twice, 07a29782eb, PR 1090

## Resume

2026-12-28 06:26 UTC: 029e9c79e6 pushed; counts green (alone 50/50 six at a time, four an_ask 20/20 alone and 20/20 six at a time); mutants caught (7116106679 10/10, no arrival mark 10/10, 'carried 2 times'); next: baseline f5b937970b 48x, telemetry suite, line doc, PR into claude/iphone-scheme-check-stall
2026-12-28 06:20 UTC: (b) committed 029e9c79e6 on claude/fill-frames-sent-twice; next: repeat counts (test alone 50x six at a time; four an_ask 20x), then mutants at 7116106679 and no arrival mark
2026-12-28 06:17 UTC: claimed; on claude/fill-frames-sent-twice f5b937970b: (a) cannot help (serve reads frame 2 between frame 1's write and frame 2's, the same race); doing (b): a test-only begin note in link.rs send_frame, the test's ask after frame 1's begin. Next: cargo test -p series-server an_ask, 50x six at a time
2026-12-28 06:16 UTC: claimed. Next: the brief.

## Result

Done. `claude/fill-frames-sent-twice` `029e9c79e6` (test) and `07a29782eb` (transport line), PR 1090 (draft, into `claude/iphone-scheme-check-stall`); product code unchanged.
(a) not taken (*read*): `serve` reads a frame before writing it, so a two-frame window only moves the race to frame 2's read.
(b) taken: a test-only `Begun(frame)` note when `send_frame` starts a write, beside `Written(frame, ask)`; the arrival test sends its ask after `Begun(1)`, when the one-frame window holds the loop in frame 1's write. The precondition assertion is kept; the test's name and claim are unchanged, so the page and WIRE.md were not touched.
*Measured* here (4 cores, debug, loopback; the load is copies of the test): before, the test alone failed its precondition 3 of 48 runs six at a time and 2 of 96 twelve at a time. After: 50 of 50 and 96 of 96 passed; the four `an_ask` tests passed 20 of 20, one at a time and six at a time.
Mutants still caught: `7116106679`'s server failed 10 of 10 and the tip with no arrival mark failed 10 of 10 ("frame 0 carried 2 times").
`cargo test -p series-server`: 196 passed; with `telemetry`: 202 passed. Both pass again on a scratch merge onto the target (no conflict). Comment budget ok; line docs within size. The gate stops at its prerequisites here (no WASM build), so it did not run whole, and CI was not read. Rows and log: `docs/queue/FILL-FRAMES-ARRIVAL-TEST-HELD/`.
For the owner: the server was right all along. The test sometimes sent its question too early, so a busy machine could fail it at random. The test now waits for a signal that the server is stuck mid-send before it asks. It passed every run under load, and it still fails on the old, broken server code.
