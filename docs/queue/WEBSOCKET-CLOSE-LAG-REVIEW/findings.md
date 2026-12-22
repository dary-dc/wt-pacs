# WEBSOCKET-CLOSE-LAG-REVIEW: findings

Blind review of `claude/websocket-close-lag` at `3bc8ca7a9` (draft PR 641 into `claude/release-v0`), 2026-12-22, by a
session that wrote none of it. **No blocker. Ready to merge: `claude/websocket-close-lag`, `3bc8ca7a9`.**

## Checked

* **Page before rows.** The protocol and P1–P3 are in `9e7e65b52` (16:43:32 UTC); the 48 rows land in `84cf27300`
  (16:46:28). The protocol section is unchanged after the rows; later edits are the test's paragraph (corrected in
  place, the first form kept and labelled) and the Result.
* **Arms.** The fix arm was built at `4260d5b27`; every server change after it is in `mod tests` (`server.rs`, 6 lines),
  so the counted binary is the branch's product code.
* **Counts recomputed from `rows.jsonl`** (derived, this review): 48 rows, 6 per cell, each round 8 units in a varying
  order. `frames_read_after_close` medians, parent → fix: s164k warm 10.5 → 3, s164k miss 16.5 → 3, s2500k warm 1 → 1,
  s2500k miss 0.5 → 1; worst 45 → 6. `frames_sent` medians 51/51, 52.5/54.5, 6/6, 6/6 (P3 holds, at its bound of 2).
  All equal the page's table.
* **The cause's trace reread** from `session-2-server.trace`: the reader thread's `epoll_wait` returns at .782270, the
  Close's 30 bytes are read at .794136 (13.14 ms after `close()`), on the writer's thread 3924, after 101 `writev` and
  25 `preadv2` on that thread in between. That fits the page's reading (the reader woken, then not run while the writer
  writes). The fix sessions' split (Close read 0.15–0.53 ms after its write) recomputed from `split.txt`'s lines.
* **The test rerun and mutated again** (release build, this container): passes 5 of 5 on the branch. Killed, 3 runs
  each: the yield removed (41 of 120 frames after the Close, = the parent's behaviour), a yield every other frame (3),
  `yield_now` replaced by `consume_budget` (42). The whole server suite green twice on the branch.
* **Nothing outside the brief changed**: `websocket.rs` (the yield, a one-line comment), the test and its helper,
  `lab/waste-disk/trace-close.mjs`, the evidence page with its rows and scripts, `WIRE.md`, `transport/design.md`'s
  one rule, the line doc. Comment budget ok. Merges with `claude/release-v0`'s tip `524e57ed0` without conflict.
* **Simpler form looked for**: one `yield_now` after each frame's flush is the smallest change that gives the reader a
  turn; reading the socket from the writer would be more code for the same counts. None simpler found.

## Minor (none blocks)

* **m1.** The kept test runs on one thread; the product runs a multi-thread runtime. The two-worker form failed inside
  the loaded suite (42 in 2 of 4), so the test guards the single-thread order and the counts cover an idle host only.
  The page says so; a loaded server is unmeasured.
* **m2.** The page's outcome table bound "P1 refuted" to a further fix row. The work traced the remaining 2–3 frames
  to before the Close leaves the client and appended none. The trace supports that, and the file's rule allows saying
  why nothing is to be done; the prediction (≤ 2) was set without the client's own millisecond.
* **m3.** Only session 2's raw server trace is committed; the other sessions' `traced.txt` and `split.txt` lines
  cannot be recomputed from the repository.
* **n1.** No CI ran on the branch (no workflow triggers on it); the author's `gate.sh --quick` stopped at missing
  prerequisites, and so would this container's. Server tests and the comment budget were run here.

Fixtures and limits (the work's and this review's): synthetic s164k and s2500k series, one 4-vCPU cloud container,
loopback, one session at a time, node's WebSocket client; counts, not times.
