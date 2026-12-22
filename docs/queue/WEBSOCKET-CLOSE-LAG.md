state: done
started: 2026-12-22 16:31 UTC
heartbeat: 2026-12-22 17:05 UTC
by: b42GUoFc
outputs: claude/websocket-close-lag 3bc8ca7a9, draft PR 641

## Resume

2026-12-22 16:54 UTC: 17:05 UTC: counted 48 rows pushed (fix s164k medians 3/3 vs parent 10.5/16.5: P1 refuted by 1 frame, P2 holds); fix traces: the 3 are read before the client's Close leaves (~1 ms of the client's own) + 1 in hand. Test moved to current_thread (two-worker form failed inside loaded suite). Next: result section, design.md rule, line doc, gate, draft PR
2026-12-22 16:44 UTC: 17:25 UTC: cause traced (client Close on time; server reader runs 10-13 ms late while the writer runs), fix 4260d5b27 (yield per frame) behind test failing on parent 4aa9cfbce, page pushed 9e7e65b52 (docs/transport/evidence/websocket-close-mid-fill.md). Next: counted run: node docs/transport/evidence/websocket-close-mid-fill/run.mjs /tmp/claude-0/wt-disk /tmp/claude-0/t-parent /tmp/claude-0/t-fix 6 docs/transport/evidence/websocket-close-mid-fill/rows.jsonl
2026-12-22 16:35 UTC: 16:50 UTC: branch claude/websocket-close-lag (local) from release-v0 55da266aa; release build with lab-levers in target/; lab/waste-disk/trace-close.mjs (count.mjs + socket syscalls, client strace) written. Next: traced diagnostic sessions (s164k warm/stop) to tell (a) client Close late from (b) server reader starved
2026-12-22 16:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. `claude/websocket-close-lag` `3bc8ca7a9`, draft PR 641 into `claude/release-v0`, not merged.
Cause (b), traced on 7 sessions: the client's Close was on its socket 0.6–1.6 ms after close() in all; in the 3 that ran on, the server read it 10–13 ms later while the fill's writer kept writing; (a) ruled out. Mechanism (split lock, then the writer thread's next-task slot): theory.
Fix: `WsWriter::send_frame` yields once a frame. Test `a_websocket_close_mid_fill_is_read_within_a_frame` (one thread) fails first: 41 of 120 frames after the Close on the parent (5/5), 1 with the fix (13/13); a two-worker form failed in the loaded suite and is recorded as such.
Counted (page pushed at `9e7e65b52` before 48 interleaved rows, count.mjs stop cells, 6 rounds): s164k medians 10.5 → 3 and 16.5 → 3, worst 45 → 6; s2500k ~1 both. P1 (≤ 2) refuted by one frame, P2 and P3 hold. Traced: the remaining 2–3 are read before the Close leaves the client, so no further fix row.
Evidence: docs/transport/evidence/websocket-close-mid-fill.md (+ rows, traces); WIRE.md and transport design.md rule; line doc.
Fixtures: synthetic s164k/s2500k, one 4-vCPU container, loopback, one session at a time, node client; counts, not time.
Checks: server tests default and lab-levers green (8/8 suite runs interleaved with the parent's 8), comment budget ok, perf counts 9 as baseline; gate --quick stops at prerequisites here (no wasm32 target / wasm-pack), log on the ledger.
In plain words: the server's sender kept its listener from hearing a reader's goodbye for up to 13 ms, so it sent up to 45 frames nobody would see; it now pauses a moment after each frame, and the frames sent after a goodbye fell to about 3, which are gone before the goodbye even leaves the reader. No owner decision needed.
