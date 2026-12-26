state: done
started: 2026-12-26 19:34 UTC
heartbeat: 2026-12-26 19:39 UTC
by: 5ucPAW8E
outputs: claude/exact-writes-bounded, bf428ac6f, PR #1026

## Resume

2026-12-26 19:37 UTC: fix + tests pushed 9dc2d98b7 on claude/exact-writes-bounded (both mutants fail, suite 200 passed); next: line doc, gate, draft PR into claude/release-gather-13
2026-12-26 19:34 UTC: claimed. Next: the brief.

## Result

Done: `claude/exact-writes-bounded` `bf428ac6f`, draft PR #1026 into `claude/release-gather-13`.
Change: beside an exact file, asks' writes sit in a JoinSet of their own (`ask_writes`), at most ASKS_AHEAD (8) unacknowledged before the next spawn, drained in `Link::finish`; fills' `acks` not counted (F1). Removes nothing.
Tests (measured, loopback unit tests): `exact_frames_read_and_unsent_are_bounded` un-ignored and passing, failing with the bound removed; new `an_exact_ask_is_not_held_behind_fills_unacknowledged` (16 fills written, server's datagrams dropped, the exact ask's stream written within 3 s) passing, failing under the `acks.len()` form; 11 exact-file tests green 5 runs in a row; server suite 200 passed, 5 ignored (4 IPv6, the admission defect).
Docs: transport `design.md` Rules line; `docs/lines/transport.md` (trimmed to 12 244 B, the merged tree's size step passes).
Not run: `scripts/gate.sh` stops at prerequisites (no wasm target here; log in `docs/queue/EXACT-WRITES-BOUNDED/gate.log`); comment budget ok, clippy adds nothing. CI did not run here.
Fixtures and limits: loopback, a UDP relay dropping the server's datagrams; no memory or time measured; no browser, phone or lab host.
For the owner: one session can no longer make the server read exact images into memory without limit; at most eight wait at a time, and an exact image never waits for the background download's acknowledgements. Its review (EXACT-WRITES-BOUNDED-REVIEW) decides the merge.
