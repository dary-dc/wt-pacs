state: done
started: 2026-12-24 15:32 UTC
heartbeat: 2026-12-24 16:01 UTC
by: BV2zvHLq
outputs: claude/reconnect-cases a10c465ab, PR 821

## Resume

2026-12-24 15:40 UTC: Draft PR 821 into claude/release-v0 at a10c465ab; local gate stopped at prerequisites (no WASM build: named, not installed); CI's gate on claude/release-reconnect-cases at a10c465ab. Next: read that run, then ledger done.
2026-12-24 15:39 UTC: a10c465ab: the page, design.md Open 2, lines/native.md pushed. Next: gate (--quick --no-browser --brief), the merged-tree line-doc check, draft PR into claude/release-v0, then ledger done.
2026-12-24 15:37 UTC: 787dbfe96: lab/visit-report/pauses.py and its test (in the gate), 5 of 6 mutants killed. Sources fetched in the session's scratch (sha256 noted). Next: write docs/native/evidence/reconnect-only-cases.md, the design.md Open 2 line, docs/lines/native.md, then the draft PR into claude/release-v0.
2026-12-24 15:34 UTC: Read the brief, SC and SHO on claude/switch-cases, telemetry.js (schema 5 steps), idle-session-redial.md; branch claude/reconnect-cases from release-v0 local, nothing pushed yet. Next: sources (web), the page docs/native/evidence/reconnect-only-cases.md, lab/visit-report/pauses.py with a test on synthetic lines.
2026-12-24 15:32 UTC: claimed. Next: the brief.

## Result

Done: `docs/native/evidence/reconnect-only-cases.md` on `claude/reconnect-cases` (draft PR 821 into `claude/release-v0`); sources and derived numbers, nothing run but a script on synthetic lines.
* A pause past the 30 s idle timeout, app in front: 2.6–5.2 an hour (*derived* from one 2024 count of 30 reading-room radiologists' interruptions, 5.2 an hour, every kind's median over 30 s); a phone reader's own rate not known.
* App away past 30 s: about 1.1 phone calls an hour (*derived*, same study); Android 14+ freezes a cached app after 10 s, iOS suspends after 5 s, so the 30 s idle timeout is the bound; no keep-alive can serve it.
* Planned server restarts: once in 9–60 days; crashes and unreachable families: not known.
* UDP blocked: 4.4 % of clients (2016), 3–5 % of networks, "commonly found in corporate networks": no reconnect serves it, only a TCP route (the browser has its WebSocket fallback; the native client none).
* Ranked by seconds an hour: UDP blocked (the whole visit without TCP), pauses 0–1.6 s, away 0–0.3 s, restarts under 0.002 s; crashes and families not known.
* Keep-alive priced: 41–55 kB an hour and about 340–680 J an hour on LTE at 10 s, for at most 1.6 s; a longer idle timeout sends nothing. Neither proposed.
* `lab/visit-report/pauses.py` counts pauses over 30 s in the kept reports; its test is in the gate, 5 of 6 mutants killed.
* No fix row: the native path is paused and ships to no reader; the browser already falls back to TCP; the TCP route is recorded in `docs/native/design.md` Open 2 for the native first version.
* Gate: this container stopped at prerequisites (no WASM build, named not installed); CI's gate on `claude/release-reconnect-cases` at `a10c465ab`: green (run 51616927419: product, lab, native, deploy).
Plain words: pauses longer than 30 s are common (about five an hour in a reading room) but cost a reader at most a second or two an hour, because the app reconnects only when it needs an image it lacks; the reconnect is small, needed first anyway, and built. What matters more is the 3–5 % of networks that block the product's traffic, which only a second route over ordinary web connections fixes.
Owner: run `lab/visit-report/pauses.py` on the deployment's visit reports; decide whether the native first version gets a TCP route.
