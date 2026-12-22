state: done
started: 2026-12-22 22:13 UTC
heartbeat: 2026-12-22 22:32 UTC
by: 5gggVUnD
outputs: claude/surface-census f84f707bb, PR 677

## Resume

2026-12-22 22:27 UTC: 23:35: lists + run rows + lab/surface-census pushed; next: docs/surface-census/run.md, docs/surface-census.md (page), fix rows appended to queue, draft PR
2026-12-22 22:26 UTC: 23:20: four reading lists pushed; viewer checks (17 runs) done under JS+server coverage in scratchpad; next: coverage reports into docs/surface-census/run.md, then page + fix rows
2026-12-22 22:21 UTC: 22:40: three reading lists pushed (docs/surface-census/); client list and viewer coverage run in progress; next: run list, page, fix rows
2026-12-22 22:20 UTC: 22:35: reading lists server+page done (scratchpad, not yet committed); viewer checks running under JS CDP coverage + llvm instrument-coverage server; next: wire+client lists, merge, write docs page on claude/surface-census
2026-12-22 22:13 UTC: Claimed 22:15; branch claude/surface-census from release-v0 524e57ed0 (local); next: reading lists by area (subagents), then a run with coverage where the container allows
2026-12-22 22:13 UTC: claimed. Next: the brief.

## Result

Done: `docs/surface-census.md` on `claude/surface-census` f84f707bb, draft PR 677 into `claude/release-v0`; four reading lists (wire, page, server, client) each written blind of the others, a run list and its raw rows; `lab/surface-census/` the coverage harness. Nothing in the product changed.
By running (measured, 16 viewer-check runs, all passing; TS and WebSocket clients, refusals): the server never received `end_stream`, `end_session`, `frame_error` or `?ask=frame:N`; the page never ran `View`'s `valueAt`, `tick`, `ledger`, `cine` or the paint worker's own handler.
Candidates (13, reader loses nothing): page P1–P6 (unread fields, dead `connect` args, two mislisted keys, a double exact tally, two lab-only kinds, the paint worker's handler), wire W1–W4, URL U1, server S1–S2; each in a fix row appended with its review (PAGE-MESSAGES-TRIM, WIRE-ASKS-TRIM, URL-ALIASES-OUT, SERVER-FLAGS-TRIM, TRANSPORT-NAMES-PROPOSAL for the renames).
Not repeated: `View`'s lab calls are api-v0.md D2's built probe (`claude/api-v0-d2`), waiting for the owner; `--opening-ask`, `--raw-quic` (paths-inventory), the complexity summary's items. Held: `end_stream` until R3's wake arm is run or dropped.
Defects found, rows appended: the `exact` service has no `--websocket` under compose.yml though its TCP 4434 is published (DEPLOY-EXACT-WEBSOCKET); the page never closes its sessions on leave, so Chromium 141 holds them 30 s against the per-address bound (SESSION-CLOSE-ON-LEAVE).
Fixtures and limits: the gate's 3-frame grey HTJ2K series and the checks' own; one 4-core cloud container, headless Chromium 141, SwiftShader; not run: an exact series, a drop, a full cache, Firefox, a phone, the WASM client. Gate: stops at its prerequisites here (no WASM build); the reachable steps by hand, green: `docs/queue/SURFACE-CENSUS/gate.log`.
For the owner: most of the surface is used. What is not is small: a few fields nobody reads, two wire messages and a URL form only old lab tools send, three URL spellings that repeat `?preset=`, two server flags only the lab sets, and a few names meaning two things; each group is its own row and review, and none changes what a reader sees. The largest unused piece, `View`'s lab calls, already has a probe waiting for your V1 or V2 in api-v0.md. Two real defects turned up and are queued.
