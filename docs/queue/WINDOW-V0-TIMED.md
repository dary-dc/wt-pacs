state: done
started: 2026-12-02 08:26 UTC
heartbeat: 2026-12-02 11:45 UTC
by: 4gb1n1uw
outputs: claude/window-v0-timed a27cd9d08 (from claude/window-v0-build dd17e31d8): lab/window-v0/jump.mjs,
  jump-summary.mjs, jump-1202.jsonl, jump-1202-summary.txt; ask-model.md §12.14; lines/client.md. No PR (rows and verdict).
## Resume
Done. Nothing left. Next: WINDOW-V0-SWAP reads §12.14 (refused), then RELEASE-ASKS-FIRST.
## Result
* **Verdict by §12.6's rule: refused.** Keep-ahead stays behind `?window=v0`; RELEASE-ASKS-FIRST becomes due.
* J1, a jump to 49 while the keep part runs (measured, median V/P [95 %]): LTE 584 -> 2048 ms x3.51 [3.07-5.43],
  LOSS 1521 -> 6981 ms x4.59 [4.41-4.76] (A/A x0.93-1.00); CLEAN x0.89, a tie. As predicted.
* J3, a jump inside the keep part: LTE x0.73 [0.59-0.77], LOSS x0.57 [0.51-0.61], as predicted; CLEAN x1.09.
* J2, after the series is held: LTE x1.06, LOSS x1.41: the predicted gain missed. A frame read back from the cache
  was no faster than one asked of the link (also dbts_c1: J1 x1.57, J2 x1.89 on LTE).
* First picture and decode-part fill tie on LTE and LOSS; on CLEAN V's fill is x1.08-1.16 slower (decode-bound host).
  Scroll (added, 9/9/5 runs): no step over 100 ms on CLEAN or LTE either arm, V's steps ~x1.13-1.19 slower; LOSS
  forward V x0.92, 23 waits against 27.
* The view's inter frames are as large as its keyframes (b1 0.463 vs 0.470 MB; c1 0.090 vs 0.092): sec 12.4's premise fails.
* Fixtures/limits: dbts_b1-q8-g8 (+107 MB exact) and dbts_c1-q8-g8-cut only; dbts_a1 not run (V = P there by
  construction); no ultrasound. One 4-vCPU container, SwiftShader, software decode, headless Chromium; decode-bound
  on CLEAN (claims an order there only); userspace relay, LTE without blackout; packets a byte proxy. 650 visits,
  632 kept, 18 void. No phone, Firefox or real link.
* No owner decision (rule 4's question stays WINDOW-V0-BUILD's, now moot for the release).

*For the owner:* the "download ahead" switch was timed against today's viewer on two DBT studies over three simulated
links. When you jump far while it is still downloading ahead, you wait much longer (about 1.5 s more on the LTE-like
link, 5.5 s more on the lossy one), because the data already sent ahead has to arrive before your frame can. When you
jump to something it already fetched, you wait less (0.3 to 1.5 s less). Once everything was downloaded, reading a
frame back from the phone's storage was not faster than fetching it again here, so storing ahead did not pay off in
latency on this machine. By the rule written before the runs, any slowdown blocks it, so it stays an off-by-default
switch for the later link work, and the simpler fallback row runs instead.
