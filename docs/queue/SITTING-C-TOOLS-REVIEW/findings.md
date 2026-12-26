# SITTING-C-TOOLS-REVIEW: findings (2026-12-26)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of draft PR 965, `claude/sitting-c-tools` at `9ffb88d6b`
into `claude/release-v0`, against `docs/queue/PHONE-SITTING-C.md` as corrected at `0d4f8a311` (and B14's paragraph,
`65e206f4f`). By a session that wrote neither the tools (rzU7WoHm) nor the page's fix (G3893L45). Nothing run on a phone
or the lab host. **Verdict: one blocker (B1); not ready to merge.** Fix rows appended: SITTING-C-TOOLS-FIX and its review.

## What was checked, and how

* **The reader's definitions, word for word** (`lab/phone/link_facts.py`): q* (`min(16_000, max(4_000, min_rtt_us / 8))`,
  the page's "clamped 4–16 ms" and `bounded_classify.rs`'s clamp); the upper bound (`may_skip`: not persistent,
  `lost_bytes` > 0, a min RTT, `rtt_latest_us − min_rtt_us < q*`); the estimate (`round_lost ≤ 0.02 × the start row's
  in_flight`, the negation of the candidate's `round_lost > round_in_flight × LOSS_THRESH`); the event's join ("the last
  row whose cumulative `lost` is under the running sum": `bisect_left(losts, total) − 1`); the round's end (`t_us −
  rtt_latest_us ≥ t_us(s)`, on B13 rows `t_us ≥ t_us(s) + srtt_us(s)`); the withheld estimate (last row's `lost` ≠ the
  events' sum); the falls (under 50 % of the previous 2 s median of queue-standing samples, depth, back to 80 %); the
  buffer (largest queue at an event that met q*, × the open's median rate); the quiet sample (`in_flight_at_send` ≤ 12 000);
  the wake (a row more than 100 ms after its connection's last); the 10 s windows; the outcomes of §What each result
  leads to; the voids. **All match the page**, except the void wording in m2 (the reader is the right one).
* **The trace fields against the wrapper's sources**, quinn-proto 0.11.19 and quinn 0.11.11 as this tree builds them
  (the patched sources under `target/debug/build/quinn{,-proto}/*/out/`; no patch touches `on_sent` or
  `drive_transmit`). `rtt_latest_us`: `on_packet_acked` calls `on_ack` per newly acked ack-eliciting packet in ascending
  packet number, `on_end_acks` follows the loop (`connection/mod.rs` 1503–1536), so the batch's last `on_ack` is its
  latest-sent packet: **correct**. The resync at `on_end_acks` (quinn's `in_flight.bytes` after the batch's acks) and the
  loss subtraction at `on_congestion_event` (called after `detect_lost_packets` has removed the lost packets, 1556,
  1810–1820): **correct**. `on_sent`'s bytes: **B1**.
* **Tests and mutants redone.** `cargo test -p server-telemetry`: 35 passed. `link_facts_test.py`, `viewer_cells_test.py`,
  `controllers_test.py`: OK. Rust mutants redone, each fails: losses not taken off; no resync; no wall clock; and
  "each call added whole", which fails both cc tests (it is B1's fix: the tests pin the wrong model). Python mutants redone,
  each fails: q* no ceiling (2), quiet at `≥` 12 000, round end strict, no hidden void, the join at `bisect_right`. Mine
  that **survive** (m1): the bound `<` for `≤`; the wake at `≥` 100 ms; the quarter rule `≥ 0.25`; no `min_rtt_us > 0`
  guard in `may_skip`.
* **B14's ids**: run 51902358764 (`sitting-c-server`, success, head `9ffb88d6b0d0…`); both artifacts downloaded;
  `SHA256SUMS` pass; each `manifest.json`'s `Config` is `blobs/sha256/<id>`, the blob hashes to its id and names its
  architecture: amd64 `5b7dd0dbffe1…`, arm64 `979606f84fcb…`, tarballs `a8f41dfc…`, `345af5fc…`, as the page records.
  Features `telemetry lab-levers lab-classify lab-frame-cache`, `image.yml`'s dev set. **Correct.** B1's fix changes
  `cc_trace.rs`, so B14 is rebuilt and its ids recorded again.
* **CI's gate, run 51902363518 at `9ffb88d6b`**: native, deploy, parts green; product red on
  `quic_and_the_websocket_present_one_certificate`, `Address already in use (os error 98)` at `server.rs:617` (the test's
  bind): this PR changes no `server/src`, and the test passes on the PR's tree here (m3). Lab: still in its first
  tool-install step at 06:21, an hour after it started (the runner's, not the code's). So CI is not green on the tip.
* **Nothing outside the brief changed**; comment budget ok; `check_links.py` shows the same 3 unresolved as
  `claude/release-v0`.

## Blocker

**B1. `in_flight_at_send` merges send calls that quinn makes separately, and counts low.** *Source:* quinn-proto
0.11.19 calls the controller's `on_sent` once per `poll_transmit`, after its loop, with the whole call's buffer:
"`builder.finish_and_track(now, self, sent_frames, buf); self.path.congestion.on_sent(now, buf.len() as u64,
last_packet_number);`" (`connection/mod.rs` 934–937, "Finish the last packet", outside the loop that ends at 916; the
packets finished inside the loop, 683 and 751, make no `on_sent`); quinn 0.11.11's `drive_transmit` clears the buffer
before each call, at one `now` for the whole drive ("`let now = self.runtime.now();`" … "`self.send_buffer.clear();`",
`connection.rs` 1000, 1013). So each `on_sent` is one call's whole length, and no call makes two. The wrapper's
`note_sent` instead takes "a length that grew at the same `now`" as the same call's and adds only the growth; at one
drive's calls of 1 200 B then 12 000 B it adds 12 000, not 13 200 (*derived*). Its error is up to the earlier calls'
bytes of the drive (a call is up to 24 datagrams, "`const MAX_TRANSMIT_SEGMENTS: usize = 24;`", quinn 0.11.11
`connection.rs` 1324: about 29 kB at 1 200 B, over twice the quiet threshold; *derived*), held until the next
batch's resync, and it errs **low**: toward more samples counted quiet, the one direction the README says none of its
limits takes. `in_flight_adds_each_send_call…` pins the wrong model (three calls at `t0` of 1 200, 2 400, 1 200 B
asserted as 3 600; quinn's in-flight is 4 800), so the correct form fails it. *Fix, simpler than the code:* `in_flight
+= bytes` at every `on_sent`, `call_bytes` and its branch removed; the tests assert each call's whole length; the README's
limits rewritten (one entry a `now`; ack-only packets counted, as now; a lost MTU probe not subtracted, which errs high);
the mutant "same-now growth subtracted" must fail; B14 rebuilt, its ids on the page.

## Minors (for the gathering row; no fix row for them alone)

* **m1.** Boundary cases the tests do not pin (mutants survive): the 2 % bound at equality (the candidate skips at
  `round_lost == 2 %`, the reader's `≤` is right); a gap of exactly 100 ms (the page: "more than"); a quarter of windows
  exactly (the page's "a quarter … above" is ambiguous: say `≥` or `>` on the page and pin it); an event with
  `min_rtt_us` 0. B1's fix row adds them, as they cost a line each.
* **m2.** The page's void "no loss-trace or CC rows while its path rows show sent bytes" would void every open without a
  loss; the reader voids on fewer loss rows than the path rows' `congestion_events`, which is the intent. The page's
  sentence is reworded to the reader's rule.
* **m3.** Product's red is a port race in an existing test (`server.rs:617`, a bind in `serving`), outside this PR; it is
  owed its own fix if it recurs on `claude/release-v0`. The lab job's hang is the runner's.

## Ready to merge

No: B1. After SITTING-C-TOOLS-FIX and its review, the review names the branch and commit.

## For the owner, in plain words

The new server records are mostly right, and the script that turns them into sitting C's three answers follows the
plan's definitions exactly. One count is wrong: the amount of data already on its way when a packet left. The networking
library hands the server one total per burst of sending, but the new code assumed it hands over running totals and
subtracted what it thought it had already counted. In a burst made of a short send then a long one, it misses the short
one. That makes some busy moments look quiet, which would make the "how jumpy is the delay when the viewer is barely
asking" answer look calmer than it is. The fix is to delete the subtraction: simpler code, a test changed to match the
library, and the server build for the sitting made again. Nothing else blocks; nothing was run on your phone.
