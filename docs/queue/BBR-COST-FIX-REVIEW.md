state: done
started: 2026-12-11 14:42 UTC
heartbeat: 2026-12-11 14:43 UTC
by: XTVSgwiL
outputs: this file; docs/queue/BBR-COST-FIX-REVIEW/ (recheck.py and recheck-out.txt: the fix's per-visit numbers from the raw rows); nothing on claude/bbr-cost changed; no fix row appended (no blocker)
## Resume
2026-12-11 14:43 UTC: done. No blocker; B1, M1, M2, m1-m3, n1, n2 closed; m4 open (minor); two new minors, one nit; one note for the coordinator.
2026-12-11 14:42 UTC: claimed. Read BBR-COST-REVIEW's findings, BBR-COST-FIX's status file, diff 41b3639fb..cfe3acf7a on claude/bbr-cost.

## What was checked, and how

A session that wrote none of BBR-COST, its review or its fix. The diff `41b3639fb..cfe3acf7a` on `claude/bbr-cost` (one
commit, `docs/transport/bbr-cost.md` +92 -5 and `docs/lines/transport.md` +3), and BBR-COST's status file's correction.

* **Nothing else changed**: every added line is a dated correction, the header's correction note, rows 10 and 11, or the
  fixtures line's fetch note; the 5 removed lines are each re-added with a correction (rows 2, 5, 8, the m3 sentence, the
  fixtures line). The old text is kept.
* **quinn-proto 0.11.19** (the crate from static.crates.io, fetched 2026-12-11): every new quote verbatim at the place cited:
  `target_window += self.ack_aggregation.max_ack_height.get();` (`bbr/mod.rs` 316), `self.recovery_window -= bytes_lost;`
  (352), `return self.cwnd.min(self.recovery_window);` under `self.recovery_state.in_recovery() && self.mode != Mode::Startup`
  (487-489), "Exit recovery when there are no losses for a round." (129), `if window_duration_ns == 0 {` `return None;`
  (`bw_estimation.rs` 84-85), `.unwrap_or(0)` (60), `self.path.congestion.on_ack(` (`connection/mod.rs` 1618).
  m2's reading holds: `on_ack` sets `acked_time` to `now` per packet, so a second packet of one frame gives a zero
  interval, `ack_rate` 0, a minimum of 0, and no update.
* **draft-ietf-ccwg-bbr-06** (ietf.org archive, fetched 2026-12-11): the three quotes verbatim (whitespace joined), at §3.2
  (the loss objective), §2.8 *Core Algorithm Design Parameters* (Beta) and §3.1 (the 1 % goal), as the fix says.
* **`transport-conclusions.md` §1** on `claude/release-v0`: *A bounded BBR, retired*'s sentence on the cap, its table
  (3.86 / 3.92 against 3.88 / 3.87 s; 0 / 0 against 43.4 / 44.5 %; 79.9 s [12.6–281.4], 4 of 7 on the floor), "did not
  rescue it", "Retired 2026-10-02" and the cause, all verbatim; *The ways out* option 1's name, its "~150 lines and tests",
  and the 2002 simulation as the one accuracy source read, as row 10 says. `controller_browser_cells.sh` exists on
  `claude/release-v0` and `claude/bbr-cost`; `lab/host/egress-profile` on `claude/h2-arm-build` has no jitter argument.
* **The fix's numbers, from the raw rows** (`recheck.py` over RANKED-LEVERS' `rows-levers-1210.jsonl` on
  `claude/ranked-deep-cause` and RANKED-ADOPT's `rows.jsonl` on `claude/ranked-adopt`): blown 4.20–19.84 MB with
  2 822–14 945 overflowed, calm 0.06–0.28 MB with 0–161 (AB, PB, ADOPT's A); ADOPT's A ends calm visits at 327–567 kB and
  blown ones at 414 kB–2.67 MB; AWB 3 of 15 blown, 5.35–15.93 MB; AWB round 4 K 9 012 overflowed and 0.01 MB lost; AWB's
  calm J1 fills 3.53–4.15 s; the three M1 visits (414 kB, 23 kB, 1 286 kB). All match.
* **Derived, re-done**: the window gain's 4–18× (848 kB–3.7 MB ÷ 200 kB = 4.2–18.4) and "4–18 BDP at gain 1"; g = 2's shrink
  condition (held at the cap, next cap = g × window × min ÷ srtt, so srtt above g × min); the ≈ 200 kB cap on LOSS.

## Findings

**B1: closed.** The retired bound is named in §3 with its source, numbers, cause and date; what g = 2 changes is labelled
theory and says it narrows the collapse and removes nothing; "by construction" is corrected (≈ 200 kB binds every calm
visit, its time unmeasured), and §4's last column carries the same correction; the recommendation is withdrawn and the
ranking marked provisional; the plan gains the ±20 ms jitter cell for every capped arm and option 3 and calm-cell time
under any cap. No unmarked calm-visit claim the cap's arithmetic contradicts remains: the old ones stand under their
corrections.

**M1: closed.** Visits classed by bytes lost or overflow, the window ranges said AB's and PB's, ADOPT's own given; check 1
classes by bytes lost, overflow or the window's maximum, never the end window.

**M2: closed.** (a) row 10, the loss-classifying Cubic, with row 8's verdict narrowed to §1's option 2; (b) row 11 and a §1
bullet for AWB, its counters' disagreement named and given to check 1; (c) the window gain named with its theory.

**m1, m2, m3, n1, n2: closed** as the review states them.

**m4: open (minor).** The review's m4 (option 1 on DEEP18 gives the fill, not the jump: A's jumps there ×2.55–3.69 of AB's,
`docs/queue/BBR-COST-REVIEW/ratios-out.txt`) has no correction: row 1 still reads "on DEEP18 fill ×1.1–1.7 of AB's", and no
"m4" appears on the page. The page's header and BBR-COST-FIX's Result both say m1–m4 were fixed. One clause in row 1
closes it.

**r1 (minor, new in the fix's ranking): option 3's own source's risk is left out.** `transport-conclusions.md` §1 *The
ways out* gives quinn's BBR without its departures the risk, verbatim: "does nothing for BBR's standing queue (2 × BDP) or
its neighbour's share". The re-ranked first choice is option 3, and the row exists because "other traffic on the link
crowded out" (BBR-COST's brief). The ranking should say option 3 targets the blow-up only, and the fairness cell should
carry a prediction for it as it does for the others. Likewise *A bounded BBR, retired* also "starved itself behind a
neighbour" and "paid 77–104 ms on every steady ask"; neither is carried into option 2's paragraph, and both bear on
option 2 at g = 2 and on the fairness cell.

**r2 (nit): "LOSS: srtt 99–158 ms"** (§3, *What g = 2 changes*) is not the rows' range: the server's `rtt_us`
(quinn's path RTT at the visit's end) runs 52.9–158.2 ms over AB, PB and ADOPT's A on LOSS (`recheck-out.txt`). The
argument it supports (the delivered rate stays the link's when the queue is the connection's own) does not depend on it.

**For the coordinator (not a finding on the page): BBR-RATE-CAP-BUILD's brief builds "BBR-COST's recommended option",
the rate cap**, and its needs are "BBR-COST-REVIEW done, no blocker open", which this review now meets. The fix withdrew
that recommendation: the cap is the October bound at g = 2, ranked third, to be measured only beside the ±20 ms jitter
cell, and BBR-RATE-CAP-BUILD's cells (J1, J3, K, X on the relay's five forms) name no jitter cell. Re-aiming it (option 3
first, or the cap with the jitter cell) is the coordinator's call before a worker takes it.

## Result

1. **B1 closed**: the recommended cap is named as the bound retired in October (kept the fill on loss, 79.9 s on ±20 ms
   jitter), its calm-visit claim corrected, the ranking provisional (option 3, then the loss-classifying Cubic, then the cap
   at g = 2 beside a jitter cell), the plan given the jitter cell and calm-cell time.
2. **M1, M2, m1-m3, n1, n2 closed**; every new quote verbatim (quinn-proto 0.11.19, draft-06, `transport-conclusions.md`);
   every new number re-derived from the raw rows by this review's `recheck.py`.
3. **No blocker**, so BBR-COST stays done and no fix row is appended. **m4 open** (DEEP18's jump ratios, claimed fixed but not
   on the page); **r1** (option 3 leaves the neighbour's share, by its own source) and **r2** (an srtt range) minor.
4. **For the coordinator**: BBR-RATE-CAP-BUILD, due now, would build the option the fix withdrew, without the jitter cell.
5. **Fixtures and limits**: as BBR-COST's: `dbts_b1-q8-g8` / `dbts_b1`, the relay's forms on one 4-vCPU container,
   headless Chromium, software decode, RANKED-LEVERS 5 rounds (15 visits an arm on LOSS), RANKED-ADOPT 20 visits an arm. This
   review ran no visit; it read source, documents and rows. Nothing on the host or a phone.
6. **Owner**: nothing needed; the cap's build row is the coordinator's to re-aim.

*For the owner, in plain words*: the correction round did what was asked. The page now says plainly that the fix it first
recommended was tried in October and failed when the delay jittered, and that it would trim healthy sessions too. The
recommendation is now marked provisional, with a new order: repair quinn's speed estimate first, then try a Cubic that
ignores random-looking losses, and test the old cap only under jitter. I checked every new quote against quinn's code, the
BBR draft and our own October write-up, and recomputed every new number from the raw runs; they hold. Three small things
remain, none blocking: one requested figure (how much slower jumps get on the deep-queue link under Cubic) was never added;
the new first choice fixes the flooding but, by our own earlier reading, not the crowding-out of other traffic, and the page
should say so; and one round-trip range is off. More urgent: the queue already holds a row to build the old cap, written
before this correction. It should be re-aimed before anyone builds it.
