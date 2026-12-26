# QUIET-CLIENT-AT-RESTART-REVIEW: findings (2026-12-26)

Blind review of QUIET-CLIENT-AT-RESTART's work, `b572631a6..23b6ad798` on `claude/under-page-whole-restart-unheard`
(draft PR 956, into `claude/under-page-whole-fix-2`). Not merged. No blocker.

## Checked

* **Page before run** (*read*). GitHub's branch activity: `484a3097a` (the protocol, docs only) pushed 11:17:38 UTC;
  `719339d7f` (the arm) pushed 11:18:06; CI 51940082385, the first counted run, created 11:18:08. The workflow ignores
  `docs/**`, so no run at `484a3097a`.
* **Rows** (*recomputed*). `restart()` of `23b6ad798`'s `verdict.py` over each run's `rows.jsonl` (51940082385,
  51941319830, 51943963515): every cell of the page's table reproduces (end after the new server, fill after it, ended
  by). Without the keep-alive: `restarted-gap` held 27.5 s after the new server in 2 of 6 rounds, both `timed out`, the
  other 4 `closed by peer` before it; `killed-gap` held 3 of 6, reset 1.42 and 1.99 s after it in 2, 0.14 s before the
  read start in 1. 5 of 12 held. With it: 6 of 6 ended at the close or 0.28-0.43 s after the new server (one 15 ms
  before the read start, inside the stated 0.3 s late read); fill whole at most 3.67 s after it.
* **Per-process logs** (*read*, `host/view.ended.out` of each run). Every SIGTERM'd old process logs its session
  closed, so the close was sent each time and lost by the client in 4 of 9. The four held rounds' restarted servers log
  no `sending stateless reset` before the redialled session; each reset time in the table matches its log against the
  `ready` line (1659, 129, 2249, 543, 571, 697, 201, 578 ms). With the keep-alive no restarted server logs `timed out`.
* **Mutant redone** (*measured*, this container, Linux loopback, `cargo test --release` in `client/native` at
  `23b6ad798`): `a_quiet_session_is_reset_by_a_server_restarted_after_a_gap` passes; with the
  `keep_alive_interval` line removed it fails 3 of 3 ("outlived the new server's start by 5.00 s"), the fix passing
  3 of 3, interleaved.
* **Cost to an open view named** on the page: 73 B per interval (38 B up, 35 B down, measured earlier on the page), the
  session kept open while the view is (where today it closes 30 s after the fill: the logs agree, no `timed out` with
  it), a radio wake each interval (theory), 5, 10 and 15 s priced (derived).
* **Nothing else changed**: `client/native/src/transport.rs` (one constant, one line, the test and its helper), the
  workflow's arms, `whole.sh`'s arm match, `verdict.py`'s `endedBy`, the evidence page and its raw rows, the transport
  design's rule and decision line, the native line doc. No server code.
* **Simpler form**: none found; quinn's own keep-alive is one constant. The helper `Killable` removes the first test's
  copy of the same code.

## Minors (for the gathering row)

* **m1** The owner's paragraph says "about 70 bytes a second each way"; the page's own price is 38 B up and 35 B down,
  73 B a second in all at 1 s.
* **m2** Run 1's committed `verdict.json` (`android-51940082385-719339d7f/`) holds `719339d7f`'s `endedBy` (`reset`
  or `close` by time against the new server), while the page says both runs' `endedBy` is read by `fa1216734`'s
  `verdict.py`: round 1 `restarted-gap` reads `reset` there though it `timed out`. The table is right; the file wants
  recomputing.
* **m3** The protocol registered a `closeHeard` field; the runs report `endedBy` (the client's own reason) instead,
  changed at `fa1216734` after run 1 started. It classifies the rounds the same way here; the page could say the
  registered field was replaced.
* **m4** The keep-alive is set in `connect()`, so every native session pings (the exact and window sessions too), not
  only a view's: the price is per open session. The code's pointer "§A restart with a gap" matches two headings
  (Protocol:, Results:), neither the newest.
* **M1** (*theory*, for the owner's interval decision; not a defect shown) Neither the page nor the code says whether
  an open view's session, now never idle, keeps pinging while the app is in the background; the lab shell only notes
  `onStop`. Nothing to fix on this branch (no product app lifecycle here); the row that settles the interval should name it.

ready to merge: claude/under-page-whole-restart-unheard, 23b6ad798
