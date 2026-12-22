state: done
started: 2026-12-22 13:15 UTC
heartbeat: 2026-12-22 13:19 UTC
by: h1Q2upoJ
outputs: claude/websocket-fallback, 79b19c1a4, PR 622

## Resume

2026-12-22 13:17 UTC: 2026-12-22 13:40 UTC: read the clients (head.js, downloader.js, session/ws/race-session.ts), ARCHITECTURE §The TCP fallback, PR 607's page and rows (one UA on both macOS), COMPLEXITY-SUMMARY item 8. Next: write docs/transport/evidence/websocket-fallback.md on claude/websocket-fallback (from release-v0 aa8e4958e), push, draft PR.
2026-12-22 13:15 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/websocket-fallback.md` on `claude/websocket-fallback` 79b19c1a4, draft PR 622 into `claude/release-v0`; design only, nothing built or run.
Today (read from code at aa8e4958e): a UDP-swallowing network gives 4 s blank then a failed page (4 s measured); a browser without WebTransport fails at once; Safari 27.2 on macOS 15 stalls every 7 frames (measured, PR 607) and the doubling stall watch makes a 50-frame fill wait ~381 s (derived).
Options, simplest first, each with the wait, who is moved for no reason and the code: A rule by browser; B WebSocket after a failed dial, remembered a day for the host (RFC 8305 head start as a variant); C after a stalled session, for the page; D the race.
Recommends B then C and removing the race (~+30 product lines, −40 and −136 of checks; theory until built). A fails on a measured fact: macOS 15 and 26 Safari send the same user agent in all 24 rows.
Scope: reading and quoted measurements (two macOS runners on loopback, headless Chromium, relay profiles); nothing on a phone or real network. Link check: the same 3 unresolved as release-v0.
In plain words: when WebTransport cannot open, open the WebSocket and remember it a day; when an open one goes silent, finish the page on the WebSocket. Owner: choose an option (or none).
