state: done
started: 2026-12-23 19:59 UTC
heartbeat: 2026-12-23 20:23 UTC
by: S8Km3mWk
outputs: claude/one-downloader-trial 914ea66f1 (fix e13999f2f, page 7a31593f0), PR 771 updated

## Resume

2026-12-23 20:20 UTC: 2026-12-23 20:20 UTC: (earlier Resume times were mistyped; the heartbeats are right) page §J1 traced pre-registered 7a31593f0; count tree /home/user/count-tree (7a31593f0 + log.patch); rounds 0-11 pushed: DEEP18 J1 E-PR -133 [-189,-85] pass; LTE -49 [-105,+5] wide → rounds 12-23 LTE running. Next: results into the page, line doc, PR 771 updated, done.
2026-12-23 20:14 UTC: 2026-12-23 21:45 UTC: fix e13999f2f pushed (exact band under 0, fill under it, Media::rank; 2 tests, 3 mutants killed, server suites green both feature sets). Next: the page's §J1 traced with the rerun's protocol pushed, then E vs PR DEEP18 and LTE XJ counted (rows lab/one-bundle/rows/j1-1223.jsonl).
2026-12-23 20:10 UTC: 2026-12-23 21:15 UTC: trace pushed (lab/one-bundle/rows/trace-1223.jsonl): under E, J1's frame 48 opens at +25 ms but its first byte reaches the page only after the exact frame's last (both ~+1007 ms): wtransport writes each stream's header at quinn's default priority 0 before set_priority, so the stream waits at 0 under the exact band (i32::MAX/2). Build's. Next: fix (exact band under 0, fill under it, lab key), tests mutated, m1; then the counted rerun.
2026-12-23 20:03 UTC: 2026-12-23 20:35 UTC: trace tree /home/user/trace-tree (2f051f131 + log.patch + trace stamps: client head/lastByte/decode per frame, server stream acked); server building, demo-series coding. Next: E and PR DEEP18 XJ, 6 visits each, uncounted.
2026-12-23 20:00 UTC: 2026-12-23 20:10 UTC: claimed; setup (fetch dbts_b1, ingest tools, demo-series, one bundle) running. Next: trace E and PR DEEP18 XJ, 6 visits each, with client and server stamps.
2026-12-23 19:59 UTC: claimed. Next: the brief.

## Result

E lost J1 to its build, not to one connection; fixed, E's J1 beats PR on DEEP18 and LTE (passes).
* Trace (measured, not counted; `lab/one-bundle/rows/trace-1223.jsonl`, `trace.patch`; DEEP18 XJ, E and PR, 6 visits each): in all six E visits J1's streams open at +25 ms but frame 48's first byte reaches the page within 2 ms after the exact frame's last (+988 to +1 126 ms). The wait is the server's send order.
* Cause (read: wtransport's `OpeningUniStream`, quinn-proto 0.11.19 `write_stream_frames`): a stream's header is queued at quinn's default priority 0 before `set_priority`, and quinn reads the new rank only when it requeues the stream. E's exact band sat above 0, so a view ask waited for the whole exact frame. The release and PR are not affected.
* Fix `e13999f2f` (lab key only): the exact band under 0, the fill under it, the rank chosen in `Media::rank`. Two tests; three mutants killed. This also closes the review's m1. Server suites pass with and without `lab-levers`.
* Rerun (pre-registered `7a31593f0`, rows `j1-1223.jsonl`, by U:§5's rule): J1 E−PR DEEP18 −133 ms [−189, −85] (n 11, margin 86), LTE −67 [−106, −29] (n 24, margin 49): pass. PR's J1 is where the trial had it.
* Page corrected in place (§J1 traced, verdict, For the owner); design.md line and transport line doc moved. The scratch merge onto `claude/one-connection-trial` conflicts only on that line doc: 12 287 B with this side taken. PR 771 updated.
* Fixtures: one 4-vCPU container, headless Chromium, software decode, the link relay, `dbts_b1`. Times are a mechanism's, never a reader's wait. Not rerun at the fix: the press, first picture, bytes (theory: unchanged), LOSS, CLEAN. Gate: stops at prerequisites here (no WASM client build); the steps run here pass.
* PR-STOP-ON-LEAVE-TRIAL was appended because E failed J1. On DEEP18 and LTE that reason no longer holds.
For the owner: the single-connection design lost only because of a flaw in how the trial was built. The server queued each image's first few bytes below the lossless image, so a jump's images could not start until the lossless one had gone. Fixed, the jump came faster than with today's pause on both links the rule decides. One downloader now passes there. Owner decision: adopt one downloader, or first rerun the other readings and the two undecided links on the fixed build.
