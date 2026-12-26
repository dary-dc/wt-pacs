# SITTING-C-TOOLS-FIX-REVIEW: findings (2026-12-26)

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`) of SITTING-C-TOOLS-FIX: `claude/sitting-c-tools`
`9ffb88d6b..7fe193cac` (PR 965, draft, into `claude/release-v0`) and its ledger commits `ac7f39cb1`, `5d253fccf`,
`72f12ddd5`. By a session that wrote neither the tools (rzU7WoHm), their review (zLB5YkWp) nor the fix (W1rbGytS).
Nothing run on a phone, the lab host or a live server. **Verdict: B1 closed, no blocker; ready to merge:
`claude/sitting-c-tools`, `7fe193cac679250ca4f0dd66fdc920f9af729ad2`.** Two minors for CONTROLLER-STUDIES-GATHER.

## What was checked, and how

* **`note_sent` against quinn-proto 0.11.19's `on_sent` call**, read in the patched source this tree builds
  (`target/debug/build/quinn-proto/*/out/quinn-proto-0.11.19/src/connection/mod.rs`; the three patches touch lines
  1685, 3101 and `streams/mod.rs`, not `poll_transmit`). The only congestion `on_sent` is after the loop, "Finish the
  last packet": "`builder.finish_and_track(now, self, sent_frames, buf); self.path .congestion .on_sent(now, buf.len()
  as u64, last_packet_number);`" (934–937); the other `on_sent`s (875, 1001, 1066) are `stats.udp_tx`'s. quinn 0.11.11's
  `drive_transmit` takes one `now` ("`let now = self.runtime.now();`", `connection.rs` 1000) and clears the buffer before
  each call ("`self.send_buffer.clear();`", 1013). So each `on_sent` is one call's whole buffer: `in_flight += call_len`
  is right, and the simplest form. `call_bytes` is gone from the struct, `clone_box` and the factory.
* **Its mutant redone, and two of mine**, `cargo test -p server-telemetry cc_trace` (35 tests in all pass on the tip):
  "same-now growth subtracted" (`9ffb88d6b`'s `note_sent` and `call_bytes` restored) fails both cc tests; "the same-now
  entry not updated" fails one; "`=` for `+=`" fails both.
* **The boundary tests' mutants redone**, `link_facts_test.py` (OK on the tip; `viewer_cells_test`, `controllers_test` OK):
  bound `<` for `≤` fails `…bounds_it_at_2_percent`; wake `≥` fails `a_gap_of_exactly_100_ms_is_not_a_wake`; quarter `≥`
  fails `a_quarter_of_windows_exactly…`; no `min_rtt_us > 0` in `may_skip` fails `…an_unset_min`. Each test is one line or
  one short method, as the brief asks.
* **B14's new ids from the run's artifacts**: run 51911433721 (`sitting-c-server`, success, head `7fe193cac679…`); both
  artifacts downloaded; `SHA256SUMS` pass; tarballs `c83a5ec3f1f5…b092c2` (amd64), `d15d0d1638c5…369cbf` (arm64); each
  `manifest.json`'s `Config` blob hashes to its id and names its architecture: amd64 `sha256:905bdc1368ab…a89c69`,
  arm64 `sha256:0de815028113…fc0900`, tag `wt-pacs-server:7fe193cac…-dev`. All as `PHONE-SITTING-C.md` records them.
* **CI on the tip**: gate run 51911437896 success (product, native, lab, deploy, parts); both image jobs success.
* **Nothing else changed**: the branch diff is `cc_trace.rs`, `lab/phone/README.md`'s limits paragraph,
  `link_facts_test.py` (+13) and `docs/lines/transport.md` (one line). The ledger edits are m1's quarter ("more than"),
  m2's void (worded to `link_facts.py` 157's rule) and B14's paragraph. `claude/release-v0`'s tip is already in the branch;
  the line doc is 12 286 B, under 12 288.

## Minors (for CONTROLLER-STUDIES-GATHER; no fix row)

* **m1. The README's "All three err high" misses two sends quinn counts with no `on_sent`.** *Source* (same tree): the
  PLPMTUD probe, written only when the call had nothing else ("`if buf.is_empty() && self.state.is_established()`",
  950), and the off-path PATH_RESPONSE (854–876, padded to 1 200 B) are each `finish_and_track`ed (986, 866), which adds
  them to quinn's in-flight (`paths.rs` 170, "`self.in_flight.insert(&packet);`"), but no congestion `on_sent` follows
  either. So the wrapper errs **low** by that packet until the next batch's resync; the README's lost-probe case is high
  only after a resync came between the send and the loss. *Bound (derived):* one datagram, at most quinn's default MTU
  discovery ceiling of 1 452 B ("`upper_bound: 1452`", `config/transport.rs` 750; the server sets none), about 12 % of
  the 12 000 B quiet threshold; probes come in the search after the handshake and then every 600 s, the PATH_RESPONSE
  only when a client changes address. Why no code: the `Controller` trait gets no call for these packets; the action is
  the sentence. Suggested wording: "…ack-only packets are counted though quinn counts them as 0 bytes (…); these err
  high. An MTU probe or an off-path PATH_RESPONSE is counted by quinn with no `on_sent` (`mod.rs` 866, 986), so the
  wrapper is low by that one datagram, at most 1 452 B, until the next batch's resync, and high after it if the probe is
  then lost without a congestion event (1734–1737, 1825–1828)."
* **m2.** `window_limited_us`'s gap test (`link_facts.py` 134, `<= WAKE_US`) is not pinned at exactly 100 ms: the mutant
  `<` survives. A line in `link_facts_test.py`, as m1 of the earlier review did for the wake.

## Ready to merge

`claude/sitting-c-tools`, `7fe193cac679250ca4f0dd66fdc920f9af729ad2` (PR 965). Not merged here.

## For the owner, in plain words

The fix is right: the network library reports each burst of sending once, with the burst's full size, and the tool now
adds each report in full, as the library's own code shows. The tests catch the old mistake and three others I tried,
the four edge cases now have tests that catch their mistakes, and the rebuilt test server's image ids match the files
CI produced. One sentence in the tool's notes is too strong: it says every remaining error makes the "quiet" count
stricter, but two rare packets (a size probe and a reply after a phone changes network) make it up to 1.5 kB looser for
a moment. That is a wording fix for the gathering row, not a reason to hold the merge.
