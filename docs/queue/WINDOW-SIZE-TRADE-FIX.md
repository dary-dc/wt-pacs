state: done
started: 2026-12-07 03:45 UTC
heartbeat: 2026-12-07 03:46 UTC
by: 4T8rqn8z
outputs: claude/window-size-trade 68c2817a4 (from fce672693): docs/client/evidence/window-size.md §1.2, §1.5, §1.6, §3, §4, §5 and *In plain words* corrected in place, each *Was* kept; docs/client/design.md §Open's line; docs/lines/client.md. Nothing built or run; no PR (none named); not merged.
## Resume
Done. Next: WINDOW-SIZE-TRADE-FIX-REVIEW (a session that wrote neither the row, its review nor this fix): git diff fce672693..68c2817a4 on claude/window-size-trade.
## Result
WINDOW-SIZE-TRADE-FIX done 2026-12-07: both blockers and both nits closed in place, docs only, no new row run (the d = 5 cell not taken: derived instead, labelled).
* B1: §3 and §5 now say the cell could not tell W 8 from W 15, by construction (d = 10 past both tails at G 1: 3 or 4 behind at W 8, 7 at W 15, derived from wantFrom and the store's farthest-first eviction; one store of 16 at G 8); a step back of 4-7 at G 1 is a paint (~25 ms) at W 15 and a decode (~300 ms this host, ~0.15 s at the phone's 134 ms) at W 8, *derived*. design.md's line and the owner's paragraph follow.
* B2: §1.5 quotes ROUND2-MEMORY-READ item 3's mechanism (a sliding window of SharedArrayBuffers V8 counts as 0 external memory), quotes main's frame-buffer.js and design.md (transferred ArrayBuffers the default, 2026-12-03) and navigation-memory.md §7.1's cloud rows (transfer peaked 848-1 002 MiB PSS against 5 036-9 141 shared, W 15 sliding, 90 s cine); "never a kill" scoped as theory, not measured on a phone or at 512 MiB-1 GiB. §4 adds a sliding arm, pre-registered before any phone row: S-transfer (G 1, W 30, 0 -> 49 -> 0 at 10 a second, 10 passes, PSS and RSS + swap each pass, exit-info read) and S-shared as the positive control; prediction S-transfer within 10 % pass 1 to 10, under 1.5 GB, no kill; refuted otherwise. A sliding 1 GiB needs a series over 63 frames: no such fixture, owed.
* N1: 134 ms and ~22 a second point at claude/window-v1 docs/design/window.md §The experiences, today and proposed.
* N2: the rule drops "the tail at least one group"; §1.6 and §5 name it a second change, in nearestGroups.
Fixtures and limits: unchanged from the row (one 4-vCPU cloud host, software decode, dbts_b1 50 slices); the cloud memory rows cited are navigation-memory.md's, headless Chromium, not a phone.
For the owner: the page now says plainly that the test could not see a difference between today's memory and half of it, because it stepped back too far for either to reach; by arithmetic, half the memory would make short steps back (4 to 7 slices) wait a decode instead of being instant. And "1 GB never gets the tab killed" is now marked a prediction: the phone kills we saw came from the older shared buffers, which the browser was slow to free; the product now uses ordinary buffers, which stayed under about 1 GB on the cloud machine, and the phone test gets a sliding case to check it on the phone. No decision for you.
