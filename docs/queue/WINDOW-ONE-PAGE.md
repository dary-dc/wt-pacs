state: done
started: 2026-12-03 14:07 UTC
heartbeat: 2026-12-03 14:11 UTC
by: TaKHTEzT
outputs: claude/window-v1 6351c4bc2, 3f1ef3dfc (docs/design/window.md; linked from docs/design/client.md §3 and docs/lines/client.md); claude/work-ledger docs/queue/WINDOW-ONE-PAGE/numbers.py. Docs only, no PR (the brief's output is the branch).
## Resume
Done. WINDOW-ONE-PAGE-REVIEW is due (its needs, this row and WINDOW-V1-TAIL, are done), by a session that wrote none of it.
## Result
Inputs read at their tip: claude/window-v1 3c9b25302 (ask-model.md §13 to §13.17, after WINDOW-V1-FAST-FIX), claude/work-ledger
0d8252b9f (WINDOW-V1-TAIL, -READER, -COMMIT, -KEPT-READ, WINDOW-V0-TIMED, Amendment 9). Theory and arithmetic only: nothing built or run.
* One page, docs/design/window.md: the proposal's drawing; one table of seven experiences (today, proposed, what delivers it,
  dbts_b1 at 20 / 100 / 300 Mbit/s, each number labelled); the requests over time; five decisions, O4 first; unknowns; fixtures.
* Beyond memory (derived, goodput taken as the link rate, A): today nothing at the open, only what the reader passes; proposed,
  the view's other 16.2 MB, held ~9.3 / ~2.0 / ~1.2 s after the open; the exact series 75 MB; the cap G*T 75 MB / 375 MB / 1.1 GB,
  on the device's store, not memory (Amendment 9). A read-through sends the same bytes either way; the cost is a reader who leaves.
* Why off: ?window=v0's far jump during the keep part 0.58 -> 2.05 s on emulated LTE (x3.51), 1.52 -> 6.98 s on LOSS (x4.59)
  (measured, WINDOW-V0-TIMED); removed by a stream a frame ranked above the kept part with a run an ask does not end (O4; theory).
* First pass over 20 Mbit/s at 9.4 slices/s: 1.2 s of waits both arms (D); the gains are turns, bursts, jumps, a second pass.
* Decisions: O4 yes; the kept part on by default after O4 and READER's rule; O5 yes; the thumb drag as today; the tail 6, fixed
  (WINDOW-V1-TAIL supersedes §13's 0.3 W). Amendment 9's decisions used as decided.
* Fixtures and limits: dbts_b1 (50 slices; its q8 view measured at G 8, G 1 by bytes), dbts_c1 behind the jump rows; one
  4-vCPU cloud host, software decode, emulated links; one phone's decode rate (~22/s, 134 ms); no real link, no Safari or
  Firefox, no breast clip stored without loss. Gate not run: docs only; check_links.py 0 unresolved.

For the owner: today the viewer keeps the 15 slices around you ready, fetches each new one as you reach it, and lets the
network rest. The proposal also fetches the rest of the series onto the device in the background, compressed, about 16 MB
for one DBT view in the first 1 to 9 seconds depending on the link, so turning back, jumping or reading again needs no
network. It is built and switched off because a far jump made while that background download ran waited three to five
times longer (measured): data already sent stood in front. Giving the jump its own faster lane is a change to how the
server sends, and is your first decision (O4, recommended yes). Nothing speeds a first read over a slow link but fewer bytes.
