state: done
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 00:46 UTC
by: NeEEaTfN
outputs: claude/work-ledger, docs/queue/RULED-OUT-RECHECK/page.md, rows appended at f24d10d77

## Resume

2026-12-23 00:45 UTC: page.md pushed (25a019762); next: append RULED-OUT-CORRECTIONS, DATA-CHANNEL-SWITCH, QUIC-PART-LEVERS, PHONE-OWED-CELLS and their reviews to queue-measure, then done
2026-12-23 00:39 UTC: client, queue sweeps and advocate pushed (669c27d5c) under RULED-OUT-RECHECK/areas; native, decode, adr sweeps running; next: merge into page.md
2026-12-23 00:39 UTC: client, queue sweeps and advocate pushed under RULED-OUT-RECHECK/areas; native, decode, adr sweeps running; next: merge into page.md
2026-12-23 00:33 UTC: 00:50 skeleton and frame draft pushed (ledger 6b4429c5f); extraction subagents and an advocate running into scratchpad; next: merge tables into page.md, judge still-holds, append rows
2026-12-23 00:32 UTC: 00:40 five read-only extraction subagents running (native/transport, client, decode/ingest, ADRs/top docs, queue files) into scratchpad; next: merge into page.md, then the frame on cache-plan.md and README §4
2026-12-23 00:31 UTC: claimed 00:31; brief has its plan; next: sweep docs (release-v0 tip 2e57ee97a, app-frameworks/native-parts-survey branches) and queue files for ruled-out options into docs/queue/RULED-OUT-RECHECK/page.md on the ledger
2026-12-23 00:31 UTC: claimed. Next: the brief.

## Result

Page: docs/queue/RULED-OUT-RECHECK/page.md; the plain list (537 entries, each with its reason quoted, its goal, its kind, whether it holds) in its areas/. A reading of the documents at claude/release-v0 2e57ee97a, two unmerged evidence files and the ledger; nothing run or fetched; outside facts marked not re-checked.
309 still hold, 187 unclear (mostly judged on a desktop container, a relay or a 4x CPU stand-in for a phone), 40 no longer hold. Kinds: judgement 219, measurement 193 (mostly not a phone), sourced constraint 107, unchecked assumption 16.
No longer holds, first: the October app shapes (Slint, Flutter, Compose, React Native, MAUI) judged desktop first; the native QUIC door paused, now needed by candidates A and C; a WebRTC data channel put last for throughput, now the one family found that keeps a browser's connection on iOS; levers closed for want of a browser peer (0-RTT, ACK frequency, 4000 B payload, endpoint per core); phone cells never run; 15 stale lines overtaken by later decisions; getStats now on Chromium 160.
Rows appended with reviews: RULED-OUT-CORRECTIONS, DATA-CHANNEL-SWITCH, QUIC-PART-LEVERS, PHONE-OWED-CELLS.
The frame (page §4): each option set aside says what goal it was judged for, the kind of reason (only a sourced constraint eliminates), and what would bring it back; when a goal changes, whoever records it lists the options judged under the old goal. Tried on cache-plan.md §2 (passes as is) and native/README.md §4 (would have caught it). The advocate for today's practice was heard; the draft cut from six lines to three.
Owner decisions: whether the frame goes into CLAUDE.md; whether .NET MAUI joins APP-OPTIONS (set aside for "no Linux" alone); whether bbr stays the default before the phone rerun (the phone's Wi-Fi run favoured cubic-restart 9 of 10).
