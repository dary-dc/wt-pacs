state: done
started: 2026-12-10 16:41 UTC
heartbeat: 2026-12-10 16:46 UTC
by: iQbFugXe
outputs: claude/modes-one-window ccaf65e1a (docs/client/evidence/ask-model.md §13, docs/lines/client.md), draft PR 515 into claude/release-v0, not merged
## Resume
2026-12-10 16:43 UTC: sources read (ask-model.md §12.13-12.15 and lab/window-v0/jump-1202-summary.txt with its F arm; claude/modes-one one-mode.md (MODES-ONE-RUN, HEAD-FIRST-AGAINST-P); RELEASE-ASKS-FIRST(-FIX, -FIX-REVIEW); HOST-ASK-QUEUE(-REVIEW); WIRE.md §An ask during a fill and §Proposed: one queue). Next: sizes of what goes, then ask-model.md §13 on claude/modes-one-window.
Claimed. Next: read docs/client/evidence/ask-model.md §12.14, WINDOW-V0-TIMED, RELEASE-ASKS-FIRST(-FIX), HOST-ASK-QUEUE, docs/WIRE.md §Proposed; inventory the modes' code; write the new section of ask-model.md on claude/modes-one-window.
2026-12-10 16:46 UTC: done. §13 written and pushed; PR 515 opened. Checks: comment budget, links (0 unresolved), personal paths; the rest of the gate not run (docs only). Next: MODES-ONE-WINDOW-REVIEW.
## Result
* **No, not as built and not as one setting** (measured rows, cited): the window (V, `?window=v0`) is worse than the default (P) on a far jump during the download (x3.51 LTE, x4.59 LOSS), single-frame reading (`g1` B x1.30 LTE), the scroll (x1.13-1.19) and the exact press (x3.75 CLEAN); on demand (F) trades: worse on a turn (x2.6-2.95 LTE) and cine, better on `g1` LOSS reading (B x0.63) and data (x0.38-0.65).
* **Derived**: no single setting can beat both on data and on a turn; **theory**: the code is already one order cut twice (decode count D, keep budget K): P is D = memory window, K = 0; V adds K = G·T; F is D = one frame; the fill is any cut reaching the end. The switches can become those two numbers.
* Wire for a jump as a new want: today's run end (V's J1 cost), ranked streams (PR 473: jumps x0.15-0.57 relay, fill +6-12 % deep FIFO; lab host N -35/-44 %, provisional), one queue (row 249: deletes the client's re-ask machinery; its gain was the send-window lever's). V on ranked streams never run.
* What goes: ~19 lines name `fillMode`, ~25 the fill's own order, ~15 the `?window=v0` switch; ~20 unit tests touched, 5 browser checks, 6 docs, 18 lab files; to build: keep-ahead under a level series, a keep-part pause on the exact press. The window's own code (~95 + ~260 lines) stays.
* Owed, rules written: O0 (the owner's: does data used count against on demand), O1 V on ranked streams vs P and F, O2 memory, O3 the window at F's setting, O4 HEAD-FIRST's cine cell.
* Fixtures and limits: `dbts_b1` (g1, g8, exact), `dbts_c1-q8-g8-cut`, `usb_cine_long-q8-g8` (lossy-sourced), `uscine_crc1-q8-g8`; one 4-vCPU cloud host, software decode (CLEAN decode-bound), userspace relay; lab host form N only, one runner; no phone, no memory read; the runs timed older trees.
* **Owner decision**: O0, whether data used counts against on demand; nothing else moves until O1.
*In plain words, for the owner:* one window cannot replace both today without being worse somewhere: fetching ahead makes a far jump much slower on mobile-like links (the frames sent ahead block the one you asked for), and on demand uses half the data but waits on every turn. The code is already one mechanism with two numbers, so the two switches can become those numbers; whether to make the window the default waits on your answer about data use and on one run of the window over ranked streams, which lets a jump overtake the download.
