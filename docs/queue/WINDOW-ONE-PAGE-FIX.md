state: done
started: 2026-12-03 15:27 UTC
heartbeat: 2026-12-03 15:29 UTC
by: PoUcM1Qk
outputs: claude/window-v1 f792ae706 (docs/design/window.md, fixed in place, §Fixed), 251517885 (docs/lines/client.md); claude/work-ledger 3c0b857a7 (docs/queue/WINDOW-ONE-PAGE/numbers.py, its FIX line)
## Resume
Done. Nothing left. Next: WINDOW-ONE-PAGE-FIX-REVIEW (another session) reads §Fixed and writes §Re-review.
## Result
Read: window.md and §Review at 9bc7e87c8; ledger 3c834afa1 (Amendments 10, 11; READER §3; WINDOW-V0-TIMED; KEPT-READ). Docs only;
nothing built or run; scripts/gate.sh not run (no code changed). Every change is marked (B1/B2/N1/N2, WINDOW-ONE-PAGE-FIX).
* B1 (derived, numbers.py): at 20 Mbit/s a first pass waits ~3.9 s from the first picture (the review's ~3.8 plus the last
  decode), 1.2 s with the opening window (2.8 s) held, both arms; the proposal waits 0 from a start ~4.2 s after the open, not ~9.
* B2: jump row one derivation at each rate. Today, a group of 8 up to the frame: 0.36-1.66 s, mean 1.01 s at 20; 0.68 s at 100;
  0.66 s at 300 (derived, phone decode 134 ms a chained frame). Proposal 0.36/0.21/0.19 s from the wire, ~0.14 s from the device
  only once §13.4 step 4 is built. Under the table (measured, one 4-vCPU cloud host, software decode, userspace relay): J1 0.58 s
  LTE 50 Mbit/s, 1.52 s LOSS 20; J2 x1.06/x1.41, and KEPT-READ's account (b1 never in the cache; c1 376 vs 254 ms, lever H 170 ms).
* N1: Amendment 10 quoted (one scroll rule provisional; O4 held). Beyond the brief: Amendment 11 noted (O1 open again for a very
  fast scroll alone; jumps out of scope). N2: today at G 8 holds W 16, two whole groups.
* Fixtures and limits: dbts_b1 (view q8 g8 measured, G 1 by bytes), dbts_c1 for KEPT-READ; one cloud host, emulated links;
  one phone's decode rate; goodput assumed equal to the link rate; no real link, no Firefox or Safari, no lossless breast clip.
Owner: none asked. In plain words: the page now says that on a slow 20 Mbit/s link a reader who starts at the first slice waits
about 4 s in all on a first read, with today's viewer or the proposal; a reader who waits about 4 s before starting waits none
with the proposal. Jumps are now compared on the same footing: today's jump fetches and decodes up to eight slices (about 1 s on
average on a slow link), the proposal one; and the fast read-back from the device is marked as needing a fix not yet built.
