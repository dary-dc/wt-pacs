# IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-REVIEW: findings

Blind (the fix row's `by:` is yVmajEii, its review's bEzXuQmE, the cause row's x5iwTYyT; this session wrote none). Read:
draft PR 1084, `claude/iphone-scheme-check-stall` at `d88c05ddec` against the reviewed `94f45a5ed` (five commits);
`docs/app/evidence/scheme-check-stops-short.md`; the committed rows of runs 52192452484 and 52200230052; run
52195231955's artifact `scheme-check-stall-ios27` (18011947406, fetched; not in the repository); `server/src/transport/link.rs`,
`server/src/main.rs`, `lab/loopback-relay/src/main.rs`. *Measured* means read from those rows; *derived*, computed from them.

## What holds

* **B1's ratios.** Each path session's last `sent_bytes`, summed by the visit whose page load precedes the session's
  start (`unix_ms - t_ms`), over the row's `schemeBytes` (*derived*, run 52192452484): 70.27/67.81 **1.036×**, 48.53/42.60
  **1.139×**, 56.68/47.47 **1.194×**. The page's 1.04×, 1.14×, 1.19× hold.
* **m1 to m3 closed.** The doubled wait is named with `watch`'s `quietMs`; `scripts/check_links.py` reports 3 unresolved,
  the base's three; the window reads 0.006 to 2.67 MB.
* **The protocol before the run.** `e8d1e4ba84` (outcomes W/S/R/E, P3) pushed 01:05:10 UTC; `77805160f4` (only the log's
  file name, `server.log` to `server.out`, and the job keeping it) pushed 01:10:14; `524dc72cff` 01:10:17; run 52200230052
  created 01:10:19 at `524dc72cff` (GitHub's push activity for the branch). No outcome or threshold moved after `e8d1e4ba84`.
* **The stamps work.** `series_server::transport::link=debug` beats `series_server=info` (`main.rs` adds the directive to
  `RUST_LOG`'s; the more specific target wins): `host/server.out` holds 1 258 `ask written`. The relay's `head of frame`
  reads the index from the head it already read; `cargo test` in `lab/loopback-relay` passes (1 test).
* **Counts.** 24 rows, each `frames` 56 of 56 in 30 to 79 s; `ps` sums 100.0 to 306.3 %, median 225.45 %, 282 samples.
  Frames passed to the page twice per visit (relay.log, by the visit each relay session belongs to): 1 to 12, median 8. The
  server sent 72.32 to 84.91 MB a visit, **1.07× to 1.25×** the series' 67.81 MB.
* **Run 52195231955** (uncounted, page unstamped): visit 7 ended at 300 s with 55 of 56; slow path sessions in visits 3, 7
  and 11. The page's lines on it hold.
* **Nothing else changed.** `client/` and `server/` identical to `94f45a5ed`; `lab/` gains the relay's stamp only; the
  workflow its directive and `out/host/*.out`. Comment budget ok; `docs/lines/app.md` 12 286 bytes.

## Blocker

**B1. The run's one stall is unread, and the page says there was none.** The page: "No slow session to read. The 25 path
sessions that carried frames ran at 1.5 to 3.8 MB/s … The server's path samples came a median 259 to 336 ms apart". Visit
9 holds what the protocol asked to read (*measured*, `host/relay.log`, `host/path.jsonl`, `host/server.out`):

* relay session 9 (path session 8) passed its last frame to the page at 1798421416.348 and the page closed it at 419.403,
  **3.05 s silent with no frame delivered in that time**; the page redialled (relay sessions 10, 11; two "opening ask none")
  and the visit ended whole. So the stall rule fired once in the 24, with the server's write times kept;
* the page asked frames 6, 7, 8, 9 at 416.130 and 17, 15 by 416.473. The relay had passed **frame 6 to the page at 415.780**,
  before the ask. `ask written frame=6` at 416.644 (**0.51 s** after the ask); no `ask written` for 7, 8, 9, 15 or 17
  before the close (3.3 s). The relay read frame 8's head (the fill's) at 416.349 and frame 6's again at 417.115;
* `sent_bytes` 11.28 to 12.14 MB from t=1.52 s to 4.62 s: **0.28 MB/s for 3.1 s** (the session's whole-span 2.63 MB/s
  hides it), with cwnd 0.31 to 0.40 MB at RTT 46 to 250 ms (cwnd/RTT 1.2 to 6.8 MB/s), 0 lost, 0 congestion events;
  the server's samples **1.13 s, 0.59 s, 1.38 s apart** (median 525 ms over the session, outside the page's 259 to 336 ms);
  the runner's two `ps` samples in those 9 s 179.4 and 194.6 %.

Against the page's table this is outcome **S** at its edge (writes begun 0.51 s after the ask, the 0.5 s bound; bytes under
0.3 MB/s while cwnd/RTT is over 1 MB/s), with P3's signature (late samples), **n = 1**: not a verdict, but not "no slow
session". *Theory, not read:* the frame being rewritten was one the page already had; the server ranks every ask above
every fill (`link.rs` `Media`), so the duplicate's 1.2 MB went ahead of the fill's frame 8, which the page was waiting on,
under the relay's whole-frame hold. If so, the frames sent twice and the slow bytes meet here, and FILL-FRAMES-SENT-TWICE-CAUSE
and SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES each read it. The verdict "24 visits brought no slow session to read" and the
sample-gap range are to be corrected in place, visit 9 read per the protocol, the outcome given with its n.

## Minors

* m1. Run 52195231955 is quoted with no raw rows in the repository; its artifact expires. Commit it beside the other two
  (`runs/52195231955-01ec13a03-ios27/`). Its rows show the duplicates too: `schemeBytes` above 67.81 MB in 22 of 24 visits
  (69.07 to 84.22 MB), so they predate this run's stamps; a fact for FILL-FRAMES-SENT-TWICE-CAUSE.
* m2. "Sent for each byte the page kept" divides by `schemeBytes`, which counts a frame passed twice twice: in 52200230052 it
  is 68.87 to 82.96 MB a visit, so sent over kept reads 1.02× to 1.05× while sent over the series reads 1.07× to 1.25×. Name
  the denominator where the ratios are quoted; by the owner's rule (bytes sent for each byte needed) the series is it.

## Fix rows

IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE-FIX-2 and its review, appended to `docs/queue-measure-2026-12-22.md`. A dated note on
SCHEME-CHECK-SLOW-BYTES-WRITE-TIMES's brief points it at visit 9 (its "no slow session" premise is this finding's).
