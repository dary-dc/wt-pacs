# FAST-LINK-DESIGN-REVIEW: findings

Blind review, 2026-12-22, of `claude/fast-link-design` at `667a42e17` (draft PR 625 into `claude/release-v0`), against
the brief (`docs/queue-measure-2026-12-22.md` §FAST-LINK-DESIGN) and the row's plan. Reviewer `uZUs5JHG`; the work is
`vgNCJRix`'s. Nothing here was run on a host; nothing measured.

**Verdict: one blocker (B1). Not ready to merge; FAST-LINK-DESIGN-FIX and its review appended.**

## What was checked, and held

* **Rerun.** `python3 lab/fast-link/floors.py` reproduces `floors.txt` byte for byte; `floors_test.py` passes (8 tests);
  every number in the page's §2 table matches `floors.txt`.
* **Sources, verbatim.** Chromium `net/quic/quic_context.cc` at `141.0.7390.37` and `158.0.8127.88` (fetched from
  chromium.googlesource.com): "`const int32_t kQuicSessionMaxRecvWindowSize = 15 * 1024 * 1024;  // 15 MB`",
  "`const int32_t kQuicStreamMaxRecvWindowSize = 6 * 1024 * 1024;    // 6 MB`",
  "`config.SetInitialStreamFlowControlWindowToSend(kQuicStreamMaxRecvWindowSize);`"; `net/http/http_network_session.cc`
  at 158: "`const int32_t kSpdyStreamMaxRecvWindowSize = 6 * 1024 * 1024;    //  6 MB`". quinn-proto 0.11.19
  (`Cargo.lock`; the crate from crates.io) `src/config/transport.rs`: "`const STREAM_RWND: u32 = MAX_STREAM_BANDWIDTH / 1000 * EXPECTED_RTT;`",
  "`send_window: (8 * STREAM_RWND).into(),`" with 12 500 000 B/s and 100 ms: 10 000 000 B; `TransportTuning::send_window`
  defaults to `None` (`server/src/transport/tuning.rs:91`). The windows are fixed on the client: quiche's
  `quic_session.cc` (main, not the tags) passes "`perspective() == Perspective::IS_SERVER`" as the auto-tune flag, so
  a client never grows its receive window: the page's premise holds (theory read from source; one revision).
  `rig-limits.md` §1's 9.8 ms/MB and the WWW '24 quote are as cited; 816 Mbit/s is 8 ÷ 9.8 ms/MB, derived.
* **PR 603's rows** (`exact-frames-under-loss.md` §11 on `claude/htj2k-transports`, columns WT / H2 / H3 / WS): the
  test's clean medians (`c40`, `c150`) and WT's J (1.81, 3.18 s) are read with the right columns; the bytes ahead
  (0.86–1.25 s and 1.94–2.69 s × 2.35 MB/s) recompute from `c40`…`b3-40` and `r1-150`…`b3-150`.
* **Scope.** The diff touches `lab/fast-link/`, the evidence page, one *Open* line of `transport/design.md`, the line
  doc and one gate step; nothing names, reaches or changes a host. Comment budget passes; the page's relative links
  resolve. Gate (`--quick --no-browser`) stops at the prerequisites as the author's did (no WASM build in this
  container; not built here): `docs/queue/FAST-LINK-DESIGN-REVIEW/gate.log`.

## Blocker

**B1. P2 and P3 are not predictions the theory makes, so the run as proposed cannot settle them.** The page's own
model gives, at 1000 · 40 with the receive path at its 816 Mbit/s end (the 4-core box's, the nearest to a 4-vCPU
runner), H2 at ×1.00 and WS at ×1.06 of WT's F (`floors.py`, rerun); P2 predicts both "below WT's" and is refuted at
"≥ ×0.95". So a runner whose IO thread costs what the box's did refutes P2 while the theory holds, and §4 then reads it as
"the fast link changes nothing for the fill, and stage B is not run". P3 likewise: H3 ÷ WT at 1000 · 150 is ×1.07–1.09
with WT's 2 round trips to the first byte, ×1.04–1.06 with the 2.5 a browser's session takes
(`ARCHITECTURE.md` §The session open: "in a browser 2.1–2.5 to the session"); the ×1.05 line runs through it.
*Fix:* make the run measure the quantity the claim turns on, the browser's receive cost per MB (check 2 already records
it), and predict each arm's F per cell from that measured rate through `floors.py`; refute on F outside a stated band of
that prediction, and key the outcomes to the measured rate (≤ ~600 Mbit/s: the TCP arms lead on short paths; near the
link: tie), not to a fixed ratio. State P3 with WT's dial as a range, or drop it to "reported".

## Major (none blocks alone)

* **M1. A cross-fixture ratio in the plain words.** "our own test box near 90 %" divides the box's QUIC receive rate
  (816, derived, loopback) by a desktop's TCP rate (900, WWW '24); the box's TCP receive rate is not on file. §2's
  ×0.57–0.92 and §6 carry the same mix. Say which machine each end is from, or call the upper end "not compared on one
  machine".
* **M2. The exact series' decode is left out of "what binds".** The brief lists decode; the page treats only the AV1
  view's. `link-profiles.md` §2 puts `dbts_b1`'s HTJ2K decode at "~470–660 Mbit/s (D, on an unmeasured assumption)",
  below the 1 Gbit/s ceilings. So at 1 Gbit/s a reader of the exact series may wait on the decoder whichever transport
  fills, and §6's "would finish a 34 MB load up to about 40 % sooner" is to the last byte, not to a picture. Add the row
  to §2, scope §6, and say whether §4 needs a painted visit at 1000 · 5.
* **M3. The model's headline limits are untested.** Of 15 mutants of `floors.py` (`/tmp`, not committed; listed
  here), five survive `floors_test.py`: `QUIC_RECEIVE = (900e6, 900e6)`, `TCP_RECEIVE = (478e6, 816e6)` (the 1 Gbit/s
  reversal), `QUINN_SEND_WINDOW = 100_000_000` (WT's 533 at 1000 · 150), `gap = min(…)` (G), and WT's round trips to
  the first byte 2 → 3. Killed: `WIRE`, doubling ×3, `min`→`max` of the limits, the stream window 15 MiB, H2 without it,
  15 frames, a jump of two round trips, WT's 150 ms bytes ahead, the session window 1 MiB, H3 without the stream window.
  The page's "six mutants killed" names none of them, so they cannot be redone. Test the receive path binding at
  1000 · 5 and 40, quinn's window at 1000 · 150, and G; list the mutants on the page.

## Minor

* **m1.** The round trips to the first byte cite `transport/design.md` §Open ("QUIC 2.1" plus one for the ask gives 3.1),
  not the 2 used; the 2 rests on the opening ask (`ARCHITECTURE.md` §The session open, 1.06–1.52 round trips saved).
  Cite that, as a range.
* **m2.** `WIRE = 0.94` is TCP's 1 448 ÷ 1 538; the stated derivation, ~1 420 ÷ 1 538, is 0.92, QUIC's. Two values or a
  corrected line; at 100 and 300 Mbit/s it moves the QUIC arms ~2 % (theory).
* **m3.** "WT's J spans its 1.81 and 3.18 s" is a fit, not a check: the bytes ahead were taken from those same J rows.
  Label it so in §2 and in the test's claim.
* **m4.** §3's "H2 and WS at ×0.57–0.92 and ×0.78–1.00" is H2's alone; WS is ×0.57–0.94 at 5 ms and ×0.82–1.06 at 40 ms.

The simpler form: none found; the model is one file of 77 lines with one function per quantity.
