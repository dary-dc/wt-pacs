state: done
started: 2026-12-22 13:21 UTC
heartbeat: 2026-12-22 13:24 UTC
by: f9LhH26Y
outputs: docs/queue/WEBSOCKET-FALLBACK-DESIGN-REVIEW/findings.md; reviewed claude/websocket-fallback 79b19c1a4, PR 622

## Plan

Decides: whether PR 622's page (`claude/websocket-fallback` 79b19c1a4) can stand as the owner's choice: its facts true, each option at its best, the recommendation following from them.
1. Recheck each "today" row and each option's waits and code against `claude/release-v0` aa8e4958e (`downloader.js`, `head.js`, `race-session.ts`, the WebSocket client) and the quoted pages (PR 607's rows, ARCHITECTURE, RFC 8305).
2. An advocate per option (A rule by browser, B failed dial remembered, C stalled session, D race), each a subagent that wrote none of it: the option's best-effort shape, what the page gets wrong against it.
3. Blocker = a false fact the recommendation rests on, or an option shown below its best in a way that changes the choice. Findings in `docs/queue/WEBSOCKET-FALLBACK-DESIGN-REVIEW/findings.md`; blockers append a fix row and its review. Not merged.

## Resume

2026-12-22 13:21 UTC: 2026-12-22 13:21 UTC: plan pushed; the four advocacies and the code recheck running in a subagent (read only). Next: findings.md in docs/queue/WEBSOCKET-FALLBACK-DESIGN-REVIEW/, then ledger.py done.
2026-12-22 13:21 UTC: claimed. Next: the brief.

## Result

Done: blind review of PR 622 (`claude/websocket-fallback` 79b19c1a4), an advocate for each option A–D (one read-only subagent), nothing run. No blocker. ready to merge: claude/websocket-fallback, 79b19c1a4.
Checked true against aa8e4958e: the client is fixed at load; a 4 s Chromium dial rejection fails the page with no retry (the 5 s deadline never fires); no WebTransport fails at once; the stall wait doubles and is never reset in a page (381 s for 50 frames, recomputed); the race is reached by no page; all 24 Safari rows carry one user agent and `webTransport: "function"` on macOS 15 and 26 (measured).
Minor, m1–m5 in docs/queue/WEBSOCKET-FALLBACK-DESIGN-REVIEW/findings.md. m1: B's memory cannot be `localStorage` in downloader.js, which is a worker; use IndexedDB or pass it from the page (more lines than +20). m2: macOS 26 stalled 1 in 6 sessions, not 1 in 3. m3: the head-start variant cannot "reuse" a removed race-session.ts. m4: "measured on loopback" stretched to short links. m5: the sourced 45.2 % at 1 Gbit/s left out.
The transport line doc was not touched: the branch is not this row's.
In plain words: the page is right about what the viewer does today and why each option helps or not. Picking by browser cannot work because both Safaris look the same. The recommended pair (switch to the WebSocket when WebTransport cannot open, and when it goes silent) stands. One detail must change before building: the "remember for a day" note has to be kept where the background download code can reach it. Owner: choose an option (or none); the page can merge as is or with m1–m5 fixed.
