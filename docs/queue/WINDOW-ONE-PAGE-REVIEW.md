state: done
started: 2026-12-03 14:47 UTC
heartbeat: 2026-12-03 14:50 UTC
by: Cq4fRaz5
outputs: claude/window-v1 c998d9334 (docs/design/window.md §Review), 9bc7e87c8 (docs/lines/client.md); rows WINDOW-ONE-PAGE-FIX and -FIX-REVIEW appended
## Resume
Done. Nothing left. Next: WINDOW-ONE-PAGE-FIX (B1, B2, N1, N2), then its -FIX-REVIEW.
## Result
Read blind: docs/design/window.md at claude/window-v1 562ac5f50, ask-model.md §13 to §13.18, ledger d8ade7609 (TAIL, READER,
COMMIT, KEPT-READ, WINDOW-V0-TIMED, Amendments 9 and 10); numbers.py run, its output matches the page. Nothing built or timed.
* Agrees with Amendment 9 and with WINDOW-V1-TAIL (6 fixed on dbts_b1, 4 on W 9, not by speed). Decision 4 is §13.7's, as fixed.
* **B1**: the 20 Mbit/s first-pass wait, 1.2 s, is READER's model "with the opening window held" (2.82 s at 20 Mbit/s); the
  page says "from the open". From the first picture it is ~3.8 s (D); the proposal waits 0 from a start ~4.1 s after the open, not ~9 s.
* **B2**: the jump row sets today's measured 0.58 s (relay LTE, 50 Mbit/s) and 1.52 s (LOSS, 20) on a software-decoding cloud host
  beside the proposal derived for the phone; and leaves out WINDOW-V0-TIMED's J2 (measured): reading a held frame back from the
  cache was no faster than the link (LTE x1.06, LOSS x1.41) until KEPT-READ's lever H (170 vs 254 ms, dbts_c1, one host, not built).
* N1: Amendment 10 (O4 held but for a beta; one scroll rule provisional) postdates the page's read. N2: today at G 8 holds W 16.
* Fixtures and limits as the page's: dbts_b1 (view q8 g8 measured, G 1 by bytes), dbts_c1 for J2; one cloud host, emulated links;
  one phone's decode rate; no real link, no 5G, no Firefox or Safari, no breast clip stored without loss.
Owner: none asked. In plain words: the page does what was asked and agrees with your window decisions; two numbers must be
corrected before deciding from it: a first read on a slow link waits ~3.8 s, not 1.2 s, if you start reading at the first slice,
and the jump row compares unlike machines and links and omits that stored slices measured no faster than fetching, until an unbuilt fix.
