state: done
started: 2026-12-11 13:40 UTC
heartbeat: 2026-12-11 13:41 UTC
by: EmnqYYoC
outputs: this file; docs/queue/LINK-CEILING-FIX-REVIEW/ (mutants.sh, mutants.txt, rerun.txt) on claude/work-ledger; claude/link-ceiling e7c416717 (docs/lines/transport.md, one clause); no blocker, so no fix row; nothing merged (the brief names no merge), PR 519 stays a draft
## Resume
2026-12-11 13:41 UTC: done. Nothing to resume.
2026-12-11 13:40 UTC: claimed (LINK-CEILING-FIX done 13:19, by SK6qiLhy; `claude/link-ceiling` quiet since 13:19:20, so claimed at 13:40 by the 20-minute rule). Read before the claim, nothing written: `claude/link-ceiling` `96de83897` against `a2e8e167a` and the review's findings. This session wrote none of LINK-CEILING (eMLiD9Vd), its review (o1YzsYqC) or its fix (SK6qiLhy).

## What was checked, and how

* **Re-run** (`rerun.txt`): `floor.py cells.tsv` and `floor.py --grid` equal the committed `cells-1211.tsv` and `grid-1211.tsv`; `floor_test.py` 10 pass.
* **Against the review's `refloor-out.tsv`**: every X floor (CLEAN, LTE, LOSS, DEEP103, DEEP18; after the fill, on demand, window) under
  `cubic-restart` and `bbr` equals it, but where `floor.py` adds its repair term (LTE 389 against 382, LOSS 931 against 908, Cubic
  LTE 519 against 513, LOSS 1 019 against 996), as both earlier rows said.
* **Each corrected ratio recomputed from the medians**: X after the fill, after column 1 091/931 = 1.17, 1 199/1 001 = 1.20, 417/249 = 1.67,
  574/389 = 1.48 (page ×1.2 / 1.2 / 1.7 / 1.5); before column 1.13 / 1.19 / 1.38 / 1.34 (page 1.1 / 1.2 / 1.4 / 1.3). During the window's fill
  2 624/931 = 2.82, 2 318/1 001 = 2.32 (×2.8 / 2.3); its CLEAN and LTE 363/193 = 1.88, 638/389 = 1.64 (×1.9 / 1.6). Read-ahead 935/193 = 4.84,
  1 284/389 = 3.30, 2 674/931 = 2.87, 2 177/1 001 = 2.17 (×4.8 / 3.3 / 2.9 / 2.2). On demand 1 175/931 = 1.26, 1 451/1 001 = 1.45 (×1.3-1.45).
  Opportunity 1: 2 624 − 931 = 1 693, 2 318 − 1 001 = 1 317 ms (1.3-1.7 s). C2r W 6 757/5 880 = 1.15, 877 ms (~0.9 s); nginx 6 525/5 291 = 1.23.
  The plain words' ×1.3 and ×2.8 follow. §2's sample table equals the grid's link, Cubic and BBR new-window columns, all 15 cells.
* **The six added cells** against `docs/queue/READ-AHEAD-O1/summary.txt` lines 74-77 (V 935 / 1 284 / 2 674 / 2 177; P 363 / 638): equal.
  Every other median in `cells.tsv` is unchanged from `a2e8e167a`; the only edits are the `way` column and "(run 1)" in the H3-HOST-RUN labels.
* **Cells under their floor**: three, K refill after ranked streams on LTE, LOSS, DEEP18 (×0.9, 0.9, 0.6), warm, unchanged by the fix, and
  worded in §4 ("ratios under 1 (DEEP18 ×0.6), which shows that more was written than was needed"); run 2's nginx C0 said in §3. No X cell
  sits under its floor now (DEEP103 417 against 249).
* **The new tests, mutated** (`mutants.sh`, my own five): the after column on Cubic, BBR's window at 12 000, one window for every column,
  TCP's at 12 000, the restart ignoring the sender's window: all five fail the tests (`mutants.txt`).
* **Sources**: draft-ietf-webtrans-http3-14 fetched; "Clients MUST NOT attempt to establish WebTransport sessions until they have received
  the setting indicating WebTransport support from the server." is verbatim at its line 342, inside §3.1 (lines 322-421). RFC 9001: "A full
  1-RTT handshake, in which the client is able to send application data after one round trip" is verbatim in §2.1 (n1 closed).
  `burst1-40` (`loss gemodel 0.26% 25.8%`, mean 1 %) and `policer-10` (`tbf rate 10mbit burst 32kb`) against
  `claude/h2-arm-build:docs/design/lab-host.md` §10: equal to what the grid takes.
* **quinn-proto 0.11.19** (the crate from crates.io, the version `Cargo.lock` names), to test whether the BBR floor is a lower bound:
  BBR's startup grows the window by the bytes acknowledged, `src/congestion/bbr/mod.rs`: "`self.cwnd += bytes_acked;`", the doubling
  `slow_start` models. Its pacing: below, m1.
* **Nothing else changed**: `git diff --stat a2e8e167a 96de83897`: the seven files of the brief only.

## Findings

No blocker. B1 closed: every after-ranked-streams floor takes `bbr`'s 240 000 B, the grid has a column per controller, a test fails when
both share one window. M1, M2, m1-m5, n1 each taken as the review asked and checked above.

**m1 (minor, new): BBR's start is not paced at 2.885 × window ÷ round trip.** §1 (from LINK-CEILING-REVIEW's B1 text): "BBR's start is
paced, at 2.885 × window ÷ round trip (quinn's `K_DEFAULT_HIGH_GAIN`), about 47 Mbit/s at 117 ms". In quinn-proto 0.11.19 the
controller's `pacing_rate` is only reported (`src/congestion.rs` "`pub pacing_rate: Option<u64>,`" in `ControllerMetrics`, read in
`src/connection/paths.rs` for stats); the connection paces every controller with one token bucket on the window and the smoothed round trip,
`src/connection/pacing.rs`: "`let new_tokens = window as f64 * 1.25 * elapsed_rtts;`". So 240 000 B at 117 ms is paced at about
20.5 Mbit/s, not 47 (**derived**). The page's conclusion holds: pacing only delays, so the model's floor stays a lower bound. It touches
opportunity 3's "term is 0" under `bbr` (**theory**): C1x's 77 593 B take ~30 ms at the pacer's rate against ~12 ms at the path's 53, so
a real `bbr` sender pays ~19 ms there (**derived**), still not measured. A one-line correction in place, at the next edit of the page.

**n1**: `docs/lines/transport.md`'s "×2.3-2.8 under the window" is LOSS and DEEP18's; under the window CLEAN and LTE are ×1.9 and ×1.6
(the page scopes it, the line does not).

## Result

1. **LINK-CEILING-FIX-REVIEW: done, no blocker.** B1 closed: each column's floor from its own sender's window (Cubic 12 000 B before
   ranked streams, BBR 240 000 B after, TCP 14 480 B); no X cell under its floor; the three K cells under it are worded in §4.
2. Every corrected number recomputed from the medians and `refloor-out.tsv`; the grid and cells re-run equal; the six added medians
   equal READ-AHEAD-O1's summary; nothing outside the brief changed.
3. The new tests killed all five of my own mutants.
4. m1 (BBR's paced start is quinn's generic pacer, 1.25 × window ÷ RTT, ~20.5 Mbit/s at 117 ms, not 2.885×; the floor stays a lower bound),
   n1 (the line's range unscoped). Neither needs a fix row.
5. Nothing merged: the brief names no merge; PR 519 stays a draft for a gather row.
6. **Fixtures and limits**: `dbts_b1` (view 23 208 339 B, exact frame 2 148 203 B), `dbts_b_max`, `usb_cine` frame 37 (77 593 B); relay rows
   one 4-vCPU container, software decode; host-path rows GitHub-hosted runners, the path's ~53 Mbit/s and 114-161 ms; no phone. Nothing run
   on the host or the relay: a reading, the page's own script re-run, mutants, quinn's source and the cited sources.

**For the owner, in plain words**: the page now compares today's release against today's controller. BBR starts with 240 kB in flight,
where the old controller started with 12 kB, and every number that changed with it is right; I recomputed each one. One sentence about
how BBR spreads its first burst is wrong: quinn spreads it at about 20 Mbit/s on the host path, not 47. That cannot make the floors too
high (spreading only slows a sender), but it means a fresh connection for a small ultrasound frame may still cost about 20 ms more than
the floor even under BBR; it was never measured on today's release.
