Done, blind review of QUIET-CLIENT-AT-RESTART (`claude/under-page-whole-restart-unheard` at `23b6ad798`, draft PR 956). No blocker. Not merged.
- Page before run: protocol `484a3097a` pushed 11:17:38 UTC; the first counted run, CI 51940082385, created 11:18:08.
- Rows recomputed with the branch's `verdict.py` from all three runs' `rows.jsonl`: every table cell reproduces. Lost close held 2 of 2; 5 of 12 held without the keep-alive; 6 of 6 within 0.43 s with it; fill whole within 3.67 s.
- Per-process logs read: every SIGTERM'd process sent its close, lost 4 of 9. The held rounds' new servers logged no reset. Reset times match the logs.
- Mutant redone (`client/native`, `cargo test --release`, Linux loopback): with the keep-alive line removed the quiet test fails 3 of 3 (5.0 s); with it, it passes 3 of 3, interleaved.
- Cost to an open view named: 73 B a second, the session kept open, a radio wake each second (theory). Nothing outside the brief changed; no simpler form found.
- Minors m1-m4 and M1 in `docs/queue/QUIET-CLIENT-AT-RESTART-REVIEW/findings.md`. m1: the owner's paragraph says 70 B each way (73 B in all). m2: run 1's `verdict.json` holds the older `endedBy`. M1: does a never-idle view keep pinging in the background? That is for the interval decision.
- Not run: `scripts/gate.sh` (review only, nothing pushed to the branch).
ready to merge: claude/under-page-whole-restart-unheard, 23b6ad798
For the owner: the work holds up. The runs show what the page says. Without the ping, a phone whose goodbye from the server got lost waited 30 seconds. With the ping it reconnected within half a second. The price is about 73 bytes a second in total, not 70 each way. Before picking the interval, check whether an open view keeps pinging while the app is in the background.
