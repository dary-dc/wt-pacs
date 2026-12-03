state: done
started: 2026-12-03 21:47 UTC
heartbeat: 2026-12-03 21:51 UTC
by: hEvyo9e6
outputs: docs/queue/EXACT-PATH-OPTIONS/page.md, floors.py, floors-output.txt (claude/work-ledger); docs/lines/client.md Open 2; nothing built, no PR
## Resume
Done. Nothing left. No review row appended: the row builds nothing and opens no PR; the protocol's builds (A at its best, C) are rows for the coordinator to queue if wanted.
## Result
1. B (one worker, two sessions) dropped: still two QUIC connections (WebTransport allowPooling defaults to false, S), so A's wire; the pause needs no second worker in A, the view worker already holds both clients (view-worker.js:101-104, 129).
2. C (one session, series named, exact frame ranked first) has the lower floor (derived, floors.py, dbts_b1 2.15 MB): during the view's download x0.15-0.49 of A's (7.32 -> 1.80 s at 18 Mbit/s behind 800 ms; 0.68 -> 0.23 at 103/46/20); at rest x0.33 at 92 ms, x0.49-0.91 at 46 ms or less. The cause is slow start: A's exact session never fills, so each press starts from quinn's 12 000 B; C rides the view's grown window. Even unranked, C stays under A.
3. C's cost: a wire change (no message names a series, common/fod/src/lib.rs:11-30), one session holding several stores on the server, a ranked stream (PR 473, not adopted). The ask-stream build QS ran 1.2 s over this floor on dbts_b1 at 18 Mbit/s (measured 2026-10-22, unexplained).
4. Levers for every option: the view paused while the exact frame is owed (not on main), the exact decoder warmed (first run x3.2, measured; whether a tiny codestream warms it is unknown), a 38 400 B start for A (-4 to -22 % during a download, derived).
5. Refuted if: random loss (one window cut for both; at 1 % Cubic holds ~3 Mbit/s), or a floor-checked C build loses to A at its best. Protocol: floors committed first, A at its best against C, each built by an advocate with equal time and read by a non-builder, 9 cells + two 1 % loss cells, stamps by stage, a stage over 1.5x its floor + A/A spread voids the run until explained, may end not decided.
Fixtures and limits: one exact series (dbts_b1), arithmetic on a fair-share and slow-start model, no run, no phone, no ultrasound clip.
In plain words: the Lossless button has its own line to the server, idle until pressed, so the server starts it slowly, about seven round trips before a 2 MB frame is through; the view's line is already at full speed. Using it, with the exact frame first, could save 0.1 s on a fast short link and 0.5-5 s on a loaded or far phone link (derived). That is a server and wire change, and its last cousin ran a second slower than the arithmetic allows for an unknown reason. Recommended (provisional): keep today's shape for the next release, try the cheap levers on it, and let a fair stage-by-stage race decide. No owner decision now.
