state: done
started: 2026-12-30 17:41 UTC
heartbeat: 2026-12-30 17:52 UTC
by: 3qM8GX7V
outputs: claude/list-finish-or-cancel a3f56f996, PR 1099 (draft into claude/list-losses-traced); docs/queue/LIST-FINISH-OR-CANCEL/page.md

## Resume

2026-12-30 17:50 UTC: Results, verdict (finish stays), owner prose and proposed lines pushed (claude/list-finish-or-cancel). Next: gate --quick --brief, draft PR into claude/list-losses-traced, ledger done
2026-12-30 17:48 UTC: 3df52648f: theory, L, predictions pushed before the run. Next: node lab/want-message/model/run.mjs ARMS=T,S,S+pause,S+cancel,S+deep,S+deep+cancel [FRAME=500000|164000] > finish-*.jsonl, then results §4
2026-12-30 17:45 UTC: Claimed; read the spec, LIST-LOSSES-TRACED's page and model, quinn-proto 0.11.19 reset/set_priority/app_limited. Next: page §1 theory and §3 predictions on claude/list-finish-or-cancel (from claude/list-losses-traced bf0ae817b), pushed before the model's pause and cancel arms run
2026-12-30 17:41 UTC: claimed. Next: the brief.

## Result

Done 12-30. Finish stays the rule (model and theory; page `docs/queue/LIST-FINISH-OR-CANCEL/page.md`, evidence `docs/design/evidence/list-finish-or-cancel.md` on `claude/list-finish-or-cancel` a3f56f996, draft PR 1099 into `claude/list-losses-traced`; predictions pushed at 3df52648f before the run).
The case that pays: exact frames of ~2 MB and up at 20 Mbit/s and under, where the server holds the queue: pause or cancel take 0.2–0.5 s off a jump, flick, run or burst (model); theory 0.43 s mean at 2.15 MB, 0.96 s at 4.8 MB. At 0.5 MB at most 0.22 s, at 164 kB 80 ms, on the deep 103 Mbit/s link nothing (what is written is already in flight).
Neither passes the pre-registered rule (≥ 100 ms saved, no other cell over 20 ms worse): cancel loses 1.1 s when the reader turns back onto a cancelled frame and sends up to 1.64 bytes a byte; pause fills quinn's send window with paused frames and loses 0.3–0.4 s on a run (it wins only with 12–20 MB held a session, ×5–8). Re-check (pause listed, cancel the rest): still loses the run.
The shallow buffer alone takes 0.73 and 0.76 of a jump's gain over a deep one (2 MB, 20 Mbit/s); the rest, 0.38–0.44 s, is the frame being finished.
L: 1.25 × rate × (wake + read), not under one 35 kB `sendmsg` batch: 64 kB holds to 100 Mbit/s; 300 Mbit/s needs read-ahead (47 kB) or ~250 kB cold. The server counts it (`unsent_stream_bytes`), not quinn's send window (that would leave frames half written). No trial written: theory and model leave no choice open.
Read, no action: the page drops a reset stream silently (`pumpFramedStream`), its waiter left to time out; unreachable today (the server never resets), so nothing to fix unless cancel is chosen.
Limits: the model (one visit a cell, no loss, fitted send window, `cubic-restart` not `bbr-bound`), three simulated links, 5 and 300 Mbit/s in theory only, lossy size derived. Gate: stopped at prerequisites (no WASM build in the container); CI did not run.
Owner: how common slow links and large exact frames are among readers is not known here; only that would reopen the choice.
