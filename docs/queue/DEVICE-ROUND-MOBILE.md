state: done
started: 2026-12-03 07:46 UTC
heartbeat: 2026-12-03 08:24 UTC
by: T9WoChFN
outputs: claude/device-round-mobile 8a483c3a5 (the release merged in 403f0d8c4; kit 6709b5092, 44c5b4b18, 8b00449e3; docs/phone-rows/round-3-mobile.md 4f26bc9d1, 8a483c3a5); no PR (the brief names a branch; Amendment 8's cutoff)
## Resume
Done. Owed by others: the owner's run, `lab/devices/release_round.sh mobile HOST`, once the host serves the release with
dbts_b1's three series (DEMO-DEPLOY); then `release_round.sh read` and the rows kept under docs/phone-rows/raw/round-3-mobile/.
A PR into claude/eval-release (or main after PR 450), with its review row, is the coordinator's to queue.
## Result
1. `release_round.sh mobile HOST`: the phone's page over USB, its sessions over its own mobile network to HOST, which is an
   argument only (stripped from rows with its addresses). Refuses Wi-Fi, no phone, a host that does not answer.
2. Cells in priority order: D view/exact/level (`?delivery=`) then a pass at 9.4 slices/s; T WebTransport/WebSocket; J
   Lossless on frame 0 during against after the fill. Blocks of as many pairs as arms, each arm first once, seeded shuffle.
3. Data a limit: printed before the start, 2 GB default (`--gb`): D 6, T 6, J 4 pairs (derived from the series' measured
   sizes); each open's own bytes counted, no pair started past it.
4. Per open: technology, NR state, LTE RSRP, NR SS-RSRP from `dumpsys telephony.registry` (no operator, cell or place), and
   goodput from its own bytes and times. The read compares by pair and by the phone's goodput bands 77/97/357 Mbit/s.
5. Predictions and rule written before any row: `docs/phone-rows/round-3-mobile.md` (derived from link-profiles §5-6).
6. Dry run end to end, a second server behind lab/scripts/link_impair.py (25 ms each way, 30/10 Mbit/s): 19 opens, none
   failed, 693 MB against 0.91 GB estimated. Measured there, not a mobile network: exact window x3.4 the view's, level's
   first picture before the view's, WebSocket ahead on 2 of 2 T pairs, J's press ~1 s either way. Rows kept.
7. Found and fixed: a level series' first picture read as -1.8e12 ms (its level picture evicted by the whole).
8. Tests first, 15 mutants killed; quick gate GATE OK in 530 s on 8a483c3a5, 26 skips by name.
9. Fixtures and limits: dbts_b1 alone (107 MB exact), one phone and network when run, Chrome only, the dry run in one
   4-vCPU container with software decode. Owner decisions: none now.

For the owner: on home Wi-Fi the phone filled the full-quality series faster than the compressed view, because Wi-Fi was
fast enough that decoding, not the network, set the pace. A mobile network is usually much slower, and the theory says the
compressed view should then win clearly: below about 77 Mbit/s the full-quality window should take over four times as long,
and the full-quality frame's first picture about half a second longer at a typical 4G speed. This row builds the one command
that tests that on your phone over its own 4G or 5G against the demo host: it compares the three ways of sending the study,
the two transports, and how fast the Lossless button answers while the study is still arriving; it records which network
the phone was on and the speed each open actually got, and it will not spend more than 2 GB of data unless you say so. It
was rehearsed end to end here against a stand-in server behind a simulated link; the real answer needs your phone's run.
