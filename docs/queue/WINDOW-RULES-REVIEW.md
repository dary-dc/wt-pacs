state: done
started: 2026-12-03 16:07 UTC
heartbeat: 2026-12-03 16:11 UTC
by: K8PrJNKp
outputs: claude/window-v1 b44abedfd (docs/design/window.md §Review (WINDOW-RULES-REVIEW)), b1b754bcb (docs/lines/client.md); rows WINDOW-RULES-FIX and -FIX-REVIEW appended
## Resume
Done. Nothing left. Next: WINDOW-RULES-FIX (another session), then WINDOW-RULES-FIX-REVIEW.
## Result
Read: the rules at claude/window-v1 2e9578097 blind, then the page's tables, then code at claude/eval-release c5b811b9b (cache.js,
store.js, downloader.js serveKeep/quiet/again, controller.js's exact frame). Nothing built, run or timed: read in code or derived.
Fixtures: none run; the page's (dbts_b1, 50 slices, the largest; no multi-gigabyte series, no phone run).
* Ten situations answered from the rules alone: eight answered, one open (a frame that never comes), two with a debatable reach.
* B1: N-memory counts decoded frames only. cache.js holds each arrival in memory until its write, and writes wait for quiet(),
  which a read on a link or phone slower than the reader never reaches: coded bytes can pile up to the series' size (read in
  code; waitingPeak reported, not bounded). A full store adds 256 MiB coded beside the decoded 256 MiB. Fix: one limit for both.
* B2: N-pace has no number (the page's own: 9.4 slices/s, derived), and with its fix (the reader held) a withheld frame
  (store.js: never asked again) would hold the reader for ever. Smallest rule: shown missing under its number, passed.
* Minors: R0 literally stops R1 and R2 too (Amendment 12 names the background download); the CPU is an unlisted queue; the
  wire's congestion window and the paint's bound are not keepable/needed as written; store.js lets go the earlier frame at equal
  distance, dropping the one ahead when reading backwards (a break not in the table); two nevers need their scope.
Owner: none asked. In plain words: the four priorities are right. Two promises are not yet promises: memory should count the
compressed slices waiting to be stored on the phone as well as the pictures, since today these can grow to the whole series on a
slow link; and "never skip a slice at a reading pace" needs its number and a rule for a slice that can never arrive, or holding
the reader would freeze the viewer on it. A fix row and its re-review are queued.
