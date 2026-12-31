state: done
started: 2026-12-31 19:11 UTC
heartbeat: 2026-12-31 20:08 UTC
by: 3BLjq9iR
outputs: claude/ordered-list-only, 443468ed25, PR 1110

## Resume

2026-12-31 19:58 UTC: 24a73ba7b3: server, TS session, downloader + its tests, window tests done; waiting on contract/telemetry port; next: line doc, gate steps, PR, ledger page
2026-12-31 19:41 UTC: 9c8462efcb: server + WIRE.md/glossary done; two subagents porting downloader.test.mjs and contract/telemetry; next: viewer ?list, line counts, gate, PR, ledger page
2026-12-31 19:37 UTC: 1e4572f36e: server done (tests green, newest_list mutated: all caught), TS session want-only; next: downloader.test.mjs rewrite (subagent), contract + telemetry, docs, gate
2026-12-31 19:21 UTC: ec6ed4ebbf: server lists-only (newest_list.rs, forget, asks.rs/planner.rs gone, W 4 MiB, L always); next: server.rs tests, list_model.rs, then page (downloader.js, frame-session.ts), docs
2026-12-31 19:11 UTC: claimed; branch claude/ordered-list-only from claude/ordered-list 2b7c5af0da, reading server/src/transport and client/transport; next: remove request_frame/stream_frames/end_stream/asks.rs, add forget
2026-12-31 19:11 UTC: claimed. Next: the brief.

## Result

Built: the list is the only message that asks for frames, on `claude/ordered-list-only` at `443468ed25`, draft PR 1110 into `claude/release-v0`; page `docs/queue/ORDERED-LIST-ONLY-BUILD/page.md`. Not timed.
The design holds with one field, `forget` (LIST-NEVER-TWICE §5 A): the server keeps one place for the newest list and a written bit a frame (`newest_list.rs`); asks.rs, planner.rs, the channel of eight, request_frame/stream_frames/end_stream, the fill and the exact writes out of the loop go; L always on, W 4 MiB (`UNDER_WAY`).
The page sends one list, frames asked by name first (the exact press an entry), naming in forget once a frame landed or failed on its way on this connection; requestFrame/fillFrames/endStream and the per-ask timeout go; wider and whole series refused on this branch.
Checked: LIST-NEVER-TWICE's orders of events as server tests, every mutation caught; the promises' model test over the new loop; the page's forget rules tested and mutated; contract (node 121/121, browser dispatch 279/279, downloader 40/40), telemetry, window and TS tests ported. Porting found and fixed two page faults (a frame waited on, lost after a resume; a refused frame not waking the decoders).
Lines: product server +286 -649, page +171 -510; tests server +438 -1171, page +781 -1355.
Must follow (not changed): the WASM and native clients and the lab's Rust harnesses no longer build against common/fod; lab pages/scripts calling requestFrame/fillFrames or ask=fill:. No row opened: waits on the owner adopting lists only.
Gate: stops here at its WASM-build prerequisite; every product step after it run by hand, green; CI's native and lab parts fail for the reason above; CI's run on PR 1110 not read.
For the owner: lists only works and is smaller on both sides; the cost is the forget field, no wider/whole, no per-frame refusal or ask timeout, and the clients and lab tools still to be ported.
