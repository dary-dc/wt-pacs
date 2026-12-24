# BBR-START-UNDER-BOUND-FIX-REVIEW: findings (2026-12-24)

Blind (this session wrote none of the work). Read: `claude/bbr-bound-first-round` 5d1453d3a (PR 803) against
`claude/release-v0` 8d8f81d40; `claude/bbr-start-for-release` 6cf1d9535 (PR 785) against its parent; the rows and
traces of `claude/bbr-start-for-release-run` bd9e305a3; quinn-proto 0.11.19 as the build patches it;
draft-ietf-ccwg-bbr-07 from the IETF archive (fetched 2026-12-24).

## What the brief asks

1. **The corrections against the rows: they hold.** `bursts.py` and `recompute.py`, rerun on bd9e305a3, give every
   corrected number of §8 and the design line: under the bound 27.4 and 26.3 loss events a visit, median 11 packets,
   one-packet share 0.05 and 0.04; REL and FIX 28.7 and 29.9 events, medians 27 and 40; A's bytes +0.026 (−0.173 to
   +0.287) at `1000-40-q10` and −0.059 (−0.183 to +0.136) at `300-40-l1`; FIX-B 8 of 20 against FIX 1 of 20 is the
   page's. Each correction is made in place, quoting what it replaces (`disk-access.md` §2's form).
2. **The tests fail on the parent: yes.** The fix's two new tests over release-v0's code: both fail; on the fix all 8
   pass (`mut.txt`).
3. **The mutants redone: four of five caught**: no floor, a 1-packet floor, `round_ends` never cleared, the round judged
   before the batch's in-flight is read. One survives (m1).
4. **Nothing else changed: yes.** 803: `loss_bound.rs`, `transport-conclusions.md` §1 (the bound's evidence, where the
   brief puts the draft's text) and the line doc. 785's fix commit: §8, the design line, the line doc.
5. **The code against the brief and the source.** quinn's order is as the page says (`on_ack_received`: `on_ack` per
   packet, then `on_end_acks` with `path.in_flight.bytes`, then `detect_lost_packets`), so a round closed in `on_ack`
   read the batch before's in-flight; the fix judges at `on_end_acks`. It reuses `MIN_PACKETS`, adds no flag or
   constant; no simpler form found. The draft's five quoted passages are verbatim.
6. **Gate:** `scripts/gate.sh` stops at its prerequisites here (no WASM client). Its repo and server steps, run as it
   runs them: green on both tips; `check_links.py`'s 3 unresolved are release-v0's own (`steps.log`). No CI run on either commit.

## Minor (none blocks)

* **m1.** Mutant e (a round needs over twice the floor) survives: no test pins the floor from above, e.g. a round of
  just 4 packets losing over 2 % caps.
* **m2.** `transport-conclusions.md` §1 quotes `RS.tx_in_flight` ("the C.inflight value when the most recently ACKed
  packet was sent") but does not say the bound uses another value: the in-flight at the end of the closing batch, which
  still holds that batch's yet-undeclared losses. *Derived:* while the flight grows (Startup) it is above
  `tx_in_flight`, so the cap is higher than v3's. Say it in one line; T1 reads the bound with it.
* **m3.** draft-ietf-ccwg-bbr-07 is dated 2 November 2026 in its header, not 2026-11-18; it names the bound
  `inflight_longterm`.
* **m4.** 803's line doc replaces T8's study links with "the design's §The questions by number, T8"; that row links
  none of them, and `network-change-ranking.md` and `emulator-network-switch.md` are linked nowhere in `design.md`.
* **m5.** Line-doc size: 803 alone fits; 785 alone onto release-v0 conflicts on the "Last verified" line and fits after
  resolving it (12 243 B); both merged, `docs/lines/transport.md` is 12 493 B, over 12 288. The second merge trims.

## Ends

No blocker. **Ready to merge: `claude/bbr-bound-first-round` 5d1453d3a (PR 803); `claude/bbr-start-for-release`
6cf1d9535 (PR 785).** m1–m5 for the row that gathers minors.
