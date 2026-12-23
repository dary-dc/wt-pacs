# WT-START-WINDOW-READ-REVIEW: findings (2026-12-23)

Blind review of `claude/wt-start-window-read` at `1cf3b2aa2` (draft PR 744 into `claude/wt-start-probe-rtt`), three commits:
`9d91dbfd3` (test, gate filter), `1914c3664` (late-quic-start §13-14, design.md, line doc), `1cf3b2aa2` (line doc size).
The branch sits on the target's tip, so the merged tree equals the branch's tree (checked in a scratch merge).

**Verdict: no blocker. Ready to merge: `claude/wt-start-window-read`, `1cf3b2aa2` (not merged, as the row says).**

## What was checked

1. **The quotes, verbatim.** quinn-proto 0.11.19 unpacked by `scripts/patch_crate.sh quinn-proto` (its checksum):
   `src/congestion/bbr/mod.rs` l. 89 `min_rtt: Default::default(),`; l. 213-219 `is_min_rtt_expired` with
   `.unwrap_or(true)`; l. 264-274 `get_target_cwnd` returning `self.init_cwnd` when `cwnd == 0`; l. 313-327
   `calculate_cwnd` (l. 326 `self.cwnd = target_window.min(self.cwnd + bytes_acked);`, l. 327
   `} else if (self.cwnd_gain < target_window as f32) || (self.acked_bytes < self.init_cwnd) {`); l. 411-413 the only
   assignment of `min_rtt` after `new` (grep); l. 498 `pacing_rate: Some(self.pacing_rate * 8),`. All as §13 quotes.
   `connection/mod.rs`: `on_packet_acked` (→ `congestion.on_ack`) runs before `self.path.rtt.update(ack_delay, rtt)`
   in `on_ack_received`, so the first `on_ack` sees the initial RTT: as §13 says. `connection/pacing.rs` `delay` paces
   from `window` and `smoothed_rtt` only: as §13 says. quiche `18c2e9042` `bbr_sender.cc` l. 542-546
   (`// Do not expire min_rtt if none was ever available.` … `|| min_rtt_.IsZero()) {`) and l. 831
   (`} else if (congestion_window_ < target_window ||`): as quoted. quinn `main` (fetched 2026-12-23) l. 89, 327, 411
   unchanged: as stated.
2. **§11's traces recomputed** from `lab/wt-start-mode/rows/trace/1000-40-3-*-{WT,WTs}-*.cc.jsonl.gz`: 7 of 20 WTs visits
   go Startup → Drain → ProbeBw, their first Drain window 240 000 + 48 024 … 116 160 B; r3 plain 7 470 047 B in
   Startup then 295 111 B in Drain; the 13 others stay in Startup at 35.1-39.5 MB; WT visits end at 13.9-28.7 MB, r4
   plain still in Startup at 33.9 MB. All as §13 says.
3. **The claims rerun** (this container, `cargo test`): `bbr_window` default build `min_rtt=40ms`, full bandwidth, window
   10 001 300 B; `lab-probe-rtt-clock-at-start` build `0ns`, full bandwidth, 241 300 B. Both pass, as the table says.
4. **The mutants redone**, each a patch added to `patch_crate.sh`'s list and `quinn-proto` rebuilt:
   A, the default build without `is_min_rtt_expired` in `on_ack`: 241 300 B, `0ns`, the test fails (l. 129).
   B, the lab build with the proposed fix (`self.min_rtt.is_zero() ||`): 10 001 300 B, `40ms`, the test fails (l. 126);
   `bbr_s_first_probe_rtt_…` still passes with it. Both as §13 says.
   C (this review's own), quiche's Startup comparison restored (`self.cwnd < target_window`) on both builds: the test
   still passes with the same numbers. So the frozen window comes from `min_rtt` alone, and the "second line" of §13
   is independent of it, as §13 says.
5. **Scope.** Five files: the new test, the gate's lab step filter `bbr_s_first` → `bbr_s_` (runs both tests; it ran
   green here), §13-14, design.md's one open item, the line doc. Nothing outside the brief; the product unchanged.
   The simpler form looked for: `RttEstimator::new` is `pub(crate)` in quinn-proto (`connection/paths.rs` l. 303), so
   the loopback handshake that captures one is the shortest way to own one. `comment_budget.sh` ok. Line doc
   `docs/lines/transport.md` 12 272 bytes on the merged tree, within 12 288. `cargo test -p series-server` (default)
   green: 168 + 8 + 5 + 1 + 1 tests.

## Minors (none blocks; doc wording, gathered at the end per this file's rule, no fix row)

* **m1** §13 *The defect*: "The pacing rate is `bandwidth × gain` and never reads `min_rtt`". `calculate_pacing_rate`
  (l. 297-301) reads it once, to seed Startup's first rate (`if self.pacing_rate == 0 && self.min_rtt.as_nanos() != 0`),
  a branch skipped while it is zero. After full bandwidth the rate is `bw × pacing_gain` (l. 289-292). The conclusion
  stands; "never reads" should be "after Startup does not read".
* **m2** The author's gate log (`docs/queue/WT-START-WINDOW-READ/gate.log`) stops at the prerequisites
  (`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing); the status file does not name the gate as not run
  (procedure step 6). This review ran the steps the diff touches (server tests, the lab feature step,
  comment budget, line-doc size): green. The client, browser and decoder steps were run by neither; no CI run exists on
  `1cf3b2aa2` (check-runs empty).
* **n1** (theory, for the owner's rig run) With the fix and the clock at start, BBR's first `min_rtt` would be the
  estimator's initial 333 ms (on_ack precedes the first sample, as §13 itself says for today's build), lowered at the
  next acknowledgement batch. The replay holds its estimator at 40 ms throughout, so it does not model that one batch.
  Nothing suggests a cost; the rig run with the fix would show it.

## Fixtures and limits of this review

One cloud container; the replay is the author's modelled link (no queue, no Chrome, one ack per packet), so the review
confirms the mechanism and the offline numbers, not a visit's time. No rig, phone or lab-host run.
