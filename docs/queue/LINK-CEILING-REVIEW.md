state: done
started: 2026-12-11 13:14 UTC
heartbeat: 2026-12-11 13:15 UTC
by: o1YzsYqC
outputs: this file; docs/queue/LINK-CEILING-REVIEW/ (refloor.py, refloor-out.tsv, quotes.py, mutant.txt) on claude/work-ledger; LINK-CEILING-FIX and LINK-CEILING-FIX-REVIEW appended to docs/queue-2026-12-09.md; nothing merged (B1 open; PR 519 stays a draft)
## Resume
2026-12-11 13:15 UTC: done. Nothing to resume.
2026-12-11 13:14 UTC: claimed (LINK-CEILING done 12:55, by eMLiD9Vd; its branch quiet since 12:54:41). Read before the claim, nothing written: `claude/link-ceiling` `a2e8e167a` against `claude/release-v0` `54d92c0b6`.

## What was checked, and how

* **Floors, by a script of my own** (`refloor.py`: each relay form parsed from `lab/ranked-deep-cause/run.mjs`'s `FORMS`, the
  one-way delay doubled, the Gilbert-Elliott mean from `ge(1)`; an ACK-clocked new window simulated round by round, the initial
  window per controller). Every link floor of the 49 cells is reproduced to the millisecond; the new-window floors under a
  12 000 B start match `floor.py` within its repair term (LTE 513 against 519, LOSS 996 against 1 019), and the cold ones with
  its one handshake round trip (C0 1 023 + 117 = 1 140). `floor.py` and `--grid` re-run equal to the committed TSVs.
* **Sources**, fetched and searched whitespace-normalized (`quotes.py`): every quote is verbatim in RFC 9002 §7.2, §7.3.1,
  §6.1.1, §7.8; RFC 5681 §4.1; RFC 6928; RFC 9293 §3.5; draft-ietf-webtrans-http3-14 §4; RFC 9001 (n1: §2.1, not §1).
* **The measured column against the rows**: every median of `cells.tsv` against its source line (RANKED-ADOPT `verdict.txt`,
  `check.txt` and `rows.jsonl`, K's being `refillMs`; READ-AHEAD-O1 `summary.txt`; FRAME-SIZE-SCALE `scale-1211.txt`;
  `h3-fetch.md`; TCP-WAYS-RUN-REVIEW `medians.txt`), all equal. The wire's bytes from `rows.jsonl` medians: LOSS J3 A 14.95 MB
  written, 28.79 sent, 13.55 lost; LOSS K A 19.41 / 25.21; DEEP18 J1 P 11.00 / 13.68, all equal. The jumps' groups against
  `run.mjs`'s targets: J1 to frame 49 (group 48-49, two frames), J3 to 20 (16-20, five), as the page counts them.
* **The test**: `floor_test.py` passes; four of five mutants killed, one survives (m5).

## Findings

**B1 (blocker): every "after" cell's real sender's floor uses Cubic's initial window; the release's default, `bbr`, starts at
240 000 B.** The page (§1, "quinn's initial window is 12 000 B") and `floor.py` (`QUIC_IW = 12_000`) apply one window to every
new-window cell. The release since RANKED-ADOPT runs `bbr`: `claude/release-v0:server/src/transport/tuning.rs`, the test
`the_initial_window_is_each_controller_s_unless_the_flag_sets_it`, "The default, BBR, starts at quinn's 240 000 bytes, Cubic at
its 12 000" with `assert_eq!(start(TransportTuning::default()), 240_000);`; quinn-proto 0.11.19 (`Cargo.lock`)
`src/congestion/bbr/mod.rs`: "`initial_window: K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE,`", "`const
K_MAX_INITIAL_CONGESTION_WINDOW: u64 = 200;`", and `src/congestion.rs` "`const BASE_DATAGRAM_SIZE: u64 = 1200;`"; RANKED-ADOPT's
`check.txt` banner "A: transport=congestion=bbr", no window flag. What follows (**derived**, `refloor-out.tsv`):
* X after the fill on DEEP103, 417 ms, is **under** the page's floor of 430 (printed ×1.0): a floor a measurement beats. With
  240 000 B the floor is 249 ms, ×1.7; LTE ×1.5 (page ×1.1), LOSS and DEEP18 ×1.2 (×1.1). §3's "X exact after the fill ×1.1"
  does not hold for the release.
* Opportunity 1: ×2.3-2.9 and 1.3-1.7 s (page ×2.1-2.6, 1.2-1.6 s); on demand ×1.3-1.45 (page ×1.2-1.3).
* Opportunity 3 (W's fresh session, "228 ms of it a new window"): measured 12-10 under `cubic-restart` (H3-HOST-RUN). Under the
  release's default a 77 593 B frame fits in the first window, so the floor's new-window term is 0 (**theory**; quinn's BBR paces
  its start at 2.885 × window ÷ RTT, `K_DEFAULT_HIGH_GAIN`, about 47 Mbit/s at 117 ms, near the path's 53). The page lists it
  among the opportunities left "after ranked streams" and names a lever for it; it is the earlier release's, not measured on
  today's. Items 4-6 are also the earlier release's rows; the heading should say so.
* The grid's new-window and cold columns are Cubic's alone, while H2-ARM-RUN, which the grid is for, runs W under `bbr` and
  under `cubic-restart` (its status file).
* Fix: the controller's window per cell (before: Cubic 12 000 B; after: BBR 240 000 B), a grid column per controller, §1, §3's
  table, list and plain words and `docs/lines/transport.md`'s line corrected in place, dated; a test that fails when both
  controllers share one window.

**M1: C2r's W fill is timed on a new window, labelled idle.** `lab/net-client/h3.mjs` (`claude/h3-host-build`): "W, or WW:
sessions dialled and ready first; then a fill". C1f's W is labelled new, C2r's idle. Under Cubic its floor is 5 880 ms, W ×1.15
(page ×1.3), opportunity 6's W share about 0.9 s.

**M2: READ-AHEAD-O1's read-ahead arm, and the window arm's X on CLEAN and LTE, left out without saying.**
`docs/queue/READ-AHEAD-O1/summary.txt` lines 74-77: X under read-ahead (V) 935 / 1 284 / 2 674 / 2 177 ms on CLEAN / LTE / LOSS /
DEEP18, ×4.8 / 3.4 / 2.9 / 2.2 of the link floor; under window (P) on CLEAN and LTE 363 / 638, ×1.9 / 1.7. So opportunity 1 is
largest under read-ahead and appears there on every form; under window only on LOSS and DEEP18. CLEAN's part is partly decode
(§4's ~200 ms).

**m1**: "W's dial ... about three round trips against the one that QUIC with an optimistic CONNECT needs". The dial is timed to
`ready` (`h3-fetch.md`: "W's dial (`new WebTransport` to `ready`) 372 / 354 ms"), which waits for the server's SETTINGS
(draft-14 §3.1: "Clients MUST NOT attempt to establish WebTransport sessions until they have received the setting indicating
WebTransport support from the server.") and resolves on the CONNECT's response: two round trips at least (**theory**). C0's gap
against nginx stands: its ask rides the session URL (`h3/index.html`: "frame `i` carried by the session URL").
**m2**: the WS and H2 cells' `if_restarted_ms` uses QUIC's 12 000 B; RFC 5681 §4.1's RW is TCP's IW, 14 480 B on Linux, and
`TCP_IW` is defined in `floor.py` and never used.
**m3**: the grid leaves out `burst1-40` and `policer-10` (`docs/design/lab-host.md` §10) without saying.
**m4**: H3-HOST-RUN's cells are run 1's, unsaid (the TCP cells say "run 2"); run 2's nginx C0, 1 087 ms, is under the 1 140 floor
at 117 ms (run 2's own round trip not read).
**m5**: `floor_test.py`: `sender_floor` returning `t` without its repair round survives every test (`mutant.txt`).
**n1**: the 1-RTT quote is RFC 9001 §2.1, cited as §1.

## Result

1. **B1, blocker**: the real sender's floor of every new-window cell after ranked streams uses Cubic's 12 000 B; the release's
   `bbr` starts at 240 000 B (its own test; quinn-proto 0.11.19). A measured X (DEEP103, 417 ms) sits under the page's floor.
2. With the right window (**derived**): opportunity 1 is ×2.3-2.9, 1.3-1.7 s (×2.1-2.6 written); X after the fill ×1.2-1.7, not
   ×1.1; opportunity 3, W's fresh session, is the earlier release's and its new-window term is 0 under today's (**theory**).
3. M1 (C2r's W on a new window), M2 (read-ahead's X left out: ×2.2-4.8, the largest), m1-m5, n1 above.
4. Reproduced: all 49 link floors exactly; every quote verbatim; every median and wire byte against its row; the jumps' groups.
5. Fix row appended: LINK-CEILING-FIX, then LINK-CEILING-FIX-REVIEW. PR 519 not merged.
6. **Fixtures and limits**: `dbts_b1` (view 23 208 339 B, a frame's mean 464 166 B, exact frame 2 148 203 B), `dbts_b_max`,
   `usb_cine` frame 37 (77 593 B); the relay rows one 4-vCPU container, software decode; the host-path rows GitHub-hosted
   runners, the path's ~53 Mbit/s and 114-161 ms; no phone. Nothing run on the host or relay: a reading, a script and the
   sources. The BBR floor is a model (the window and pacing from quinn's source), not a measurement.

**For the owner, in plain words**: the page's floors for the link itself are right; I recomputed every one. The mistake is in
the part that models how a real server starts: it assumes every new connection begins with 12 kB in flight. That was true of
the old controller; the release's BBR starts with 240 kB. So for today's release the floor is lower, the gaps are a bit larger
than written (the exact frame during the window's fill waits 1.3-1.7 s too long, not 1.2-1.6), and one item on the list, a
fresh connection for a small ultrasound frame, may already be fixed by BBR's larger start: it was measured on the old one. The
page also leaves out that the exact frame waits longest under read-ahead (up to ~5 times its floor). A fix row corrects it.
