# EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW: findings

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read 2026-12-23: the diff
`d9e6158a4..b3c5bd4cd` on `claude/one-connection-trial` (PR 747, draft, into `claude/exact-pauses-fill`) against
`docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md`, the code at `b3c5bd4cd`, quinn-proto 0.11.19's source (the
crate `Cargo.lock` pins) and `lab/exact-race/rows/one-connection-1223.jsonl`. Nothing built or run; every figure below is
**derived** from those rows or **theory**, labelled. Fixtures as the page's: `dbts_b1` (16 view frames, 7 378 024 B; the
exact frame 2 113 277 B), one container, the link relay, headless Chromium; not a phone. Not merged (the brief).

## What changed, and only that

Three files: the page's §Under the new goal (§1 two rows and the build list, §2 the serial send's two terms and the window
premise, the lever row, §3's J1 row and a paragraph, §4's E and predictions with *The premise*, §5's build list, readings, a
pilot and LTE's cap, a §The review list), `docs/client/design.md`'s E line (four words), `docs/lines/transport.md` one line.
Nothing outside the findings' asks.

## B1: closed, as option (a)

* §1 *the send* names the part (an ask's write moved into the per-frame task that `link.rs:141-148` already spawns), its
  size (about 6 lines, theory) and its test for the build row (a loopback quinn pair, a send window under a frame, a second
  ask's bytes arriving before the first ask's write returns; fails with the write awaited): a test that can be mutated.
* §2's two terms recompute: one fill frame 7 378 024 ÷ 16 = 461 127 B; × 8 over 90, 50, 20, 18 Mbit/s = **41.0, 73.8,
  184.5, 204.9 ms** (the page: 41, 74, 184, 205); the exact frame's term 188, 338, 845, 939 − 100 ms = **+0.09, +0.24,
  +0.75, +0.84 s**. Both over the press margins (33, 57-61, 126, 139-149 ms) at their bound, as §4 says.
* Quotes found verbatim: `write_limit` (quinn-proto 0.11.19 `connection/streams/state.rs:841-846`); `send_window:
  (8 * STREAM_RWND)`, `STREAM_RWND` = 12 500 000 ÷ 1000 × 100 = 1 250 000, so **10 000 000 B** (`config/transport.rs:366-379`);
  "Only report blocking on the peer's limit, not on our own send window" (`connection/streams/mod.rs:263`).
* The window premise from rows: `aheadBytes` is the fill's bytes whose send began before the session took the first ask
  (`lab/ranked-deep-cause/session.mjs:16`, logged at the top of `send_frame`, `log.patch:9`). C's nearby rows: 7 378 024 to
  9 696 405 B, 16 to 21 frames: as the page says. Its arithmetic (9.70 − 0.46 − 1.66 = 7.58; − 1.52 = 7.72; 10 − 7.72 − 2.11
  = 0.17; 7.38 − 0.46 − 1.52 = 5.40) recomputes. "The press 1 s after frame 0 shown" is the cell (§Cells).
* §3's J1 row, §4's prediction, the premise's fallback and §5's readings (arrival, stream opened, write returned, writes over
  1 ms, `cwnd`, `rtt_us`, `data_blocked`) are as the findings asked in (a) to (d).

## M1: closed as the findings ask

The keep rates are the rows' (LTE X: PR 4 of 12, C 3 of 12); 8 ÷ (3/12 × 4/12) = **96 rounds**; × 6 visits (3 arms, X and XJ)
= 576 visits, about 55-56 min at the run's 5.7-5.8 s a visit (derived). The pilot also looks for the voids' cause. Written
before any counted visit; a cap over 96 names LTE not decided first.

## m1, m2 (of the review): closed as worded

m1: §1's cache row and *the memory cache* row name the halved room and a one-line alternative (`cache.js:5`: 256 MiB "one
series", checked). m2: §5 says the trial waits on this review.

## Minors (none blocks; for EXACT-ONE-DOWNLOADER-TRIAL's page, before the count)

* **m1: the window premise's worst case is mislabelled, its conclusion holds more simply.** The 9.70 MB row is an LTE X
  void row, not DEEP18 (DEEP18's largest is 8 768 780 B); the goodputs 6.5, 3.5, 1.66, 1.52 MB/s are not this trial's PR X
  medians (354, 568, 1 259, 1 486 ms: 5.97, 3.72, 1.68, 1.42 MB/s), and at 1.42 the composed margin is 0.07 MB, not 0.17.
  quinn's `buffered_data` is "Total quantity of outgoing data retained in send buffers, including acknowledged data"
  (`state.rs:124`: acknowledged bytes past a gap stay counted on LOSS), not "written and not yet acknowledged". None moves
  the verdict: C's rows above 7.38 MB are frames asked again, which E does not do (`fill_resumes`), so under E at most the
  series' 7 378 024 B is written before the exact ask, under 10 000 000 − 2 113 277 = 7 886 723 B **with nothing
  acknowledged** (derived; 0.51 MB room). State it so; the pilot's reading stays.
* **m2: "8 pairs expected" reads LTE about half the time.** At 96 rounds and a kept pair 1 in 12, P(fewer than 8 pairs) =
  **0.45** (binomial, derived, voids independent); 144 rounds give 0.08. Set the cap from a stated chance (for example 90 %),
  or say before the count that LTE is undecided about half the time at 96.
* n1: the `data_blocked` quote sits in quinn-proto's `write_source`, not `write`; `write_frame` is at `link.rs:136`, not 135.
* n2: `open_uni().await` stays in the session's loop (`link.rs:132`), so the peer's stream limit can still hold the next
  ask's stream; not binding at 16-28 streams a session (theory), Chromium's limit not read. A reading for the pilot.
* The line doc: `docs/lines/transport.md` is 12 286 of 12 288 bytes on the tree merged onto `claude/exact-pauses-fill`
  (clean merge, step green, run here): two bytes spare.

ready to run: EXACT-ONE-DOWNLOADER-TRIAL, at `claude/one-connection-trial` `b3c5bd4cd`, with m1 and m2 applied in its page
before the count. Not merged (the brief).
